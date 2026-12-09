"""The actual journey from each dorm when leaving at its leave-by time (Monday), step by step.

Written so it can be checked by hand against the timetable on stops.lt. Also: how often the first
bus/trolleybus of each journey comes between spread_from and the lecture start.
"""
import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from commute import csa, data  # noqa: E402
from commute.config import PROCESSED, RESULTS, hhmm_to_s, load_config, s_to_hhmm, s_to_hhmmss  # noqa: E402

cfg = load_config()
stops = data.load_stops()
names = stops["stop_name"].tolist()
routes = pd.read_csv(PROCESSED / "routes.csv", dtype=str).set_index("route_id")
dest = cfg["destination"]
deadline = hhmm_to_s(cfg["arrive_by"])
morning_from = hhmm_to_s(cfg["commute"]["spread_from"])
egress = data.walk_links(dest["lat"], dest["lon"], stops, cfg)
net = data.load_network("monday", stops, cfg)
latest = csa.latest_departure(net, egress, deadline, earliest=deadline - cfg["max_journey_h"] * 3600)
f = net["fwd"]  #the connections, in time order


def line_name(trip):
    #e.g. "trolleybus 2" and its long name
    r = routes.loc[net["route_of_trip"][trip]]
    return "{} {}".format(r["kind"], r["route_short_name"]), r["route_long_name"]


def describe(legs, t):
    #one line of text per leg of the journey
    out = []
    for leg in legs:
        if leg[0] == "walk":
            a = leg[1]  #from this stop (None = the dorm)
            b = leg[2]  #to this stop (None = the faculty)
            w = leg[3]  #walking seconds
            if a is not None and b is not None and names[a] == names[b]:
                out.append("{} cross to the other {} stop ({:.1f} min)".format(s_to_hhmmss(t), names[b], w / 60))
            else:
                if a is None:
                    frm = "the dorm"
                else:
                    frm = names[a]
                if b is None:
                    to = "the faculty"
                else:
                    to = "stop " + names[b]
                out.append("{} walk {:.1f} min from {} to {}".format(s_to_hhmmss(t), w / 60, frm, to))
            t = t + w
        else:
            trip = leg[1]
            i_on = leg[2]   #connection where I get on
            i_off = leg[3]  #connection where I get off
            short, long = line_name(trip)
            out.append("{} {} ({}) from {} to {}, arriving {}".format(
                s_to_hhmmss(f["dep_s"][i_on]), short, long, names[f["dep_stop"][i_on]],
                names[f["arr_stop"][i_off]], s_to_hhmmss(f["arr_s"][i_off])))
            t = f["arr_s"][i_off]
    return out


lines = []
rides = []
frequency = []
for dorm in cfg["dorms"]:
    r = data.leave_by(dorm["lat"], dorm["lon"], latest, stops, cfg, deadline)
    t0 = math.floor(r["leave_by_s"] / 60) * 60  #leave-by time, whole minute
    if r["walk"]:
        arrive = t0 + r["walk_only_s"]
        legs = [("walk", None, None, r["walk_only_s"])]
    else:
        start = {}
        for s in r["access"]:
            start[s] = t0 + r["access"][s]
        arrive, legs = csa.earliest_journey(net, start, egress, t0)
    lines.append("{}: leave at {}, arrive {}".format(dorm["name"], s_to_hhmmss(t0), s_to_hhmmss(arrive)))
    for x in describe(legs, t0):
        lines.append("    " + x)
    if not r["walk"]:  #how late would you be if you left one minute later?
        start = {}
        for s in r["access"]:
            start[s] = t0 + 60 + r["access"][s]
        late = csa.earliest_arrival(net, start, egress, t0 + 60, r["walk_only_s"])
        lines.append("    (leaving one minute later, at {}: arrive {})".format(
            s_to_hhmmss(t0 + 60), s_to_hhmmss(late)))
    lines.append("")

    ride_legs = []
    for leg in legs:
        if leg[0] == "ride":
            ride_legs.append(leg)
    #every ride, so the test can check it against the original timetable files
    for leg in ride_legs:
        trip = leg[1]
        i_on = leg[2]
        i_off = leg[3]
        rides.append({"dorm": dorm["name"], "trip_id": net["trip_ids"][trip],
                      "board_stop_id": stops["stop_id"][f["dep_stop"][i_on]], "board_s": f["dep_s"][i_on],
                      "alight_stop_id": stops["stop_id"][f["arr_stop"][i_off]], "alight_s": f["arr_s"][i_off]})
    if len(ride_legs) > 0:  #how often does the first line taken leave from that stop in the morning?
        trip = ride_legs[0][1]
        stop = f["dep_stop"][ride_legs[0][2]]
        route = net["route_of_trip"][trip]
        times = []
        for k in range(len(f["dep_s"])):
            if f["dep_stop"][k] == stop and net["route_of_trip"][f["trip"][k]] == route:
                if morning_from <= f["dep_s"][k] <= deadline and f["dep_s"][k] not in times:
                    times.append(f["dep_s"][k])
        times.sort()
        gaps = np.diff(times) / 60  #minutes between two buses
        text = "{}: first ride {} from {} leaves every {:.0f}-{:.0f} min (median {:.0f}) between {} and {}".format(
            dorm["name"], line_name(trip)[0], names[stop], gaps.min(), gaps.max(), np.median(gaps),
            s_to_hhmm(morning_from), s_to_hhmm(deadline))
        frequency.append(text)

text = "Fastest journey when leaving at the leave-by time, Monday, arrive by {}\n\n".format(cfg["arrive_by"])
text = text + "\n".join(lines) + "\nHow often the first bus/trolleybus comes (Monday):\n" + "\n".join(frequency) + "\n"
print(text)
with open(RESULTS / "itineraries_monday.txt", "w", encoding="utf-8") as file:
    file.write(text)
pd.DataFrame(rides).to_csv(RESULTS / "itineraries_monday_rides.csv", index=False)
