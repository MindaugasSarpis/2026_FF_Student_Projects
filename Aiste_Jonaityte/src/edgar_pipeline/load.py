import json
from datetime import date
from pathlib import Path

import duckdb

from edgar_pipeline.parse import flatten_facts, validate_rows

DB_PATH = "data/warehouse.duckdb"
RAW_DIR = Path("data/raw/companyfacts")
CLEAN_DIR = Path("data/clean/companyfacts")


def create_tables(con):
    con.execute("""
        CREATE TABLE IF NOT EXISTS raw_facts (
            cik BIGINT,
            taxonomy VARCHAR,
            concept VARCHAR,
            unit VARCHAR,
            period_start DATE,
            period_end DATE,
            value DOUBLE,
            accession_number VARCHAR,
            form VARCHAR,
            filed_date DATE,
            ingest_date DATE
        )
    """)
    con.execute("""
        CREATE TABLE IF NOT EXISTS rejected_facts (
            cik BIGINT,
            ingest_date DATE,
            row_data VARCHAR,
            error VARCHAR
        )
    """)


def write_clean_file(rows, path):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.writelines(json.dumps(row, default=str) + "\n" for row in rows)


def load_file(con, raw_path):
    ingest_date = date.fromisoformat(raw_path.parent.name.split("=")[1])
    cik = int(raw_path.stem)

    facts = json.loads(raw_path.read_text(encoding="utf-8"))
    valid, rejected = validate_rows(flatten_facts(facts))
    for row in valid:
        row["ingest_date"] = ingest_date

    clean_path = CLEAN_DIR / raw_path.parent.name / f"{raw_path.stem}.jsonl"
    write_clean_file(valid, clean_path)

    con.execute("BEGIN TRANSACTION")
    try:
        con.execute(
            "DELETE FROM raw_facts WHERE cik = ? AND ingest_date = ?",
            [cik, ingest_date],
        )
        con.execute(
            "DELETE FROM rejected_facts WHERE cik = ? AND ingest_date = ?",
            [cik, ingest_date],
        )
        con.execute(
            "INSERT INTO raw_facts SELECT * FROM read_json(?, format = 'newline_delimited', columns = {"
            "cik: 'BIGINT', taxonomy: 'VARCHAR', concept: 'VARCHAR', unit: 'VARCHAR', "
            "period_start: 'DATE', period_end: 'DATE', value: 'DOUBLE', "
            "accession_number: 'VARCHAR', form: 'VARCHAR', filed_date: 'DATE', ingest_date: 'DATE'})",
            [str(clean_path)],
        )
        for r in rejected:
            con.execute(
                "INSERT INTO rejected_facts VALUES (?, ?, ?, ?)",
                [cik, ingest_date, json.dumps(r["row"]), r["error"]],
            )
        con.execute("COMMIT")
    except Exception:
        con.execute("ROLLBACK")
        raise

    print(f"Loaded CIK {cik}: {len(valid)} rows, {len(rejected)} rejected")


def load_all():
    con = duckdb.connect(DB_PATH)
    create_tables(con)
    for raw_path in sorted(RAW_DIR.glob("ingest_date=*/*.json")):
        load_file(con, raw_path)
    con.close()
