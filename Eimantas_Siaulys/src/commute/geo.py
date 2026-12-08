"""Distances and walking times."""
import numpy as np

EARTH_R = 6371000.0  #earth radius in metres


def haversine_m(lat1, lon1, lat2, lon2):
    #great-circle distance in metres between two points on the earth (works with numpy arrays too)
    lat1 = np.radians(lat1)
    lon1 = np.radians(lon1)
    lat2 = np.radians(lat2)
    lon2 = np.radians(lon2)
    a = np.sin((lat2 - lat1) / 2) ** 2 + np.cos(lat1) * np.cos(lat2) * np.sin((lon2 - lon1) / 2) ** 2
    return 2 * EARTH_R * np.arcsin(np.sqrt(a))


def walk_s(dist_m, walking):
    #walking time in seconds for a straight-line distance (streets are not straight -> detour factor)
    speed = walking["speed_kmh"] / 3.6  #km/h -> m/s
    return dist_m * walking["detour_factor"] / speed


def stops_within(lat, lon, stop_lat, stop_lon, radius_m):
    #numbers of the stops within radius_m of a point, and their distances in metres
    d = haversine_m(lat, lon, np.array(stop_lat), np.array(stop_lon))
    idx = np.where(d <= radius_m)[0]
    return idx, d[idx]


def footpaths(stop_lat, stop_lon, radius_m, walking):
    #for every stop, a list of (other stop, walking seconds) for the stops within radius_m
    #the city is small, so the earth can be treated as flat: x and y in metres
    lat0 = np.mean(stop_lat)
    x = np.radians(np.array(stop_lon, dtype=float)) * EARTH_R * np.cos(np.radians(lat0))
    y = np.radians(np.array(stop_lat, dtype=float)) * EARTH_R
    out = []
    for i in range(len(x)):
        out.append([])
    for i in range(len(x)):
        d = np.hypot(x - x[i], y - y[i])  #distance from stop i to every stop
        for j in np.where(d <= radius_m)[0]:
            if j > i:  #every pair only once
                w = walk_s(float(np.hypot(x[i] - x[j], y[i] - y[j])), walking)
                out[i].append((int(j), w))
                out[j].append((int(i), w))
    return out
