"""Replace the ASN-derived per-incident records in Vejas_Urbonas/ with toy records.

Same files, same columns and keys, same row counts; every value is made up:
operators "Operator NN", aircraft "Type NN", registrations "TOY-NNNNN", random dates
1990-2020, places at airports from his data/airports.csv (OurAirports, public domain)
moved by up to 0.3 degrees, weather values that fit each record's category.
Usage, from the repository root: python Vejas_Urbonas/make_toy_data.py Vejas_Urbonas
"""
import csv, json, random, sys
from datetime import date, timedelta
from pathlib import Path

root = Path(sys.argv[1])
rng = random.Random(2026)

airports = [a for a in csv.DictReader(open(root / "data/airports.csv", encoding="utf-8"))
            if a["type"] in ("large_airport", "medium_airport") and a["scheduled_service"] == "yes"
            and a["municipality"]]
us = [a for a in airports if a["iso_country"] == "US"]

def place(pool):
    a = rng.choice(pool)
    lat = float(a["latitude_deg"]) + rng.uniform(-0.3, 0.3)
    lon = float(a["longitude_deg"]) + rng.uniform(-0.3, 0.3)
    return lat, lon, f'{a["municipality"]}, {a["iso_country"]}'

def day(y0, y1):
    d0 = date(y0, 1, 1)
    return d0 + timedelta(days=rng.randrange((date(y1, 12, 31) - d0).days + 1))

def fat():
    return 0 if rng.random() < 0.8 else min(int(rng.lognormvariate(1.2, 1.3)) + 1, 300)

CATS = [("clear_mild", 7183), ("storm_rain", 440), ("snow_icing", 372), ("high_wind", 149), ("unknown", 105)]
CODE = {"clear_mild": "0.0", "storm_rain": "65.0", "snow_icing": "71.0", "high_wind": "61.0", "unknown": ""}

def weather(cat):
    if cat == "unknown":
        return dict(wx_code="", tmin_c="", precip_mm="", snow_cm="", wind_kmh="")
    t = rng.uniform(-30, 0) if cat == "snow_icing" else rng.uniform(-10, 28)
    p = rng.uniform(10, 80) if cat == "storm_rain" else rng.uniform(0, 4)
    s = rng.uniform(1, 25) if cat == "snow_icing" else 0.0
    w = rng.uniform(50, 90) if cat == "high_wind" else rng.uniform(2, 40)
    return dict(wx_code=CODE[cat], tmin_c=round(t, 2), precip_mm=round(p, 2), snow_cm=round(s, 3), wind_kmh=round(w, 3))

# ---- events_geocoded.csv: 9 137 rows, 888 of them without coordinates
N, N_NOLOC = 9137, 888
rows = []
for i in range(N):
    d = day(1990, 2020)
    f = fat()
    lat, lon, loc = place(airports)
    located = i >= N_NOLOC
    rows.append({"acc. date": f"{d.day} {d:%b %Y}", "type": f"Type {rng.randrange(1, 41):02d}",
                 "reg.": f"TOY-{i + 1:05d}", "operator": f"Operator {rng.randrange(1, 61):02d}",
                 "fat.": str(f), "location": loc, "year": d.year, "page": 0, "fat_num": f"{f:.1f}",
                 "lat": round(lat, 6) if located else "", "lon": round(lon, 6) if located else "",
                 "source": rng.choice(["airport", "geocoded"]) if located else "", "query": loc, "_d": d})
rng.shuffle(rows)
rows.sort(key=lambda r: r["_d"])
by_year = {}
for r in rows:
    by_year[r["year"]] = by_year.get(r["year"], 0) + 1
    r["page"] = (by_year[r["year"]] - 1) // 100 + 1
