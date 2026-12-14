"""Figures for the project  ->  results/figures/*.png

    python src/make_plots.py                              # figures 1, 3, 4; fig 3 defaults to 2016-2025, no highlight  
    python src/make_plots.py --years 2024                 # figure 3 for one year
    python src/make_plots.py --years 2022-2024            # ... or one interval (a single image)
    python src/make_plots.py --years 2020,2021,2022       # ... or several images, one per entry
    python src/make_plots.py --years each                 # ... one image for every year in the data
    python src/make_plots.py --years each,2016-2025       # ... every year AND the whole interval
    python src/make_plots.py --years 2024 --months 6-9    # ... only summer
    python src/make_plots.py --figures 1,2,3,4            # also build the heatmaps (figure 2)

Figure 3 files are named by period, e.g. fig3_countries_by_cause_2021.png, so they do not overwrite
each other. When several are made in one run they share the same x-axis scale (so they can be compared).

1  fig1_europe_timeline.png          monthly ATFM delay per flight, 2016-today, with traffic
2  fig2_seasonality_heatmaps.png     month x year heatmaps (not built by default)
3  fig3_countries_by_cause_<period>.png   countries ranked by ATFM delay per flight (arrival and
                                     en-route), stacked by cause
4  fig4_cause_mix_by_year.png        ATFM delay per flight by year, stacked by cause
"""
from __future__ import annotations

import argparse
import calendar
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from common import (DATA_DIR, GROUP_COLORS, GROUP_ORDER, ISO3_NAME, RESULTS_DIR, cause_group_note,
                    load_all, load_delay_causes)

SOURCE = "Source: EUROCONTROL / Aviation Intelligence Portal (ansperformance.eu)"
C_ARR, C_ERT, C_TRAFFIC = "#c2410c", "#1d6fb8", "#0f9d8a"
MON = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]

plt.rcParams.update({
    "font.size": 10, "axes.spines.top": False, "axes.spines.right": False,
    "axes.titleweight": "bold", "axes.titlesize": 12, "figure.facecolor": "white",
})


# --------------------------------------------------------------------------
# helpers
# --------------------------------------------------------------------------
def month_index(df: pd.DataFrame) -> pd.DatetimeIndex:
    return pd.DatetimeIndex(pd.to_datetime(dict(year=df["year"], month=df["month"], day=1)))


def monthly(df: pd.DataFrame, partial: set, perday: bool = False) -> pd.DataFrame:
    """Monthly weighted ratio. Returns DataFrame[num, den, value] indexed by month start."""
    g = df.groupby(["year", "month"], as_index=False).agg(
        num=("num", "sum"), den=("den", "max" if perday else "sum"))
    g.index = month_index(g)
    g = g[[(y, m) not in partial for y, m in zip(g["year"], g["month"])]]
    g["value"] = g["num"] / g["den"].where(g["den"] > 0)
    return g[["num", "den", "value"]]


def rolling12(g: pd.DataFrame, full: pd.DatetimeIndex) -> pd.Series:
    g = g.reindex(full)
    return g["num"].rolling(12, min_periods=10).sum() / g["den"].rolling(12, min_periods=10).sum()


def parse_months(text: str) -> list:
    out = []
    for part in text.split(","):
        if "-" in part:
            a, b = part.split("-")
            out += list(range(int(a), int(b) + 1))
        else:
            out.append(int(part))
    return sorted(set(out))


def parse_years(text: str):
    """'2024' -> (2024, 2024); '2022-2024' -> (2022, 2024)"""
    if "-" in text:
        a, b = text.split("-")
        return int(a), int(b)
    return int(text), int(text)


def parse_periods(text: str, available_years: list) -> list:
    """'2024' | '2022-2024' | '2020,2021,2022' | '2019,2022-2024' | 'each' | 'each,2016-2025'
    -> list of (y0, y1); 'each' expands to every year in the data; duplicates are dropped."""
    out = []
    for part in (p.strip() for p in text.split(",") if p.strip()):
        items = [(y, y) for y in available_years] if part.lower() == "each" else [parse_years(part)]
        for it in items:
            if it not in out:
                out.append(it)
    return out


