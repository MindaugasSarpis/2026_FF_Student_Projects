"""Job Copilot for CVbankas: ranked matches, an application tracker and job-market insights.

Run:  .venv/bin/streamlit run app.py
"""
import json
import os
import re
from datetime import date, timedelta

import altair as alt
import pandas as pd
import streamlit as st

import ai
from core import PROFILE_PATH, STATUSES, connect, profile_hash, profile_text, save_setting

st.set_page_config(page_title="Job Copilot · CVbankas", page_icon="🎯", layout="wide")
BLUE = "#257de0"
FOLLOW_UP_DAYS = 7
# :gray[...] renders as its own <span>, which the CSS below pushes to the right edge of the card title.
STATUS_ICON = {"Saved": ":gray[⭐]", "Applied": ":gray[✅ Applied]", "Interview": ":gray[🗣️ Interview]",
               "Offer": ":gray[🎉 Offer]", "Rejected": ":gray[❌ Rejected]", "Dismissed": ":gray[🚫]"}
con = connect()
for _k, _v in st.session_state.pop("pending_widgets", {}).items():
    st.session_state[_k] = _v
st.markdown("""<style>
[data-testid="stExpander"] summary > span { width: 100%; }
[data-testid="stExpander"] summary > span > div { flex: 1; }
[data-testid="stExpander"] summary [data-testid="stMarkdownContainer"] { flex: 1; }
[data-testid="stExpander"] summary p > span:last-child { float: right; margin-left: 1rem; }
</style>""", unsafe_allow_html=True)


# ---------- helpers ----------

def monthly_gross(row):
    """Rough gross €/month for filtering. Net is converted with ~60% take-home; hourly with 168 h/month."""
    vals = [v for v in (row["salary_min"], row["salary_max"]) if pd.notna(v)]
    if not vals:
        return None
    v = max(vals) * (168 if row["salary_period"] == "hour" else 1)
    return v / 0.6 if row["salary_basis"] == "net" else v


def salary_label(r):
    if pd.isna(r["salary_min"]) and pd.isna(r["salary_max"]):
        return "salary not stated"
    rng = "–".join(f"{x:,.0f}".replace(",", " ") for x in (r["salary_min"], r["salary_max"]) if pd.notna(x))
    unit = "€/mo" if r["salary_period"] == "month" else "€/h"
    return f"{rng} {unit} {'gross' if r['salary_basis'] == 'gross' else 'net'}"


def age_label(r):
    """English version of CVbankas' 'prieš 11 d.' / 'Liko 3 dienos'."""
    if pd.notna(r["days_ago"]):
        d = int(r["days_ago"])
        return "Posted today" if d == 0 else f"Posted {d} day{'s' if d > 1 else ''} ago"
    left = re.search(r"Liko (\d+) (dien|val)", r["age_text"] or "")
    if left:
        return f"Closes in {left[1]} {'day(s)' if left[2] == 'dien' else 'hour(s)'}"
    return None


def load_letters(job_id):
    raw = con.execute("SELECT cover_letter FROM applications WHERE job_id=?", (job_id,)).fetchone()[0]
    try:
        return json.loads(raw)
    except (json.JSONDecodeError, TypeError):  # letters made before LT+EN were plain text
        return {"Letter": raw}


def save_letter(job_id, lang, text):
    versions = load_letters(job_id)
    versions[lang] = text
    con.execute("UPDATE applications SET cover_letter=? WHERE job_id=?", (json.dumps(versions, ensure_ascii=False), job_id))
    con.commit()


def on_letter_edit(job_id, lang, key):
    save_letter(job_id, lang, st.session_state[key])


def keep_open(job_id):
    st.session_state["open_job"] = job_id


def set_status(job_id, status):
    today = date.today().isoformat()
    con.execute(
        "INSERT INTO applications (job_id, status, applied_on, updated_at) VALUES (?,?,?,?) "
        "ON CONFLICT(job_id) DO UPDATE SET status=excluded.status, updated_at=excluded.updated_at, "
        "applied_on=COALESCE(applications.applied_on, excluded.applied_on)",
        (job_id, status, today if status == "Applied" else None, today))
    con.commit()


