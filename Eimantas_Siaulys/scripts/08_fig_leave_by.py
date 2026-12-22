"""Figure 4: latest time to leave each dorm for the lecture, and how long the trip typically takes."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from commute import style  # noqa: E402
from commute.config import FIGURES, RESULTS, ensure_dirs, load_config, round_half_up  # noqa: E402
from commute.gtfs import WEEKDAYS  # noqa: E402

style.apply()
import matplotlib.pyplot as plt  # noqa: E402

cfg = load_config()
ensure_dirs()
lb = pd.read_csv(RESULTS / "leave_by.csv")
dorms = []
for d in cfg["dorms"]:
    dorms.append(d["name"])
#are the leave-by and trip times the same on every weekday for every dorm?
same = True
for d in dorms:
    rows = lb[lb["dorm"] == d]
    for col in ["leave_by", "median_min", "p16_min", "p84_min"]:
        if rows[col].nunique() > 1:
            same = False
if same:
    days = ["monday"]
    offsets = [0.0]
else:
    days = WEEKDAYS
    offsets = np.linspace(-0.28, 0.28, len(days))  #dots for the 5 days next to each other
#dorms from the quickest to the slowest trip
order = lb[lb["day"] == "monday"].sort_values("median_min")["dorm"].tolist()

fig, ax = plt.subplots(figsize=(8, 3.6))
xmax = lb["p84_min"].max()
for j in range(len(days)):
    day = days[j]
    d = lb[lb["day"] == day].set_index("dorm").loc[order]
    y = np.arange(len(order)) + offsets[j]
    if same:
        label = "Mon–Fri (identical)"
    else:
        label = day.capitalize()
    #dot = median, error bar = 16-84 percentile
    ax.errorbar(d["median_min"], y, xerr=[d["median_min"] - d["p16_min"], d["p84_min"] - d["median_min"]],
                fmt="o", ms=7, color=style.DAY_COLORS[day], elinewidth=2, capsize=4, label=label)
for i in range(len(order)):
    r = lb[(lb["dorm"] == order[i]) & (lb["day"] == "monday")].iloc[0]
    if r["walking_is_best"]:
        label = "{} min on foot".format(round_half_up(r["median_min"]))
    else:
        label = "{} min ({}–{})".format(round_half_up(r["median_min"]), round_half_up(r["p16_min"]),
                                        round_half_up(r["p84_min"]))
    ax.text(r["p84_min"] + 1.2, i, label, fontsize=8.5, color=style.INK2, va="center")
    #leave-by time on the right side, outside the plot
    ax.text(1.02, i, "leave by {}".format(r["leave_by"]), va="center", fontsize=9.5, fontweight="bold",
            color=style.INK, transform=ax.get_yaxis_transform())
    pin_range = "({}–{}) if pin {} m off".format(
        r["leave_by_if_moved_earliest"], r["leave_by_if_moved_latest"], cfg["commute"]["location_uncertainty_m"])
    ax.text(1.02, i + 0.3, pin_range, va="center", fontsize=7, color=style.INK2,
            transform=ax.get_yaxis_transform())
ax.set_yticks(range(len(order)), order)
ax.set_ylim(len(order) - 0.4, -0.6)
ax.set_xlim(0, xmax * 1.35)
ax.set_xlabel("door-to-door minutes: dot = typical (median), bar = middle 68%, "
              "over departures from {} to the leave-by time".format(cfg["commute"]["spread_from"]))
title = "When to leave VU dorms for a {} lecture at the Faculty of Physics".format(cfg["arrive_by"])
if same:
    title = title + " (same Mon–Fri)"
ax.set_title(title, loc="left")
if not same:
    ax.legend(ncol=5, loc="upper center", bbox_to_anchor=(0.45, -0.22), fontsize=8)
fig.savefig(FIGURES / "fig4_leave_by.png", bbox_inches="tight", pad_inches=0.15)
print("Saved results/figures/fig4_leave_by.png")
