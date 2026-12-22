"""Download public FRED series and align them to calendar months."""
from pathlib import Path
import argparse
import sys
import requests
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"
OUT = DATA_DIR / "fred_monthly.csv"
START = "1959-01-01"
SERIES = ["USREC", "UNRATE", "CPIAUCSL", "INDPRO", "FEDFUNDS", "GS10", "T10Y2Y"]

def fetch_series(series_id: str) -> pd.Series:
    url = f"https://fred.stlouisfed.org/graph/fredgraph.csv?id={series_id}&cosd={START}"
    try:
        response = requests.get(url, timeout=60, headers={"User-Agent": "student-research-project/1.0"})
        response.raise_for_status()
    except requests.RequestException as exc:
        raise RuntimeError(f"Could not download {series_id} from FRED: {exc}") from exc

    from io import StringIO
    frame = pd.read_csv(StringIO(response.text))
    if frame.shape[1] < 2:
        raise RuntimeError(f"Unexpected CSV format for {series_id}.")
    frame = frame.iloc[:, :2].copy()
    frame.columns = ["date", series_id]
    frame["date"] = pd.to_datetime(frame["date"], errors="coerce")
    frame[series_id] = pd.to_numeric(frame[series_id], errors="coerce")
    frame = frame.dropna(subset=["date"]).set_index("date").sort_index()

    if series_id == "T10Y2Y":
        # Daily spread -> monthly arithmetic mean; weekends/holidays have no observations.
        result = frame[series_id].resample("MS").mean()
    else:
        # FRED monthly observations are timestamped on the first day of the month.
        result = frame[series_id].resample("MS").last()
    result.name = series_id
    return result

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--refresh", action="store_true", help="Download even if cached data exist.")
    args = parser.parse_args()
    DATA_DIR.mkdir(parents=True, exist_ok=True)

    if OUT.exists() and not args.refresh:
        print(f"Using cached data: {OUT}")
        return

    series = []
    for sid in SERIES:
        print(f"Downloading {sid}...")
        series.append(fetch_series(sid))

    data = pd.concat(series, axis=1).sort_index()
    data.index.name = "date"
    data.to_csv(OUT, date_format="%Y-%m-%d")
    print(f"Saved {len(data):,} monthly rows to {OUT}")
    print(f"Coverage: {data.index.min():%Y-%m} to {data.index.max():%Y-%m}")
    if data["USREC"].notna().sum() == 0:
        raise RuntimeError("USREC contains no usable observations.")

if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        raise