def save_tracker_edits(apps, key):
    today = date.today().isoformat()
    for idx, change in st.session_state[key]["edited_rows"].items():
        job_id = apps.iloc[int(idx)]["job_id"]
        for col in ("status", "applied_on", "notes"):
            if col in change:
                con.execute(f"UPDATE applications SET {col}=?, updated_at=? WHERE job_id=?", (change[col], today, job_id))
        if change.get("status") == "Applied":
            con.execute("UPDATE applications SET applied_on=COALESCE(applied_on, ?) WHERE job_id=?", (today, job_id))
    con.commit()


def bar_chart(df, cat, val, x_title, fmt=",.0f", height=None, extra_tooltip=()):
    tooltip = [alt.Tooltip(cat, title=cat.capitalize()), alt.Tooltip(val, title=x_title, format=fmt), *extra_tooltip]
    chart = (alt.Chart(df).mark_bar(color=BLUE, cornerRadiusEnd=4, height={"band": 0.7})
             .encode(y=alt.Y(cat, sort="-x", title=None,
                            axis=alt.Axis(labelOverlap=False, labelLimit=260, labelFontSize=13)),  # always show every label
                     x=alt.X(val, title=x_title), tooltip=tooltip)
             .properties(height=height or max(160, 34 * len(df))))
    st.altair_chart(chart, width="stretch")
    with st.expander("Show table"):
        st.dataframe(df, hide_index=True, width="stretch")


def load_jobs(ph):
    df = pd.read_sql_query(
        "SELECT j.*, s.quick_score, s.quick_reason, s.deep_score, s.deep_json, a.status "
        "FROM jobs j LEFT JOIN scores s ON s.job_id=j.id AND s.profile_hash=? "
        "LEFT JOIN applications a ON a.job_id=j.id WHERE j.active=1", con, params=(ph,))
    df["gross_month"] = df.apply(monthly_gross, axis=1)
    df["score"] = df["deep_score"].fillna(df["quick_score"])
    return df


profile = profile_text()
ph = profile_hash(profile)
has_profile = len(profile.strip()) > 40
has_key = ai.has_key()
jobs = load_jobs(ph)
n_scored = int(jobs["quick_score"].notna().sum())

# ---------- sidebar: setup checklist ----------

def key_form(prefix):
    """Paste-and-save form for the DeepSeek key (checked with DeepSeek before saving)."""
    key = st.text_input("DeepSeek API key", type="password", key=f"{prefix}_key", placeholder="sk-…",
                        help="Get one at platform.deepseek.com → API keys. Saved only on this computer.")
    if st.button("Save key", key=f"{prefix}_save", type="primary", width="stretch", disabled=not key.strip()):
        with st.spinner("Checking the key with DeepSeek…"):
            ok, msg = ai.check_key(key.strip())
        if ok:
            ai.save_key(key.strip())
            st.session_state["pending_widgets"] = {f"{prefix}_key": ""}
            st.rerun()
        st.error(msg)


def run_refresh():
    import scrape
    bar = st.progress(0.0, "Connecting to CVbankas…")
    try:
        r = scrape.refresh(con, progress=lambda p, msg: bar.progress(p, msg))
    except Exception as e:
        st.error(f"Refresh stopped: {e}. Nothing was removed; try again later.")
        return
    note = f"{r['found']:,} live ads · {r['new']:,} new · {r['gone']:,} gone"
    if not r["complete"]:
        note += " (incomplete pass, so nothing was marked as gone)"
    if ai.has_key():  # new ads get categories and, with a profile, scores straight away
        bar.progress(0.0, "Categorising new ads…")
        ai.categorise(con, progress=lambda p: bar.progress(p, f"Categorising new ads… {p:.0%}"))
        if has_profile:
            bar.progress(0.0, "Scoring new ads…")
            ai.quick_score(con, profile, progress=lambda p: bar.progress(p, f"Scoring new ads… {p:.0%}"))
    st.session_state["refresh_note"] = note
    st.rerun()


