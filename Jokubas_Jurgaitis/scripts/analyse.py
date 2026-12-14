"""Statistics for the three questions of the project.

Input:  data/processed/positions.csv.gz, data/processed/scheduled_trips.csv
Output (all in results/):
    punctuality_overall.csv, punctuality_by_route.csv, punctuality_by_hour.csv,
    delay_histogram.csv                          -> are vehicles on time?
    fit_bins.csv, fit.json                       -> does delay build up along a trip?
    bunching_by_route.csv, bunching_by_hour.csv,
    headway_ratio_histogram.csv                  -> do vehicles arrive in pairs?
    distribution_stats.json                      -> mean, SD, skewness of delays and gap ratios
    speed_by_route.csv, speed_by_hour.csv,
    speed_grid.csv                               -> where and when are they slow?

Uncertainties: readings of the same trip are not independent (a late bus stays
late), so means are taken over trips, not readings: first the mean of each
trip, then the mean of those, with standard error = std / sqrt(number of trips).
"""

import json

import numpy as np
import pandas as pd

from common import CONFIG, PROCESSED, RESULTS

ON_TIME_LO, ON_TIME_HI = CONFIG["on_time_window_seconds"]


# Only the columns the analysis uses, in compact types: a week of data has
# millions of rows, and this keeps the memory needed to about 1-2 GB.
COLUMNS = {
    "vehicle_type": "category", "route": "category", "trip_id": "float64", "vehicle_id": "int32",
    "lon": "float64", "lat": "float64", "trip_start_min": "float32", "delay_s": "float32",
    "gtfs_trip_id": "str", "gap_ahead_s": "float32", "in_service": "bool", "on_time": "object",
    "date": "category", "hour": "int8", "weekday": "bool", "measured_at": "str",
}


def load():
    pos = pd.read_csv(PROCESSED / "positions.csv.gz", usecols=list(COLUMNS), dtype=COLUMNS)
    pos["measured_at"] = pd.to_datetime(pos["measured_at"], utc=True).dt.tz_convert("Europe/Vilnius")
    # 1 = on time, 0 = not, empty = no delay known; a number, so that its mean is the share on time
    pos["on_time"] = pos["on_time"].map({"True": 1.0, "False": 0.0, True: 1.0, False: 0.0}).astype("float32")

    # Timetabled gap of each trip, looked up by (date, GTFS trip id).
    sched = pd.read_csv(PROCESSED / "scheduled_trips.csv",
                        usecols=["date", "gtfs_trip_id", "scheduled_headway_s"])
    sched = sched.drop_duplicates(["date", "gtfs_trip_id"]).set_index(["date", "gtfs_trip_id"])
    keys = pd.MultiIndex.from_arrays([pos["date"].astype(str), pos["gtfs_trip_id"]])
    pos["scheduled_headway_s"] = sched["scheduled_headway_s"].reindex(keys).to_numpy(dtype="float32")
    pos = pos.drop(columns="gtfs_trip_id")

    pos["day_type"] = pd.Categorical(np.where(pos["weekday"], "weekday", "weekend"))
    # One number per trip (a trip id is unique within a day).
    pos["trip_key"] = pd.factorize(pd.MultiIndex.from_arrays([pos["date"], pos["trip_id"]]))[0]
    return pos


def trip_mean_stats(df, value, by):
    """Mean of per-trip means, its standard error, and the number of trips, per group."""
    per_trip = df.groupby(by + ["trip_key"], observed=True)[value].mean().reset_index()
    g = per_trip.groupby(by, observed=True)[value]
    out = pd.DataFrame({"trips": g.size(), "mean": g.mean(), "std": g.std()})
    out["se"] = out["std"] / np.sqrt(out["trips"])
    return out.drop(columns="std")


def describe(values):
    """Mean, SD and shape of a distribution, to compare it with a normal one.

    skewness: 0 for a symmetric distribution, > 0 when the right tail is longer.
    excess kurtosis: 0 for a normal distribution, > 0 for a sharper peak and heavier tails.
    """
    x = np.asarray(values, dtype="float64")
    x = x[~np.isnan(x)]
    mean, sd = x.mean(), x.std()
    z = (x - mean) / sd
    lo, median, hi = np.percentile(x, [12.5, 50, 87.5])
    # Normal curve covering the same middle 75% as the data: centred between the
    # 12.5th and 87.5th percentiles, and as wide as them. For a normal distribution,
    # 75% of values lie within 1.1503 SD of the mean, so SD = (P87.5 - P12.5) / (2 * 1.1503).
    # The 12.5% tails on each side do not affect it.
    return {"n": int(len(x)), "mean": round(float(mean), 3), "sd": round(float(sd), 3),
            "median": round(float(median), 3),
            "p12_5": round(float(lo), 3), "p87_5": round(float(hi), 3),
            "mid75_mean": round(float((lo + hi) / 2), 3),
            "mid75_sd": round(float((hi - lo) / (2 * 1.1503)), 3),
            "skewness": round(float((z**3).mean()), 2),
            "excess_kurtosis": round(float((z**4).mean() - 3), 2)}


