"""Extract what the analysis needs from the GTFS timetable.

Input:  data/raw/published/gtfs/gtfs_*.zip (each day uses the version saved on or before it)
Output: data/processed/scheduled_trips.csv  one row per trip on each collected day:
            date, gtfs_trip_id, route, direction_id, start_s, scheduled_headway_s
        data/processed/shapes.csv           route lines, for drawing maps
        data/processed/terminals.csv        first and last stops of all trips

The scheduled headway of a trip is the time between its start and the start of
the previous trip of the same route in the same direction on the same day:
how far behind the bus ahead it is meant to run.
"""

import json
import zipfile

import pandas as pd

from common import MISSING_DATA, PROCESSED, RAW_GTFS, RESULTS


def read(zf, name, **kwargs):
    return pd.read_csv(zf.open(name), encoding="utf-8-sig", **kwargs)


def to_seconds(hhmmss):
    """'25:10:00' -> 90600. GTFS times can pass 24:00 for trips after midnight."""
    h, m, s = hhmmss.str.split(":", expand=True).astype(int).T.values
    return h * 3600 + m * 60 + s


def active_services(calendar, calendar_dates, date):
    """service_ids that run on the given date (a pandas Timestamp)."""
    day_name = date.day_name().lower()
    ymd = int(date.strftime("%Y%m%d"))
    regular = calendar[(calendar["start_date"] <= ymd) & (calendar["end_date"] >= ymd)
                       & (calendar[day_name] == 1)]["service_id"]
    exceptions = calendar_dates[calendar_dates["date"] == ymd]
    added = exceptions[exceptions["exception_type"] == 1]["service_id"]
    removed = exceptions[exceptions["exception_type"] == 2]["service_id"]
    return (set(regular) | set(added)) - set(removed)


def load_gtfs(path):
    """The tables of one GTFS file that the analysis needs."""
    with zipfile.ZipFile(path) as zf:
        routes = read(zf, "routes.txt", dtype=str)[["route_id", "route_short_name"]]
        trips = read(zf, "trips.txt", dtype={"service_id": str})[
            ["route_id", "service_id", "trip_id", "direction_id", "shape_id"]]
        g = {
            "calendar": read(zf, "calendar.txt", dtype={"service_id": str}),
            "calendar_dates": read(zf, "calendar_dates.txt", dtype={"service_id": str}),
            "stop_times": read(zf, "stop_times.txt",
                               usecols=["trip_id", "departure_time", "stop_sequence", "stop_id"],
                               dtype={"stop_id": str}),
            "stops": read(zf, "stops.txt", dtype={"stop_id": str})[["stop_id", "stop_lat", "stop_lon"]],
            "shapes": read(zf, "shapes.txt"),
        }
    # Start of each trip = departure from its first stop.
    first_stop = g["stop_times"].sort_values("stop_sequence").drop_duplicates("trip_id")
    starts = first_stop.assign(start_s=to_seconds(first_stop["departure_time"]))[["trip_id", "start_s"]]
    g["trips"] = trips.merge(starts, on="trip_id").merge(routes, on="route_id")
    return g


def gtfs_for_date(files, date):
    """The newest timetable saved on or before the date (the oldest one for earlier dates)."""
    valid = [f for f in files if f.stem.split("_")[1] <= date.strftime("%Y-%m-%d")]
    return valid[-1] if valid else files[0]


def main():
    files = sorted(RAW_GTFS.glob("gtfs_*.zip"))
    if not files:
        raise SystemExit(f"No GTFS file in {RAW_GTFS}. {MISSING_DATA}")
    quality = json.loads((RESULTS / "data_quality.json").read_text(encoding="utf-8"))
    first = pd.Timestamp(quality["first_reading"]).date()
    last = pd.Timestamp(quality["last_reading"]).date()
    dates = pd.date_range(first, last, freq="D")

    # The timetable is updated now and then: match each day with the version valid that day.
    loaded = {}
    per_day = []
    for date in dates:
        path = gtfs_for_date(files, date)
        if path not in loaded:
            loaded[path] = load_gtfs(path)
        g = loaded[path]
        services = active_services(g["calendar"], g["calendar_dates"], date)
        day = g["trips"][g["trips"]["service_id"].isin(services)].copy()
        # route_id, not the route number: bus 1 and trolleybus 1 are different routes.
        day = day.sort_values(["route_id", "direction_id", "start_s"])
        day["scheduled_headway_s"] = day.groupby(["route_id", "direction_id"])["start_s"].diff()
        day["date"] = date.strftime("%Y-%m-%d")
        day["gtfs_file"] = path.name
        per_day.append(day)

    out = pd.concat(per_day, ignore_index=True).rename(
        columns={"trip_id": "gtfs_trip_id", "route_short_name": "route"})
    out = out[["date", "gtfs_file", "gtfs_trip_id", "route_id", "route", "direction_id", "start_s",
               "scheduled_headway_s", "shape_id"]]

    PROCESSED.mkdir(parents=True, exist_ok=True)
    out.to_csv(PROCESSED / "scheduled_trips.csv", index=False)

    # Stops and route lines for the maps: from the newest timetable.
    g = loaded.get(files[-1]) or load_gtfs(files[-1])

    # Terminal stops (first and last stop of any trip): vehicles stand there between
    # trips, which would look like a traffic jam on the speed map.
    order = g["stop_times"].sort_values("stop_sequence")
    ends = pd.concat([order.drop_duplicates("trip_id", keep="first"),
                      order.drop_duplicates("trip_id", keep="last")])
    g["stops"][g["stops"]["stop_id"].isin(ends["stop_id"])].to_csv(PROCESSED / "terminals.csv", index=False)

    # Route lines: keep every 3rd point, enough for a city-scale map.
    shapes = g["shapes"].sort_values(["shape_id", "shape_pt_sequence"])
    shapes = shapes[shapes.groupby("shape_id").cumcount() % 3 == 0]
    shapes[["shape_id", "shape_pt_lat", "shape_pt_lon"]].to_csv(PROCESSED / "shapes.csv", index=False)

    print(f"timetable: {len(out)} scheduled trips on {len(dates)} day(s) from {len(loaded)} timetable file(s)")


if __name__ == "__main__":
    main()