last_refresh = con.execute("SELECT MAX(last_seen) FROM jobs").fetchone()[0]

with st.sidebar:
    st.title("🎯 Job Copilot")
    if note := st.session_state.pop("refresh_note", None):
        st.success(f"Refreshed: {note}")

    st.markdown(f"{'✅' if has_key else '⬜'} **1.** DeepSeek key" + (f" `{ai.masked_key()}`" if has_key else ""))
    if not has_key:
        key_form("sidebar")

    st.markdown(f"{'✅' if len(jobs) else '⬜'} **2.** Job ads: {len(jobs):,} live"
                + (f" · updated {last_refresh}" if last_refresh else ""))
    if st.button("🔄 Refresh ads from CVbankas", width="stretch", type="secondary" if len(jobs) else "primary",
                 help="Reads all CVbankas result pages, 1 per second (about 2–3 minutes)."):
        run_refresh()

    st.markdown(f"{'✅' if has_profile else '⬜'} **3.** Profile / CV filled in")
    st.markdown(f"{'✅' if n_scored else '⬜'} **4.** Ads scored ({n_scored:,}/{len(jobs):,})")
    if has_key and has_profile and n_scored < len(jobs):
        remaining = len(jobs) - n_scored
        label = f"Score the remaining {remaining} ad{'s' if remaining > 1 else ''}" if n_scored else "Score all live ads with AI"
        if st.button(label, type="primary" if not n_scored else "secondary", width="stretch"):
            bar = st.progress(0.0, "Scoring ads…")
            n = ai.quick_score(con, profile, progress=lambda p: bar.progress(p, f"Scoring ads… {p:.0%}"))
            st.success(f"Scored {n:,} ads")
            st.rerun()
    if has_key and jobs["category"].isna().any():
        if st.button("Categorise ads with AI (for charts)", width="stretch"):
            bar = st.progress(0.0, "Categorising…")
            ai.categorise(con, progress=lambda p: bar.progress(p, f"Categorising… {p:.0%}"))
            st.rerun()
    follow_ups = con.execute(
        "SELECT COUNT(*) FROM applications WHERE status='Applied' AND applied_on <= ?",
        ((date.today() - timedelta(days=FOLLOW_UP_DAYS)).isoformat(),)).fetchone()[0]
    if follow_ups:
        st.warning(f"⏰ {follow_ups} application(s) waiting {FOLLOW_UP_DAYS}+ days: time to follow up")

if jobs.empty:
    st.title("👋 Welcome to Job Copilot")
    st.markdown("1. Paste your **DeepSeek API key** in the sidebar (get one at platform.deepseek.com → API keys).\n"
                "2. Click **🔄 Refresh ads from CVbankas** to download the current job ads (about 2–3 minutes).\n"
                "3. Then fill in your profile and let the AI rank the ads for you.")
    st.stop()

tab_match, tab_track, tab_market, tab_profile, tab_settings = st.tabs(
    ["🎯 Matches", "📋 My applications", "📊 Job market", "👤 Profile", "⚙️ Settings"])

# ---------- tab 1: matches ----------

