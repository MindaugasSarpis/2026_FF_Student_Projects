"""Travel time to the Faculty of Physics from every stop, arriving by the lecture start, Mon-Fri.

Travel time from a stop = arrival deadline - latest time you can stand at that stop and still make it.
That is the time you must set aside if you time your departure well (no waiting at the first stop).
"""
import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from commute import csa, data  # noqa: E402
from commute.config import PROCESSED, RESULTS, ensure_dirs, hhmm_to_s, load_config, round_half_up  # noqa: E402
from commute.gtfs import WEEKDAYS  # noqa: E402

cfg = load_config()
ensure_dirs()
week = data.load_week()
stops = data.load_stops()
dest = cfg["destination"]
deadline = hhmm_to_s(cfg["arrive_by"])
egress = data.walk_links(dest["lat"], dest["lon"], stops, cfg)
print("{} stops within {} m of {}".format(len(egress), cfg["walking"]["max_access_m"], dest["name"]))

out = stops.copy()
for day in WEEKDAYS:
    net = data.load_network(day, stops, cfg)
    ld = csa.latest_departure(net, egress, deadline, earliest=deadline - cfg["max_journey_h"] * 3600)
    #minutes to allow from every stop (nan if the faculty can not be reached from it)
    minutes = []
    for x in ld:
        if math.isfinite(x):
            minutes.append((deadline - x) / 60)
        else:
            minutes.append(np.nan)
    out[day] = np.round(np.array(minutes), 1)
    if day == "monday":  #kept for the neighbourhood table below
        mon_net = net
        mon_ld = ld

out["median_mon_fri"] = out[WEEKDAYS].median(axis=1)
out["spread_mon_fri"] = out[WEEKDAYS].max(axis=1) - out[WEEKDAYS].min(axis=1)

#is the stop inside the area of the city map?
bb = cfg["map"]["bounds"]
in_city = out["stop_lat"].between(bb["lat_min"], bb["lat_max"]) & out["stop_lon"].between(bb["lon_min"], bb["lon_max"])
out["in_city_map"] = in_city
out.to_csv(PROCESSED / "stop_minutes.csv", index=False)
reach = out[WEEKDAYS].notna().all(axis=1)

#all numbers go into a list of text lines, printed and saved at the end
lines = []
lines.append("Feed: {} (covers {} to {}), week of {}".format(
    week["feed"], week["feed_start"], week["feed_end"], week["monday"]))
lines.append("Destination: {}, arrive by {}".format(dest["name"], cfg["arrive_by"]))
lines.append("Minutes to allow = arrival deadline minus the latest time you can be at the stop and still make it.")
lines.append("Stops in feed: {}; reachable within {} h on all weekdays: {}; inside the city map area: {}; "
             "outside it (suburban lines): {}".format(
                 len(out), cfg["max_journey_h"], reach.sum(), in_city.sum(), (~in_city).sum()))
groups = [["City stops (map area)", in_city], ["All stops incl. suburban lines", ~in_city | in_city]]
for label, sel in groups:
    m = out["median_mon_fri"][sel].dropna()
    lines.append("{}: median {:.0f} min (16-84 percentile over stops: {:.0f}-{:.0f} min), n = {}".format(
        label, m.median(), m.quantile(0.16), m.quantile(0.84), len(m)))
    shares = []
    for lim in [15, 30, 45, 60]:
        shares.append("within {} min: {:.0f}%".format(lim, 100 * (m <= lim).mean()))
    lines.append("    " + ", ".join(shares))
for day in WEEKDAYS:
    d = out[day][in_city].dropna()
    lines.append("  {:9s} city median {:5.1f} min, city stops within 30 min: {}".format(
        day, d.median(), (d <= 30).sum()))
diff = out["spread_mon_fri"].dropna()
lines.append("Stops whose travel time differs between weekdays: {} of {}; largest difference {:.0f} min".format(
    (diff > 0).sum(), len(diff), diff.max()))
far = out.dropna(subset=["median_mon_fri"]).nlargest(5, "median_mon_fri")
slow = []
for name, m in zip(far["stop_name"], far["median_mon_fri"]):
    slow.append("{} {:.0f} min".format(name, m))
lines.append("Slowest five stops: " + "; ".join(slow))

#neighbourhood table: the stop the map label is placed at. A stop name has several platforms (one per
#direction), use the best one and count how many vehicles its fastest journey uses (2 = one change). Monday.
hood = []
for label in cfg["map_labels"]:
    stop_name = cfg["map_labels"][label]
    platforms = out.index[out["stop_name"] == stop_name].tolist()
    if len(platforms) == 0:
        continue
    best = platforms[0]  #the platform with the latest possible departure
    for i in platforms:
        if mon_ld[i] > mon_ld[best]:
            best = i
    arrival, legs = csa.earliest_journey(mon_net, {best: mon_ld[best]}, egress, mon_ld[best])
    vehicles = 0
    for leg in legs:
        if leg[0] == "ride":
            vehicles = vehicles + 1
    hood.append({"neighbourhood": label, "stop": stop_name,
                 "minutes": round_half_up(out["median_mon_fri"][best]), "vehicles": vehicles})
hood = pd.DataFrame(hood).sort_values("minutes")
hood.to_csv(RESULTS / "neighbourhoods.csv", index=False)
lines.append("")
lines.append("Neighbourhoods (stop named after it; minutes; vehicles used, 2 = one change):")
for i in range(len(hood)):
    lines.append("  {}: {} min, {} vehicle(s)".format(
        hood["neighbourhood"].iloc[i], hood["minutes"].iloc[i], hood["vehicles"].iloc[i]))
text = "\n".join(lines)
print(text)
with open(RESULTS / "numbers_map.txt", "w", encoding="utf-8") as f:
    f.write(text + "\n")
