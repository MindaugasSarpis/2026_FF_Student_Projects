"""Figure 1: map of door-to-door travel time to the Faculty of Physics for a 9:00 arrival.

Every 100 m x 100 m square of the city gets: the quickest of (walk to a nearby stop + that stop's travel
time) or (walk all the way). Squares more than the access distance from any stop stay blank.
Background lines are the bus and trolleybus routes, so the street network is visible.
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from commute import data, geo, gtfs, style  # noqa: E402
from commute.config import FIGURES, PROCESSED, RESULTS, ROOT, ensure_dirs, load_config  # noqa: E402

style.apply()
import matplotlib.patheffects as pe  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.colors import BoundaryNorm, ListedColormap  # noqa: E402
from matplotlib.patches import Patch  # noqa: E402

cfg = load_config()
ensure_dirs()
week = data.load_week()
st = pd.read_csv(PROCESSED / "stop_minutes.csv").dropna(subset=["median_mon_fri"])
bb = cfg["map"]["bounds"]
#True if every stop has the same time on all five weekdays
same_days = st[["monday", "tuesday", "wednesday", "thursday", "friday"]].nunique(axis=1).max() == 1
walking = cfg["walking"]
dest = cfg["destination"]
lat0 = st["stop_lat"].mean()
kx = geo.EARTH_R * np.cos(np.radians(lat0)) * np.pi / 180  #metres per degree longitude
ky = geo.EARTH_R * np.pi / 180                              #metres per degree latitude


def to_xy(lat, lon):
    #latitude/longitude -> x, y in metres (flat map, fine for one city)
    return np.array(lon) * kx, np.array(lat) * ky


#door-to-door minutes on a grid
sx, sy = to_xy(st["stop_lat"], st["stop_lon"])
cell = cfg["map"]["cell_m"]
xlo, ylo = to_xy(bb["lat_min"], bb["lon_min"])  #south-west corner of the map
xhi, yhi = to_xy(bb["lat_max"], bb["lon_max"])  #north-east corner
xs = np.arange(xlo, xhi, cell)
ys = np.arange(ylo, yhi, cell)
gx, gy = np.meshgrid(xs, ys)
best = np.full(gx.shape, np.inf)  #quickest time found so far for every square
stop_min = st["median_mon_fri"].to_numpy()
#for every stop: the squares within walking distance can use it (walk to the stop + its time)
for k in range(len(sx)):
    d = np.hypot(gx - sx[k], gy - sy[k])
    t = stop_min[k] + geo.walk_s(d, walking) / 60
    best = np.where((d <= walking["max_access_m"]) & (t < best), t, best)
dx, dy = to_xy(dest["lat"], dest["lon"])
walk_all = geo.walk_s(np.hypot(gx - dx, gy - dy), walking) / 60
#walking the whole way also counts, if it is short enough
best = np.where((walk_all <= walking["max_direct_walk_min"]) & (walk_all < best), walk_all, best)

edges = cfg["map"]["bands_min"]
covered = np.isfinite(best)
area_km2 = covered.sum() * (cell / 1000) ** 2
shares = []
summary = "Map area shown, within {} m of a stop: {:.0f} km2".format(walking["max_access_m"], area_km2)
for e in edges:
    share = (best[covered] <= e).mean() * 100
    shares.append(share)
    summary = summary + "\nShare of that area within {} min door-to-door: {:.0f}%".format(e, share)
with open(RESULTS / "numbers_map_area.txt", "w", encoding="utf-8") as f:
    f.write(summary + "\n")
print(summary)

#drawing the map
#viridis colours (colour-blind safe): light yellow = quick ... dark purple = slow
colors = ["#fde725", "#5ec962", "#21918c", "#3b528b", "#440154"]
bounds = [0] + edges + [1000]
cmap = ListedColormap(colors[:len(bounds) - 1])
fig, ax = plt.subplots(figsize=(9, 8.2))
ax.set_axis_off()
ax.set_aspect("equal")
ax.pcolormesh(gx / 1000, gy / 1000, np.ma.masked_invalid(best), cmap=cmap,
              norm=BoundaryNorm(bounds, cmap.N), alpha=0.85, shading="nearest", zorder=1, rasterized=True)

shapes = gtfs.read_table(ROOT / week["feed"], "shapes.txt")
if shapes is not None:
    #every route shape is a list of points; draw each one as a thin grey line
    shapes["seq"] = shapes["shape_pt_sequence"].astype(int)
    shapes = shapes.sort_values(["shape_id", "seq"])
    for shape_id in shapes["shape_id"].unique():
        g = shapes[shapes["shape_id"] == shape_id]
        x, y = to_xy(g["shape_pt_lat"].astype(float), g["shape_pt_lon"].astype(float))
        ax.plot(x / 1000, y / 1000, color="#555555", lw=0.4, alpha=0.35, zorder=2)

halo = [pe.withStroke(linewidth=3, foreground="white")]
stops_all = data.load_stops()
#neighbourhood names, placed at the timetable stop with that name
for label in cfg["map_labels"]:
    s = stops_all[stops_all["stop_name"] == cfg["map_labels"][label]]
    if len(s):
        x, y = to_xy(s["stop_lat"].mean(), s["stop_lon"].mean())
        ax.text(x / 1000, y / 1000, label, ha="center", va="center", fontsize=8.5, color="#333333",
                style="italic", path_effects=halo, zorder=4)

dorm_key = []
#dorms as numbered white circles
for i in range(len(cfg["dorms"])):
    dorm = cfg["dorms"][i]
    k = i + 1
    x, y = to_xy(dorm["lat"], dorm["lon"])
    ax.scatter(x / 1000, y / 1000, marker="o", s=150, color="white", edgecolors="black", lw=1.2, zorder=7)
    ax.text(x / 1000, y / 1000, str(k), ha="center", va="center", fontsize=7.5, fontweight="bold", zorder=8)
    dorm_key.append("{}  {}".format(k, dorm["name"]))
ax.scatter(dx / 1000, dy / 1000, marker="*", s=320, color="black", edgecolors="white", lw=1, zorder=6)
ax.annotate("Faculty of Physics", (dx / 1000, dy / 1000), xytext=(8, -14), textcoords="offset points",
            fontsize=9, fontweight="bold", path_effects=halo, zorder=6)

#5 km scale bar
x0, y0 = xs.min() / 1000 + 0.8, ys.min() / 1000 + 0.8
ax.plot([x0, x0 + 5], [y0, y0], color="black", lw=2.5)
ax.text(x0 + 2.5, y0 + 0.35, "5 km", ha="center", fontsize=8.5, fontweight="bold", path_effects=halo)

#legend: one coloured box per band
names = ["under {} min".format(edges[0])]
for i in range(len(edges) - 1):
    names.append("{}–{} min".format(edges[i], edges[i + 1]))
names.append("over {} min".format(edges[-1]))
handles = []
for i in range(len(names)):
    handles.append(Patch(color=colors[i], label=names[i]))
no_stop = "no stop within {} m".format(walking["max_access_m"])
handles.append(Patch(facecolor="white", edgecolor="#bbbbbb", label=no_stop))
leg = ax.legend(handles=handles, loc="upper left", bbox_to_anchor=(1.01, 0.78),
                title="Minutes to allow before {}".format(cfg["arrive_by"]),
                fontsize=8.5, title_fontsize=9,
                frameon=True, facecolor="white", edgecolor="#dddddd")
ax.add_artist(leg)
ax.text(1.01, 1.0, "VU dormitories\n" + "\n".join(dorm_key), transform=ax.transAxes, ha="left", va="top",
        fontsize=7.5, linespacing=1.5, zorder=9, multialignment="left",
        bbox=dict(boxstyle="round,pad=0.5", facecolor="white", edgecolor="#dddddd"))
ax.set_xlim(xlo / 1000, xhi / 1000)
ax.set_ylim(ylo / 1000, yhi / 1000)
title = "Minutes to allow to reach the VU Faculty of Physics for a {} lecture by bus or trolleybus".format(
    cfg["arrive_by"])
ax.set_title(title, loc="left", fontsize=12, pad=22)
subtitle = ("Walk to a stop + ride + changes + walk to the faculty, no waiting at the first stop. "
            "{:.0f}% of the mapped area ({:.0f} km²) is under 30 min.".format(shares[1], area_km2))
ax.text(0, 1.01, subtitle, transform=ax.transAxes, fontsize=8.5, color=style.INK2, va="bottom")
if same_days:
    which_days = "same every weekday"
else:
    which_days = "median of Mon–Fri"
note = ("Data: Vilnius public transport timetable ({}), {}, {}. Grey lines: bus and trolleybus routes. "
        "Dorm and faculty positions: buildings from Google Maps (±{} m).".format(
            Path(week["feed"]).name, data.week_label(week), which_days, cfg["commute"]["location_uncertainty_m"]))
ax.text(0, -0.01, note, transform=ax.transAxes, fontsize=7, color=style.INK2, va="top")
fig.savefig(FIGURES / "fig1_map_travel_time.png", dpi=200)
print("Saved results/figures/fig1_map_travel_time.png")