with tab_match:
    c1, c2, c3, c4 = st.columns([2, 2, 1.3, 1.2])
    cities = jobs["city"].value_counts().index.tolist()
    pick_cities = c1.multiselect("City", cities, placeholder="Any city")
    query = c2.text_input("Keyword", placeholder="e.g. analitikas, Python, Excel")
    min_gross = c3.number_input("Min. salary €/mo gross (approx.)", 0, 20000, 0, step=100)
    hide_dismissed = c4.toggle("Hide 'not interested'", True)

    view = jobs
    if pick_cities:
        view = view[view["cities"].apply(lambda s: any(c in (s or "") for c in pick_cities))]
    if query:
        hay = (view["title"] + " " + view["company"] + " " + view["description"].fillna("")).str.lower()
        view = view[hay.str.contains(query.lower(), regex=False)]
    if min_gross:
        view = view[view["gross_month"] >= min_gross]
    if hide_dismissed:
        view = view[view["status"] != "Dismissed"]

    if n_scored:
        view = view.sort_values(["quick_score", "days_ago"], ascending=[False, True], na_position="last")
        st.caption(f"{len(view):,} ads match the filters, best quick AI match first. 🔍 = analysed in detail (the card keeps its place).")
    else:
        view = view.sort_values("days_ago", na_position="last")
        msg = "Finish the setup steps in the sidebar to rank ads by fit with AI. Until then: newest first."
        st.info(msg)

    for _, r in view.head(30).iterrows():
        if pd.notna(r["deep_score"]):
            score = f"**{int(r['deep_score'])}** 🔍 (quick {int(r['quick_score'])}) · " if pd.notna(r["quick_score"]) else f"**{int(r['deep_score'])}** 🔍 · "
        else:
            score = f"**{int(r['quick_score'])}** · " if pd.notna(r["quick_score"]) else ""
        badge = f" {STATUS_ICON[r['status']]}" if pd.notna(r["status"]) else ""
        with st.expander(f"{score}{r['title']} — {r['company']} · {r['cities'] or '?'} · {salary_label(r)}{badge}",
                         expanded=st.session_state.get("open_job") == r["id"]):
            left, right = st.columns([3, 1])
            with left:
                if pd.notna(r["quick_reason"]):
                    st.markdown(f"*{r['quick_reason']}*")
                if pd.notna(r["deep_json"]):
                    d = json.loads(r["deep_json"])
                    st.markdown(f"**Detailed match: {d.get('score')}/100**: {d.get('summary', '')}")
                    m, g = st.columns(2)
                    m.markdown("**You have**\n" + "\n".join(f"- ✅ {x}" for x in d.get("matches", [])))
                    g.markdown("**You lack**\n" + "\n".join(f"- ⚠️ {x}" for x in d.get("gaps", [])))
                    if d.get("tips"):
                        st.markdown(f"💡 {d['tips']}")
                meta = [age_label(r),
                        f"{int(r['applicants'])} applicants" if pd.notna(r["applicants"]) else None,
                        f"{int(r['views'])} views" if pd.notna(r["views"]) else None]
                st.caption(" · ".join(x for x in meta if x))
                st.link_button("Open on CVbankas ↗", r["url"])
            with right:
                key = r["id"]
                if has_key and has_profile and st.button("🔍 Analyse in detail", key=f"deep{key}", width="stretch", on_click=keep_open, args=(key,)):
                    with st.spinner("Reading the full ad…"):
                        try:
                            ai.deep_score(con, r, profile)
                        except Exception as e:
                            st.error(str(e))
                            st.stop()
                    st.rerun()
                if r["status"] == "Saved":
                    if st.button("★ Saved (click to remove)", key=f"save{key}", width="stretch", on_click=keep_open, args=(key,)):
                        con.execute("DELETE FROM applications WHERE job_id=? AND status='Saved'", (key,)); con.commit(); st.rerun()
                elif st.button("⭐ Save", key=f"save{key}", width="stretch", on_click=keep_open, args=(key,)):
                    set_status(key, "Saved"); st.rerun()
                if st.button("✅ I applied", key=f"app{key}", width="stretch", on_click=keep_open, args=(key,)):
                    set_status(key, "Applied"); st.rerun()
                if st.button("🚫 Not interested", key=f"dis{key}", width="stretch", on_click=keep_open, args=(key,)):
                    set_status(key, "Dismissed"); st.rerun()
                if has_key and has_profile and st.button("✍️ Cover letter (LT + EN)", key=f"cl{key}", width="stretch", on_click=keep_open, args=(key,)):
                    with st.spinner("Writing…"):
                        letter = json.dumps(ai.cover_letters(con, r, profile), ensure_ascii=False)
                    set_status(key, "Saved")
                    con.execute("UPDATE applications SET cover_letter=? WHERE job_id=?", (letter, key)); con.commit()
                    st.toast("Cover letters (LT + EN) saved. Find them under My applications")

