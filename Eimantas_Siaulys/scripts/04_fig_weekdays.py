"""Figure 2: do weekday timetables differ in the morning? Trips added/removed compared with Monday, by hour.

Also writes results/weekday_summary.csv: per weekday, the median travel time over the city stops and the share
of city stops within 30/45/60 min of the faculty for a 9:00 arrival.
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from commute import data, style  # noqa: E402
from commute.config import FIGURES, PROCESSED, RESULTS, ensure_dirs, hhmm_to_s, load_config  # noqa: E402
from commute.gtfs import WEEKDAYS  # noqa: E402

style.apply()
import matplotlib.pyplot as plt  # noqa: E402

cfg = load_config()
ensure_dirs()
st = pd.read_csv(PROCESSED / "stop_minutes.csv")
city = st[st["in_city_map"]]  #same stops as the city numbers in numbers_map.txt
rows = []
for day in WEEKDAYS:
    v = city[day].dropna().to_numpy()
    rows.append({"day": day, "city_median_min": np.median(v), "within_30_pct": (v <= 30).mean() * 100,
                 "within_45_pct": (v <= 45).mean() * 100, "within_60_pct": (v <= 60).mean() * 100})
tab = pd.DataFrame(rows).round(1)
tab.to_csv(RESULTS / "weekday_summary.csv", index=False)
same_times = st[WEEKDAYS].dropna().nunique(axis=1).max() == 1  #all stops, not only the city

#the hour every trip starts, for every weekday: starts[day][trip_id] = hour
starts = {}
for day in WEEKDAYS:
    con = pd.read_csv(PROCESSED / "connections_{}.csv.gz".format(day), usecols=["trip_id", "dep_s"],
                      dtype={"trip_id": str})
    starts[day] = {}
    for trip, dep in zip(con["trip_id"], con["dep_s"]):
        if trip not in starts[day] or dep / 3600 < starts[day][trip]:
            starts[day][trip] = dep / 3600

#trips added or removed compared with Monday's timetable, by the hour they start
mon = starts["monday"]
hours = np.arange(4, 30)  #4:00 until 6:00 the next morning (GTFS writes 1:00 at night as 25:00)
bins = np.append(hours, hours[-1] + 1)
added = {}
removed = {}
differences = []
first_change = None
for day in WEEKDAYS[1:]:
    new_trips = []   #start hours of trips that run this day but not on Monday
    gone_trips = []  #and the other way round
    for trip in starts[day]:
        if trip not in mon:
            new_trips.append(starts[day][trip])
    for trip in mon:
        if trip not in starts[day]:
            gone_trips.append(mon[trip])
    changed = new_trips + gone_trips
    if len(changed) > 0:
        #every changed trip must fit on the plot
        assert hours[0] <= min(changed) and max(changed) < hours[-1] + 1, "extend hours so every trip is drawn"
        if first_change is None or min(changed) < first_change:
            first_change = min(changed)
    added[day] = np.histogram(new_trips, bins=bins)[0]
    removed[day] = np.histogram(gone_trips, bins=bins)[0]
    night = 0
    if len(new_trips) > 0:
        night = (np.array(new_trips) >= 22).mean() * 100
    differences.append("{} vs monday: {} trips added ({:.0f}% start at 22:00 or later), {} removed".format(
        day, len(new_trips), night, len(gone_trips)))

fig, ax = plt.subplots(figsize=(7.5, 4.0))
lo = hhmm_to_s(cfg["commute"]["depart_from"]) / 3600
hi = hhmm_to_s(cfg["arrive_by"]) / 3600
ax.axvspan(lo, hi, color="#eeeeee", zorder=0)
biggest = 0
for d in WEEKDAYS[1:]:
    biggest = max(biggest, added[d].max(), removed[d].max())
ymax = biggest * 1.25 + 1
ax.text((lo + hi) / 2, ymax * 0.95, "morning\ncommute", ha="center", va="top", fontsize=8, color=style.INK2)
ax.axvline(24, color=style.INK2, lw=0.8, ls=":")
ax.text(24.2, ymax * 0.95, "midnight: Friday-night\nbuses run into Saturday", fontsize=7.5, color=style.INK2,
        va="top")
width = 0.2
for j in range(4):  #tuesday ... friday, bars next to each other
    day = WEEKDAYS[j + 1]
    x = hours + 0.5 + (j - 1.5) * width
    ax.bar(x, added[day], width=width, color=style.DAY_COLORS[day], zorder=2,
           label="{}: {} added, {} removed".format(day.capitalize(), added[day].sum(), removed[day].sum()))
    ax.bar(x, -removed[day], width=width, color=style.DAY_COLORS[day], alpha=0.5, zorder=2)
ax.axhline(0, color=style.INK, lw=0.8)
labels = []
for h in range(4, 31, 2):
    if h >= 24:  #after midnight
        labels.append("{:02d}:00\n+1 day".format(h % 24))
    else:
        labels.append("{:02d}:00".format(h))
ax.set_xticks(range(4, 31, 2), labels)
ax.set_xlim(4, 30)
ax.set_ylim(-ymax * 0.2, ymax)
ax.set_xlabel("hour the trip starts")
ax.set_ylabel("trips compared with Monday\n(above 0: added, below 0: removed)")
if first_change is None:
    when = "never"
else:
    when = "{:02d}:{:02d}".format(int(first_change), int(first_change % 1 * 60))
title = "Weekday timetables are identical until {}".format(when)
if same_times:
    title = title + ", so the {} commute is the same Mon–Fri".format(cfg["arrive_by"])
else:
    title = title + "; travel times for a {} arrival still differ".format(cfg["arrive_by"])
title = title + "\nTrips added or removed compared with Monday, by the hour they start ({})".format(data.week_label())
ax.set_title(title, loc="left")
ax.legend(loc="upper left", bbox_to_anchor=(0.22, 1.0), title="(a trip = one run of one bus)",
          title_fontsize=7.5, fontsize=8)
fig.savefig(FIGURES / "fig2_weekdays.png")
print(tab.to_string(index=False))
print("\n".join(differences))
with open(RESULTS / "numbers_weekdays.txt", "w", encoding="utf-8") as f:
    f.write("\n".join(differences) + "\n")
print("Travel times identical on all weekdays: {}; earliest trip that differs from Monday starts at {}".format(
    same_times, when))
print("Saved results/figures/fig2_weekdays.png")
