"""Refresh the long-run chart data used by figures 01 and 02 from FRED.

This downloader uses FRED's public CSV graph endpoint and does not require an API key.
It does not change the historical model training dataset.
"""
from __future__ import annotations

from datetime import datetime, timezone
from io import StringIO
from pathlib import Path
import json
import sys

import numpy as np
import pandas as pd
import requests

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"
QUARTERLY_PATH = DATA_DIR / "fred_extended_quarterly.csv"
RECESSIONS_PATH = DATA_DIR / "fred_extended_recession_dates.csv"
METADATA_PATH = DATA_DIR / "fred_plot_history_metadata.json"
START_DATE = "1959-01-01"
SERIES_IDS = ("GDPC1", "UNRATE", "CPIAUCSL", "TB3MS", "USREC")
FRED_CSV_URL = "https://fred.stlouisfed.org/graph/fredgraph.csv"


def parse_fred_csv(csv_text: str, series_id: str) -> pd.Series:
    """Parse one FRED CSV response into a clean, date-indexed numeric Series."""
    frame = pd.read_csv(StringIO(csv_text))
    if frame.shape[1] < 2:
        raise ValueError(f"FRED returned an unexpected CSV for {series_id}.")
    date_col, value_col = frame.columns[:2]
    frame = frame[[date_col, value_col]].copy()
    frame[date_col] = pd.to_datetime(frame[date_col], errors="coerce")
    frame[value_col] = pd.to_numeric(frame[value_col], errors="coerce")
    frame = frame.dropna(subset=[date_col, value_col]).sort_values(date_col)
    if frame.empty:
        raise ValueError(f"FRED returned no numeric observations for {series_id}.")
    series = pd.Series(frame[value_col].to_numpy(), index=frame[date_col], name=series_id)
    series = series[~series.index.duplicated(keep="last")]
    return series


def quarter_end_index(index: pd.DatetimeIndex) -> pd.DatetimeIndex:
    return index.to_period("Q").to_timestamp(how="end").normalize()


def quarterly_average(series: pd.Series) -> pd.Series:
    """Convert monthly (or higher frequency) observations to quarterly means."""
    clean = series.dropna().copy()
    values = clean.groupby(clean.index.to_period("Q")).mean()
    values.index = values.index.to_timestamp(how="end").normalize()
    return values


def build_quarterly_plot_data(series_map: dict[str, pd.Series]) -> pd.DataFrame:
    """Build aligned quarterly indicators and growth rates from raw FRED series."""
    missing = set(SERIES_IDS).difference(series_map)
    if missing:
        raise ValueError(f"Missing FRED series: {', '.join(sorted(missing))}")

    gdp = series_map["GDPC1"].dropna().copy()
    gdp.index = quarter_end_index(pd.DatetimeIndex(gdp.index))
    gdp = gdp[~gdp.index.duplicated(keep="last")].sort_index()
    gdp = gdp.loc[gdp.index >= pd.Timestamp(START_DATE) + pd.offsets.QuarterEnd(0)]

    frame = pd.DataFrame(index=gdp.index)
    frame.index.name = "date"
    frame["real_gdp"] = gdp
    frame["unemployment_rate"] = quarterly_average(series_map["UNRATE"]).reindex(frame.index)
    frame["cpi_index"] = quarterly_average(series_map["CPIAUCSL"]).reindex(frame.index)
    frame["three_month_tbill_rate"] = quarterly_average(series_map["TB3MS"]).reindex(frame.index)
    frame["nber_recession"] = (
        quarterly_average(series_map["USREC"]).reindex(frame.index).fillna(0).gt(0).astype(int)
    )

    # Keep only quarters for which all four plotted economic series are available.
    required = ["real_gdp", "unemployment_rate", "cpi_index", "three_month_tbill_rate"]
    frame = frame.dropna(subset=required)
    if len(frame) < 20:
        raise ValueError("Too few complete quarterly observations were returned by FRED.")

    frame["real_gdp_growth_qoq_annualized"] = 400 * np.log(frame["real_gdp"] / frame["real_gdp"].shift(1))
    frame["cpi_inflation_yoy"] = 100 * np.log(frame["cpi_index"] / frame["cpi_index"].shift(4))
    frame["quarter"] = frame.index.to_period("Q").astype(str)
    frame = frame.reset_index()
    return frame


def build_recession_intervals(usrec: pd.Series) -> pd.DataFrame:
    """Return NBER/FRED contraction intervals from the monthly USREC flag."""
    monthly = usrec.dropna().copy()
    monthly.index = monthly.index.to_period("M")
    monthly = monthly.groupby(level=0).max().sort_index()
    recession_months = monthly[monthly >= 0.5].index
    columns = ["nber_peak_month", "nber_trough_month"]
    if len(recession_months) == 0:
        return pd.DataFrame(columns=columns)

    periods = list(recession_months)
    groups: list[list[pd.Period]] = []
    current = [periods[0]]
    for period in periods[1:]:
        if period.ordinal == current[-1].ordinal + 1:
            current.append(period)
        else:
            groups.append(current)
            current = [period]
    groups.append(current)

    rows = []
    for group in groups:
        start_month = group[0]
        end_month = group[-1]
        # NBER peak month is the final month of expansion; contraction starts next month.
        peak_month = (start_month - 1).to_timestamp(how="start")
        trough_month = end_month.to_timestamp(how="start")
        rows.append({"nber_peak_month": peak_month, "nber_trough_month": trough_month})
    return pd.DataFrame(rows, columns=columns)


def fetch_series(series_id: str, session=requests) -> pd.Series:
    params = {"id": series_id, "cosd": START_DATE}
    try:
        response = session.get(
            FRED_CSV_URL,
            params=params,
            timeout=60,
            headers={"User-Agent": "economic-crisis-student-project/1.0"},
        )
        response.raise_for_status()
    except requests.RequestException as exc:
        raise RuntimeError(
            f"Could not download {series_id} from FRED. Check your internet connection and try again."
        ) from exc
    return parse_fred_csv(response.text, series_id)


def refresh_plot_history(session=requests) -> pd.DataFrame:
    """Download series, write quarterly plot data/recession intervals/metadata."""
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    downloaded = {}
    for series_id in SERIES_IDS:
        print(f"Downloading {series_id} from FRED...")
        downloaded[series_id] = fetch_series(series_id, session=session)

    quarterly = build_quarterly_plot_data(downloaded)
    recession_dates = build_recession_intervals(downloaded["USREC"])
    quarterly.to_csv(QUARTERLY_PATH, index=False, date_format="%Y-%m-%d")
    recession_dates.to_csv(RECESSIONS_PATH, index=False, date_format="%Y-%m-%d")

    last_date = pd.to_datetime(quarterly["date"]).max()
    metadata = {
        "source": "Federal Reserve Bank of St. Louis FRED public CSV graph endpoint",
        "series": list(SERIES_IDS),
        "downloaded_at_utc": datetime.now(timezone.utc).isoformat(),
        "first_quarter": str(pd.to_datetime(quarterly["date"]).min().to_period("Q")),
        "latest_quarter": str(last_date.to_period("Q")),
        "latest_quarter_end": last_date.date().isoformat(),
        "observations": int(len(quarterly)),
        "notes": "Chart-only extended dataset. It does not retrain the historical logistic-regression model.",
    }
    METADATA_PATH.write_text(json.dumps(metadata, indent=2), encoding="utf-8")
    print(f"Saved {len(quarterly)} aligned quarters through {metadata['latest_quarter']}.")
    print(f"Updated {QUARTERLY_PATH}")
    return quarterly


def main() -> None:
    refresh_plot_history()


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        raise
