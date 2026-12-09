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
FACTS_URL = "https://data.sec.gov/api/xbrl/companyfacts/CIK{cik}.json"


def get_company_facts(cik):
    return get_json(FACTS_URL.format(cik=cik))