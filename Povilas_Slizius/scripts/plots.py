#!/usr/bin/env python3
"""Draw the figures for the report and slides into results/figures/.

fig01_calendar.png             HRV the night after every day of the year
fig02_every_night.png          every night by day type: HRV, lowest and average heart rate
fig03_weekend_slopes.png       every training weekend: Saturday -> Sunday (rest) -> Monday
fig04_weekday_month.png        average HRV vs my normal for each weekday in each month
fig05_sleep_diary.png          a typical night before each kind of morning
fig06_week_dumbbell.png        bedtime, wake-up and sleep before each weekday
fig07_sleep_calendar.png       hours of sleep every night of the year
fig08_weekly_sleep.png         hours of sleep per week
fig09_illness_episodes.png     the illnesses: temperature, breathing, heart rate, HRV
fig10_temp_vs_heart_rate.png   skin temperature against lowest heart rate, ill nights marked
fig11_illness_fingerprint.png  which signal reacts most on ill nights
fig12_breathing_year.png       breathing rate every night, illnesses marked
fig13_night_shape.png          the typical heart-rate curve through the night
fig14_lowest_vs_average.png    lowest against average heart rate, every night
fig15_daylight_loop.png        weekly HRV against day length, joined in time order
fig16_monthly_daylight.png     monthly HRV coloured by day length
fig17_predicted_vs_actual.png  prediction model: predicted against actual HRV
fig18_what_moves_hrv.png       prediction model: how much each factor changes HRV
fig19_hrv_vs_sleep.png         HRV against hours slept
fig20_sleep_stages.png         deep, REM, light and awake time after training, rest, illness
fig21_nap_latency.png          minutes to fall asleep with and without a nap
fig22_nap_clock.png            when I nap, by day type
fig23_nap_length.png           nap length against minutes to fall asleep

Reads data/processed/ and results/; run after clean.py, analyse.py, model.py
and naps.py. Figures are numbered in the order of the story for the slides. Run from the project folder: python3 scripts/plots.py
"""

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.dates as mdates  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from matplotlib.colors import LinearSegmentedColormap, TwoSlopeNorm  # noqa: E402
from matplotlib.patches import Rectangle  # noqa: E402

from week import Week  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
RES = ROOT / "results"
FIG = RES / "figures"

# One colour per meaning, used in every figure.
TEXT, MUTED, GRID, SHADE = "#191919", "#666666", "#e6e6e6", "#f2f2f2"
BLUE, ORANGE, AQUA, RED = "#257de0", "#f47230", "#00b894", "#ec4647"
TYPE_C = {"hard": BLUE, "double": ORANGE, "rest": AQUA}
TYPE_N = {"hard": "hard (Tue/Thu/Sat)", "double": "double (Mon/Wed/Fri)", "rest": "rest (Sun)"}
ORDER = ["hard", "double", "rest"]
WEEK = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
WEEK_LAB = [f"{d} ?" for d in WEEK]   # "Mon double", ...: set from config.json in main()
W = None                               # the training week (week.Week), set in main()
DIV = LinearSegmentedColormap.from_list("blue_red", [RED, "#efefef", BLUE])   # below / normal / above

plt.rcParams.update({
    "figure.dpi": 110, "savefig.dpi": 200, "font.size": 11,
    "axes.edgecolor": MUTED, "axes.labelcolor": TEXT, "xtick.color": MUTED, "ytick.color": MUTED,
    "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True, "axes.axisbelow": True,
    "grid.color": GRID, "grid.linewidth": 0.8, "axes.titleweight": "bold", "axes.titlesize": 13,
    "axes.titlelocation": "left", "legend.frameon": False,
})


def boolcol(s):
    return s.astype("boolean").fillna(False).astype(bool)


def save(fig, name, note=None):
    if note:
        fig.text(0.01, 0.012, note, fontsize=8, color=MUTED)
        fig.tight_layout(rect=(0, 0.04, 1, 1))
    else:
        fig.tight_layout()
    fig.savefig(FIG / f"{name}.png")
    plt.close(fig)


def hhmm(h):
    m = int(round((h % 24) * 60)) % 1440
    return f"{m // 60:02d}:{m % 60:02d}"


def clock_axis(ax, first, last):
    t = np.arange(first, last + 1)
    ax.set_xticks(t, [f"{x % 24:02d}:00" for x in t], fontsize=9)


# ------------------------------------------------------------------ figures


