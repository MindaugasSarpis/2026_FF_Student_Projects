"""Figures for the project  ->  results/figures/*.png

    python src/make_plots.py                          # defaults: last complete year
    python src/make_plots.py --from-year 2024 --to-year 2025 --months 6-9      # summer 2024-25
    python src/make_plots.py --highlight LTU --top 15

1  fig1_europe_timeline.png          monthly ATFM delay per flight, 2016-today, with traffic
2  fig2_seasonality_heatmaps.png     month x year heatmaps (arrival and en-route)
3  fig3_countries_by_cause.png       countries ranked by delay per flight, stacked by cause
4  fig4_cause_mix_by_year.png        how the mix of delay causes changes year by year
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
from matplotlib.colors import ListedColormap

from common import (DATA_DIR, GROUP_COLORS, GROUP_ORDER, ISO3_NAME, RESULTS_DIR,
                    cause_group_note, load_all, load_delay_causes)

SOURCE = "Source: EUROCONTROL / Aviation Intelligence Portal (ansperformance.eu)"
C_ARR, C_ERT = "#c2410c", "#1d6fb8"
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
    r = g["num"].rolling(12, min_periods=10).sum() / g["den"].rolling(12, min_periods=10).sum()
    return r


def parse_months(text: str) -> list:
    out = []
    for part in text.split(","):
        if "-" in part:
            a, b = part.split("-")
            out += list(range(int(a), int(b) + 1))
        else:
            out.append(int(part))
    return sorted(set(out))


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
def fig_timeline(tables, partial, out, dpi):
    arr = monthly(tables["arr_atfm_flt"], partial)
    ert = monthly(tables["ert"], partial)
    trf = monthly(tables["traffic"], partial, perday=True)
    full = pd.date_range(min(arr.index.min(), ert.index.min()), max(arr.index.max(), ert.index.max()), freq="MS")

    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(13, 7.6), sharex=True,
                                   gridspec_kw={"height_ratios": [3, 1.25], "hspace": 0.07})
    cov0, cov1 = pd.Timestamp("2020-03-01"), pd.Timestamp("2021-12-31")
    if full[0] <= cov1 and full[-1] >= cov0:                      # only if the data overlaps the period
        ax1.axvspan(cov0, cov1, color="#e5e7eb", zorder=0)
        ax2.axvspan(cov0, cov1, color="#e5e7eb", zorder=0)
        ax1.text(max(cov0, full[0]) + pd.Timedelta(days=15), 0.97, "COVID-19 period",
                 transform=ax1.get_xaxis_transform(), va="top", fontsize=9, color="#4b5563", clip_on=True)

    for g, col, name in ((arr, C_ARR, "Arrival airport ATFM delay (min per arriving flight)"),
                         (ert, C_ERT, "En-route ATFM delay (min per flight)")):
        ax1.plot(g.reindex(full).index, g.reindex(full)["value"], color=col, alpha=0.28, lw=1.2)
        ax1.plot(full, rolling12(g, full), color=col, lw=2.8, label=name + " \u2013 12-month avg.")
        pk = g["value"].idxmax()
        ax1.annotate(f"peak {pk:%b %Y}: {g.loc[pk, 'value']:.2f}", xy=(pk, g.loc[pk, "value"]),
                     xytext=(0, 14), textcoords="offset points", ha="center", fontsize=8.5, color=col,
                     arrowprops=dict(arrowstyle="-", color=col, lw=0.8))
    top = max(arr["value"].max(), ert["value"].max())
    ax1.set_ylim(0, top * 1.22)
    ax1.set_xlim(full[0] - pd.Timedelta(days=20), full[-1] + pd.Timedelta(days=45))
    ax1.set_ylabel("minutes per flight")
    fig.suptitle("ATFM delay in Europe, per flight", x=0.125, ha="left", fontweight="bold", fontsize=13, y=0.995)
    ax1.legend(loc="lower left", frameon=False, bbox_to_anchor=(0.0, 1.0), ncol=2, fontsize=9)
    ax1.text(1.0, 1.015, "faint = monthly value", transform=ax1.transAxes, ha="right", va="bottom",
             fontsize=8.5, color="#6b7280")
    ax1.grid(axis="y", color="#e5e7eb")

    ax2.fill_between(trf.index, trf["value"] / 1000, color="#9ca3af", alpha=0.7, step="mid")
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
# figure 2: seasonality heatmaps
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
# figure 3: countries by cause
# --------------------------------------------------------------------------
def country_cause_table(rows, causes, y0, y1, months, min_flights):
    """Per country: minutes per flight by cause group (only airport-months/ANSP-months that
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


def draw_country_panel(ax, tab, top, highlight, title, unit_note):
    show = tab.head(top)
    extra = None
    if highlight in tab.index and highlight not in show.index:
        extra = tab.loc[[highlight]]
        show = pd.concat([show, extra])
    labels, ypos = [], np.arange(len(show))[::-1].astype(float)
    if extra is not None:
        ypos[-1] -= 0.8                                    # gap before the highlighted country
    left = np.zeros(len(show))
    for g in GROUP_ORDER:
        ax.barh(ypos, show[g].to_numpy(), left=left, color=GROUP_COLORS[g], height=0.72, label=g,
                edgecolor="white", linewidth=0.4)
        left += show[g].to_numpy()
    xmax = max(left.max(), 1e-9)
    for y, (iso, row) in zip(ypos, show.iterrows()):
        rank = list(tab.index).index(iso) + 1
        ax.text(row["total"] + xmax * 0.012, y, f"{row['total']:.2f}", va="center", fontsize=8.5,
                fontweight="bold" if iso == highlight else "normal")
        name = ISO3_NAME.get(iso, iso)
        labels.append(f"{name}" + (f"  (#{rank})" if extra is not None and iso == highlight else ""))
    ax.set_yticks(ypos, labels)
    for lab, iso in zip(ax.get_yticklabels(), show.index):
        if iso == highlight:
            lab.set_fontweight("bold"); lab.set_color("#b91c1c")
    if extra is not None:
        ax.axhline(ypos[-2] - 0.4, color="#9ca3af", lw=0.8, ls=(0, (3, 3)))
    ax.set_xlim(0, xmax * 1.14)
    ax.set_xlabel("minutes per flight")
    ax.set_title(title, loc="left", pad=20)
    ax.text(0, 1.015, unit_note, transform=ax.transAxes, fontsize=8, color="#6b7280", va="bottom")
    ax.grid(axis="x", color="#e5e7eb")
    ax.set_axisbelow(True)


def fig_countries(tables, causes, y0, y1, months, top, highlight, min_flights, out, dpi):
    arr = country_cause_table(tables["arr_atfm_flt"], causes["apt"], y0, y1, months, min_flights)
    ert = country_cause_table(tables["ert"], causes["ert"], y0, y1, months, min_flights)
    n = max(min(top, len(arr)), min(top, len(ert)), 1) + 1
    fig, axes = plt.subplots(1, 2, figsize=(15, 0.36 * n + 3.2))
    period = f"{y0}" if y0 == y1 else f"{y0}\u2013{y1}"
    draw_country_panel(axes[0], arr, top, highlight, "Arrival airport ATFM delay",
                       f"per arriving flight; countries with \u2265 {min_flights:,} arrivals")
    draw_country_panel(axes[1], ert, top, highlight, "En-route ATFM delay",
                       f"per en-route flight handled by the country's ANSP; \u2265 {min_flights:,} flights")
    h, l = axes[0].get_legend_handles_labels()
    fig.legend(h, l, loc="lower center", ncol=len(l), frameon=False, bbox_to_anchor=(0.5, -0.04))
    fig.suptitle(f"Which countries lose the most time, and why?  {period}, {months_label(months)}",
                 x=0.01, ha="left", fontweight="bold", fontsize=13)
    fig.text(0.01, -0.06, SOURCE + ". " + cause_group_note(), fontsize=7.5, color="#6b7280",
             ha="left", va="top", wrap=True)
    fig.tight_layout(rect=(0, 0.03, 1, 0.95))
    save(fig, out / "fig3_countries_by_cause.png", dpi)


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
    fig, axes = plt.subplots(2, 2, figsize=(15, 8.6), sharex=True, gridspec_kw={"hspace": 0.16, "wspace": 0.14})
    notes = []
    for row, (title, tab) in enumerate(panels):
        short = [y for y in tab.index if tab.loc[y, "months"] < len(months)]
        label = {y: f"{y}*" if y in short else str(y) for y in tab.index}
        if short:
            notes.append(f"{title.split(' ATFM')[0].lower()}: " + ", ".join(
                f"{y} ({int(tab.loc[y, 'months'])} of {len(months)} months)" for y in short))
        x = np.arange(len(years))
        pos = {y: i for i, y in enumerate(years)}
        ax_abs, ax_pct = axes[row]
        bottom = np.zeros(len(years))
        share_bottom = np.zeros(len(years))
        for g in GROUP_ORDER:
            vals = np.array([tab.loc[y, g] if y in tab.index else 0.0 for y in years])
            tot = np.array([tab.loc[y, "total"] if y in tab.index else np.nan for y in years])
            share = np.where(tot > 0, vals / tot * 100, 0.0)
            ax_abs.bar(x, vals, bottom=bottom, color=GROUP_COLORS[g], width=0.72, label=g, edgecolor="white", linewidth=0.4)
            ax_pct.bar(x, share, bottom=share_bottom, color=GROUP_COLORS[g], width=0.72, edgecolor="white", linewidth=0.4)
            for i, sh in enumerate(share):
                if sh >= 7:
                    ax_pct.text(i, share_bottom[i] + sh / 2, f"{sh:.0f}%", ha="center", va="center", fontsize=8,
                                color="white" if g in ("Capacity/Staffing (ATC)", "Aerodrome capacity", "Other", "Disruptions (ATC)") else "#1f2937")
            bottom += vals
            share_bottom += share
        for i, y in enumerate(years):
            if y in tab.index:
                ax_abs.text(i, bottom[i], f"{tab.loc[y, 'total']:.2f}", ha="center", va="bottom", fontsize=8.5)
        ax_abs.set_ylim(0, max(bottom.max(), 1e-9) * 1.12)
        ax_abs.set_ylabel(f"{title}\nminutes per flight")
        ax_pct.set_ylabel("share of total delay (%)")
        ax_pct.set_ylim(0, 100)
        ax_abs.grid(axis="y", color="#e5e7eb"); ax_abs.set_axisbelow(True)
        for ax in (ax_abs, ax_pct):
            ax.set_xticks(x, [label.get(y, str(y)) for y in years])
        if row == 0:
            ax_abs.set_title("How much? (stacked by cause)", loc="left")
            ax_pct.set_title("What share? (100% = all delay that year)", loc="left")
    h, l = axes[0, 0].get_legend_handles_labels()
    fig.legend(h, l, loc="lower center", ncol=len(l), frameon=False, bbox_to_anchor=(0.5, 0.0))
    fig.suptitle(f"Why do flights get delayed? Cause mix by year ({months_label(months)})", x=0.01, ha="left",
                 fontweight="bold", fontsize=13, y=0.98)
    foot = SOURCE + ". "
    if notes:
        foot += "* Fewer months than asked for - " + "; ".join(notes) + ". "
    foot += cause_group_note()
    fig.text(0.01, -0.012, foot, fontsize=7.5, color="#6b7280", ha="left", va="top", wrap=True)
    fig.tight_layout(rect=(0, 0.04, 1, 0.96))
    save(fig, out / "fig4_cause_mix_by_year.png", dpi)


# --------------------------------------------------------------------------
def main() -> None:
    ap = argparse.ArgumentParser(description="Build the project figures.")
    ap.add_argument("--data-dir", type=Path, default=DATA_DIR)
    ap.add_argument("--out-dir", type=Path, default=RESULTS_DIR / "figures")
    ap.add_argument("--from-year", type=int)
    ap.add_argument("--to-year", type=int)
    ap.add_argument("--months", default="1-12", help="e.g. 6-9 for June-September (figures 3 and 4)")
    ap.add_argument("--top", type=int, default=15)
    ap.add_argument("--highlight", default="LTU", help="ISO-3 code always shown in figure 3")
    ap.add_argument("--min-flights", type=int, default=20000)
    ap.add_argument("--denominator", choices=["monitored", "all"], default="monitored")
    ap.add_argument("--dpi", type=int, default=200)
    args = ap.parse_args()

    tables, _ = load_all(args.data_dir, args.denominator)
    causes = load_delay_causes(args.data_dir)
    for need in ("arr_atfm_flt", "ert", "traffic"):
        if need not in tables:
            raise SystemExit(f"dataset for '{need}' is missing - run the download script first")
    if "apt" not in causes or "ert" not in causes:
        raise SystemExit("cause columns need airport_arrival_atfm_delays and daily_en-route_delays")

    # months with fewer observed days than the calendar (normally only the latest month)
    tr = tables["traffic"].groupby(["year", "month"])["den"].max()
    partial = {(int(y), int(m)) for (y, m), d in tr.items() if d < calendar.monthrange(int(y), int(m))[1]}
    complete_years = sorted({int(y) for y in tr.index.get_level_values(0)
                             if all((int(y), m) not in partial and (int(y), m) in tr.index for m in range(1, 13))})
    last_full = complete_years[-1] if complete_years else int(tr.index.get_level_values(0).max())
    y0 = args.from_year or last_full
    y1 = args.to_year or y0
    months = parse_months(args.months)
    print(f"\nFigures 1, 2, 4: whole history; figure 3: {y0}-{y1}; months used in figures 3-4: {months_label(months)}")

    fig_timeline(tables, partial, args.out_dir, args.dpi)
    fig_heatmaps(tables, partial, args.out_dir, args.dpi)
    fig_countries(tables, causes, y0, y1, months, args.top, args.highlight.upper(),
                  args.min_flights, args.out_dir, args.dpi)
    fig_cause_mix(tables, causes, months, partial, args.out_dir, args.dpi)


if __name__ == "__main__":
    main()
