from pathlib import Path

import duckdb

DB_PATH = "data/warehouse.duckdb"
OUTPUT = Path("results/annual_revenue.csv")

QUERY = """
WITH companies (cik, ticker) AS (
    VALUES (320193, 'AAPL'), (789019, 'MSFT'), (19617, 'JPM')
)
SELECT
    c.ticker,
    m.period_end AS fiscal_year_end,
    ROUND(m.value / 1e9, 1) AS revenue_billion_usd,
    m.source_concept,
    m.was_revised
FROM financial_metrics AS m
JOIN companies AS c ON m.cik = c.cik
WHERE m.metric = 'revenue' AND m.period_type = 'annual'
ORDER BY c.ticker, m.period_end
"""


def export():
    OUTPUT.parent.mkdir(exist_ok=True)
    con = duckdb.connect(DB_PATH, read_only=True)
    con.execute(f"COPY ({QUERY}) TO '{OUTPUT.as_posix()}' (HEADER, DELIMITER ',')")
    print(con.sql(QUERY))
    con.close()
    print(f"Saved {OUTPUT}")


if __name__ == "__main__":
    export()