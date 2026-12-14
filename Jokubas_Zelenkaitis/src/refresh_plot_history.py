"""Download updated US macroeconomic time series from FRED and build a quarterly panel.

The public FRED graph CSV endpoint does not require an API key. Internet access is
required. The historic teaching/model dataset is kept separate and unchanged.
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
MONTHLY_PATH = DATA_DIR / "fred_extended_monthly.csv"
RECESSIONS_PATH = DATA_DIR / "fred_extended_recession_dates.csv"
METADATA_PATH = DATA_DIR / "fred_plot_history_metadata.json"
START_DATE = "1959-01-01"
FRED_CSV_URL = "https://fred.stlouisfed.org/graph/fredgraph.csv"

# Core series are required for the two long-run figures. The other indicators are
# downloaded as additional context; if a series is temporarily unavailable the
# project continues with the core panel and records the missing series in metadata.
SERIES_INFO = {
    "GDPC1": ("Real GDP", "quarterly"),
    "UNRATE": ("Unemployment rate", "monthly"),
    "CPIAUCSL": ("CPI index", "monthly"),
    "TB3MS": ("3-month Treasury bill rate", "monthly"),
    "USREC": ("NBER recession indicator", "monthly"),
    "FEDFUNDS": ("Effective federal funds rate", "monthly"),
    "GS2": ("2-year Treasury constant maturity rate", "monthly"),
    "GS10": ("10-year Treasury constant maturity rate", "monthly"),
    "T10Y2Y": ("10-year minus 2-year Treasury spread", "daily"),
    "INDPRO": ("Industrial production index", "monthly"),
    "PAYEMS": ("Total nonfarm payroll employment", "monthly"),
    "RSAFS": ("Retail sales", "monthly"),
    "M2SL": ("M2 money stock", "monthly"),
    "PCEC96": ("Real personal consumption expenditures", "monthly"),
    "DSPIC96": ("Real disposable personal income", "monthly"),
}
CORE_SERIES = {"GDPC1", "UNRATE", "CPIAUCSL", "TB3MS", "USREC"}


def parse_fred_csv(csv_text: str, series_id: str) -> pd.Series:
    frame = pd.read_csv(StringIO(csv_text))
    if frame.shape[1] < 2:
        raise ValueError(f"FRED returned an unexpected CSV for {series_id}.")
    date_col, value_col = frame.columns[:2]
    frame[date_col] = pd.to_datetime(frame[date_col], errors="coerce")
    frame[value_col] = pd.to_numeric(frame[value_col], errors="coerce")
    frame = frame.dropna(subset=[date_col, value_col]).sort_values(date_col)
    if frame.empty:
        raise ValueError(f"FRED returned no numeric observations for {series_id}.")
    out = pd.Series(frame[value_col].to_numpy(), index=frame[date_col], name=series_id)
    return out[~out.index.duplicated(keep="last")].sort_index()


def fetch_series(series_id: str, session=requests) -> pd.Series:
    try:
        response = session.get(
            FRED_CSV_URL,
            params={"id": series_id},
            timeout=30,
            headers={"User-Agent": "economic-crisis-course-project/1.0"},
        )
        response.raise_for_status()
    except requests.RequestException as exc:
        raise RuntimeError(f"Could not download FRED series {series_id}: {exc}") from exc
    return parse_fred_csv(response.text, series_id).loc[START_DATE:]


def _to_monthly(series: pd.Series) -> pd.Series:
    """Average daily/weekly/monthly observations by calendar month."""
    s = series.dropna().copy()
    s.index = pd.DatetimeIndex(s.index)
    return s.resample("MS").mean()


def _quarterly_mean(series: pd.Series) -> pd.Series:
    s = series.dropna().copy()
    values = s.groupby(s.index.to_period("Q")).mean()
    values.index = values.index.to_timestamp(how="end").normalize()
    return values


def build_quarterly_plot_data(series_map: dict[str, pd.Series]) -> pd.DataFrame:
    missing = CORE_SERIES.difference(series_map)
    if missing:
        raise ValueError(f"Missing required FRED series: {', '.join(sorted(missing))}")

    gdp = series_map["GDPC1"].dropna().copy()
    gdp.index = gdp.index.to_period("Q").to_timestamp(how="end").normalize()
    gdp = gdp[~gdp.index.duplicated(keep="last")].sort_index()
    frame = pd.DataFrame(index=gdp.index)
    frame.index.name = "date"
    frame["real_gdp"] = gdp

    aliases = {
        "UNRATE": "unemployment_rate",
        "CPIAUCSL": "cpi_index",
        "TB3MS": "three_month_tbill_rate",
        "FEDFUNDS": "effective_fed_funds_rate",
        "GS2": "treasury_2y_rate",
        "GS10": "treasury_10y_rate",
        "T10Y2Y": "spread_10y2y",
        "INDPRO": "industrial_production_index",
        "PAYEMS": "nonfarm_payrolls_thousands",
        "RSAFS": "retail_sales_millions",
        "M2SL": "m2_billions",
        "PCEC96": "real_pce_billions",
        "DSPIC96": "real_disposable_income_billions",
    }
    for series_id, column in aliases.items():
        if series_id in series_map and not series_map[series_id].dropna().empty:
            frame[column] = _quarterly_mean(series_map[series_id]).reindex(frame.index)
        else:
            frame[column] = np.nan

    # Recession indicator: any recession month in a given quarter.
    rec = _quarterly_mean(series_map["USREC"]).reindex(frame.index)
    frame["nber_recession"] = rec.fillna(0).gt(0).astype(int)

    frame["real_gdp_growth_qoq_annualized"] = 100 * ((frame["real_gdp"] / frame["real_gdp"].shift(1)) ** 4 - 1)
    frame["real_gdp_growth_yoy"] = 100 * np.log(frame["real_gdp"] / frame["real_gdp"].shift(4))
    frame["cpi_inflation_yoy"] = 100 * np.log(frame["cpi_index"] / frame["cpi_index"].shift(4))
    frame["industrial_production_growth_yoy"] = 100 * np.log(frame["industrial_production_index"] / frame["industrial_production_index"].shift(4))
    frame["payroll_growth_yoy"] = 100 * np.log(frame["nonfarm_payrolls_thousands"] / frame["nonfarm_payrolls_thousands"].shift(4))
    frame["retail_sales_growth_yoy"] = 100 * np.log(frame["retail_sales_millions"] / frame["retail_sales_millions"].shift(4))
    frame["m2_growth_yoy"] = 100 * np.log(frame["m2_billions"] / frame["m2_billions"].shift(4))
    frame["real_pce_growth_yoy"] = 100 * np.log(frame["real_pce_billions"] / frame["real_pce_billions"].shift(4))
    frame["real_disposable_income_growth_yoy"] = 100 * np.log(frame["real_disposable_income_billions"] / frame["real_disposable_income_billions"].shift(4))
    frame["quarter"] = frame.index.to_period("Q").astype(str).str.replace(r"(\d{4})Q", r"\1 Q", regex=True)
    required = ["real_gdp", "unemployment_rate", "cpi_index", "three_month_tbill_rate"]
    frame = frame.dropna(subset=required)
    return frame.reset_index()


def build_recession_intervals(usrec: pd.Series) -> pd.DataFrame:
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
        rows.append({
            "nber_peak_month": (group[0] - 1).to_timestamp(how="start"),
            "nber_trough_month": group[-1].to_timestamp(how="start"),
        })
    return pd.DataFrame(rows, columns=columns)


def _monthly_panel(series_map: dict[str, pd.Series]) -> pd.DataFrame:
    columns = {}
    for series_id, series in series_map.items():
        if series_id == "GDPC1" or series.dropna().empty:
            continue
        columns[series_id] = _to_monthly(series)
    panel = pd.concat(columns, axis=1).sort_index()
    panel.index.name = "date"
    return panel.reset_index()


def refresh_plot_history(session=requests) -> pd.DataFrame:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    downloaded: dict[str, pd.Series] = {}
    missing_optional: list[str] = []
    for series_id in SERIES_INFO:
        print(f"Downloading {series_id} from FRED...")
        try:
            downloaded[series_id] = fetch_series(series_id, session=session)
        except Exception as exc:
            if series_id in CORE_SERIES:
                raise
            missing_optional.append(series_id)
            print(f"WARNING: optional series {series_id} skipped: {exc}")

    if missing_optional or not all(len(s) for s in downloaded.values()):
        raise ValueError(f"Incomplete refresh. Existing files retained. Missing {missing_optional}")
    quarterly = build_quarterly_plot_data(downloaded)
    recessions = build_recession_intervals(downloaded["USREC"])
    monthly = _monthly_panel(downloaded)
    quarterly.to_csv(QUARTERLY_PATH, index=False, date_format="%Y-%m-%d")
    monthly.to_csv(MONTHLY_PATH, index=False, date_format="%Y-%m-%d")
    recessions.to_csv(RECESSIONS_PATH, index=False, date_format="%Y-%m-%d")
    dates = pd.to_datetime(quarterly["date"])
    metadata = {
        "source": "Federal Reserve Bank of St. Louis, FRED public CSV graph endpoint",
        "series": list(downloaded),
        "missing_optional_series": missing_optional,
        "downloaded_at_utc": datetime.now(timezone.utc).isoformat(),
        "first_quarter": str(dates.min().to_period("Q")),
        "latest_quarter": str(dates.max().to_period("Q")),
        "latest_quarter_end": dates.max().date().isoformat(),
        "observations_quarterly": int(len(quarterly)),
        "observations_monthly": int(len(monthly)),
        "notes": "FRED values are revised. Monthly/quarterly observations are not publication-lag-adjusted. The model training dataset is unchanged.",
    }
    METADATA_PATH.write_text(json.dumps(metadata, indent=2), encoding="utf-8")
    print(f"Saved {len(quarterly)} aligned quarters through {metadata['latest_quarter']}.")
    print(f"Saved {len(monthly)} monthly observations through {monthly['date'].max():%Y-%m}.")
    return quarterly


def main() -> None:
    refresh_plot_history()


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        raise
