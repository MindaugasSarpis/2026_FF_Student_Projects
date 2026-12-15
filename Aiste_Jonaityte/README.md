# SEC EDGAR Financial Data Pipeline
 
## Question
 
Companies report their financial numbers to the US Securities and Exchange Commission (SEC)
in a machine-readable format (XBRL), but the raw data is messy: the same number is reported
many times, older numbers are corrected in later filings, and companies use different names
for the same item.
 
**How can this raw data be turned into one reliable value per company, metric and period?**
 
This is a data engineering project: the goal is a reproducible pipeline that produces clean,
trustworthy tables, not an analysis of the numbers.
 
## Data source
 
[SEC EDGAR](https://www.sec.gov/edgar), the SEC's free public database of company filings:
 
| Endpoint | What it returns |
|---|---|
| `https://www.sec.gov/files/company_tickers.json` | all listed companies with ticker and CIK (the SEC's company ID) |
| `https://data.sec.gov/api/xbrl/companyfacts/CIK##########.json` | every number a company has reported in XBRL, with period, value, filing type and filing date |
 
The SEC asks every user to identify themselves with a contact (name and email) in the
User-Agent header and to send at most 10 requests per second. Requests without a contact are
refused with HTTP 403.
 
## How it works
 
```
SEC API -> raw JSON files -> flatten + validate -> DuckDB (raw_facts)
        -> SQL deduplication (clean_facts) -> standard metrics (financial_metrics)
```
 
| Step | File | What it does |
|---|---|---|
| Client | `src/edgar_pipeline/client.py` | Requests data with your contact in the User-Agent, at most 8 requests/s, and retries temporary errors (429, 5xx) with exponential backoff |
| Extract | `src/edgar_pipeline/extract.py` | Saves each company's raw JSON in a folder per day (`data/raw/companyfacts/ingest_date=YYYY-MM-DD/`) |
| Parse | `src/edgar_pipeline/parse.py`, `models.py` | Flattens the nested JSON into rows and validates each row with Pydantic |
| Load | `src/edgar_pipeline/load.py` | Loads valid rows into DuckDB (`raw_facts`); invalid rows go to `rejected_facts` with the reason |
| Transform | `src/edgar_pipeline/transform.py` | SQL that removes duplicates (`clean_facts`) and maps XBRL names to standard metrics (`financial_metrics`) |
| Pipeline | `src/edgar_pipeline/pipeline.py` | Runs extract, load and transform in order |
| Export | `export_results.py` | Writes the results table to `results/` |
 
## How to run
 
Requires Python 3.11 or newer.
 
**1. Install** (Windows PowerShell, from this folder):
 
```powershell
py -m venv .venv
.venv\Scripts\activate
pip install -e ".[dev]"
```
 
On macOS or Linux, use `python3 -m venv .venv` and `source .venv/bin/activate`.
 
**2. Set your own contact for the SEC.** The pipeline reads it from the `SEC_USER_AGENT`
environment variable, so no personal data is stored in the code and every user sends
requests under their own name:
 
```powershell
$env:SEC_USER_AGENT = "Your Name your.email@example.com"
```
 
On macOS or Linux: `export SEC_USER_AGENT="Your Name your.email@example.com"`.
The variable lasts until the terminal is closed. Without it, the pipeline stops with a
message explaining how to set it.
 
**3. Run the pipeline and export the results:**
 
```powershell
python -m edgar_pipeline.pipeline
python export_results.py
```
 
The default companies are AAPL, MSFT and JPM. Other tickers can be given as arguments:
`python -m edgar_pipeline.pipeline AAPL NVDA`.
 
**4. Run the tests** (no internet or contact needed; they use made-up sample data):
 
```powershell
pytest
```
 
**Query the database** with any SQL:
 
```powershell
python query.py "SELECT * FROM financial_metrics WHERE metric = 'net_income' LIMIT 10"
```
 
## Results
 
`results/annual_revenue.csv` holds the annual revenue of Apple, Microsoft and JPMorgan from
`financial_metrics`, in billions of USD, with the XBRL name each value came from and whether
it was ever revised.
 
What the results show about the pipeline:
 
- **Duplicates removed.** Apple's net income for fiscal 2023 appears 3 times in the raw data
  (in the 2023, 2024 and 2025 annual reports) and once in `clean_facts`. For the three
  companies, about 114,000 raw rows became about 55,000 clean rows.
- **Different names unified.** Apple's revenue forms one series from 2007 to 2026 although
  Apple used three different XBRL names:
 
  | Fiscal years | XBRL name used by Apple |
  |---|---|
  | 2007-2015 | `SalesRevenueNet` |
  | 2016-2018 | `Revenues` |
  | 2019-2026 | `RevenueFromContractWithCustomerExcludingAssessedTax` |
 
- **Corrections handled.** Apple's revenue for 2007, 2008 and 2009 has `was_revised = true`:
  later filings reported different values than the original reports. The table uses the
  most recently filed values.
- **No invalid rows.** All rows from the SEC passed validation; the checks still run on every
  load, and the tests show that invalid rows are rejected.
 
## Design decisions
 
- **Raw files are kept unchanged**, so a bug in the cleaning steps can be fixed and the
  pipeline rerun without downloading again.
- **Validation before loading** (Pydantic): every row must have real dates, a numeric value,
  a correctly formatted accession number and a start date before its end date.
- **Idempotent loading:** each company's rows for a day are deleted and re-inserted inside one
  transaction, so running the pipeline twice never duplicates data.
- **Newest filing wins:** a SQL window function (`ROW_NUMBER() OVER (PARTITION BY ...)`) keeps
  the most recently filed version of each fact, so corrected values (10-K/A) replace older ones.
- **Periods from the data's own dates:** the SEC's `fy`/`fp` fields describe the filing, not
  the number, so the period type (annual, quarterly, instant) is derived from start and end dates.
- **DuckDB** stores the whole database in one file and needs no server, which keeps the
  project easy to run.
 
## Tools
 
Python, httpx, Pydantic, DuckDB, SQL, pytest, ruff
 
## Possible improvements
 
- Download the SEC company list only once per run instead of once per ticker
- Track company name changes over time (slowly changing dimension)
- Schedule the pipeline to run automatically (e.g. with Dagster or Airflow)
- Add GitHub Actions to run the tests on every push
 