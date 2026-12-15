"""Draw the figures of the report from the tables in results/.

Input:  results/*.csv, results/fit.json, data/processed/shapes.csv
Output: results/figures/*.png
"""

import json

import matplotlib

matplotlib.use("Agg")  # draw to files, no window needed
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from common import CONFIG, PROCESSED, RESULTS, route_label

FIGURES = RESULTS / "figures"

# Colours: one fixed colour per thing, the same in every figure.
BLUE, ORANGE = "#257de0", "#f47230"
TYPE_COLOURS = {"bus": BLUE, "trolleybus": ORANGE}
DAY_COLOURS = {"weekday": BLUE, "weekend": ORANGE}
TEXT, TEXT_2, GRID = "#191919", "#666666", "#e4e4e4"
# Speed map: viridis, dark blue = slow, yellow = fast. Every colour stands out
# from the white background, and it reads correctly for colour-blind viewers.
SPEED_CMAP = "viridis"

plt.rcParams.update({
    "figure.dpi": 150, "savefig.bbox": "tight", "font.size": 10,
    "axes.edgecolor": GRID, "axes.labelcolor": TEXT, "axes.titlecolor": TEXT,
    "axes.titlesize": 12, "axes.titleweight": "bold", "axes.titlelocation": "left",
    "axes.spines.top": False, "axes.spines.right": False,
    "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.8,
    "xtick.color": TEXT_2, "ytick.color": TEXT_2, "legend.frameon": False,
})


def normal_share(x, mean, sd, bin_width):
    """Percent of a normal distribution per bin of bin_width."""
    density = np.exp(-0.5 * ((x - mean) / sd) ** 2) / (sd * np.sqrt(2 * np.pi))
    return density * bin_width * 100


def distribution_stats():
    return json.loads((RESULTS / "distribution_stats.json").read_text(encoding="utf-8"))


def normal_label(st, unit=""):
    digits = 0 if unit else 2
    return (f"normal covering the middle 75% ({st['p12_5']:.{digits}f}{unit} to "
            f"{st['p87_5']:.{digits}f}{unit});  data skewness {st['skewness']:.1f}")


def legend_data_first(ax, **kwargs):
    """Legend with 'data' first, then the normal curve, then the shaded areas.

    The y axis gets extra room at the top, so that the legend sits above the bars.
    """
    ax.set_ylim(0, ax.get_ylim()[1] * 1.45)
    handles, labels = ax.get_legend_handles_labels()
    order = sorted(range(len(labels)), key=lambda i: (labels[i] != "data", not labels[i].startswith("normal"), i))
    legend = ax.legend([handles[i] for i in order], [labels[i] for i in order], frameon=True, **kwargs)
    legend.get_frame().set(facecolor="white", edgecolor="none", alpha=0.9)


def save(fig, name):
    fig.savefig(FIGURES / name)
    plt.close(fig)


def delay_histogram():
    h = pd.read_csv(RESULTS / "delay_histogram.csv")
    lo, hi = CONFIG["on_time_window_seconds"]
    fig, ax = plt.subplots(figsize=(7, 3.5))
    ax.axvspan(lo / 60, hi / 60, color="#e8f2fc", zorder=0, label="on time")
    centres = (h["delay_from_s"] + h["delay_to_s"]) / 2 / 60
    ax.bar(centres, h["readings"] / h["readings"].sum() * 100, width=0.45, color=BLUE, zorder=2,
           label="data")
    st = distribution_stats()["delay_s"]
    x_s = np.linspace(h["delay_from_s"].min(), h["delay_to_s"].max(), 300)
    ax.plot(x_s / 60, normal_share(x_s, st["mid75_mean"], st["mid75_sd"], 30), color=ORANGE, lw=2, zorder=3,
            label=normal_label(st, " s"))
    ax.set(xlabel="Delay [min]  (first bar: 5 or more min early; last bar: 15 to 30 min late)",
           ylabel="Share of readings [%]", title="How late are vehicles?")
    legend_data_first(ax, loc="upper right", fontsize=8)
    save(fig, "delay_histogram.png")


def by_hour(file, column, ylabel, title, name, percent=True):
    t = pd.read_csv(RESULTS / file)
    fig, ax = plt.subplots(figsize=(7, 3.5))
    for day_type, part in t.groupby("day_type"):
        y = part[column] * (100 if percent else 1)
        ax.plot(part["hour"], y, color=DAY_COLOURS[day_type], lw=2, marker="o", ms=4, label=day_type)
    ax.set(xlabel="Hour of day", ylabel=ylabel, title=title, xlim=(4, 24), xticks=range(4, 25, 2))
    ax.legend()
    save(fig, name)


def route_bars(file, column, xlabel, title, name, n=15, ascending=True, percent=True):
    t = pd.read_csv(RESULTS / file, dtype={"route": str})
    t = t.sort_values(column, ascending=ascending).head(n).iloc[::-1]
    labels = route_label(t["vehicle_type"], t["route"])
    values = t[column] * (100 if percent else 1)
    fig, ax = plt.subplots(figsize=(7, 0.32 * len(t) + 1.2))
    ax.barh(labels, values, color=[TYPE_COLOURS[v] for v in t["vehicle_type"]], height=0.7)
    for y, v in enumerate(values):
        ax.text(v, y, f" {v:.0f}", va="center", color=TEXT_2, fontsize=8)
    ax.grid(axis="y", visible=False)
    ax.set(xlabel=xlabel, title=title)
    handles = [plt.Rectangle((0, 0), 1, 1, color=c) for c in TYPE_COLOURS.values()]
    ax.legend(handles, ["bus", "trolleybus"], loc="upper left", bbox_to_anchor=(1.0, 1.0))
    save(fig, name)