def months_tag(ms: list) -> str:
    """ASCII tag for file names: '' for all months, 'Jun-Sep', 'Jun', 'm1-3-7'"""
    if ms == list(range(1, 13)):
        return ""
    if ms == list(range(ms[0], ms[-1] + 1)):
        return MON[ms[0] - 1] if len(ms) == 1 else f"{MON[ms[0] - 1]}-{MON[ms[-1] - 1]}"
    return "m" + "-".join(str(m) for m in ms)


def months_label(ms: list) -> str:
    if ms == list(range(1, 13)):
        return "all months"
    if ms == list(range(ms[0], ms[-1] + 1)):
        return f"{MON[ms[0] - 1]}\u2013{MON[ms[-1] - 1]}"
    return ", ".join(MON[m - 1] for m in ms)


def save(fig, path: Path, dpi: int):
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, dpi=dpi, bbox_inches="tight")
    plt.close(fig)
    print(f"  wrote {path}")


# --------------------------------------------------------------------------
# figure 1: timeline
# --------------------------------------------------------------------------
def fig_timeline(tables, partial, out, dpi, rolling=False):
    arr = monthly(tables["arr_atfm_flt"], partial)
    ert = monthly(tables["ert"], partial)
    trf = monthly(tables["traffic"], partial, perday=True)
    full = pd.date_range(min(arr.index.min(), ert.index.min()), max(arr.index.max(), ert.index.max()), freq="MS")

    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(13, 7.6), sharex=True,
                                   gridspec_kw={"height_ratios": [3, 1.25], "hspace": 0.07})
    for g, col, name in ((arr, C_ARR, "Arrival airport ATFM delay (min per arriving flight)"),
                         (ert, C_ERT, "En-route ATFM delay (min per flight)")):
        gg = g.reindex(full)
        ax1.plot(full, gg["value"], color=col, lw=2.4, label=name)
        if rolling:
            ax1.plot(full, rolling12(g, full), color=col, lw=1.6, ls="--", alpha=0.5)
    top = max(arr["value"].max(), ert["value"].max())
    ax1.set_ylim(0, top * 1.08)
    ax1.set_xlim(full[0] - pd.Timedelta(days=20), full[-1] + pd.Timedelta(days=45))
    ax1.set_ylabel("minutes per flight")
    fig.suptitle("ATFM delay in Europe, per flight (monthly)", x=0.125, ha="left",
                 fontweight="bold", fontsize=13, y=0.995)
    ax1.legend(loc="lower left", frameon=False, bbox_to_anchor=(0.0, 1.0), ncol=2, fontsize=9)
    ax1.grid(axis="y", color="#e5e7eb")

    ax2.fill_between(trf.index, trf["value"] / 1000, color=C_TRAFFIC, alpha=0.7, step="mid")
    ax2.set_ylabel("flights per day\n(thousands, all airports)")
    ax2.set_ylim(bottom=0)
    ax2.set_xlim(ax1.get_xlim())
    ax2.grid(axis="y", color="#e5e7eb")
    ax2.xaxis.set_major_locator(mdates.YearLocator())
    ax2.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))

    note = SOURCE
    if partial:
        note += ". Incomplete months are left out (" + ", ".join(f"{MON[m - 1]} {y}" for y, m in sorted(partial)) + ")"
    note += ". Arrival delay is divided by arrivals at the monitored airports, en-route delay by en-route flights."
    fig.text(0.01, -0.005, note, fontsize=8, color="#6b7280", ha="left", va="top")
    save(fig, out / "fig1_europe_timeline.png", dpi)