GEO_COLS = ["acc. date", "type", "reg.", "operator", "fat.", "location", "year", "page", "fat_num", "lat", "lon", "source", "query"]
with open(root / "Scripts_and_Notebooks/events_geocoded.csv", "w", newline="", encoding="utf-8") as fh:
    w = csv.DictWriter(fh, GEO_COLS, extrasaction="ignore"); w.writeheader(); w.writerows(rows)

# ---- events_with_weather.csv: the 8 249 located rows, each with a weather category
located = [r for r in rows if r["lat"] != ""]
cats = [c for c, n in CATS for _ in range(n)]
assert len(cats) == len(located) == 8249
rng.shuffle(cats)
WX_COLS = GEO_COLS + ["fatalities", "date_str", "lat_g", "lon_g", "wx_code", "tmin_c", "precip_mm", "snow_cm", "wind_kmh", "weather_cat"]
wx_rows = []
for r, c in zip(located, cats):
    x = dict(r)
    x.update(fatalities=f'{float(r["fat."]):.1f}', date_str=r["_d"].isoformat() if c != "unknown" else "",
             lat_g=round(r["lat"] * 2) / 2, lon_g=round(r["lon"] * 2) / 2,
             weather_cat=c, **weather(c))
    wx_rows.append(x)
with open(root / "data/events_with_weather.csv", "w", newline="", encoding="utf-8") as fh:
    w = csv.DictWriter(fh, WX_COLS, extrasaction="ignore"); w.writeheader(); w.writerows(wx_rows)

# ---- the globes: const D = [...] with the keys each page uses
def globe_rec(x, with_id, i):
    rec = {"id": i} if with_id else {}
    num = lambda v, n: round(float(v), n) if v != "" else None
    rec.update({"lat": round(x["lat"], 3), "lng": round(x["lon"], 3), "y": x["year"], "f": int(x["fat."]),
                "o": x["operator"], "d": x["acc. date"], "t": x["type"], "l": x["location"], "w": x["weather_cat"],
                "tmin": num(x["tmin_c"], 1), "rain": num(x["precip_mm"], 1), "wind": num(x["wind_kmh"], 0)})
    return rec

def swap(path, marker, data, sep):
    s = path.read_text(encoding="utf-8")
    assert s.count(marker) == 1, path
    i = s.index(marker) + len(marker)
    old, end = json.JSONDecoder().raw_decode(s, i)
    assert set(old[0]) == set(data[0]), (path, set(old[0]) ^ set(data[0]))
    path.write_text(s[:i] + json.dumps(data, ensure_ascii=False, separators=sep) + s[end:], encoding="utf-8")
    return len(old), len(data)

for name, with_id in [("globe_v4.html", True), ("globe_for_video.html", True),
                      ("globe_deaths_incidents.html", False), ("globe_deaths_incidents_weather.html", False)]:
    print(name, swap(root / "figures" / name, "const D = ",
                     [globe_rec(x, with_id, i) for i, x in enumerate(wx_rows)], (", ", ": ")))

# ---- the US risk explorer: 1 874 crashes at US airports, 1990-2009
LABEL = {"clear_mild": "clear / mild", "storm_rain": "storm / rain", "snow_icing": "snow / icing"}
crashes = []
for c, n in [("storm_rain", 1036), ("clear_mild", 682), ("snow_icing", 156)]:
    for _ in range(n):
        lat, lon, loc = place(us)
        crashes.append({"lat": round(lat, 4), "lon": round(lon, 4), "y": day(1990, 2009).year,
                        "op": f"Operator {rng.randrange(1, 61):02d}", "tp": f"Type {rng.randrange(1, 41):02d}",
                        "fat": fat(), "loc": loc, "wx": LABEL[c]})
crashes.sort(key=lambda c: c["y"])
(root / "data/risk_app_output/crashes_geo.json").write_text(json.dumps(crashes, separators=(",", ":")), encoding="utf-8")
print("explorer", swap(root / "data/risk_app_output/flight_risk_explorer.html", "const CRASHES = ", crashes, (",", ":")))
