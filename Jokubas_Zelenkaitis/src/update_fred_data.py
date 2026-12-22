"""Download an expanded monthly US macro dataset from public FRED CSV endpoints.

No API key is required. Internet access is required when this script is run.
The bundled quarterly teaching dataset remains unchanged; this is a separate,
more recent monthly monitoring dataset used by the local dashboard.
"""
from __future__ import annotations

from datetime import datetime, timezone
from io import StringIO
from pathlib import Path
import json
import sys
import requests
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"
OUTPUT = DATA_DIR / "fred_extended_monthly.csv"
METADATA = DATA_DIR / "fred_refresh_metadata.json"
START_DATE = "1959-01-01"
SERIES = {
    "USREC": "NBER-based US recession indicator",
    "UNRATE": "Unemployment rate",
    "CPIAUCSL": "Consumer Price Index, all urban consumers",
    "INDPRO": "Industrial production index",
    "FEDFUNDS": "Effective federal funds rate",
    "TB3MS": "3-month Treasury bill rate",
    "T10Y2Y": "10-year minus 2-year Treasury yield spread",
    "PAYEMS": "Total nonfarm payroll employment",
    "M2SL": "M2 money stock",
    "RSAFS": "Advance retail sales: retail and food services",
}


def fetch_fred_series(series_id: str) -> pd.Series:
    url = "https://fred.stlouisfed.org/graph/fredgraph.csv"
    try:
        response = requests.get(
            url,
            params={"id": series_id, "cosd": START_DATE},
            timeout=45,
            headers={"User-Agent": "Economic-Crisis-Prediction-Student-Project/1.0"},
        )
        response.raise_for_status()
    except requests.RequestException as exc:
        raise RuntimeError(f"FRED download failed for {series_id}: {exc}") from exc

    frame = pd.read_csv(StringIO(response.text))
    if frame.shape[1] < 2:
        raise RuntimeError(f"Unexpected FRED CSV response for {series_id}.")
    frame = frame.iloc[:, :2].copy()
    frame.columns = ["date", series_id]
    frame["date"] = pd.to_datetime(frame["date"], errors="coerce")
    frame[series_id] = pd.to_numeric(frame[series_id], errors="coerce")
    frame = frame.dropna(subset=["date"]).set_index("date").sort_index()

    # Daily yield-curve observations are averaged to monthly frequency. Other
    # series are sampled at the last available observation within each month.
    if series_id == "T10Y2Y":
        monthly = frame[series_id].resample("MS").mean()
    else:
        monthly = frame[series_id].resample("MS").last()
    monthly.name = series_id
    if monthly.notna().sum() == 0:
        raise RuntimeError(f"FRED returned no numeric observations for {series_id}.")
    return monthly


def download_dataset() -> pd.DataFrame:
    columns = []
    for series_id, description in SERIES.items():
        print(f"Downloading {series_id}: {description}")
        columns.append(fetch_fred_series(series_id))
    result = pd.concat(columns, axis=1).sort_index()
    result.index.name = "date"
    # Retain missing values: the yield curve begins later than some other series.
    if result["USREC"].notna().sum() == 0:
        raise RuntimeError("The recession series is empty; refusing to save the dataset.")
    return result


def main() -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    data = download_dataset()
    data.to_csv(OUTPUT, date_format="%Y-%m-%d")
    metadata = {
        "retrieved_at_utc": datetime.now(timezone.utc).isoformat(),
        "source": "Federal Reserve Bank of St. Louis, FRED public CSV graph endpoint",
        "start_date": data.index.min().date().isoformat(),
        "last_date": data.index.max().date().isoformat(),
        "rows": int(len(data)),
        "series": SERIES,
        "frequency": "Monthly; daily T10Y2Y observations averaged within month",
        "note": "FRED historical observations may be revised. This dataset is separate from the bundled quarterly model dataset.",
    }
    METADATA.write_text(json.dumps(metadata, indent=2), encoding="utf-8")
    print(f"\nSaved {len(data):,} monthly observations to {OUTPUT}")
    print(f"Coverage: {data.index.min():%Y-%m} to {data.index.max():%Y-%m}")
    print(f"Retrieved: {metadata['retrieved_at_utc']}")


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        raise