# --------------------------------------------------------------------------
# figure 2: seasonality heatmaps (optional)
# --------------------------------------------------------------------------
def fig_heatmaps(tables, partial, out, dpi):
    series = (("Arrival airport ATFM delay\n(min per arriving flight)", monthly(tables["arr_atfm_flt"], partial), "YlOrRd"),
              ("En-route ATFM delay\n(min per flight)", monthly(tables["ert"], partial), "YlGnBu"))
    years = sorted({d.year for _, g, _ in series for d in g.index})
    fig, axes = plt.subplots(1, 2, figsize=(15, 0.42 * len(years) + 2.6))
    for ax, (title, g, cmap_name) in zip(axes, series):
        mat = np.full((len(years), 12), np.nan)
        for d, v in g["value"].items():
            mat[years.index(d.year), d.month - 1] = v
        cmap = plt.get_cmap(cmap_name).copy()
        cmap.set_bad("#eceff3")
        vmax = np.nanpercentile(mat, 97) if np.isfinite(mat).any() else 1
        im = ax.imshow(mat, aspect="auto", cmap=cmap, vmin=0, vmax=vmax)
        for i in range(len(years)):
            for j in range(12):
                v = mat[i, j]
                if np.isfinite(v):
                    ax.text(j, i, f"{v:.2f}", ha="center", va="center", fontsize=7.5,
                            color="white" if v > 0.62 * vmax else "#1f2937")
        ax.set_xticks(range(12), MON)
        ax.set_yticks(range(len(years)), years)
        ax.tick_params(length=0)
        for sp in ax.spines.values():
            sp.set_visible(False)
        ax.set_title(title, loc="left")
        cb = fig.colorbar(im, ax=ax, fraction=0.04, pad=0.02)
        cb.outline.set_visible(False)
        cb.set_label("min / flight")
    fig.suptitle("When do the delays happen? Month \u00d7 year (grey = no data)", x=0.01, ha="left",
                 fontweight="bold", fontsize=13)
    fig.text(0.01, 0.0, SOURCE + ". Colour scale capped at the 97th percentile so a few extreme months do not wash out the rest.",
             fontsize=8, color="#6b7280", ha="left", va="top")
    fig.tight_layout(rect=(0, 0.01, 1, 0.96))
    save(fig, out / "fig2_seasonality_heatmaps.png", dpi)


# --------------------------------------------------------------------------
# figure 3: countries by cause (arrival ATFM | en-route ATFM | pre-departure)
# --------------------------------------------------------------------------
def country_cause_table(rows, causes, y0, y1, months, min_flights):
    """Per country: minutes per flight by cause group (only airport-months / ANSP-months that
    are part of the indicator), plus the flights used as denominator."""
    r = rows[(rows["year"] >= y0) & (rows["year"] <= y1) & rows["month"].isin(months) & (rows["den"] > 0)]
    r = r[r["iso"] != ""]
    keys = r[["ent", "year", "month", "iso"]].drop_duplicates()
    c = causes[(causes["year"] >= y0) & (causes["year"] <= y1) & causes["month"].isin(months)]
    c = c.merge(keys, on=["ent", "year", "month"], how="inner")
    minutes = c.groupby(["iso", "group"])["minutes"].sum().unstack(fill_value=0)
    flights = r.groupby("iso")["den"].sum()
    minutes = minutes.reindex(columns=GROUP_ORDER, fill_value=0).reindex(flights.index, fill_value=0)
    per_flight = minutes.div(flights, axis=0)
    per_flight["total"] = per_flight.sum(axis=1)
    per_flight["flights"] = flights
    return per_flight[per_flight["flights"] >= min_flights].sort_values("total", ascending=False)


def shown_max(tab, top, highlight):
    """largest total among the rows that figure 3 will draw (top N plus the highlighted country)"""
    if tab.empty:
        return 0.0
    rows = list(tab.head(top).index) + ([highlight] if highlight in tab.index else [])
    return float(tab.loc[rows, "total"].max())