def fit_plot():
    bins = pd.read_csv(RESULTS / "fit_bins.csv")
    fit = json.loads((RESULTS / "fit.json").read_text(encoding="utf-8"))
    if "b_s_per_min" not in fit:
        return
    cubic = fit["cubic"]
    fig, (ax, axp) = plt.subplots(2, 1, figsize=(7, 5), sharex=True,
                                  gridspec_kw={"height_ratios": [3, 1.3]})
    ax.errorbar(bins["minutes_since_start"], bins["mean_delay_s"], yerr=bins["se_s"],
                fmt="o", color=TEXT, ms=4, capsize=2, label="mean delay of trips ± standard error", zorder=3)
    x = np.linspace(0, bins["minutes_since_start"].max() + 2.5, 100)
    ax.plot(x, fit["a_s"] + fit["b_s_per_min"] * x, color=BLUE, lw=2,
            label=f"straight line: {fit['b_s_per_min']:.2f} ± {fit['sigma_b_s_per_min']:.2f} s/min,"
                  f"  χ²/ndf = {fit['chi2']:.0f}/{fit['ndf']}")
    ax.plot(x, np.polyval(cubic["params"][::-1], x), color=ORANGE, lw=2, ls="--",
            label=f"cubic:  χ²/ndf = {cubic['chi2']:.1f}/{cubic['ndf']}")
    ax.set(ylabel="Mean delay [s]", title="Does delay build up along a trip?")
    ax.legend(loc="upper left", fontsize=8)
    axp.bar(bins["minutes_since_start"] - 0.8, bins["pull"], width=1.5, color=BLUE, label="line")
    axp.bar(bins["minutes_since_start"] + 0.8, bins["cubic_pull"], width=1.5, color=ORANGE, label="cubic")
    axp.axhline(0, color=TEXT_2, lw=1)
    for level in (-2, 2):
        axp.axhline(level, color=GRID, lw=1, ls=":")
    axp.set(xlabel="Minutes since the trip started", ylabel="Pull")
    axp.legend(loc="upper left", fontsize=8, ncol=2)
    save(fig, "delay_fit.png")


def headway_histogram():
    h = pd.read_csv(RESULTS / "headway_ratio_histogram.csv")
    lo, hi = CONFIG["bunched_below_ratio"], CONFIG["big_gap_above_ratio"]
    fig, ax = plt.subplots(figsize=(7, 3.5))
    ax.axvspan(0, lo, color="#fde3d6", zorder=0, label="bunched")
    ax.axvspan(hi, 3, color="#e2e2e2", zorder=0, label="big gap")
    ax.bar(h["ratio_from"] + 0.05, h["readings"] / h["readings"].sum() * 100, width=0.08, color=BLUE, zorder=2,
           label="data")
    st = distribution_stats()["gap_ratio"]
    x = np.linspace(0, 3, 300)
    ax.plot(x, normal_share(x, st["mid75_mean"], st["mid75_sd"], 0.1), color=ORANGE, lw=2, zorder=3,
            label=normal_label(st))
    ax.set(xlabel="Actual gap to the vehicle ahead ÷ timetabled gap  (1 = exactly as planned)",
           ylabel="Share of readings [%]", title="Do vehicles keep their spacing?", xlim=(0, 3))
    legend_data_first(ax, loc="upper right", fontsize=8)
    save(fig, "headway_ratio.png")


def speed_map():
    grid = pd.read_csv(RESULTS / "speed_grid.csv")
    shapes = pd.read_csv(PROCESSED / "shapes.csv")
    fig, ax = plt.subplots(figsize=(7, 6.5))
    for _, s in shapes.groupby("shape_id"):
        ax.plot(s["shape_pt_lon"], s["shape_pt_lat"], color="#d6d6d6", lw=0.6, zorder=1)
    vmax = np.nanpercentile(grid["speed_kmh"], 95) if len(grid) else 40
    sc = ax.scatter(grid["cell_lon"], grid["cell_lat"], c=grid["speed_kmh"], cmap=SPEED_CMAP,
                    vmin=0, vmax=vmax, s=14, marker="s", zorder=2)
    ax.set_aspect(1 / np.cos(np.radians(54.69)))
    ax.set(xlim=(25.12, 25.42), ylim=(54.62, 54.78), xticks=[], yticks=[],
           title="Where are vehicles slow?  (dark = slow, yellow = fast)")
    ax.grid(False)
    for side in ax.spines.values():
        side.set_visible(False)
    bar = fig.colorbar(sc, ax=ax, shrink=0.6, pad=0.01)
    bar.set_label("Average speed incl. stops [km/h]", color=TEXT)
    save(fig, "speed_map.png")


def main():
    FIGURES.mkdir(parents=True, exist_ok=True)
    delay_histogram()
    by_hour("punctuality_by_hour.csv", "on_time_share", "On time [%]",
            "On-time share by hour", "on_time_by_hour.png")
    route_bars("punctuality_by_route.csv", "on_time_share", "On time [%]",
               "Least punctual routes", "least_punctual_routes.png")
    fit_plot()
    headway_histogram()
    route_bars("bunching_by_route.csv", "bunched_share", "Readings bunched [%]",
               "Routes that bunch most", "most_bunched_routes.png", ascending=False)
    by_hour("speed_by_hour.csv", "speed_kmh", "Average speed [km/h]",
            "Average speed by hour", "speed_by_hour.png", percent=False)
    route_bars("speed_by_route.csv", "speed_kmh", "Average speed incl. stops [km/h]",
               "Slowest routes", "slowest_routes.png", percent=False)
    speed_map()
    print(f"plot: {len(list(FIGURES.glob('*.png')))} figures in {FIGURES.relative_to(RESULTS.parent)}")


if __name__ == "__main__":
    main()
