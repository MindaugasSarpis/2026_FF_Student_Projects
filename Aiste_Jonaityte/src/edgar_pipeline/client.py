import os
import time

import httpx

MIN_SECONDS_BETWEEN_REQUESTS = 1 / 8  # at most 8 requests per second
RETRY_STATUS_CODES = {429, 500, 502, 503, 504}
MAX_RETRIES = 4

TICKERS_URL = "https://www.sec.gov/files/company_tickers.json"
FACTS_URL = "https://data.sec.gov/api/xbrl/companyfacts/CIK{cik}.json"

_last_request_time = 0.0


def get_user_agent():
    user_agent = os.environ.get("SEC_USER_AGENT")
    if not user_agent:
        raise RuntimeError(
            "Set the SEC_USER_AGENT environment variable to your name and email, "
            'for example: $env:SEC_USER_AGENT = "Jane Doe jane@example.com"'
        )
    return user_agent


def wait_for_rate_limit():
    global _last_request_time
    elapsed = time.monotonic() - _last_request_time
    if elapsed < MIN_SECONDS_BETWEEN_REQUESTS:
        time.sleep(MIN_SECONDS_BETWEEN_REQUESTS - elapsed)
    _last_request_time = time.monotonic()


def get_json(url):
    headers = {"User-Agent": get_user_agent()}
    for attempt in range(MAX_RETRIES + 1):
        wait_for_rate_limit()
        try:
            response = httpx.get(url, headers=headers, timeout=30)
        except httpx.TransportError:
            if attempt == MAX_RETRIES:
                raise
        else:
            if response.status_code not in RETRY_STATUS_CODES:
                response.raise_for_status()
                return response.json()
            if attempt == MAX_RETRIES:
                response.raise_for_status()
        time.sleep(2**attempt)


def get_cik(ticker):
    companies = get_json(TICKERS_URL)
    for company in companies.values():
        if company["ticker"] == ticker.upper():
            return str(company["cik_str"]).zfill(10)
    raise ValueError(f"Ticker not found: {ticker}")


def get_company_facts(cik):
    return get_json(FACTS_URL.format(cik=cik))