# Global Aviation Incidents & Weather Analysis (1990–2020)

## 1. Summary

This project analyzes historical aviation accidents and incidents from **1990 to 2020** alongside daily weather conditions at each event's time and location. It is designed so anyone cloning the repository can understand what the data shows, which files are included vs. omitted, and how to reproduce the pipeline.

Specifically, the project explores:
- **Trends Over Time:** How incident counts and fatalities changed from 1990 through 2020.
- **Weather vs. Exposure:** Whether adverse weather categories (`storm_rain`, `snow_icing`, `high_wind`) account for a disproportionately large share of incidents and fatalities compared to how often those weather conditions occur (`clear_mild` vs. severe weather days).
- **Geographic & Interactive Exploration:** Where incidents and fatalities cluster globally, and how weather exposure rates vary across locations.

---

## 2. Data

The project brings together Aviation Safety Network (ASN) incident records, airport coordinates, geocoded event locations, daily weather data, and exposure durations across grid cells.

> **Toy data (22 December 2026).** The incident records in this folder are toy data: `Scripts_and_Notebooks/events_geocoded.csv`, `data/events_with_weather.csv`, `data/risk_app_output/crashes_geo.json` and the records inside the four globes in `figures/` and inside `data/risk_app_output/flight_risk_explorer.html`. The Aviation Safety Network's records are © Flight Safety Foundation and are not republished here. The toy files keep the columns, the row counts and the number of events in each weather category; operators, aircraft types, registrations, dates, places and weather values are made up (`make_toy_data.py`). The figures and numbers in this README and in `report.md` come from the real ASN records: run `fetch_asn.py` and the steps below to rebuild the files from them.

### Included vs. Missing / Excluded Files
- **Aviation Safety Network Incidents (`data/ASN_data_1990-2020.csv` & `data/asn_html_1990_2020/`):** Covers 1990–2020 (`9,137` rows in `ASN_data_1990-2020.csv`), including accident date, aircraft type, registration, operator, fatalities (`fat.` / `fat_num`), location, and year.
- **Airport Reference Data (`data/airports.csv`):** Global airport reference table (`86,402` rows) with airport identifiers, names, types, and coordinates (`latitude_deg`, `longitude_deg`).
- **Geocoded Events & Weather (`data/events_with_weather.csv`, `Scripts_and_Notebooks/events_geocoded.csv`, `Scripts_and_Notebooks/geocode_cache.csv`):** Event records (`8,249` rows in `data/events_with_weather.csv`) with coordinates (`lat`, `lon`), grid coordinates (`lat_g`, `lon_g`), weather metrics (`wx_code`, `tmin_c`, `precip_mm`, `snow_cm`, `wind_kmh`), fatalities, and weather categories (`weather_cat`).
- **Location Weather Durations (`data/location_weather_durations.csv`):** Counts of days in each weather category (`days_clear_mild`, `days_storm_rain`, `days_snow_icing`, `days_high_wind`, `days_valid`) across `3,330` grid locations (`37,705,590` total valid location-days).
- **Missing / Excluded Large File — `data/USA_flights_1990-2009.csv`:** This file is **~259.95 MB**, which exceeds GitHub's 100 MB per-file push limit (`GH001`) and is therefore excluded from Git rather than stored in the repository.
  - **How long it takes to generate:** Exact runtime is not recorded in the visible repository files and depends on your network connection, external data source response times, and local CPU/disk speed—expect anywhere from **a few minutes to a few hours** (or longer if rate limits or large multi-year downloads apply).
- **Visualizations & App Outputs (`figures/` and `data/risk_app_output/`):** Static PNG charts, interactive HTML globes/explorers (`globe_deaths_incidents.html`, `globe_deaths_incidents_weather.html`, `globe_v4.html`, `globe_for_video.html`, `data/risk_app_output/flight_risk_explorer.html`), and JSON files (`data/risk_app_output/crashes_geo.json`, `data/risk_app_output/risk_stats.json`).

