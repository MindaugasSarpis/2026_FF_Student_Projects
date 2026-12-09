import httpx

USER_AGENT = "Aiste Jonaityte your.email@example.com"


def get_json(url):
    response = httpx.get(url, headers={"User-Agent": USER_AGENT})
    response.raise_for_status()
    return response.json()
TICKERS_URL = "https://www.sec.gov/files/company_tickers.json"


def get_cik(ticker):
    companies = get_json(TICKERS_URL)
    for company in companies.values():
        if company["ticker"] == ticker.upper():
            return str(company["cik_str"]).zfill(10)
    raise ValueError(f"Ticker not found: {ticker}")