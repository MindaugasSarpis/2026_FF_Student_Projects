import time
from pathlib import Path
import numpy as np
import pandas as pd
import requests

# Script is in Scripts_and_Notebooks; data folder is one level up at ../data
BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR.parent / "data"
INPUT_CSV = BASE_DIR / "events_geocoded.csv"
OUTPUT_CSV = DATA_DIR / "events_with_weather.csv"

POWER_URL = "https://power.larc.nasa.gov/api/temporal/daily/point"
WX_COLS = ["wx_code", "tmin_c", "precip_mm", "snow_cm", "wind_kmh"]


def log(msg: str):
    print(msg, flush=True)


def total_fat(s):
    return sum(float(p) for p in str(s).split("+") if p.strip())


def clean_power_val(val):
    if val is None:
        return np.nan
    try:
        fval = float(val)
        # NASA POWER uses -999 (or <= -900) for missing values
        return np.nan if fval <= -900 else fval
    except (TypeError, ValueError):
        return np.nan


def classify_weather(row):
    if pd.isna(row["wx_code"]) and pd.isna(row["wind_kmh"]) and pd.isna(row["precip_mm"]):
        return "unknown"
    code = row["wx_code"] if pd.notna(row["wx_code"]) else -1
    wind = row["wind_kmh"] if pd.notna(row["wind_kmh"]) else 0
    precip = row["precip_mm"] if pd.notna(row["precip_mm"]) else 0
    snow = row["snow_cm"] if pd.notna(row["snow_cm"]) else 0

    if code >= 95 or precip >= 20:
        return "storm_rain"
    if snow >= 2 or (pd.notna(row["tmin_c"]) and row["tmin_c"] <= 0 and precip >= 2):
        return "snow_icing"
    if wind >= 35:
        return "high_wind"
    return "clear_mild"


def write_weather_csv(df: pd.DataFrame, weather_by_cell_date: dict, out_path: Path):
    mapped = {c: [] for c in WX_COLS}

    for _, r in df.iterrows():
        key = (float(r["lat_g"]), float(r["lon_g"]))
        d_str = r["date_str"]
        rec = weather_by_cell_date.get(key, {}).get(d_str) if pd.notna(d_str) else None

        for src_k, dst_c in [
            ("code", "wx_code"),
            ("tmin", "tmin_c"),
            ("precip", "precip_mm"),
            ("snow", "snow_cm"),
            ("wind", "wind_kmh"),
        ]:
            mapped[dst_c].append(rec[src_k] if rec else np.nan)

    out_df = df.copy()
    for c, vals in mapped.items():
        out_df[c] = vals

    out_df["weather_cat"] = out_df.apply(classify_weather, axis=1)

    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_df.drop(columns=["date_dt"], errors="ignore").to_csv(out_path, index=False)


