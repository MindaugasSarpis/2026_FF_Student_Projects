"""Figure 3: door-to-door commute time from each VU dorm by departure time (Mon-Fri)."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from commute import data, style  # noqa: E402
from commute.config import FIGURES, PROCESSED, RESULTS, ensure_dirs, hhmm_to_s, load_config, round_half_up  # noqa: E402
from commute.gtfs import WEEKDAYS  # noqa: E402

style.apply()
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402

cfg = load_config()
ensure_dirs()
trips = pd.read_csv(PROCESSED / "dorm_commute.csv")
lb = pd.read_csv(RESULTS / "leave_by.csv")
dorms = lb[lb["day"] == "monday"].sort_values("median_min")["dorm"].tolist()  #same order as Figure 4
deadline_h = hhmm_to_s(cfg["arrive_by"]) / 3600

#True if every dorm has the same door-to-door times on all five weekdays
monday = trips[trips["day"] == "monday"]["minutes"].to_numpy()
all_same = True
for day in WEEKDAYS:
    if not np.array_equal(trips[trips["day"] == day]["minutes"].to_numpy(), monday):
        all_same = False
line_styles = ["-", "--", "-.", ":", "-"]  #one per weekday
fig, axes = plt.subplots(len(dorms), 1, figsize=(7, 1.9 * len(dorms)), sharex=True, sharey=True)
for k in range(len(dorms)):
    ax = axes[k]
    dorm = dorms[k]
    sub = trips[trips["dorm"] == dorm]
    mon = sub[sub["day"] == "monday"]["minutes"].to_numpy()
    same = True  #same times every weekday for this dorm?
    for day in WEEKDAYS:
        if not np.array_equal(sub[sub["day"] == day]["minutes"].to_numpy(), mon):
            same = False
    r = lb[(lb["dorm"] == dorm) & (lb["day"] == "monday")].iloc[0]
    leave_s = hhmm_to_s(r["leave_by"])
    for i in range(len(WEEKDAYS)):
        day = WEEKDAYS[i]
        if same and day != "monday":
            continue  #identical to Monday, drawing it again would hide nothing new
        d = sub[sub["day"] == day]
        on_time = d[d["depart_s"] <= leave_s]
        late = d[d["depart_s"] >= leave_s]  #leaving after the leave-by time: late for the lecture
        ax.step(on_time["depart_s"] / 3600, on_time["minutes"], where="post", color=style.DAY_COLORS[day],
                lw=1.6, ls=line_styles[i])
        ax.step(late["depart_s"] / 3600, late["minutes"], where="post", color=style.DAY_COLORS[day],
                lw=1.6, ls=line_styles[i], alpha=0.3)
    ax.axvline(leave_s / 3600, color=style.INK, lw=0.8)
    ax.axvline(deadline_h, color="#ec4647", lw=0.8)
    if r["walking_is_best"]:
        text = "{}: walking takes {} min, leave by {}".format(dorm, round_half_up(r["walk_only_min"]), r["leave_by"])
        if sub["minutes"].min() < r["walk_only_min"] - 0.5:
            text = text + "; dips = a bus that is quicker"
    else:
        text = "{}: leave by {}, typically {} min door-to-door".format(dorm, r["leave_by"],
                                                                       round_half_up(r["median_min"]))
    if not same:
        text = text + " (Monday)"
    ax.set_title(text, loc="left", fontsize=9)
    ax.set_ylabel("door-to-door\n(min)")
    ax.set_ylim(0, trips["minutes"].max() * 1.1)

#legend above the first panel
if all_same:
    first_label = "door-to-door time (same Mon–Fri)"
else:
    first_label = "door-to-door time (Monday)"
handles = []
handles.append(Line2D([], [], color=style.DAY_COLORS["monday"], lw=1.6, label=first_label))
handles.append(Line2D([], [], color=style.INK, lw=0.8, label="leave-by time (pale line after it: late)"))
handles.append(Line2D([], [], color="#ec4647", lw=0.8, label="{} lecture".format(cfg["arrive_by"])))
if not all_same:
    for i in range(1, len(WEEKDAYS)):
        handles.append(Line2D([], [], color=style.DAY_COLORS[WEEKDAYS[i]], ls=line_styles[i],
                              label=WEEKDAYS[i].capitalize()))
axes[0].legend(handles=handles, ncol=3, loc="lower left", bbox_to_anchor=(0, 1.18), fontsize=8)
t_from = hhmm_to_s(cfg["commute"]["depart_from"]) / 3600
t_to = hhmm_to_s(cfg["commute"]["depart_to"]) / 3600
axes[-1].set_xlim(t_from - 0.05, t_to + 0.05)
ticks = []        #every half hour
tick_labels = []
for h in range(int(np.ceil(t_from * 2)), int(t_to * 2) + 1):
    t = h / 2
    ticks.append(t)
    tick_labels.append("{:02d}:{:02d}".format(int(t), int(t % 1 * 60)))
axes[-1].set_xticks(ticks, tick_labels)
axes[-1].set_xlabel("time you leave the dorm")
title = "Door-to-door time from VU dorms to the Faculty of Physics, by the minute you leave\n"
title = title + "Saw-tooth: leave just after a bus and you wait for the next one ({}".format(data.week_label())
if all_same:
    title = title + ", same every weekday)"
else:
    title = title + ")"
fig.suptitle(title, x=0.02, ha="left", fontweight="bold", y=1.0)
fig.tight_layout()
fig.savefig(FIGURES / "fig3_dorm_commute_by_departure.png")
#biggest penalty for leaving one minute later (= just missing a bus), Monday.
#only for dorms reached by bus, and only departures from spread_from until the leave-by time
lines = ["Departures from {} until the leave-by time, Monday:".format(cfg["commute"]["spread_from"])]
for dorm in dorms:
    r = lb[(lb["dorm"] == dorm) & (lb["day"] == "monday")].iloc[0]
    if r["walking_is_best"]:
        continue
    d = trips[(trips["dorm"] == dorm) & (trips["day"] == "monday")]
    d = d[(d["depart_s"] >= hhmm_to_s(cfg["commute"]["spread_from"])) & (d["depart_s"] <= hhmm_to_s(r["leave_by"]))]
    d = d.sort_values("depart_s")
    jump = np.max(np.diff(d["minutes"].to_numpy()))  #change from one departure minute to the next
    lines.append("{}: leaving 1 min later can make the trip up to {:.0f} min longer".format(dorm, jump))
text = "\n".join(lines)
print(text)
with open(RESULTS / "numbers_missed_bus.txt", "w", encoding="utf-8") as file:
    file.write(text + "\n")
print("Saved results/figures/fig3_dorm_commute_by_departure.png")