# ---------------------------------------------------------------- punctuality
def punctuality(pos):
    p = pos[pos["in_service"] & pos["delay_s"].notna()].copy()
    p["late"] = p["delay_s"] > ON_TIME_HI
    p["early"] = p["delay_s"] < ON_TIME_LO

    def table(df, by):
        g = df.groupby(by, observed=True)
        shares = pd.DataFrame({
            "readings": g.size(),
            "on_time_share": g["on_time"].mean(),
            "late_share": g["late"].mean(),
            "early_share": g["early"].mean(),
            "median_delay_s": g["delay_s"].median(),
        })
        stats = trip_mean_stats(df, "delay_s", by).rename(
            columns={"mean": "mean_delay_s", "se": "mean_delay_se_s"})
        return shares.join(stats).reset_index()

    # one row per vehicle type, plus one row for all vehicles together
    overall = pd.concat([table(p, ["vehicle_type"]),
                         table(p.assign(vehicle_type="all"), ["vehicle_type"])], ignore_index=True)

    by_route = table(p, ["vehicle_type", "route"])
    by_route = by_route[by_route["trips"] >= CONFIG["min_trips_per_route"]]
    by_route = by_route.sort_values("on_time_share")

    by_hour = table(p, ["day_type", "hour"])
    by_hour = by_hour[by_hour["readings"] >= CONFIG["min_readings_per_hour"]]

    edges = np.arange(-300, 901, 30)
    counts, _ = np.histogram(p["delay_s"].clip(edges[0], edges[-1] - 1), bins=edges)
    hist = pd.DataFrame({"delay_from_s": edges[:-1], "delay_to_s": edges[1:], "readings": counts})

    overall.to_csv(RESULTS / "punctuality_overall.csv", index=False)
    by_route.to_csv(RESULTS / "punctuality_by_route.csv", index=False)
    by_hour.to_csv(RESULTS / "punctuality_by_hour.csv", index=False)
    hist.to_csv(RESULTS / "delay_histogram.csv", index=False)
    return p


# ------------------------------------------------------------------- the fit
def weighted_poly_fit(x, y, sigma, degree):
    """Least-squares polynomial y = p0 + p1*x + ... + pn*x**n with uncertainties sigma on y.

    Minimises chi2 = sum(((y - model) / sigma)**2). The parameters and their
    covariance come from the normal equations, as in Lecture 9.
    """
    w = 1 / sigma**2
    design = np.vander(x, degree + 1, increasing=True)      # columns 1, x, x**2, ...
    cov = np.linalg.inv(design.T @ (design * w[:, None]))
    params = cov @ design.T @ (w * y)
    model = design @ params
    pulls = (y - model) / sigma
    return {"params": params, "errors": np.sqrt(np.diag(cov)), "chi2": float(np.sum(pulls**2)),
            "ndf": len(x) - (degree + 1), "model": model, "pulls": pulls}


def weighted_line_fit(x, y, sigma):
    """Straight line y = a + b*x (a polynomial of degree 1)."""
    fit = weighted_poly_fit(x, y, sigma, 1)
    (a, b), (sigma_a, sigma_b) = fit["params"], fit["errors"]
    return {"a": a, "b": b, "sigma_a": sigma_a, "sigma_b": sigma_b, **fit}


