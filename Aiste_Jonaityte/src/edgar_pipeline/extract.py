import json
from datetime import date
from pathlib import Path

from edgar_pipeline.client import get_cik, get_company_facts

RAW_DIR = Path("data/raw/companyfacts")


def extract(tickers):
    today = date.today().isoformat()
    folder = RAW_DIR / f"ingest_date={today}"
    folder.mkdir(parents=True, exist_ok=True)

    for ticker in tickers:
        cik = get_cik(ticker)
        facts = get_company_facts(cik)
        path = folder / f"{cik}.json"
        path.write_text(json.dumps(facts), encoding="utf-8")
        print(f"Saved {ticker} -> {path}")