# ---------- tab 2: tracker ----------

with tab_track:
    apps = pd.read_sql_query(
        "SELECT a.job_id, j.title, j.company, j.cities, a.status, a.applied_on, a.notes, j.url, a.cover_letter "
        "FROM applications a JOIN jobs j ON j.id=a.job_id WHERE a.status != 'Dismissed' ORDER BY a.rowid DESC", con)
    if apps.empty:
        st.info("Nothing tracked yet. Use ⭐ Save or ✅ I applied on the Matches tab.")
    else:
        counts = apps["status"].value_counts()
        cols = st.columns(5)
        for col, s in zip(cols, ["Saved", "Applied", "Interview", "Offer", "Rejected"]):
            col.metric(s, int(counts.get(s, 0)))

        apps["applied_on"] = pd.to_datetime(apps["applied_on"]).dt.date
        apps["waiting_days"] = apps["applied_on"].apply(lambda d: (date.today() - d).days if pd.notna(d) else None)
        apps["follow_up"] = (apps["status"] == "Applied") & (apps["waiting_days"] >= FOLLOW_UP_DAYS)
        # The key changes whenever the saved data changes, so stale edits never linger on the wrong row.
        editor_key = "tracker-" + str(hash(tuple(map(tuple, apps[["job_id", "status", "applied_on", "notes"]].astype(str).values))))
        st.data_editor(
            apps.drop(columns=["cover_letter"]), hide_index=True, width="stretch", key=editor_key,
            on_change=save_tracker_edits, args=(apps, editor_key),
            disabled=["job_id", "title", "company", "cities", "url", "waiting_days", "follow_up"],
            column_config={
                "job_id": None,
                "status": st.column_config.SelectboxColumn("Status", options=STATUSES, required=True),
                "applied_on": st.column_config.DateColumn("Applied on"),
                "notes": st.column_config.TextColumn("Notes", width="large"),
                "url": st.column_config.LinkColumn("Ad", display_text="open ↗"),
                "waiting_days": st.column_config.NumberColumn("Days waiting"),
                "follow_up": st.column_config.CheckboxColumn("⏰ Follow up?"),
            })
        st.caption("Edit status, date or notes directly in the table; changes save automatically.")

        letters = apps[apps["cover_letter"].notna()]
        if not letters.empty:
            st.subheader("Cover letters")
            st.caption("Edit a letter directly (saved automatically), or tell the AI what to change and press ✨ Rewrite.")
            flags = {"Lithuanian": "🇱🇹 Lietuviškai", "English": "🇬🇧 English"}
            for _, r in letters.iterrows():
                jid = r["job_id"]
                with st.expander(f"{r['title']} — {r['company']}", expanded=st.session_state.get("open_letters") == jid):
                    for lang, text in load_letters(jid).items():
                        tkey, ikey, ukey = f"letter{jid}{lang}", f"instr{jid}{lang}", f"undo{jid}{lang}"
                        if tkey not in st.session_state:
                            st.session_state[tkey] = text
                        left, right = st.columns([3, 1.2])
                        left.text_area(flags.get(lang, lang), key=tkey, height=340, on_change=on_letter_edit, args=(jid, lang, tkey))
                        with right:
                            st.text_area("Tell the AI what to change", key=ikey, height=150,
                                         placeholder="e.g. shorter · put my Power BI project first · less formal · add that I can start in January")
                            if st.button("✨ Rewrite", key=f"rw{jid}{lang}", width="stretch", type="primary", disabled=not has_key):
                                instruction = st.session_state[ikey].strip()
                                if not instruction:
                                    st.warning("Write what to change first.")
                                else:
                                    job = con.execute("SELECT * FROM jobs WHERE id=?", (jid,)).fetchone()
                                    with st.spinner("Rewriting…"):
                                        new = ai.refine_letter(job, profile, lang if lang in flags else "the same language as the letter",
                                                               st.session_state[tkey], instruction)
                                    save_letter(jid, lang, new)
                                    st.session_state[ukey] = st.session_state[tkey]
                                    st.session_state["pending_widgets"] = {tkey: new, ikey: ""}
                                    st.session_state["open_letters"] = jid
                                    st.rerun()
                            if ukey in st.session_state and st.button("↩️ Undo last rewrite", key=f"ub{jid}{lang}", width="stretch"):
                                save_letter(jid, lang, st.session_state[ukey])
                                st.session_state["pending_widgets"] = {tkey: st.session_state.pop(ukey)}
                                st.session_state["open_letters"] = jid
                                st.rerun()

