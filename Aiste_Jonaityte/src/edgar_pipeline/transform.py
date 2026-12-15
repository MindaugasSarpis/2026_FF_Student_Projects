import duckdb

DB_PATH = "data/warehouse.duckdb"

CLEAN_FACTS_SQL = """
CREATE OR REPLACE TABLE clean_facts AS
SELECT
    cik,
    taxonomy,
    concept,
    unit,
    period_start,
    period_end,
    CASE
        WHEN period_start IS NULL THEN 'instant'
        WHEN period_end - period_start BETWEEN 350 AND 380 THEN 'annual'
        WHEN period_end - period_start BETWEEN 80 AND 100 THEN 'quarterly'
        ELSE 'other'
    END AS period_type,
    value,
    form,
    filed_date,
    accession_number,
    times_reported,
    was_revised
FROM (
    SELECT
        *,
        ROW_NUMBER() OVER (fact ORDER BY filed_date DESC, accession_number DESC, ingest_date DESC)
            AS version_rank,
        COUNT(DISTINCT accession_number) OVER fact AS times_reported,
        COUNT(DISTINCT value) OVER fact > 1 AS was_revised
    FROM raw_facts
    WHERE form IN ('10-K', '10-K/A', '10-Q', '10-Q/A')
    WINDOW fact AS (PARTITION BY cik, taxonomy, concept, unit, period_start, period_end)
)
WHERE version_rank = 1
"""

METRICS_SQL = """
CREATE OR REPLACE TABLE financial_metrics AS
WITH concept_map (metric, concept, priority) AS (
    VALUES
        ('revenue', 'Revenues', 1),
        ('revenue', 'RevenueFromContractWithCustomerExcludingAssessedTax', 2),
        ('revenue', 'SalesRevenueNet', 3),
        ('revenue', 'RevenuesNetOfInterestExpense', 4),
        ('net_income', 'NetIncomeLoss', 1),
        ('operating_income', 'OperatingIncomeLoss', 1),
        ('total_assets', 'Assets', 1),
        ('total_liabilities', 'Liabilities', 1),
        ('stockholders_equity', 'StockholdersEquity', 1),
        ('cash', 'CashAndCashEquivalentsAtCarryingValue', 1),
        ('operating_cash_flow', 'NetCashProvidedByUsedInOperatingActivities', 1)
)
SELECT
    f.cik,
    m.metric,
    f.period_type,
    f.period_start,
    f.period_end,
    f.value,
    f.concept AS source_concept,
    f.form,
    f.filed_date,
    f.was_revised
FROM clean_facts AS f
JOIN concept_map AS m ON f.concept = m.concept
WHERE f.taxonomy = 'us-gaap'
  AND f.unit = 'USD'
  AND f.period_type IN ('annual', 'quarterly', 'instant')
QUALIFY ROW_NUMBER() OVER (
    PARTITION BY f.cik, m.metric, f.period_start, f.period_end
    ORDER BY m.priority
) = 1
"""


def transform():
    con = duckdb.connect(DB_PATH)
    con.execute(CLEAN_FACTS_SQL)
    con.execute(METRICS_SQL)
    for table in ["clean_facts", "financial_metrics"]:
        count = con.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
        print(f"{table}: {count} rows")
    con.close()
