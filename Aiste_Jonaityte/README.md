\# SEC EDGAR Financial Data Pipeline

&#x20;

A data engineering pipeline that downloads company financial data from the

SEC EDGAR API, validates it, loads it into a DuckDB database and turns it into

clean tables: one correct value per company, metric and period.

&#x20;

\## How it works

&#x20;

```

SEC API -> raw JSON files -> flatten + validate -> DuckDB (raw\_facts)

&#x20;       -> SQL deduplication (clean\_facts) -> standard metrics (financial\_metrics)

```

&#x20;

| Step | File | What it does |

|---|---|---|

| Client | `client.py` | Requests data from the SEC with a User-Agent, a rate limit (max 8 requests/s) and retries with exponential backoff |

| Extract | `extract.py` | Saves each company's raw JSON in a folder per day (`data/raw/companyfacts/ingest\_date=YYYY-MM-DD/`) |

| Parse | `parse.py`, `models.py` | Flattens the nested JSON into rows and validates each row with Pydantic |

| Load | `load.py` | Loads valid rows into DuckDB; invalid rows go to `rejected\_facts` with the reason |

| Transform | `transform.py` | SQL that removes duplicates and maps XBRL names to standard metrics |

| Pipeline | `pipeline.py` | Runs all steps in order |

&#x20;

\## Data engineering problems solved

&#x20;

\- \*\*Duplicates:\*\* the SEC reports the same number many times, because each annual

&#x20; report repeats earlier years for comparison. A SQL window function keeps only the most

&#x20; recently filed version of each fact. For 3 companies, about 114,000 raw rows became

&#x20; about 55,000 clean rows.

\- \*\*Corrections:\*\* amended reports (10-K/A) replace earlier values automatically, and

&#x20; `was\_revised` marks values that changed.

\- \*\*Different names for the same thing:\*\* companies use different XBRL names for the

&#x20; same metric and switch names over time. Apple used three different names for revenue

&#x20; between 2007 and 2026. A mapping table turns them into one `revenue` metric.

\- \*\*Idempotency:\*\* rerunning the pipeline doesn't create duplicates. Each load

&#x20; deletes and re-inserts a company's data for that day inside a transaction.

\- \*\*Bad data:\*\* invalid rows are kept in a separate table with the error

&#x20; instead of crashing the pipeline.

\- \*\*Fair use of the SEC API:\*\* rate limiting and retries on temporary errors (429, 5xx).

&#x20;

\## Tables

&#x20;

| Table | Contents |

|---|---|

| `raw\_facts` | every validated value as loaded |

| `rejected\_facts` | rows that failed validation, with the reason |

| `clean\_facts` | one row per company, item, unit and period (newest filing wins) |

| `financial\_metrics` | standard metrics (revenue, net income, assets...) for annual, quarterly and point-in-time periods |

&#x20;

\## How to run

&#x20;

```powershell

py -m venv .venv

.venv\\Scripts\\activate

pip install -e ".\[dev]"

```

&#x20;

Set your name and email as `USER\_AGENT` in `src/edgar\_pipeline/client.py` (required by the SEC), then:

&#x20;

```powershell

python -m edgar\_pipeline.pipeline AAPL MSFT JPM NVDA

python query.py "SELECT \* FROM financial\_metrics WHERE metric = 'revenue' LIMIT 10"

pytest

```

&#x20;

\## Tools

&#x20;

Python, httpx, Pydantic, DuckDB, SQL, pytest, ruff

&#x20;

\## Possible improvements

&#x20;

\- Download the SEC company list only once per run instead of once per ticker

\- Read the User-Agent from an environment variable instead of the code

\- Track company name changes over time (slowly changing dimension)

\- Schedule the pipeline to run automatically (e.g. Dagster or Airflow)

\- Add GitHub Actions to run the tests on every push

&#x20;

