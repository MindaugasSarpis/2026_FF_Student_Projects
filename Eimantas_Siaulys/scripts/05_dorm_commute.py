"""Door-to-door commute from each VU dorm to the Faculty of Physics, for every departure minute, Mon-Fri.

Door-to-door time = walk to the stop + wait + ride + change + walk to the faculty.
Also the "leave by" time: the latest departure that still arrives by the lecture start.
"""
import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from commute import csa, data  # noqa: E402
from commute.config import PROCESSED, RESULTS, ensure_dirs, hhmm_to_s, load_config, s_to_hhmm  # noqa: E402
from commute.config import round_half_up  # noqa: E402
from commute.gtfs import WEEKDAYS  # noqa: E402

cfg = load_config()
ensure_dirs()
stops = data.load_stops()
dest = cfg["destination"]
c = cfg["commute"]
deadline = hhmm_to_s(cfg["arrive_by"])
departures = range(hhmm_to_s(c["depart_from"]), hhmm_to_s(c["depart_to"]) + 1, 60 * c["step_min"])
egress = data.walk_links(dest["lat"], dest["lon"], stops, cfg)
shift_m = c["location_uncertainty_m"]


def floor_min(t):
    #seconds -> 'HH:MM', rounded down to the whole minute (leaving at that minute is still in time)
    return s_to_hhmm(math.floor(t / 60) * 60)


trips = []
leave = []
for day in WEEKDAYS:
    net = data.load_network(day, stops, cfg)
    latest = csa.latest_departure(net, egress, deadline, earliest=deadline - cfg["max_journey_h"] * 3600)
    for dorm in cfg["dorms"]:
        r = data.leave_by(dorm["lat"], dorm["lon"], latest, stops, cfg, deadline)
        #how much does the leave-by time change if the dorm pin is shift_m metres off (8 directions)?
        shifted = []
        for angle in np.radians(np.arange(0, 360, 45)):
            dlat = shift_m * np.cos(angle) / 111195  #111195 m = one degree of latitude
            dlon = shift_m * np.sin(angle) / (111195 * np.cos(np.radians(dorm["lat"])))
            moved = data.leave_by(dorm["lat"] + dlat, dorm["lon"] + dlon, latest, stops, cfg, deadline)
            shifted.append(moved["leave_by_s"])
        if math.isfinite(r["bus_leave_by_s"]):
            bus_leave_by = floor_min(r["bus_leave_by_s"])
        else:
            bus_leave_by = ""  #no bus at all
        leave.append({"dorm": dorm["name"], "day": day, "leave_by": floor_min(r["leave_by_s"]),
                      "leave_by_s": r["leave_by_s"], "walk_only_min": round(r["walk_only_s"] / 60, 1),
                      "distance_m": round(r["distance_m"]), "walking_is_best": r["walk"],
                      "bus_leave_by": bus_leave_by,
                      "leave_by_if_moved_earliest": floor_min(min(shifted)),
                      "leave_by_if_moved_latest": floor_min(max(shifted))})
        #forward search for every departure minute
        for t in departures:
            start = {}
            for s in r["access"]:
                start[s] = t + r["access"][s]
            arr = csa.earliest_arrival(net, start, egress, t, r["walk_only_s"])
            trips.append({"dorm": dorm["name"], "day": day, "depart": s_to_hhmm(t), "depart_s": t,
                          "arrive": s_to_hhmm(arr), "arrive_s": round(arr, 1), "minutes": round((arr - t) / 60, 1)})
    print("{}: done".format(day))

trips = pd.DataFrame(trips)
trips.to_csv(PROCESSED / "dorm_commute.csv", index=False)

#spread of the door-to-door time: median and 16-84 percentile (the middle 68%, like +-1 sigma) over every
#departure minute from spread_from until that dorm's leave-by time (only departures that still make it)
for row in leave:
    mine = trips[(trips["dorm"] == row["dorm"]) & (trips["day"] == row["day"])]
    window = mine[(mine["depart_s"] >= hhmm_to_s(c["spread_from"])) & (mine["depart_s"] <= hhmm_to_s(row["leave_by"]))]
    if row["walking_is_best"]:  #if walking is recommended, the time is just the walk
        row["p16_min"] = row["walk_only_min"]
        row["median_min"] = row["walk_only_min"]
        row["p84_min"] = row["walk_only_min"]
    else:
        row["p16_min"] = window["minutes"].quantile(0.16)
        row["median_min"] = window["minutes"].quantile(0.5)
        row["p84_min"] = window["minutes"].quantile(0.84)
    row["arrive_by"] = cfg["arrive_by"]
lb = pd.DataFrame(leave)
lb.round(1).to_csv(RESULTS / "leave_by.csv", index=False)

lines = []
lines.append("Arrive by {} at {}.".format(cfg["arrive_by"], dest["name"]))
lines.append("Door-to-door: typical (median) minutes over departures from {} to the leave-by time (every {} min); "
             "in brackets the middle 68% (16-84 percentile) of those departure minutes.".format(
                 c["spread_from"], c["step_min"]))
lines.append("Leave-by in brackets: range if the dorm position is {} m off in any direction.".format(shift_m))
lines.append("")
for dorm in cfg["dorms"]:
    first = True
    for row in leave:
        if row["dorm"] != dorm["name"]:
            continue
        if first:
            lines.append("{} ({} m from the faculty, {:.1f} min on foot)".format(
                dorm["name"], row["distance_m"], row["walk_only_min"]))
            first = False
        if row["walking_is_best"]:
            how = "walk, no waiting"
        else:
            how = "bus/trolleybus"
        lines.append("  {:9s} leave by {} ({}-{}), {}; door-to-door typically {} min ({}-{})".format(
            row["day"], row["leave_by"], row["leave_by_if_moved_earliest"], row["leave_by_if_moved_latest"], how,
            round_half_up(row["median_min"]), round_half_up(row["p16_min"]), round_half_up(row["p84_min"])))
text = "\n".join(lines)
print(text)
with open(RESULTS / "numbers_dorms.txt", "w", encoding="utf-8") as f:
    f.write(text + "\n")