def draw_country_panel(ax, tab, groups, colors, top, highlight, title, unit_note, xmax_fixed=None):
    ax.set_title(title, loc="left", pad=20)
    ax.text(0, 1.015, unit_note, transform=ax.transAxes, fontsize=8, color="#6b7280", va="bottom")
    if tab.empty:
        ax.text(0.5, 0.5, "no data for this selection", transform=ax.transAxes, ha="center", va="center",
                color="#6b7280")
        ax.set_xticks([]); ax.set_yticks([])
        return
    show = tab.head(top)
    extra = None                                           # highlighted country that is outside the top N
    if highlight in tab.index and highlight not in show.index:
        extra = tab.loc[[highlight]]
        show = pd.concat([show, extra])
    missing = bool(highlight) and highlight not in tab.index   # highlighted country has no data here
    rows_n = len(show) + (1 if missing else 0)
    ypos_all = np.arange(rows_n)[::-1].astype(float)
    if extra is not None or missing:
        ypos_all[-1] -= 0.8                                # gap before the highlighted country
    ypos = ypos_all[:len(show)]
    left = np.zeros(len(show))
    for g in groups:
        ax.barh(ypos, show[g].to_numpy(), left=left, color=colors[g], height=0.72,
                edgecolor="white", linewidth=0.4)
        left += show[g].to_numpy()
    xmax = max(xmax_fixed if xmax_fixed else left.max(), 1e-9)
    labels = []
    for y, (iso, row) in zip(ypos, show.iterrows()):
        rank = list(tab.index).index(iso) + 1
        ax.text(row["total"] + xmax * 0.012, y, f"{row['total']:.2f}", va="center", fontsize=8.5,
                fontweight="bold" if iso == highlight else "normal")
        labels.append(ISO3_NAME.get(iso, iso) + (f"  (#{rank})" if extra is not None and iso == highlight else ""))
    tick_pos, tick_lab, hl_rows = list(ypos), list(labels), [i for i, iso in enumerate(show.index) if iso == highlight]
    if missing:
        tick_pos.append(ypos_all[-1]); tick_lab.append(ISO3_NAME.get(highlight, highlight)); hl_rows.append(len(tick_pos) - 1)
        ax.text(xmax * 0.02, ypos_all[-1], "no data for this selection", va="center", fontsize=8.5,
                color="#b91c1c", style="italic")
    ax.set_yticks(tick_pos, tick_lab)
    for i, lab in enumerate(ax.get_yticklabels()):
        if i in hl_rows:
            lab.set_fontweight("bold"); lab.set_color("#b91c1c")
    if extra is not None or missing:
        ax.axhline(ypos_all[-2] - 0.4, color="#9ca3af", lw=0.8, ls=(0, (3, 3)))
    ax.set_ylim(ypos_all.min() - 0.6, ypos_all.max() + 0.6)
    ax.set_xlim(0, xmax * 1.14)
    ax.set_xlabel("minutes per flight")
    ax.grid(axis="x", color="#e5e7eb")
    ax.set_axisbelow(True)


def render_countries(arr, ert, y0, y1, months, top, highlight, min_flights, xmax=(None, None)):
    n = max(min(top, len(arr)), min(top, len(ert)), 1) + 1
    fig, axes = plt.subplots(1, 2, figsize=(15, 0.36 * n + 3.2))
    period = f"{y0}" if y0 == y1 else f"{y0}\u2013{y1}"
    draw_country_panel(axes[0], arr, GROUP_ORDER, GROUP_COLORS, top, highlight, "Arrival airport ATFM delay",
                       f"per arriving flight; countries with \u2265 {min_flights:,} arrivals", xmax[0])
    draw_country_panel(axes[1], ert, GROUP_ORDER, GROUP_COLORS, top, highlight, "En-route ATFM delay",
                       f"per en-route flight handled by the country's ANSP; \u2265 {min_flights:,} flights", xmax[1])
    handles = [plt.Rectangle((0, 0), 1, 1, color=GROUP_COLORS[g]) for g in GROUP_ORDER]
    fig.legend(handles, GROUP_ORDER, loc="lower center", ncol=len(GROUP_ORDER), frameon=False,
               bbox_to_anchor=(0.5, -0.04))
    fig.suptitle(f"Which countries lose the most time, and why?  {period}, {months_label(months)}",
                 x=0.01, ha="left", fontweight="bold", fontsize=13)
    fig.text(0.01, -0.07, SOURCE + ". " + cause_group_note(), fontsize=7.5, color="#6b7280",
             ha="left", va="top", wrap=True)
    fig.tight_layout(rect=(0, 0.03, 1, 0.95))
    return fig