# ---------- tab 3: market ----------

with tab_market:
    monthly_gross_ads = jobs[(jobs["salary_basis"] == "gross") & (jobs["salary_period"] == "month")].copy()
    monthly_gross_ads["mid"] = monthly_gross_ads[["salary_min", "salary_max"]].mean(axis=1)
    snapshots = con.execute("SELECT MIN(first_seen), MAX(last_seen) FROM jobs").fetchone()
    gone = con.execute("SELECT COUNT(*) FROM jobs WHERE active=0").fetchone()[0]
    new = con.execute("SELECT COUNT(*) FROM jobs WHERE active=1 AND first_seen=?", (snapshots[1],)).fetchone()[0]

    k = st.columns(4)
    k[0].metric("Live ads", f"{len(jobs):,}")
    k[1].metric("Median salary (gross, €/mo)", f"{monthly_gross_ads['mid'].median():,.0f}".replace(",", " "))
    k[2].metric("Ads stating a salary", f"{jobs['salary_basis'].notna().mean():.0%}")
    k[3].metric(f"Ads gone since {snapshots[0]}", f"{gone:,}", f"+{new} new", delta_color="off")
    st.caption("Salary charts use only ads that state a **gross monthly** salary (midpoint of the range), "
               f"{len(monthly_gross_ads):,} ads, so net and gross are never mixed.")

    a, b = st.columns(2)
    with a:
        st.subheader("Where the jobs are")
        top = jobs["city"].value_counts().head(8).rename_axis("city").reset_index(name="ads")
        bar_chart(top, "city", "ads", "Live ads")
    with b:
        st.subheader("Biggest employers")
        named = jobs[~jobs["company"].str.contains("pavadinimas paslėptas", case=False, na=True)]  # skip anonymous ads
        top = named["company"].value_counts().head(8).rename_axis("company").reset_index(name="ads")
        bar_chart(top, "company", "ads", "Live ads")

    categorised = jobs["category"].notna().mean()
    if categorised >= 0.9:
        a, b = st.columns(2)
        with a:
            st.subheader("Ads by occupation")
            top = jobs["category"].value_counts().rename_axis("category").reset_index(name="ads")
            bar_chart(top, "category", "ads", "Live ads")
        with b:
            st.subheader("Median salary by occupation")
            g = monthly_gross_ads.groupby("category")["mid"].agg(["median", "count"]).reset_index()
            g = g[g["count"] >= 20].rename(columns={"median": "median_salary", "count": "ads"})
            bar_chart(g, "category", "median_salary", "Median gross €/month",
                      extra_tooltip=[alt.Tooltip("ads", title="Ads")])
    else:
        st.info(f"Occupation charts appear after **Categorise ads with AI** in the sidebar ({categorised:.0%} of ads done so far, about 75 cheap DeepSeek calls, ~1 min).")

    st.subheader("Salary distribution")
    hist = (alt.Chart(monthly_gross_ads[monthly_gross_ads["mid"] <= 8000])
            .mark_bar(color=BLUE, cornerRadiusTopLeft=4, cornerRadiusTopRight=4)
            .encode(x=alt.X("mid:Q", bin=alt.Bin(step=250), title="Gross €/month (range midpoint)"),
                    y=alt.Y("count():Q", title="Ads"),
                    tooltip=[alt.Tooltip("mid:Q", bin=alt.Bin(step=250), title="Salary band"), alt.Tooltip("count():Q", title="Ads")])
            .properties(height=260))
    st.altair_chart(hist, width="stretch")

    st.subheader("Competition: applicants per ad")
    comp = jobs[jobs["applicants"].notna()]
    st.caption(f"Only ads whose full page was collected ({len(comp):,}, mostly IT/automation/office roles), so this is not the whole market.")
    if len(comp):
        by = "category" if categorised >= 0.9 else "city"
        g = comp.groupby(by)["applicants"].agg(["median", "count"]).reset_index()
        g = g[g["count"] >= 10].rename(columns={"median": "median_applicants", "count": "ads"})
        bar_chart(g, by, "median_applicants", "Median applicants per ad", fmt=",.0f",
                  extra_tooltip=[alt.Tooltip("ads", title="Ads")])
        st.markdown("**Most-applied ads**")
        st.dataframe(comp.nlargest(10, "applicants")[["title", "company", "applicants", "views", "url"]], hide_index=True,
                     width="stretch", column_config={"url": st.column_config.LinkColumn("Ad", display_text="open ↗")})

