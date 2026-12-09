import time

import httpx

USER_AGENT = "Aiste Jonaityte aistejonaityte1@gmail.com"
MIN_SECONDS_BETWEEN_REQUESTS = 1 / 8   # at most 8 requests per second

_last_request_time = 0.0


def wait_for_rate_limit():
    global _last_request_time
    elapsed = time.monotonic() - _last_request_time
    if elapsed < MIN_SECONDS_BETWEEN_REQUESTS:
        time.sleep(MIN_SECONDS_BETWEEN_REQUESTS - elapsed)
    _last_request_time = time.monotonic()


def get_json(url):
    wait_for_rate_limit()
    response = httpx.get(url, headers={"User-Agent": USER_AGENT})
    response.raise_for_status()
    return response.json()

def get_cik(ticker):
    companies = get_json(TICKERS_URL)
    for company in companies.values():
        if company["ticker"] == ticker.upper():
            return str(company["cik_str"]).zfill(10)
    raise ValueError(f"Ticker not found: {ticker}")
FACTS_URL = "https://data.sec.gov/api/xbrl/companyfacts/CIK{cik}.json"


def get_company_facts(cik):
    return get_json(FACTS_URL.format(cik=cik))