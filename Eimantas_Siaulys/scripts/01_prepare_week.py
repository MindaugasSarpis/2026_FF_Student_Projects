"""Read the GTFS timetable and write one table of connections per weekday (Mon-Fri) into data/processed/."""
import datetime as dt
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from commute import gtfs  # noqa: E402
from commute.config import PROCESSED, ROOT, ensure_dirs, load_config  # noqa: E402

cfg = load_config()
ensure_dirs()
feed = ROOT / cfg["gtfs"]["file"]
calendar = gtfs.read_table(feed, "calendar.txt")
calendar_dates = gtfs.read_table(feed, "calendar_dates.txt")
monday = dt.date.fromisoformat(str(cfg["analysis_week"]))
#first and last day of the timetable
start = dt.datetime.strptime(calendar["start_date"].min(), "%Y%m%d").date()
end = dt.datetime.strptime(calendar["end_date"].max(), "%Y%m%d").date()
print("GTFS feed {} covers {} to {}; analysing the week of Monday {}".format(cfg["gtfs"]["file"], start, end, monday))
if monday.weekday() != 0 or monday < start or monday + dt.timedelta(days=4) > end:
    sys.exit("analysis_week in config/config.yaml must be a Monday inside the feed's dates")

stops = gtfs.read_table(feed, "stops.txt")
stops = stops[stops["location_type"].isin(["", "0"])]  #real stops only, not station areas
stops = stops[["stop_id", "stop_name", "stop_lat", "stop_lon"]].copy()
stops["stop_lat"] = stops["stop_lat"].astype(float)
stops["stop_lon"] = stops["stop_lon"].astype(float)
stops.to_csv(PROCESSED / "stops.csv", index=False)

#what kind of vehicle each route is (route_type numbers from the GTFS standard)
routes = gtfs.read_table(feed, "routes.txt")
kind = {}
kind["0"] = "tram"
kind["3"] = "bus"
kind["11"] = "trolleybus"
kind["800"] = "trolleybus"
routes["kind"] = routes["route_type"].map(kind).fillna("bus")
routes.loc[routes["route_id"].str.contains("trol", case=False), "kind"] = "trolleybus"
routes[["route_id", "route_short_name", "route_long_name", "kind"]].to_csv(PROCESSED / "routes.csv", index=False)

trips = gtfs.read_table(feed, "trips.txt")
stop_times = gtfs.load_stop_times(feed)
days = {}
#one table of connections for every weekday
for i in range(len(gtfs.WEEKDAYS)):
    name = gtfs.WEEKDAYS[i]
    day = monday + dt.timedelta(days=i)
    services = gtfs.active_services(calendar, calendar_dates, day)
    con = gtfs.connections_for_day(stop_times, trips, services)
    con.to_csv(PROCESSED / "connections_{}.csv.gz".format(name), index=False)
    n_trips = int(con["trip_id"].nunique())
    days[name] = {}
    days[name]["date"] = day.isoformat()
    days[name]["trips"] = n_trips
    days[name]["connections"] = len(con)
    print("  {:9s} {}  {:5d} trips  {:7d} connections".format(name, day, n_trips, len(con)))

#the chosen week and the numbers above, for the other scripts
week = {}
week["feed"] = cfg["gtfs"]["file"]
week["feed_start"] = start.isoformat()
week["feed_end"] = end.isoformat()
week["monday"] = monday.isoformat()
week["days"] = days
with open(PROCESSED / "week.json", "w", encoding="utf-8") as f:
    json.dump(week, f, indent=2)
print("{} stops written to data/processed/stops.csv".format(len(stops)))
