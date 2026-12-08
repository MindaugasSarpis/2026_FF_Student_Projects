"""Read the GTFS timetable zip and turn one day into a list of connections."""
import io
import zipfile

import pandas as pd

WEEKDAYS = ["monday", "tuesday", "wednesday", "thursday", "friday"]


def read_table(zip_path, name):
    #one GTFS table (e.g. "stops.txt") from the zip as a table of strings, None if it is not in the zip
    with zipfile.ZipFile(zip_path) as z:
        if name not in z.namelist():
            return None
        raw = z.read(name)
    return pd.read_csv(io.BytesIO(raw), encoding="utf-8-sig", dtype=str, keep_default_na=False)


def time_to_s(series):
    #'08:30:15' -> seconds after midnight. GTFS allows hours >= 24 for trips after midnight
    parts = series.str.split(":", expand=True).astype(int)
    return (parts[0] * 3600 + parts[1] * 60 + parts[2]).to_numpy()


def active_services(calendar, calendar_dates, day):
    #the service_ids that run on a date: first calendar.txt, then the exceptions in calendar_dates.txt
    ymd = day.strftime("%Y%m%d")
    weekday = day.strftime("%A").lower()
    runs = (calendar[weekday] == "1") & (calendar["start_date"] <= ymd) & (calendar["end_date"] >= ymd)
    active = set(calendar["service_id"][runs])
    today = calendar_dates[calendar_dates["date"] == ymd]
    for service, kind in zip(today["service_id"], today["exception_type"]):
        if kind == "1":    #added that day
            active.add(service)
        elif kind == "2":  #removed that day
            active.discard(service)
    return active


def load_stop_times(zip_path):
    #stop_times.txt with the times in seconds
    st = read_table(zip_path, "stop_times.txt")
    st["arr_s"] = time_to_s(st["arrival_time"])
    st["dep_s"] = time_to_s(st["departure_time"])
    st["seq"] = st["stop_sequence"].astype(int)
    return st[["trip_id", "stop_id", "seq", "arr_s", "dep_s", "pickup_type", "drop_off_type"]]


def connections_for_day(stop_times, trips, services):
    """Cut every trip that runs that day into connections: stop A -> the next stop B on the same trip."""
    #trips that run that day, and the route (line) of each
    running = trips[trips["service_id"].isin(services)]
    route_of = {}
    trip_ids = running["trip_id"].tolist()
    route_ids = running["route_id"].tolist()
    for i in range(len(trip_ids)):
        route_of[trip_ids[i]] = route_ids[i]

    st = stop_times[stop_times["trip_id"].isin(route_of)].copy()
    st["route_id"] = st["trip_id"].map(route_of)
    st = st.sort_values(["trip_id", "seq"])  #every trip in the order of its stops
    nxt = st.shift(-1)                        #the row below = the next stop
    ok = nxt["trip_id"] == st["trip_id"]      #...but only if it is still the same trip
    st = st[ok]
    nxt = nxt[ok]
    con = pd.DataFrame({
        "trip_id": st["trip_id"].to_numpy(),
        "route_id": st["route_id"].to_numpy(),
        "seq": st["seq"].to_numpy(),
        "dep_stop": st["stop_id"].to_numpy(),
        "arr_stop": nxt["stop_id"].to_numpy(),
        "dep_s": st["dep_s"].to_numpy(),
        "arr_s": nxt["arr_s"].astype(int).to_numpy(),
        "board": (st["pickup_type"] != "1").to_numpy(),      #1 = no boarding at this stop
        "alight": (nxt["drop_off_type"] != "1").to_numpy(),  #1 = no getting off at this stop
    })
    return con.sort_values(["dep_s", "trip_id", "seq"]).reset_index(drop=True)
