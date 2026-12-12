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


def transform():
    con = duckdb.connect(DB_PATH)
    con.execute(CLEAN_FACTS_SQL)
    count = con.execute("SELECT COUNT(*) FROM clean_facts").fetchone()[0]
    print(f"clean_facts: {count} rows")
    con.close()