def fig_countries_multi(tables, causes, periods, months, top, highlight, min_flights, same_scale, out, dpi):
    """One image per period. With several periods the x-axes are shared so the images can be compared."""
    data = []
    for y0, y1 in periods:
        arr = country_cause_table(tables["arr_atfm_flt"], causes["apt"], y0, y1, months, min_flights)
        ert = country_cause_table(tables["ert"], causes["ert"], y0, y1, months, min_flights)
        data.append((y0, y1, arr, ert))
    xmax = (None, None)
    if same_scale and len(data) > 1:
        xmax = (max(shown_max(a, top, highlight) for _, _, a, _ in data) or None,
                max(shown_max(e, top, highlight) for _, _, _, e in data) or None)
        print(f"  figure 3: {len(data)} images share one x-axis scale "
              f"(arrival up to {xmax[0] or 0:.2f}, en-route up to {xmax[1] or 0:.2f} min/flight)")
    for y0, y1, arr, ert in data:
        fig = render_countries(arr, ert, y0, y1, months, top, highlight, min_flights, xmax)
        period = f"{y0}" if y0 == y1 else f"{y0}-{y1}"
        tag = months_tag(months)
        save(fig, out / f"fig3_countries_by_cause_{period}{'_' + tag if tag else ''}.png", dpi)


# --------------------------------------------------------------------------
# figure 4: cause mix by year
# --------------------------------------------------------------------------
def year_cause_table(rows, causes, months, partial):
    """Europe-wide, per year: minutes per flight by cause group, flights, and the months covered."""
    r = rows[(rows["den"] > 0) & rows["month"].isin(months)]
    r = r[[(y, m) not in partial for y, m in zip(r["year"], r["month"])]]
    keys = r[["ent", "year", "month"]].drop_duplicates()
    c = causes[causes["month"].isin(months)].merge(keys, on=["ent", "year", "month"], how="inner")
    minutes = c.groupby(["year", "group"])["minutes"].sum().unstack(fill_value=0)
    minutes = minutes.reindex(columns=GROUP_ORDER, fill_value=0)
    flights = r.groupby("year")["den"].sum()
    minutes = minutes.reindex(flights.index, fill_value=0)
    tab = minutes.div(flights, axis=0)
    tab["total"] = tab.sum(axis=1)
    tab["months"] = r.groupby("year")["month"].nunique()
    return tab


def fig_cause_mix(tables, causes, months, partial, out, dpi):
    panels = (("Arrival airport ATFM delay", year_cause_table(tables["arr_atfm_flt"], causes["apt"], months, partial)),
              ("En-route ATFM delay", year_cause_table(tables["ert"], causes["ert"], months, partial)))
    years = sorted(set(panels[0][1].index) | set(panels[1][1].index))
    x = np.arange(len(years))
    fig, axes = plt.subplots(2, 1, figsize=(12, 9), gridspec_kw={"hspace": 0.32})
    notes = []
    for ax, (title, tab) in zip(axes, panels):
        short = [y for y in tab.index if tab.loc[y, "months"] < len(months)]
        if short:
            notes.append(f"{title.split(' ATFM')[0].lower()}: " + ", ".join(
                f"{y} ({int(tab.loc[y, 'months'])} of {len(months)} months)" for y in short))
        bottom = np.zeros(len(years))
        for g in GROUP_ORDER:
            vals = np.array([tab.loc[y, g] if y in tab.index else 0.0 for y in years])
            ax.bar(x, vals, bottom=bottom, color=GROUP_COLORS[g], width=0.72, edgecolor="white", linewidth=0.4)
            bottom += vals
        for i, y in enumerate(years):
            if y in tab.index:
                ax.text(i, bottom[i], f"{tab.loc[y, 'total']:.2f}", ha="center", va="bottom", fontsize=8.5)
        ax.set_ylim(0, max(bottom.max(), 1e-9) * 1.12)
        ax.set_ylabel("minutes per flight")
        ax.set_title(title, loc="left")
        ax.set_xticks(x, [f"{y}*" if y in short else str(y) for y in years])
        ax.grid(axis="y", color="#e5e7eb")
        ax.set_axisbelow(True)
    handles = [plt.Rectangle((0, 0), 1, 1, color=GROUP_COLORS[g]) for g in GROUP_ORDER]
    fig.legend(handles, GROUP_ORDER, loc="lower center", ncol=len(GROUP_ORDER), frameon=False,
               bbox_to_anchor=(0.5, 0.0))
    fig.suptitle(f"Why do flights get delayed? ATFM delay per flight by year and cause ({months_label(months)})",
                 x=0.01, ha="left", fontweight="bold", fontsize=13, y=0.98)
    foot = SOURCE + ". "
    if notes:
        foot += "* Fewer months than asked for - " + "; ".join(notes) + ". "
    foot += cause_group_note()
    fig.text(0.01, -0.012, foot, fontsize=7.5, color="#6b7280", ha="left", va="top", wrap=True)
    fig.subplots_adjust(left=0.08, right=0.98, top=0.91, bottom=0.13, hspace=0.32)
    save(fig, out / "fig4_cause_mix_by_year.png", dpi)