def fig_calendar(days):
    start = days.index.min() - pd.Timedelta(days=days.index.min().weekday())
    norm = TwoSlopeNorm(vmin=-15, vcenter=0, vmax=15)
    fig, ax = plt.subplots(figsize=(14, 3.7))
    for d, v in days["after_hrv_dev"].clip(-15, 15).items():
        w, wd = (d - start).days // 7, d.weekday()
        ax.add_patch(Rectangle((w, 6 - wd), 0.9, 0.9, lw=0, color="#ffffff" if pd.isna(v) else DIV(norm(v))))
        if days.loc[d, "after_ill"]:
            ax.add_patch(Rectangle((w, 6 - wd), 0.9, 0.9, fill=False, ec=TEXT, lw=1.6))
        if days.loc[d, "planned"] == "meet":
            ax.plot(w + 0.45, 6 - wd + 0.45, "o", ms=3, color=TEXT)
    brk = days.index[days["period"] == "break"]
    if len(brk):
        w0, w1 = (brk.min() - start).days // 7, (brk.max() - start).days // 7
        ax.plot([w0, w1 + 0.9], [7.25, 7.25], color=MUTED, lw=2)
        ax.text((w0 + w1) / 2, 7.45, "holiday, no training", ha="center", fontsize=9, color=MUTED)
    ax.set_xlim(-0.5, (days.index.max() - start).days // 7 + 1.5)
    ax.set_ylim(-0.2, 8.1)
    ax.grid(False)
    ax.set_yticks([6.45 - i for i in range(7)], WEEK, fontsize=9)
    months = pd.date_range(days.index.min(), days.index.max(), freq="MS")
    ax.set_xticks([(m - start).days / 7 for m in months], [m.strftime("%b") for m in months], fontsize=9)
    for side in ["left", "bottom"]:
        ax.spines[side].set_visible(False)
    ax.tick_params(length=0)
    ax.set_title("My HRV the night after every day (blue = above my normal, red = below)")
    cb = fig.colorbar(plt.cm.ScalarMappable(cmap=DIV, norm=norm), ax=ax, fraction=0.015, pad=0.01, ticks=[-15, 0, 15])
    cb.ax.set_yticklabels(["−15 ms", "normal", "+15 ms"], fontsize=8)
    cb.outline.set_visible(False)
    save(fig, "fig01_calendar",
         "Black outline: probably ill.   Dot: meet day.   The Sunday row is the bluest: the night after my rest day.")


def fig_every_night(train, rng):
    panels = [("after_hrv_dev", "ms vs my normal", "HRV"),
              ("after_rhr_dev", "bpm vs my normal", "Lowest heart rate"),
              ("after_avg_hr_dev", "bpm vs my normal", "Average heart rate")]
    fig, axes = plt.subplots(1, 3, figsize=(15, 4.8))
    for ax, (col, unit, title) in zip(axes, panels):
        ax.axhline(0, color=MUTED, lw=1)
        for i, t in enumerate(ORDER):
            x = train.loc[train["planned"] == t, col].dropna()
            ax.plot(i + rng.uniform(-0.3, 0.3, len(x)), x, "o", ms=4, color=TYPE_C[t], alpha=0.45, mec="none")
            ax.plot([i - 0.38, i + 0.38], [x.median()] * 2, color=TEXT, lw=3)
            ax.text(i + 0.42, x.median(), f"{x.median():+.0f}", va="center", fontsize=10, fontweight="bold")
        ax.set_xticks(range(3), ["hard\n(Tue/Thu/Sat)", "double\n(Mon/Wed/Fri)", "rest\n(Sun)"], fontsize=9)
        ax.set_ylabel(unit)
        ax.set_title(f"{title}, the night after", fontsize=12)
        ax.grid(axis="x", visible=False)
    save(fig, "fig02_every_night", "One dot per night (training period). Black line: median. Ill nights and meets left out.")


def fig_weekday_month(ok):
    tm = ok.copy()
    tm["m"] = tm.index.to_period("M")
    pv = tm.pivot_table(index="weekday", columns="m", values="after_hrv_dev", aggfunc="mean").reindex(WEEK)
    fig, ax = plt.subplots(figsize=(13, 3.9))
    im = ax.imshow(pv.clip(-12, 12), cmap=DIV, norm=TwoSlopeNorm(vmin=-12, vcenter=0, vmax=12), aspect="auto")
    ax.set_yticks(range(7), WEEK_LAB, fontsize=9)
    ax.set_xticks(range(pv.shape[1]), [m.strftime("%b") for m in pv.columns], fontsize=9)
    ax.grid(False)
    for (i, j), v in np.ndenumerate(pv.to_numpy()):
        if pd.notna(v):
            ax.text(j, i, f"{v:+.0f}", ha="center", va="center", fontsize=8, color=TEXT)
    ax.set_title("Average HRV vs my normal, by weekday and month (night after)")
    cb = fig.colorbar(im, ax=ax, fraction=0.02, pad=0.01)
    cb.outline.set_visible(False)
    cb.set_label("ms", fontsize=9)
    save(fig, "fig04_weekday_month", "Each cell: average of that weekday in that month. Sunday (rest) is blue in most months.")


def morning_groups(tr):
    seen = tr["swim_morning"]
    late = W.name(W.late) if W.late else "late"
    return [(f"Before a {W.early_time} practice\n({W.short(W.early, ' / ')})", tr["planned"].eq("double") & seen, ORANGE),
            (f"Before a {late}\nmorning practice ({W.late_time})",
             tr["planned"].eq("hard") & tr["weekday"].isin(W.late) & seen, BLUE),
            (f"No morning practice\n({W.short(W.no_morning, ' / ')})",
             tr["weekday"].isin(W.no_morning) & tr["planned"].ne("meet"), AQUA)]


def fig_sleep_diary(tr):
    fig, ax = plt.subplots(figsize=(13, 3.9))
    for i, (name, mask, color) in enumerate(morning_groups(tr)):
        g = tr[mask].dropna(subset=["before_bed_clock", "before_wake_clock", "before_sleep_h"])
        if g.empty:
            continue
        bq = g["before_bed_clock"].quantile([.25, .5, .75]) + 12      # hours after the previous midnight
        wq = g["before_wake_clock"].quantile([.25, .5, .75]) + 24
        y = 2 - i
        ax.barh(y, wq[.5] - bq[.5], left=bq[.5], height=0.46, color=color)
        for q in (bq, wq):
            ax.plot([q[.25], q[.75]], [y, y], color=TEXT, lw=1.2, alpha=0.6)
            for e in (q[.25], q[.75]):
                ax.plot([e, e], [y - .09, y + .09], color=TEXT, lw=1.2, alpha=0.6)
        ax.text(bq[.25] - 0.1, y, f"in bed {hhmm(bq[.5])}", ha="right", va="center", fontsize=9)
        ax.text(wq[.75] + 0.1, y, f"up {hhmm(wq[.5])}", ha="left", va="center", fontsize=9)
        h = g["before_sleep_h"].median()
        ax.text((bq[.5] + wq[.5]) / 2, y, f"{int(h)} h {int(round(h % 1 * 60)):02d} min asleep  (n = {len(g)})",
                ha="center", va="center", fontsize=10, color="white", fontweight="bold")
    ax.set_yticks([2, 1, 0], [g[0] for g in morning_groups(tr)], fontsize=10)
    clock_axis(ax, 21, 34)
    ax.set_xlim(20.3, 34.6)
    ax.grid(axis="y", visible=False)
    ax.spines["left"].set_visible(False)
    ax.tick_params(axis="y", length=0)
    ax.set_title("A typical night before each kind of morning")
    save(fig, "fig05_sleep_diary", "Bars: median bedtime to median wake-up. Whiskers: middle half of the nights. "
         "Practice mornings: only days Oura saw the swim.")


def fig_week_dumbbell(tr):
    fig, ax = plt.subplots(figsize=(12, 4.6))
    for i, wd in enumerate(WEEK):
        g = tr[(tr["weekday"] == wd) & tr["planned"].ne("meet")]
        if wd in W.early or wd in W.late:
            g = g[g["swim_morning"]]
        g = g.dropna(subset=["before_bed_clock", "before_wake_clock"])
        if g.empty:
            continue
        b, w = g["before_bed_clock"].median() + 12, g["before_wake_clock"].median() + 24
        c = ORANGE if wd in W.early else (BLUE if wd in W.late else AQUA)
        y = 6 - i
        ax.plot([b, w], [y, y], color=c, lw=5, solid_capstyle="round")
        ax.plot([b, w], [y, y], "o", color=c, ms=11, mec="white", mew=2)
        ax.text(w + 0.2, y, f"{g['before_sleep_h'].median():.1f} h", va="center", fontsize=10, fontweight="bold")
    ax.set_yticks(range(7), [f"{d} morning" for d in WEEK[::-1]])
    clock_axis(ax, 22, 34)
    ax.grid(axis="y", visible=False)
    ax.set_title("The night before each weekday: median bedtime, wake-up and hours slept")
    late = f"blue: {W.name(W.late)} practice, " if W.late else ""
    save(fig, "fig06_week_dumbbell", f"Orange: {W.early_time} practice mornings, {late}green: no morning practice. "
         "Practice mornings: only days Oura saw the swim.")


def fig_illness(nights):
    eps = [g for _, g in nights[nights["ill"]].groupby("ill_episode")]
    if not eps:
        return
    rows = [("temp_dev", "skin temp\n(°C vs normal)", MUTED), ("breath", "breathing\n(per min)", "#8c5cd1"),
            ("rhr", "lowest HR\n(bpm)", RED), ("avg_hr", "average HR\n(bpm)", ORANGE), ("hrv", "HRV\n(ms)", BLUE)]
    fig, axes = plt.subplots(len(rows), len(eps), figsize=(13, 9.5), sharey="row", squeeze=False)
    for j, g in enumerate(eps):
        a, b = g.index.min() - pd.Timedelta(days=7), g.index.max() + pd.Timedelta(days=7)
        w = nights.loc[a:b]
        for i, (col, unit, color) in enumerate(rows):
            ax = axes[i, j]
            ax.axvspan(g.index.min() - pd.Timedelta(hours=12), g.index.max() + pd.Timedelta(hours=12),
                       color=RED, alpha=0.12, lw=0)
            ax.plot(w.index, w[col], "-o", color=color, ms=4, lw=1.8)
            ax.xaxis.set_major_locator(mdates.DayLocator(interval=6))
            ax.xaxis.set_major_formatter(mdates.DateFormatter("%d %b"))
            ax.tick_params(axis="x", labelsize=8)
            if j == 0:
                ax.set_ylabel(unit, fontsize=9)
        axes[0, j].set_title(f"{g.index.min():%d %b} – {g.index.max():%d %b %Y}", fontsize=11)
    save(fig, "fig09_illness_episodes", "Each illness, a week before and after. Red band: nights flagged as probably ill.")


def fig_temp_vs_hr(nights):
    n = nights.dropna(subset=["temp_dev", "rhr_dev"])
    fig, ax = plt.subplots(figsize=(8, 5.5))
    ax.plot(n.loc[~n["ill"], "temp_dev"], n.loc[~n["ill"], "rhr_dev"], "o", ms=5, color=MUTED, alpha=0.35,
            mec="none", label="normal night")
    ax.plot(n.loc[n["ill"], "temp_dev"], n.loc[n["ill"], "rhr_dev"], "o", ms=9, color=RED, mec="white", mew=1.5,
            label="probably ill")
    ax.axvline(0.5, color=RED, ls="--", lw=1)
    ax.text(0.53, ax.get_ylim()[1] * 0.92, "+0.5 °C", color=RED, fontsize=9)
    ax.set_xlabel("skin temperature (°C above my normal)")
    ax.set_ylabel("lowest heart rate (bpm above my normal)")
    ax.legend(fontsize=9, loc="upper left")
    ax.set_title("Warm nights come with a higher heart rate")
    save(fig, "fig10_temp_vs_heart_rate")


def fig_monthly_daylight(nights, days):
    mon = nights[~nights["ill"]].copy()
    mon["dl"] = days["day_length_h"].reindex(mon.index - pd.Timedelta(days=1)).to_numpy()
    mm = mon.resample("MS").agg(hrv=("hrv", "mean"), dl=("dl", "mean"), n=("hrv", "count")).dropna()
    mm = mm[mm["n"] >= 15]                     # full months only
    seq = LinearSegmentedColormap.from_list("daylight", ["#cfe3f9", "#0b3c75"])
    cn = plt.Normalize(7, 17.3)
    fig, ax = plt.subplots(figsize=(13, 4.4))
    ax.bar(range(len(mm)), mm["hrv"], color=[seq(cn(v)) for v in mm["dl"]], width=0.75)
    for i, h in enumerate(mm["hrv"]):
        ax.text(i, h + 0.5, f"{h:.0f}", ha="center", fontsize=9)
    ax.set_xticks(range(len(mm)), [d.strftime("%b") for d in mm.index], fontsize=9)
    ax.set_ylim(30, max(60, mm["hrv"].max() + 4))
    ax.set_ylabel("average HRV (ms)")
    ax.grid(axis="x", visible=False)
    cb = fig.colorbar(plt.cm.ScalarMappable(cmap=seq, norm=cn), ax=ax, fraction=0.02, pad=0.01)
    cb.set_label("day length (h)", fontsize=9)
    cb.outline.set_visible(False)
    ax.set_title("Monthly HRV, coloured by how long the days were")
    save(fig, "fig16_monthly_daylight", "Darker = longer days. Full months only, ill nights left out.")


def fig_predicted(pr, ms):
    fig, ax = plt.subplots(figsize=(6.5, 6.2))
    lim = (min(pr[["actual", "model"]].min()) - 3, max(pr[["actual", "model"]].max()) + 3)
    ax.plot(lim, lim, color=MUTED, lw=1, ls="--")
    ax.text(lim[1] - 1, lim[1] - 3, "perfect", ha="right", fontsize=9, color=MUTED, rotation=45)
    ax.plot(pr["model"], pr["actual"], "o", ms=6, color=BLUE, alpha=0.6, mec="white", mew=1)
    ax.set_xlim(lim)
    ax.set_ylim(lim)
    ax.set_aspect("equal")
    ax.set_xlabel("predicted HRV (ms)")
    ax.set_ylabel("actual HRV (ms)")
    ax.set_title("Predictions vs reality (test nights)")
    save(fig, "fig17_predicted_vs_actual",
         f"Average error {ms['model']['mae']:.1f} ms; just guessing my baseline: {ms['guess_baseline']['mae']:.1f} ms.")


def fig_nap_clock(naps):
    hrs = np.arange(8, 21)
    fig, ax = plt.subplots(figsize=(12, 4.2))
    bottom = np.zeros(len(hrs))
    for t in ["double", "hard", "rest"]:
        c = naps.loc[naps["day_type"] == t, "start_clock"].astype(int).value_counts().reindex(hrs, fill_value=0).to_numpy()
        ax.bar(hrs, c, bottom=bottom, color=TYPE_C[t], width=0.8, label=TYPE_N[t], edgecolor="white", linewidth=1.5)
        bottom += c
    ax.set_xticks(hrs, [f"{h:02d}:00" for h in hrs], fontsize=9)
    ax.set_ylabel("naps")
    ax.grid(axis="x", visible=False)
    ax.legend(fontsize=9)
    ax.set_title("When I nap: after lunch, most of all on double days")
    save(fig, "fig22_nap_clock", "Nap start times over the year, by day type (meet and holiday days not shown).")


def fig_nap_length(pts):
    fig, ax = plt.subplots(figsize=(9, 5.5))
    for t in ORDER:
        s = pts[pts["planned"] == t]
        ax.plot(s["nap_min"], s["after_latency_min"], "o", ms=7, color=TYPE_C[t], alpha=0.6, mec="white", mew=1,
                label=TYPE_N[t])
    b = np.polyfit(pts["nap_min"], pts["after_latency_min"], 1)
    x = np.linspace(0, pts["nap_min"].max(), 2)
    ax.plot(x, np.polyval(b, x), color=TEXT, lw=1.5, ls="--")
    ax.set_xlabel("nap length (minutes)")
    ax.set_ylabel("minutes to fall asleep that night")
    ax.legend(fontsize=9)
    ax.set_title("Longer naps don't make falling asleep slower")
    save(fig, "fig23_nap_length", "One dot per nap day (training period). Dashed: straight-line fit.")


# --------------------------------------------------------------- new figures


def fig_weekend_slopes(ok):
    hrv = ok.loc[ok["period"] == "training", "after_hrv"]
    lines = []
    for sat in ok.index[(ok["weekday"] == "Sat") & (ok["period"] == "training")]:
        v = [hrv.get(sat + pd.Timedelta(days=k)) for k in range(3)]
        if all(pd.notna(x) for x in v):
            lines.append(v)
    if not lines:
        return
    lines = np.array(lines)
    fig, ax = plt.subplots(figsize=(7, 5.2))
    for v in lines:
        ax.plot([0, 1, 2], v, color=MUTED, alpha=0.25, lw=1)
    m = lines.mean(0)
    ax.plot([0, 1, 2], m, "-o", color=AQUA, lw=3.5, ms=10, mec="white", mew=2)
    for i, v in enumerate(m):
        ax.text(i, v + 1.8, f"{v:.0f} ms", ha="center", fontsize=11, fontweight="bold")
    ax.set_xticks([0, 1, 2], ["after Saturday\n(hard)", "after Sunday\n(rest)", "after Monday\n(double)"])
    ax.set_ylabel("HRV (ms)")
    ax.grid(axis="x", visible=False)
    ax.set_xlim(-0.3, 2.3)
    ax.set_title("Every weekend: HRV jumps after the rest day")
    save(fig, "fig03_weekend_slopes", f"Grey: each of {len(lines)} training weekends (ill nights and meets left out). Green: average.")


def fig_sleep_calendar(days):
    start = days.index.min() - pd.Timedelta(days=days.index.min().weekday())
    seq = LinearSegmentedColormap.from_list("sleep", ["#fde3cf", "#8a2c00"])
    sn = plt.Normalize(5, 9.5)
    fig, ax = plt.subplots(figsize=(14, 3.6))
    for d, v in days["after_sleep_h"].items():
        w, wd = (d - start).days // 7, d.weekday()
        ax.add_patch(Rectangle((w, 6 - wd), 0.9, 0.9, lw=0, color="#ffffff" if pd.isna(v) else seq(sn(v))))
    ax.set_xlim(-0.5, (days.index.max() - start).days // 7 + 1.5)
    ax.set_ylim(-0.2, 7.2)
    ax.grid(False)
    ax.set_yticks([6.45 - i for i in range(7)], WEEK, fontsize=9)
    months = pd.date_range(days.index.min(), days.index.max(), freq="MS")
    ax.set_xticks([(m - start).days / 7 for m in months], [m.strftime("%b") for m in months], fontsize=9)
    for side in ["left", "bottom"]:
        ax.spines[side].set_visible(False)
    ax.tick_params(length=0)
    cb = fig.colorbar(plt.cm.ScalarMappable(cmap=seq, norm=sn), ax=ax, fraction=0.015, pad=0.01)
    cb.outline.set_visible(False)
    cb.set_label("hours", fontsize=9)
    ax.set_title("Hours of sleep the night after every day (darker = longer)")
    save(fig, "fig07_sleep_calendar", "Monday, Wednesday and Saturday nights are the long ones: no early alarm the next morning.")


def fig_weekly_sleep(nights, days):
    ws = nights["sleep_h"].resample("W").agg(["sum", "count"])
    ws = ws[ws["count"] >= 6]
    brk = days.index[days["period"] == "break"]
    fig, ax = plt.subplots(figsize=(14, 4))
    colors = [MUTED if (d - pd.Timedelta(days=3)) in brk else BLUE for d in ws.index]
    ax.bar(ws.index, ws["sum"] / ws["count"] * 7, width=5, color=colors)
    ax.axhline(56, color=TEXT, lw=1, ls="--")
    ax.text(ws.index[0], 56.5, "8 h a night", fontsize=9, color=TEXT)
    ax.set_ylabel("hours of sleep per week")
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%b"))
    ax.set_title("How much I slept each week")
    save(fig, "fig08_weekly_sleep", "Blue: training weeks. Grey: holiday. Weeks with fewer than 6 nights recorded left out; "
         "the rest scaled to 7 nights.")


def fig_fingerprint(fp):
    if fp.empty:
        return
    fig, ax = plt.subplots(figsize=(10, 4.4))
    for i, (_, r) in enumerate(fp.iloc[::-1].iterrows()):
        z = r["change_in_sd"]
        ax.barh(i, z, color=RED if z > 0 else BLUE, height=0.55)
        ax.text(z + (0.08 if z >= 0 else -0.08), i, f"{z:+.1f}", va="center", ha="left" if z >= 0 else "right",
                fontsize=10, fontweight="bold")
    ax.axvline(0, color=TEXT, lw=1)
    ax.set_yticks(range(len(fp)), fp["measure"].iloc[::-1])
    ax.set_xlabel("change on ill nights, in typical night-to-night swings (standard deviations)")
    ax.grid(axis="y", visible=False)
    ax.set_title("My illness fingerprint: which signals react most")
    save(fig, "fig11_illness_fingerprint", "1 = one typical night-to-night swing of a healthy night. Bigger bar = clearer warning signal.")


def fig_breathing_year(nights, days):
    brk = days.index[days["period"] == "break"]
    fig, ax = plt.subplots(figsize=(14, 3.8))
    if len(brk):
        ax.axvspan(brk.min(), brk.max(), color=SHADE, lw=0)
    ax.plot(nights.index, nights["breath"], color="#8c5cd1", lw=1, alpha=0.5)
    ax.plot(nights.index, nights["breath"].rolling(7, center=True, min_periods=3).median(), color="#8c5cd1", lw=2.5)
    for _, g in nights[nights["ill"]].groupby("ill_episode"):
        ax.axvspan(g.index.min(), g.index.max() + pd.Timedelta(days=1), color=RED, alpha=0.18, lw=0)
    ax.set_ylabel("breaths per minute")
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%b"))
    ax.set_title("Breathing rate during sleep: steady, except when I'm ill")
    save(fig, "fig12_breathing_year", "Thin: each night. Thick: 7-night median. Red bands: probably ill. Grey: holiday.")


def night_kind(wake, nights, days):
    """'ill', 'rest' (after Sunday) or 'training' (after a hard/double day), else None."""
    if wake in nights.index and nights.loc[wake, "ill"]:
        return "ill"
    d = wake - pd.Timedelta(days=1)
    if d not in days.index or days.loc[d, "period"] != "training" or days.loc[d, "rest_mode"]:
        return None
    return {"rest": "rest", "hard": "training", "double": "training"}.get(days.loc[d, "planned"])


def fig_night_shape(profiles, nights, days):
    colors = {"training": BLUE, "rest": AQUA, "ill": RED}
    names = {"training": "after a training day", "rest": "after Sunday rest", "ill": "probably ill"}
    kinds = pd.Series({w: night_kind(w, nights, days) for w in profiles.index})
    xs = np.linspace(0, 100, profiles.shape[1])
    fig, ax = plt.subplots(figsize=(11, 4.8))
    for k in ["training", "rest", "ill"]:
        sub = profiles[kinds == k]
        if sub.empty:
            continue
        m = pd.Series(sub.median().to_numpy()).rolling(5, center=True, min_periods=1).mean().to_numpy()
        ax.plot(xs, m, color=colors[k], lw=3 if k != "ill" else 2, label=f"{names[k]} (n={len(sub)})")
        i = int(np.argmin(m))
        ax.plot(xs[i], m[i], "o", ms=10, color=colors[k], mec="white", mew=2)
    ax.set_xlabel("progress through the night (%)")
    ax.set_ylabel("bpm above the night's lowest point")
    ax.legend(fontsize=10)
    ax.set_title("The shape of a night: heart rate from falling asleep to waking")
    save(fig, "fig13_night_shape", "Median heart-rate curve (smoothed), each night stretched to the same length. "
         "Dots: where the typical curve bottoms out.")


def fig_lowest_vs_average(nights):
    n = nights.dropna(subset=["rhr", "avg_hr"])
    fig, ax = plt.subplots(figsize=(7.5, 6.5))
    ax.plot(n.loc[~n["ill"], "rhr"], n.loc[~n["ill"], "avg_hr"], "o", ms=5, color=BLUE, alpha=0.35, mec="none",
            label="normal night")
    ax.plot(n.loc[n["ill"], "rhr"], n.loc[n["ill"], "avg_hr"], "o", ms=9, color=RED, mec="white", mew=1.5,
            label="probably ill")
    b = np.polyfit(n["rhr"], n["avg_hr"], 1)
    x = np.linspace(n["rhr"].min(), n["rhr"].max(), 2)
    ax.plot(x, np.polyval(b, x), color=TEXT, lw=1.5, ls="--")
    r = np.corrcoef(n["rhr"], n["avg_hr"])[0, 1]
    ax.set_xlabel("lowest heart rate (bpm)")
    ax.set_ylabel("average heart rate through the night (bpm)")
    ax.legend(fontsize=9, loc="upper left")
    ax.set_title(f"Lowest and average heart rate move together (r = {r:.2f})")
    save(fig, "fig14_lowest_vs_average")


def fig_daylight_loop(dw):
    if len(dw) < 3:
        return
    sm = dw["hrv"].rolling(3, center=True, min_periods=1).mean()
    pts = np.column_stack([dw["day_length_h"], sm])
    cmap = plt.get_cmap("twilight_shifted")
    fig, ax = plt.subplots(figsize=(9, 6))
    for k in range(len(pts) - 1):
        ax.plot(pts[k:k + 2, 0], pts[k:k + 2, 1], color=cmap(k / len(pts)), lw=3, solid_capstyle="round")
    for k in range(0, len(pts) - 1, 4):
        ax.annotate("", xy=pts[k + 1], xytext=pts[k], arrowprops=dict(arrowstyle="->", color=TEXT, lw=1.2))
    shown = set()
    for d, (x, y) in zip(dw.index, pts):
        if d.month in (1, 3, 5, 6, 8, 10, 11) and (d.year, d.month) not in shown:
            shown.add((d.year, d.month))
            ax.text(x + 0.15, y + 0.6, d.strftime("%b"), fontsize=10, color=TEXT)
    ax.set_xlabel("day length in Vilnius (hours)")
    ax.set_ylabel("HRV (ms, 3-week smoothed)")
    ax.set_title("The year as a loop: same daylight, different HRV")
    save(fig, "fig15_daylight_loop", "Follow the arrows from December. Spring (days getting longer) runs below autumn "
         "at the same day length, so daylight alone does not explain HRV.")


def fig_what_moves(coef):
    items = [("hard", "hard training day", 1), ("double", "double training day", 1), ("meet", "meet day", 1),
             ("break", "holiday day", 1), ("before_temp_dev", "+1 °C skin temperature last night", 1),
             ("before_sleep_h", "+1 h sleep last night", 1), ("day_length_h", "+1 h of daylight", 1),
             ("before_hrv_dev", "+10 ms HRV last night", 10)]
    items = [it for it in items if it[0] in coef.index]
    fig, ax = plt.subplots(figsize=(11, 4.8))
    for i, (k, lab, sc) in enumerate(items[::-1]):
        e, lo, hi = coef.loc[k, "estimate"] * sc, coef.loc[k, "lo"] * sc, coef.loc[k, "hi"] * sc
        ax.barh(i, e, color=RED if hi < 0 else (BLUE if lo > 0 else MUTED), height=0.55)
        ax.plot([lo, hi], [i, i], color=TEXT, lw=1.2)
        ax.text(max(hi, 0) + 0.25, i, f"{e:+.1f} ms", ha="left", va="center", fontsize=9, fontweight="bold")
    ax.axvline(0, color=TEXT, lw=1)
    ax.set_xlim(right=ax.get_xlim()[1] + 1.2)
    ax.set_yticks(range(len(items)), [lab for _, lab, _ in items[::-1]], fontsize=10)
    ax.grid(axis="y", visible=False)
    ax.set_xlabel("change in tonight's HRV (ms): day types compared with a rest day, others holding everything else equal")
    ax.set_title("What moves tonight's HRV")
    save(fig, "fig18_what_moves_hrv", "Red: clearly lowers HRV. Blue: clearly raises it. Grey: not clear (the line crosses 0). "
         "Lines: 95% intervals.")


def fig_hrv_vs_sleep(nights):
    s = nights[~nights["ill"]].dropna(subset=["sleep_h", "hrv"])
    fig, ax = plt.subplots(figsize=(8, 5.8))
    ax.plot(s["sleep_h"], s["hrv"], "o", ms=5, color=BLUE, alpha=0.4, mec="none")
    edges = np.arange(4, 11.5, 1)
    mid, med = [], []
    for a, b in zip(edges[:-1], edges[1:]):
        x = s.loc[(s["sleep_h"] >= a) & (s["sleep_h"] < b), "hrv"]
        if len(x) >= 5:                       # medians from at least 5 nights
            mid.append((a + b) / 2)
            med.append(x.median())
    ax.plot(mid, med, "-o", color=TEXT, lw=2.5, ms=8, mec="white", mew=2, label="median per hour of sleep (5+ nights)")
    ax.set_xlabel("hours asleep")
    ax.set_ylabel("HRV that night (ms)")
    ax.legend(fontsize=9)
    ax.set_title("Does a longer sleep mean a higher HRV?")
    save(fig, "fig19_hrv_vs_sleep", "One dot per healthy night.")


def fig_sleep_stages(nights, days):
    stages = [("deep_min", "deep", "#0b3c75"), ("rem_min", "REM", BLUE), ("light_min", "light", "#9cc5f3"),
              ("awake_min", "awake", "#dddddd")]
    names = {"training": "after a training day", "rest": "after Sunday rest", "ill": "probably ill"}
    kinds = pd.Series({w: night_kind(w, nights, days) for w in nights.index})
    fig, ax = plt.subplots(figsize=(12, 3.6))
    for i, k in enumerate(["training", "rest", "ill"]):
        sub = nights[kinds == k]
        left = 0
        for col, lab, c in stages:
            v = sub[col].median()
            if pd.isna(v):
                continue
            ax.barh(2 - i, v, left=left, color=c, height=0.55, edgecolor="white", linewidth=2)
            if v > 25:
                ax.text(left + v / 2, 2 - i, f"{lab}\n{int(v // 60)}:{int(v % 60):02d}", ha="center", va="center",
                        fontsize=8, color="white" if lab in ("deep", "REM") else TEXT)
            left += v
    ax.set_yticks([2, 1, 0], [f"{names[k]} (n={int((kinds == k).sum())})" for k in ["training", "rest", "ill"]])
    ax.grid(axis="y", visible=False)
    ax.set_xticks(np.arange(0, 601, 60), [f"{h} h" for h in range(11)])
    ax.set_xlabel("time in bed (median minutes of each stage)")
    ax.set_title("What a night is made of: sleep stages")
    save(fig, "fig20_sleep_stages", "Median minutes of each sleep stage, from Oura's sleep staging.")


def fig_nap_latency(train, rng):
    fig, ax = plt.subplots(figsize=(11, 4.6))
    pos, ticks = 0, []
    for t in ORDER:
        for nap in (False, True):
            x = train[(train["planned"] == t) & (train["nap"] == nap)]["after_latency_min"].dropna()
            if len(x):
                ax.plot(pos + rng.uniform(-0.22, 0.22, len(x)), x, "o", ms=3.5, color=TYPE_C[t],
                        alpha=0.35 if nap else 0.2, mec="none")
                q = x.quantile([.25, .5, .75])
                ax.add_patch(Rectangle((pos - 0.3, q[.25]), 0.6, q[.75] - q[.25], fill=nap,
                                       fc=TYPE_C[t] if nap else "none", ec=TYPE_C[t], lw=2, alpha=0.6 if nap else 1))
                ax.plot([pos - 0.3, pos + 0.3], [q[.5]] * 2, color=TEXT, lw=2.5)
                ax.text(pos + 0.33, q[.5], f"{q[.5]:.0f}", va="center", fontsize=9, fontweight="bold")
            ax.text(pos, -4, "nap" if nap else "no nap", ha="center", fontsize=9, color=MUTED)
            pos += 1
        ticks.append(pos - 1.5)
        pos += 0.6
    ax.set_xticks(ticks, [TYPE_N[t] for t in ORDER], fontsize=10)
    ax.tick_params(axis="x", pad=18)
    ax.set_ylim(-7, 70)
    ax.set_ylabel("minutes to fall asleep")
    ax.grid(axis="x", visible=False)
    ax.set_title("Time to fall asleep that night, with and without a nap")
    save(fig, "fig21_nap_latency", "Box: middle half of the nights; line and number: median. Dots: single nights. "
         "Training period, ill nights left out.")


def main():
    global W, WEEK_LAB
    cfg = json.loads((ROOT / "config.json").read_text(encoding="utf-8"))
    W = Week(cfg)
    WEEK_LAB = [f"{d} {W.usual[d]}" for d in WEEK]
    rng = np.random.default_rng(cfg["analysis"]["seed"])     # same jitter on every run
    FIG.mkdir(parents=True, exist_ok=True)
    days = pd.read_csv(ROOT / "data/processed/days.csv", parse_dates=["date"], index_col="date")
    nights = pd.read_csv(ROOT / "data/processed/nights.csv", parse_dates=["wake_date"], index_col="wake_date")
    naps = pd.read_csv(ROOT / "data/processed/naps.csv", parse_dates=["date"])
    for c in ["after_ill", "before_ill", "rest_mode", "swim_morning"]:
        days[c] = boolcol(days[c])
    nights["ill"] = boolcol(nights["ill"])
    ok = days[~days["after_ill"] & ~days["rest_mode"] & days["planned"].ne("meet")]
    train = ok[ok["period"] == "training"]
    tr = days[(days["period"] == "training") & ~days["before_ill"]]
    t = RES / "tables"

    profiles = pd.read_csv(ROOT / "data/processed/night_hr_profiles.csv", parse_dates=["wake_date"], index_col="wake_date")
    days["nap"] = boolcol(days["nap"])
    train = train.assign(nap=days["nap"].reindex(train.index))

    # In story order: overview, training, sleep, illness, the night, daylight, model, naps.
    fig_calendar(days)
    fig_every_night(train, rng)
    fig_weekend_slopes(ok)
    fig_weekday_month(ok)
    fig_sleep_diary(tr)
    fig_week_dumbbell(tr)
    fig_sleep_calendar(days)
    fig_weekly_sleep(nights, days)
    fig_illness(nights)
    fig_temp_vs_hr(nights)
    fig_fingerprint(pd.read_csv(t / "illness_fingerprint.csv"))
    fig_breathing_year(nights, days)
    fig_night_shape(profiles, nights, days)
    fig_lowest_vs_average(nights)
    fig_daylight_loop(pd.read_csv(t / "daylight_weekly.csv", parse_dates=["week_ending"], index_col="week_ending"))
    fig_monthly_daylight(nights, days)
    fig_predicted(pd.read_csv(t / "model_test_predictions_hrv.csv", parse_dates=["date"], index_col="date"),
                  json.loads((RES / "model_summary.json").read_text(encoding="utf-8"))["model"]["hrv"])
    fig_what_moves(pd.read_csv(t / "model_coefficients_hrv.csv").set_index("term"))
    fig_hrv_vs_sleep(nights)
    fig_sleep_stages(nights, days)
    fig_nap_latency(train, rng)
    fig_nap_clock(naps)
    fig_nap_length(pd.read_csv(t / "naps_latency_points.csv"))
    print(f"Figures written to {FIG.relative_to(ROOT)}/")


if __name__ == "__main__":
    main()
