import duckdb

from edgar_pipeline.load import create_tables
from edgar_pipeline.parse import flatten_facts, validate_rows
from edgar_pipeline.transform import CLEAN_FACTS_SQL

SAMPLE_FACTS = {
    "cik": 123,
    "facts": {
        "us-gaap": {
            "NetIncomeLoss": {
                "units": {
                    "USD": [
                        {
                            "start": "2023-01-01",
                            "end": "2023-12-31",
                            "val": 100,
                            "accn": "0000000123-24-000001",
                            "form": "10-K",
                            "filed": "2024-02-01",
                        },
                        {
                            "start": "2022-01-01",
                            "end": "2022-12-31",
                            "val": 90,
                            "accn": "0000000123-24-000001",
                            "form": "10-K",
                            "filed": "2024-02-01",
                        },
                    ]
                }
            }
        }
    },
}


def test_flatten_makes_one_row_per_value():
    rows = flatten_facts(SAMPLE_FACTS)
    assert len(rows) == 2
    assert rows[0]["concept"] == "NetIncomeLoss"
    assert rows[0]["value"] == 100


def test_validation_rejects_bad_rows():
    rows = flatten_facts(SAMPLE_FACTS)
    rows[1]["period_end"] = "not-a-date"
    valid, rejected = validate_rows(rows)
    assert len(valid) == 1
    assert len(rejected) == 1
    assert "period_end" in rejected[0]["error"]


def test_newest_filing_wins():
    con = duckdb.connect(":memory:")
    create_tables(con)
    con.execute("""
        INSERT INTO raw_facts VALUES
        (123, 'us-gaap', 'NetIncomeLoss', 'USD', '2023-01-01', '2023-12-31', 100,
         '0000000123-24-000001', '10-K', '2024-02-01', '2026-01-01'),
        (123, 'us-gaap', 'NetIncomeLoss', 'USD', '2023-01-01', '2023-12-31', 95,
         '0000000123-24-000009', '10-K/A', '2024-05-01', '2026-01-01'),
        (123, 'us-gaap', 'NetIncomeLoss', 'USD', '2023-01-01', '2023-12-31', 999,
         '0000000123-24-000010', '8-K', '2024-06-01', '2026-01-01')
    """)
    con.execute(CLEAN_FACTS_SQL)
    rows = con.execute(
        "SELECT value, form, times_reported, was_revised FROM clean_facts"
    ).fetchall()
    assert rows == [(95.0, "10-K/A", 2, True)]
