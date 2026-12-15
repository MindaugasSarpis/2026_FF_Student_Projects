import csv
import os
import sys
import time
from concurrent.futures import ThreadPoolExecutor

import requests

API_HOST = "https://api.themoviedb.org/3"
ID_FILE = "data/tmdb_ids.csv"
OUTPUT_FILE = "data/tmdb_top_movies.csv"

FIELDS = [
    "tmdb_id", "imdb_id", "name", "release_date", "genres",
    "production_countries", "country_codes", "runtime_minutes",
    "vote_average", "vote_count", "popularity", "original_language",
    "budget", "revenue", "description",
]

TOKEN = os.environ.get("TMDB_API_KEY")
if not TOKEN:
    print("Set TMDB_API_KEY first, for example: export TMDB_API_KEY=your_token")
    sys.exit(1)

HEADERS = {"accept": "application/json", "Authorization": "Bearer " + TOKEN}


def read_ids():
    ids = []
    with open(ID_FILE, newline="", encoding="utf-8") as file:
        for row in csv.DictReader(file):
            ids.append(row["tmdb_id"])
    return ids


def get_details(movie_id):
    for attempt in range(3):
        response = requests.get(
            API_HOST + "/movie/" + movie_id,
            headers=HEADERS,
            params={"language": "en-US"},
        )
        if response.status_code == 429:
            time.sleep(2 ** attempt)
            continue
        if response.status_code != 200:
            return None
        data = response.json()
        countries = data.get("production_countries", [])
        return {
            "tmdb_id": data.get("id"),
            "imdb_id": data.get("imdb_id"),
            "name": data.get("title"),
            "release_date": data.get("release_date"),
            "genres": ", ".join(g["name"] for g in data.get("genres", [])),
            "production_countries": ", ".join(c["name"] for c in countries),
            "country_codes": ", ".join(c["iso_3166_1"] for c in countries),
            "runtime_minutes": data.get("runtime"),
            "vote_average": data.get("vote_average"),
            "vote_count": data.get("vote_count"),
            "popularity": data.get("popularity"),
            "original_language": data.get("original_language"),
            "budget": data.get("budget"),
            "revenue": data.get("revenue"),
            "description": (data.get("overview") or "").replace("\n", " ").replace("\r", " ").strip(),
        }
    return None


movie_ids = read_ids()
print("Downloading", len(movie_ids), "movies. This takes a few minutes.")

with ThreadPoolExecutor(max_workers=10) as pool:
    results = list(pool.map(get_details, movie_ids))

rows = []
for movie in results:
    if movie is not None:
        rows.append(movie)

with open(OUTPUT_FILE, "w", newline="", encoding="utf-8") as file:
    writer = csv.DictWriter(file, fieldnames=FIELDS, delimiter=";")
    writer.writeheader()
    writer.writerows(rows)

print("Saved", len(rows), "movies to", OUTPUT_FILE)