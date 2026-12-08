"""Helpers shared by the scripts: load the prepared data, walking links, and the leave-by rule."""
import datetime as dt
import json

import pandas as pd

from . import csa, geo
from .config import PROCESSED


def load_week():
    #week.json is written by scripts/01_prepare_week.py
    with open(PROCESSED / "week.json", encoding="utf-8") as f:
        return json.load(f)


def week_label(week=None):
    #'week of 7 Dec 2026', for figure titles
    if week is None:
        week = load_week()
    monday = dt.date.fromisoformat(week["monday"])
    return "week of {} {}".format(monday.day, monday.strftime("%b %Y"))


def load_stops():
    return pd.read_csv(PROCESSED / "stops.csv", dtype={"stop_id": str})


def load_network(day, stops, cfg):
    #the network (see csa.py) for one weekday
    con = pd.read_csv(PROCESSED / "connections_{}.csv.gz".format(day),
                      dtype={"trip_id": str, "dep_stop": str, "arr_stop": str})
    stop_ids = stops["stop_id"].tolist()
    stop_index = {}  #stop_id -> stop number
    for i in range(len(stop_ids)):
        stop_index[stop_ids[i]] = i
    walks = geo.footpaths(stops["stop_lat"], stops["stop_lon"], cfg["walking"]["max_transfer_m"], cfg["walking"])
    return csa.make_network(con, stop_index, walks, transfer_s=cfg["walking"]["min_transfer_s"])


def walk_links(lat, lon, stops, cfg):
    #{stop number: walking seconds} for every stop within max_access_m of a point
    idx, dist = geo.stops_within(lat, lon, stops["stop_lat"], stops["stop_lon"], cfg["walking"]["max_access_m"])
    links = {}
    for k in range(len(idx)):
        links[int(idx[k])] = float(geo.walk_s(dist[k], cfg["walking"]))
    return links


def direct_walk_s(lat, lon, cfg):
    #(seconds, metres) to walk from a point all the way to the destination
    d = cfg["destination"]
    dist = float(geo.haversine_m(lat, lon, d["lat"], d["lon"]))
    return float(geo.walk_s(dist, cfg["walking"])), dist


def leave_by(lat, lon, latest, stops, cfg, deadline):
    """Latest time to leave a point (e.g. a dorm) and still arrive by the deadline.

    latest - result of csa.latest_departure for that deadline.
    Walking all the way is recommended if the bus would let you leave at most
    prefer_walk_within_min later (no waiting, no risk of a late bus).
    """
    access = walk_links(lat, lon, stops, cfg)
    walk_only, dist = direct_walk_s(lat, lon, cfg)
    by_walk = deadline - walk_only
    #latest time to leave by bus: try every stop I can walk to
    by_bus = -float("inf")
    for s in access:
        if latest[s] - access[s] > by_bus:
            by_bus = latest[s] - access[s]
    walk = by_walk >= by_bus - 60 * cfg["commute"]["prefer_walk_within_min"]
    if walk:
        leave = by_walk
    else:
        leave = by_bus
    result = {}
    result["leave_by_s"] = leave
    result["walk"] = walk
    result["bus_leave_by_s"] = by_bus
    result["walk_only_s"] = walk_only
    result["distance_m"] = dist
    result["access"] = access
    return result