# --------------------------------------------------------------------------
def main() -> None:
    ap = argparse.ArgumentParser(description="Build the project figures.")
    ap.add_argument("--data-dir", type=Path, default=DATA_DIR)
    ap.add_argument("--out-dir", type=Path, default=RESULTS_DIR / "figures")
    ap.add_argument("--figures", default="1,3,4", help="which figures to build, e.g. 1,2,3,4")
    ap.add_argument("--years", action="append",
                    help="figure 3 periods: 2024 | 2022-2024 | 2020,2021,2022 | each | each,2016-2025 "
                         "(may be repeated; the entries are added up)")
    ap.add_argument("--months", default="1-12", help="e.g. 6-9 for June-September (figures 3 and 4)")
    ap.add_argument("--top", type=int, default=15)
    ap.add_argument("--highlight", default="", help="ISO-3 code always shown in figure 3 ('' = none)")
    ap.add_argument("--free-scale", action="store_true",
                    help="figure 3: do not force the same x-axis on all images of one run")
    ap.add_argument("--min-flights", type=int, default=20000)
    ap.add_argument("--rolling", action="store_true", help="figure 1: add a dashed 12-month average")
    ap.add_argument("--denominator", choices=["monitored", "all"], default="monitored")
    ap.add_argument("--dpi", type=int, default=200)
    args = ap.parse_args()
    want = {f.strip() for f in args.figures.split(",")}

    tables, _ = load_all(args.data_dir, args.denominator)
    for need in ("arr_atfm_flt", "ert", "traffic"):
        if need not in tables:
            raise SystemExit(f"dataset for '{need}' is missing - run the download script first")
    causes = load_delay_causes(args.data_dir) if want & {"3", "4"} else {}
    if want & {"3", "4"} and ("apt" not in causes or "ert" not in causes):
        raise SystemExit("cause columns need airport_arrival_atfm_delays and daily_en-route_delays")

    # months with fewer observed days than the calendar (normally only the latest month)
    tr = tables["traffic"].groupby(["year", "month"])["den"].max()
    partial = {(int(y), int(m)) for (y, m), d in tr.items() if d < calendar.monthrange(int(y), int(m))[1]}
    complete_years = sorted({int(y) for y in tr.index.get_level_values(0)
                             if all((int(y), m) not in partial and (int(y), m) in tr.index for m in range(1, 13))})
    last_full = complete_years[-1] if complete_years else int(tr.index.get_level_values(0).max())
    data_years = sorted({int(y) for y in tables["arr_atfm_flt"]["year"].unique()})
    periods = parse_periods(",".join(args.years), data_years) if args.years else [(2016, 2025)]
    for y0, y1 in periods:
        if y1 < y0:
            raise SystemExit(f"--years: {y0}-{y1} ends before it starts")
    months = parse_months(args.months)
    print(f"\nFigure 3 periods: {', '.join(str(a) if a == b else f'{a}-{b}' for a, b in periods)}, "
          f"months {months_label(months)} | figures requested: {sorted(want)}")

    if "1" in want:
        fig_timeline(tables, partial, args.out_dir, args.dpi, rolling=args.rolling)
    if "2" in want:
        fig_heatmaps(tables, partial, args.out_dir, args.dpi)
    if "3" in want:
        fig_countries_multi(tables, causes, periods, months, args.top, args.highlight.upper(),
                            args.min_flights, not args.free_scale, args.out_dir, args.dpi)
    if "4" in want:
        fig_cause_mix(tables, causes, months, partial, args.out_dir, args.dpi)


if __name__ == "__main__":
    main()