# ---------- tab 4: profile ----------

with tab_profile:
    st.markdown("The AI compares every ad against this text. Paste your CV and **add what you want**: field, city, "
                "minimum salary, remote, languages. Hard limits written here are respected.")
    upload = st.file_uploader("Upload CV (PDF) to fill the box", type=["pdf"])
    initial = profile
    if upload is not None:
        from pypdf import PdfReader
        cv = "\n".join(p.extract_text() or "" for p in PdfReader(upload).pages)
        if cv.strip()[:200] not in profile:  # don't append the same CV again after saving
            initial = (profile.strip() + "\n\n## CV\n" + cv) if profile.strip() else "## What I'm looking for\n- \n\n## CV\n" + cv
    text = st.text_area("Profile", initial, height=420,
                        placeholder="## What I'm looking for\n- Junior data analyst or similar\n- Vilnius or remote\n- At least 1500 € gross\n\n## CV\n…")
    if st.button("Save profile", type="primary"):
        PROFILE_PATH.write_text(text, encoding="utf-8")
        st.success("Saved. Ads will be re-scored for the new profile when you press Score in the sidebar.")
        st.rerun()

# ---------- tab 5: settings ----------

with tab_settings:
    st.subheader("DeepSeek API key")
    if has_key:
        st.markdown(f"Current key: `{ai.masked_key()}` (saved only on this computer)")
        if st.button("Test key"):
            ok, msg = ai.check_key(os.environ["DEEPSEEK_API_KEY"])
            (st.success if ok else st.error)(msg)
        with st.expander("Replace key"):
            key_form("settings")
    else:
        key_form("settings")
    st.divider()
    st.subheader("Cover letter prompt")
    custom = ai.letter_prompt() != ai.DEFAULT_LETTER_PROMPT
    st.caption(("✏️ Using your own prompt. " if custom else "Using the default prompt. ")
               + "The AI follows these instructions for every new cover letter. `{language}` is replaced with "
               "Lithuanian and English in turn (both letters are written). Your profile and the full ad are sent along automatically.")
    if "prompt_box" not in st.session_state:
        st.session_state["prompt_box"] = ai.letter_prompt()
    st.text_area("Prompt", key="prompt_box", height=460)
    c1, c2, _ = st.columns([1, 1, 3])
    if c1.button("Save prompt", type="primary", width="stretch"):
        save_setting("letter_prompt", st.session_state["prompt_box"])
        st.success("Saved. New cover letters will use this prompt.")
    if c2.button("Reset to default", width="stretch", disabled=not custom):
        save_setting("letter_prompt", None)
        st.session_state["pending_widgets"] = {"prompt_box": ai.DEFAULT_LETTER_PROMPT}
        st.rerun()
