"""How much do the results depend on my assumptions? Re-run with one setting changed at a time.

Changed settings: walking speed, minimum change time, faculty position, longest walk to/from a stop.
Output: results/sensitivity.csv and results/figures/fig5_sensitivity.png (Monday; all weekdays are the
same in the morning, see Figure 2).
"""
import copy
import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from commute import csa, data, style  # noqa: E402
from commute.config import FIGURES, RESULTS, ensure_dirs, hhmm_to_s, load_config  # noqa: E402

style.apply()
import matplotlib.pyplot as plt  # noqa: E402

base = load_config()
ensure_dirs()
stops = data.load_stops()

sens = base["sensitivity"]
w0 = base["walking"]
#every variant: [label, group, config section, setting, new value]. The baseline changes nothing.
variants = [["baseline", "as in config", None, None, None]]
for v in sens["walking_speed_kmh"]:
    variants.append(["walk {} km/h (baseline {})".format(v, w0["speed_kmh"]), "walking speed",
                     "walking", "speed_kmh", v])
for v in sens["min_transfer_s"]:
    variants.append(["change time {:g} min (baseline {:g})".format(v / 60, w0["min_transfer_s"] / 60),
                     "minimum change time", "walking", "min_transfer_s", v])
m = sens["faculty_shift_m"]
dlon = m / (111195 * np.cos(np.radians(base["destination"]["lat"])))  #metres -> degrees of longitude
variants.append(["faculty entrance {} m west".format(m), "faculty position", "destination", "lon",
                 base["destination"]["lon"] - dlon])
variants.append(["faculty entrance {} m east".format(m), "faculty position", "destination", "lon",
                 base["destination"]["lon"] + dlon])
for v in sens["max_access_m"]:
    variants.append(["walk to stop up to {} m (baseline {})".format(v, w0["max_access_m"]), "longest walk to a stop",
                     "walking", "max_access_m", v])

bb = base["map"]["bounds"]
in_city = (stops["stop_lat"].between(bb["lat_min"], bb["lat_max"])
           & stops["stop_lon"].between(bb["lon_min"], bb["lon_max"])).to_numpy()
rows = []
for label, group, section, setting, value in variants:
    cfg = copy.deepcopy(base)  #a copy of the config with one setting changed
    if section is not None:
        cfg[section][setting] = value
    deadline = hhmm_to_s(cfg["arrive_by"])
    dest = cfg["destination"]
    net = data.load_network("monday", stops, cfg)
    egress = data.walk_links(dest["lat"], dest["lon"], stops, cfg)
    ld = csa.latest_departure(net, egress, deadline, earliest=deadline - cfg["max_journey_h"] * 3600)
    minutes = []  #minutes to allow from every city stop that can reach the faculty
    for i in range(len(ld)):
        if in_city[i] and math.isfinite(ld[i]):
            minutes.append((deadline - ld[i]) / 60)
    minutes = np.array(minutes)
    row = {"variant": label, "group": group, "median_city_stop_min": round(float(np.median(minutes)), 1),
           "city_stops_within_30_pct": round(float((minutes <= 30).mean() * 100), 1)}
    for dorm in cfg["dorms"]:
        r = data.leave_by(dorm["lat"], dorm["lon"], ld, stops, cfg, deadline)
        #minutes needed before the deadline
        row[dorm["name"]] = round((deadline - r["leave_by_s"]) / 60, 1)
    rows.append(row)
    print("{:28s} median stop {:5.1f} min, within 30 min {:4.1f}%".format(
        label, row["median_city_stop_min"], row["city_stops_within_30_pct"]))

tab = pd.DataFrame(rows)
tab.to_csv(RESULTS / "sensitivity.csv", index=False)
lb = pd.read_csv(RESULTS / "leave_by.csv")
dorms = lb[lb["day"] == "monday"].sort_values("median_min")["dorm"].tolist()  #same order as Figure 4
#change compared with the baseline (first row), for every variant and dorm
delta = {}
worst = 0
for dorm in dorms:
    delta[dorm] = tab[dorm].to_numpy() - tab[dorm].to_numpy()[0]
    worst = max(worst, np.abs(delta[dorm]).max())
print("Largest change in the time needed before the lecture, over all dorms and variants: {:.1f} min".format(worst))
print("Median city stop travel time ranges {:.1f}-{:.1f} min".format(tab["median_city_stop_min"].min(),
                                                                     tab["median_city_stop_min"].max()))

fig, ax = plt.subplots(figsize=(7.5, 4.6))
var = tab["variant"].tolist()[1:]  #all variants except the baseline
y = np.arange(len(var))
markers = ["o", "s", "D", "^", "v"]
colors = ["#257de0", "#f47230", "#00b894", "#f2a600", "#6a4ce2"]
for k in range(len(dorms)):  #open markers, shifted up/down a little, so dots at 0 don't hide each other
    ax.scatter(delta[dorms[k]][1:], y + (k - 2) * 0.17, s=34, marker=markers[k], facecolors="none",
               edgecolors=colors[k], linewidths=1.5, label=dorms[k], zorder=3)
ax.axvline(0, color=style.INK, lw=0.8)
ax.set_yticks(y, var)
for yy in y[:-1]:  #thin lines between the variants
    ax.axhline(yy + 0.5, color=style.GRID, lw=0.8)
ax.grid(axis="y", visible=False)
ax.invert_yaxis()
ax.set_xlabel("extra minutes needed before {} compared with the baseline (+ = leave earlier)".format(base["arrive_by"]))
ax.set_title("Changing one assumption moves a leave-by time by at most {:.1f} min".format(worst), loc="left")
ax.legend(fontsize=7.5, ncol=3, loc="upper center", bbox_to_anchor=(0.35, -0.14))
fig.savefig(FIGURES / "fig5_sensitivity.png")
print("Saved results/figures/fig5_sensitivity.png")