def main():
    # 1. Load and clean geocoded incident data
    df = pd.read_csv(INPUT_CSV)
    df["year"] = pd.to_numeric(df["year"], errors="coerce")
    df = df.dropna(subset=["lat", "lon", "year"]).copy()
    df = df[df["lat"].between(-90, 90) & df["lon"].between(-180, 180)]

    df["fatalities"] = df["fat."].fillna("0").apply(total_fat)
    df["date_dt"] = pd.to_datetime(df["acc. date"], format="mixed", errors="coerce")
    df["date_str"] = df["date_dt"].dt.strftime("%Y-%m-%d")

    # 2. Group by 0.5-degree grid cell
    df["lat_g"] = (np.round(df["lat"] * 2) / 2).round(1)
    df["lon_g"] = (np.round(df["lon"] * 2) / 2).round(1)

    valid_dates = df.dropna(subset=["date_dt", "date_str"])
    grouped = (
        valid_dates.groupby(["lat_g", "lon_g"])
        .agg(
            min_date=("date_dt", "min"),
            max_date=("date_dt", "max"),
            needed_dates=("date_str", lambda s: set(s.unique())),
        )
        .reset_index()
    )

    total_cells = len(grouped)
    weather_by_cell_date = {}
    fetched_cells = 0

    log(f"Loaded {len(df)} valid events across {total_cells} grid cells (NASA POWER -> CSV only).")

    # 3. Fetch from NASA POWER Daily Point API
    for _, row in grouped.iterrows():
        lat_g = float(row["lat_g"])
        lon_g = float(row["lon_g"])
        key = (lat_g, lon_g)
        needed = row["needed_dates"]

        params = {
            "latitude": lat_g,
            "longitude": lon_g,
            "start": row["min_date"].strftime("%Y%m%d"),
            "end": row["max_date"].strftime("%Y%m%d"),
            "parameters": "T2M_MIN,PRECTOTCORR,WS10M",
            "community": "RE",
            "format": "JSON",
        }

        for attempt in range(4):
            try:
                r = requests.get(POWER_URL, params=params, timeout=25)
                if r.status_code == 429:
                    wait_s = 30 * (attempt + 1)
                    log(f"Rate limited (429) on {key}; sleeping {wait_s}s...")
                    time.sleep(wait_s)
                    continue
                r.raise_for_status()

                param_data = r.json().get("properties", {}).get("parameter", {})
                tmin_map = param_data.get("T2M_MIN", {})
                precip_map = param_data.get("PRECTOTCORR", {})
                ws10m_map = param_data.get("WS10M", {})

                filtered_days = {}
                for d_str in needed:
                    ymd = d_str.replace("-", "")
                    tmin_c = clean_power_val(tmin_map.get(ymd))
                    precip_mm = clean_power_val(precip_map.get(ymd))
                    ws10m_ms = clean_power_val(ws10m_map.get(ymd))
                    wind_kmh = ws10m_ms * 3.6 if pd.notna(ws10m_ms) else np.nan

                    # Approximate WMO-like weather code from precipitation/temp when POWER has no code
                    if pd.isna(precip_mm):
                        wx_code = np.nan
                    elif precip_mm >= 20:
                        wx_code = 65
                    elif precip_mm >= 2 and pd.notna(tmin_c) and tmin_c <= 0:
                        wx_code = 71
                    elif precip_mm > 0.2:
                        wx_code = 61
                    else:
                        wx_code = 0

                    # NASA POWER daily point doesn't provide a direct snow_cm field; approximate if freezing + precip
                    snow_cm = (precip_mm * 0.8) if (pd.notna(precip_mm) and pd.notna(tmin_c) and tmin_c <= 0 and precip_mm > 0) else 0.0

                    filtered_days[d_str] = {
                        "code": wx_code,
                        "tmin": tmin_c,
                        "precip": precip_mm,
                        "snow": snow_cm,
                        "wind": wind_kmh,
                    }

                weather_by_cell_date[key] = filtered_days
                fetched_cells += 1

                if fetched_cells % 50 == 0:
                    log(f"Downloaded {fetched_cells}/{total_cells} grid cells")
                if fetched_cells % 500 == 0:
                    write_weather_csv(df, weather_by_cell_date, OUTPUT_CSV)
                    log(f"CSV checkpoint written: {OUTPUT_CSV}")

                break
            except Exception as e:
                if attempt == 3:
                    log(f"Skipping {key}: {e}")
                else:
                    time.sleep(3 * (attempt + 1))

        time.sleep(0.5)

    # 4. Write final CSV to ../data/events_with_weather.csv
    write_weather_csv(df, weather_by_cell_date, OUTPUT_CSV)
    final_df = pd.read_csv(OUTPUT_CSV)
    log(f"\nSaved CSV file: {OUTPUT_CSV}")
    log("\nWeather category counts:")
    log(str(final_df["weather_cat"].value_counts(dropna=False)))


if __name__ == "__main__":
    main()