### How to Get / Regenerate the Data
1. **ASN records (`1990–2020`):** Run `fetch_asn.py` to fetch/parse ASN pages into `data/asn_html_1990_2020/` and `data/ASN_data_1990-2020.csv`.
2. **US flights (`1990–2009`, ~260 MB—not in Git):** Run `Scripts_and_Notebooks/fetch_USA_flights_1990-2009.py` to generate `data/USA_flights_1990-2009.csv` locally.
3. **Geocoding & weather enrichment:** Run `Scripts_and_Notebooks/getting_weather_data.py` to geocode events (using `data/airports.csv` and `Scripts_and_Notebooks/geocode_cache.csv`), attach daily weather, classify `weather_cat`, and write `data/events_with_weather.csv` and `data/location_weather_durations.csv`.

---

## 3. How to Run

### 1. Install Dependencies
From the project root (`Vejas_Urbonas`), install the required Python packages:

```bash
pip install -r requirements.txt
```

### 2. Run in Order
Run the pipeline scripts and analysis notebook in sequence so each step's outputs are ready for the next:

1. **`fetch_asn.py`** — Downloads/parses ASN records into `data/asn_html_1990_2020/` and `data/ASN_data_1990-2020.csv`.
2. **`Scripts_and_Notebooks/fetch_USA_flights_1990-2009.py`** *(required if you need the ~260 MB `data/USA_flights_1990-2009.csv` file omitted from Git)* — Generates `data/USA_flights_1990-2009.csv`. *(Exact runtime is not benchmarked in the repo and varies by network speed, remote server throttling, and machine specs—plan for a potentially multi-minute run.)*
3. **`Scripts_and_Notebooks/getting_weather_data.py`** — Geocodes locations, queries weather data, assigns `weather_cat`, and produces `data/events_with_weather.csv` and `data/location_weather_durations.csv`.
4. **`Scripts_and_Notebooks/THE_python_notebook.ipynb`** — Runs the analysis, computes exposure-normalized rates, and saves figures to `figures/` and interactive/JSON outputs to `data/risk_app_output/`.

*(Note: Check working directories when running scripts from `Scripts_and_Notebooks/` vs. the repository root, and ensure you have internet access and any required API access if re-fetching external data rather than using cached CSVs.)*

---

## 4. Results

In `data/events_with_weather.csv` (`8,249` weather-matched events), `7,183` events occurred under `clear_mild` conditions, compared to `440` under `storm_rain`, `372` under `snow_icing`, `149` under `high_wind`, and `105` under `unknown`. Across `3,330` grid cells in `data/location_weather_durations.csv` (`37,705,590` valid location-days), `clear_mild` accounts for `35,017,915` days, versus `1,260,927` (`days_snow_icing`), `937,834` (`days_storm_rain`), and `488,914` (`days_high_wind`). Normalizing incidents by weather-day exposure lets you compare how frequently incidents happen per unit of time in clear vs. severe weather.

### Key Figures & Outputs
- **Annual Trends:**
  - [Incidents per Year](figures/incidents_per_year.png)
  - [Fatalities per Year](figures/fatalities_per_year.png)
- **Weather vs. Exposure:**
  - [Weather Time vs. Incident Share](figures/weather_time_vs_incident_share.png)
  - [Weather Rate per 1,000 Days](figures/weather_rate_per_1000_days.png)
- **Interactive Maps & Report:**
(figures/globe_deaths_incidents_weather.html)
  - [Globe v4](figures/globe_v4.html)
  - [Flight Risk Explorer](data/risk_app_output/flight_risk_explorer.html) | [Report](report.md)
---

**Note (22 December 2026, on merging):** three things from the pull request are not in this repository: `Video.mp4` (37 MB), and the Aviation Safety Network pages and table (`data/asn_html_1990_2020/`, `data/ASN_data_1990-2020.csv`), which are © Flight Safety Foundation. `fetch_asn.py` downloads the last two again.
