"""Paths and settings shared by all scripts."""

import json
import re
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parent.parent
CONFIG = json.loads((PROJECT_DIR / "config.json").read_text(encoding="utf-8"))

# The analysis reads only the published data, downloaded by scripts/download_data.py
# from the data repository (pinned to one commit in config.json), so anyone gets the
# same input. scripts/collect.py, run on a laptop, saves to data/raw/gps/ and
# data/raw/gtfs/ instead: a local backup that the analysis does not read.
RAW_GPS = PROJECT_DIR / "data" / "raw" / "published" / "gps"
RAW_GTFS = PROJECT_DIR / "data" / "raw" / "published" / "gtfs"
MISSING_DATA = "Run `python scripts/download_data.py` first to download the raw data."
PROCESSED = PROJECT_DIR / "data" / "processed"
RESULTS = PROJECT_DIR / "results"

TIMEZONE = "Europe/Vilnius"

# English names for the columns of the live feed (gps_full.txt).
GPS_COLUMNS = {
    "Transportas": "vehicle_type",
    "Marsrutas": "route",
    "ReisoID": "trip_id",
    "MasinosNumeris": "vehicle_id",
    "Ilguma": "lon",
    "Platuma": "lat",
    "Greitis": "speed_kmh",
    "Azimutas": "heading_deg",
    "ReisoPradziaMinutemis": "trip_start_min",
    "NuokrypisSekundemis": "delay_s",
    "MatavimoLaikas": "measured_s",
    "MasinosTipas": "model",
    "KryptiesTipas": "direction_type",
    "KryptiesPavadinimas": "direction_name",
    "ReisoIdGTFS": "gtfs_trip_id",
    "IntervalasPries": "gap_ahead_s",
    "IntervalasPaskui": "gap_behind_s",
}

VEHICLE_TYPES = {"Autobusai": "bus", "Troleibusai": "trolleybus"}


def route_label(vehicle_type, route):
    """Short route name as on the vehicles: buses '53', '2G', trolleybuses 'T2'.

    Works on single values and on pandas columns.
    """
    if isinstance(route, str):
        return ("T" + route) if vehicle_type == "trolleybus" else route
    return route.where(vehicle_type != "trolleybus", "T" + route)


HAIR_SPACE = "\u200a"  # a blank so thin it is almost invisible


def sortable(label):
    """'2G' -> two hair spaces + '2G', so that sorting the table by route puts 2G before 11.

    Streamlit sorts text letter by letter ('114' before '12'). Padding the number to
    three characters with a blank that sorts before every digit makes letter-by-letter
    order the same as number order. Trolleybuses (T...) and night buses (N...) keep
    their letter first, so they stay together after the day buses.
    """
    match = re.match(r"([A-Z]*)(\d+)(.*)", label)
    if not match:
        return label
    prefix, number, rest = match.groups()
    return prefix + number.rjust(3, HAIR_SPACE) + rest


def latest_gtfs():
    """Path of the newest saved GTFS timetable."""
    files = sorted(RAW_GTFS.glob("gtfs_*.zip"))
    if not files:
        raise FileNotFoundError(f"No GTFS file in {RAW_GTFS}. {MISSING_DATA}")
    return files[-1]