def delay_build_up(p):
    """Does a vehicle fall further behind the longer its trip has been running?

    Two models are fitted to the mean delay per 5-minute bin:
    - a straight line (constant rate of falling behind), and
    - a cubic polynomial (a rate that may change along the trip).
    chi2/ndf near 1 means the model describes the data within the uncertainties.
    """
    minutes_of_day = p["measured_at"].dt.hour * 60 + p["measured_at"].dt.minute + p["measured_at"].dt.second / 60
    since_start = minutes_of_day - p["trip_start_min"]
    since_start = since_start.where(since_start > -60, since_start + 1440)  # trips across midnight
    step, top = CONFIG["fit_bin_minutes"], CONFIG["fit_max_minutes"]
    d = p.assign(minutes=since_start)
    d = d[(d["minutes"] >= 0) & (d["minutes"] < top)]
    d["bin"] = (d["minutes"] // step) * step + step / 2

    bins = trip_mean_stats(d, "delay_s", ["bin"]).reset_index()
    bins = bins[(bins["trips"] >= CONFIG["fit_min_trips_per_bin"]) & (bins["se"] > 0)]
    bins = bins.rename(columns={"bin": "minutes_since_start", "mean": "mean_delay_s", "se": "se_s"})

    result = {"description": "mean delay [s] against minutes since the trip started",
              "bins_used": len(bins)}
    if len(bins) >= 5:
        x, y, sig = (bins[c].to_numpy() for c in ["minutes_since_start", "mean_delay_s", "se_s"])
        line = weighted_line_fit(x, y, sig)
        cubic = weighted_poly_fit(x, y, sig, 3)
        bins["fit_s"], bins["pull"] = line["model"], line["pulls"]
        bins["cubic_s"], bins["cubic_pull"] = cubic["model"], cubic["pulls"]
        result.update({
            "line": "delay = a + b * minutes",
            "a_s": round(line["a"], 2), "sigma_a_s": round(line["sigma_a"], 2),
            "b_s_per_min": round(line["b"], 3), "sigma_b_s_per_min": round(line["sigma_b"], 3),
            "chi2": round(line["chi2"], 2), "ndf": line["ndf"],
            "chi2_per_ndf": round(line["chi2"] / line["ndf"], 2),
            "cubic": {
                "model": "delay = p0 + p1*m + p2*m**2 + p3*m**3",
                "params": [float(f"{v:.4g}") for v in cubic["params"]],
                "errors": [float(f"{v:.2g}") for v in cubic["errors"]],
                "chi2": round(cubic["chi2"], 2), "ndf": cubic["ndf"],
                "chi2_per_ndf": round(cubic["chi2"] / cubic["ndf"], 2),
            },
        })
    else:
        result["note"] = "not enough data for a fit yet"
    bins.to_csv(RESULTS / "fit_bins.csv", index=False)
    (RESULTS / "fit.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    return result


# ------------------------------------------------------------------ bunching
def bunching(pos):
    """Gap to the vehicle ahead, compared with the gap the timetable plans."""
    b = pos[pos["in_service"] & (pos["gap_ahead_s"] > 0)
            & pos["scheduled_headway_s"].between(120, CONFIG["frequent_route_max_headway_s"])].copy()
    b["ratio"] = b["gap_ahead_s"] / b["scheduled_headway_s"]
    # Extreme outliers: a gap of more than max_gap_ratio times the plan almost always
    # means the vehicle ahead dropped out of the feed, not a real gap.
    too_big = b["ratio"] > CONFIG["max_gap_ratio"]
    b = b[~too_big].copy()
    b.attrs["removed_above_max_ratio"] = int(too_big.sum())
    b["bunched"] = b["ratio"] < CONFIG["bunched_below_ratio"]
    b["big_gap"] = b["ratio"] > CONFIG["big_gap_above_ratio"]

    def table(by):
        g = b.groupby(by, observed=True)
        return pd.DataFrame({
            "readings": g.size(),
            "trips": g["trip_key"].nunique(),
            "scheduled_headway_min": g["scheduled_headway_s"].median() / 60,
            "bunched_share": g["bunched"].mean(),
            "big_gap_share": g["big_gap"].mean(),
            "ratio_median": g["ratio"].median(),
            # how irregular the gaps are: 0 = perfectly even
            "ratio_cv": g["ratio"].std() / g["ratio"].mean(),
        }).reset_index()

    by_route = table(["vehicle_type", "route"])
    by_route = by_route[by_route["readings"] >= CONFIG["min_readings_per_route"]]
    by_route.sort_values("bunched_share", ascending=False).to_csv(RESULTS / "bunching_by_route.csv", index=False)
    by_hour = table(["day_type", "hour"])
    by_hour[by_hour["readings"] >= CONFIG["min_readings_per_hour"]].to_csv(
        RESULTS / "bunching_by_hour.csv", index=False)

    edges = np.arange(0, 3.01, 0.1)
    counts, _ = np.histogram(b["ratio"].clip(0, 2.999), bins=edges)
    pd.DataFrame({"ratio_from": edges[:-1].round(1), "ratio_to": edges[1:].round(1),
                  "readings": counts}).to_csv(RESULTS / "headway_ratio_histogram.csv", index=False)
    return b


# --------------------------------------------------------------------- speed
def haversine_m(lat1, lon1, lat2, lon2):
    r = 6_371_000
    p1, p2 = np.radians(lat1), np.radians(lat2)
    dphi, dlmb = p2 - p1, np.radians(lon2 - lon1)
    h = np.sin(dphi / 2) ** 2 + np.cos(p1) * np.cos(p2) * np.sin(dlmb / 2) ** 2
    return 2 * r * np.arcsin(np.sqrt(h))


def segments(pos):
    """Pieces of travel between two readings of the same vehicle on the same trip.

    Speed = distance / time between the readings, so time standing at stops
    and at traffic lights counts too: the speed a passenger experiences.
    """
    cols = ["vehicle_id", "measured_at", "lat", "lon", "trip_id", "vehicle_type", "route", "day_type", "hour"]
    s = pos.loc[pos["in_service"], cols].sort_values(["vehicle_id", "measured_at"])
    nxt = s.groupby("vehicle_id", observed=True)[["measured_at", "lat", "lon", "trip_id"]].shift(-1)
    dt = (nxt["measured_at"] - s["measured_at"]).dt.total_seconds()
    seg = pd.DataFrame({
        "vehicle_type": s["vehicle_type"], "route": s["route"], "day_type": s["day_type"],
        "hour": s["hour"], "dt_s": dt,
        "dist_m": haversine_m(s["lat"], s["lon"], nxt["lat"], nxt["lon"]),
        "lat": (s["lat"] + nxt["lat"]) / 2, "lon": (s["lon"] + nxt["lon"]) / 2,
        "same_trip": s["trip_id"] == nxt["trip_id"],
    })
    lo, hi = CONFIG["segment_seconds"]
    seg = seg[seg["same_trip"] & seg["dt_s"].between(lo, hi)]
    seg["speed_kmh"] = seg["dist_m"] / seg["dt_s"] * 3.6
    return seg[seg["speed_kmh"] <= CONFIG["max_segment_speed_kmh"]]


def near_terminal(seg, radius_m):
    """True for segments within radius_m of a terminal stop."""
    term = pd.read_csv(PROCESSED / "terminals.csv")
    near = np.zeros(len(seg), dtype=bool)
    lat, lon = seg["lat"].to_numpy(), seg["lon"].to_numpy()
    for t_lat, t_lon in zip(term["stop_lat"], term["stop_lon"]):
        near |= haversine_m(lat, lon, t_lat, t_lon) < radius_m
    return near


def speed(pos):
    seg = segments(pos)
    seg = seg[~near_terminal(seg, CONFIG["terminal_radius_m"])]

    def table(df, by):
        g = df.groupby(by, observed=True)
        # total distance / total time: long segments count more, as they should
        return pd.DataFrame({
            "segments": g.size(),
            "speed_kmh": g["dist_m"].sum() / g["dt_s"].sum() * 3.6,
        }).reset_index()

    by_route = table(seg, ["vehicle_type", "route"])
    by_route = by_route[by_route["segments"] >= CONFIG["min_readings_per_route"]]
    by_route.sort_values("speed_kmh").to_csv(RESULTS / "speed_by_route.csv", index=False)
    by_hour = table(seg, ["day_type", "hour"])
    by_hour[by_hour["segments"] >= CONFIG["min_readings_per_hour"]].to_csv(
        RESULTS / "speed_by_hour.csv", index=False)

    # Square grid cells of about grid_cell_m metres.
    cell = CONFIG["grid_cell_m"]
    dlat = cell / 111_320
    dlon = cell / (111_320 * np.cos(np.radians(54.69)))
    seg = seg.assign(cell_lat=(np.floor(seg["lat"] / dlat) + 0.5) * dlat,
                     cell_lon=(np.floor(seg["lon"] / dlon) + 0.5) * dlon)
    grid = table(seg, ["cell_lat", "cell_lon"])
    grid = grid[grid["segments"] >= CONFIG["min_segments_per_cell"]]
    grid.round({"cell_lat": 6, "cell_lon": 6, "speed_kmh": 2}).to_csv(RESULTS / "speed_grid.csv", index=False)
    return seg


def main():
    RESULTS.mkdir(parents=True, exist_ok=True)
    pos = load()
    p = punctuality(pos)
    fit = delay_build_up(p)
    b = bunching(pos)
    seg = speed(pos)
    stats = {"delay_s": describe(p["delay_s"]), "gap_ratio": describe(b["ratio"]),
             "gap_ratio_readings_removed_above_max": b.attrs["removed_above_max_ratio"]}
    (RESULTS / "distribution_stats.json").write_text(json.dumps(stats, indent=2), encoding="utf-8")
    print(f"analyse: {len(p)} delay readings, {len(b)} gap readings, {len(seg)} speed segments; "
          f"fit slope {fit.get('b_s_per_min', 'n/a')} s/min")


if __name__ == "__main__":
    main()
