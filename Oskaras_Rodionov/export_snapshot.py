#!/usr/bin/env python3
"""Freeze the live ads in jobs.db into a dated CSV in data/, the input of rebuild.py.

Only listing-level fields are exported (title, company, salary, city, AI occupation category).
Full ad texts are left out: they can contain recruiters' names and contacts.

Usage: .venv/bin/python export_snapshot.py
"""
import csv
from pathlib import Path

from core import connect

ROOT = Path(__file__).resolve().parent
COLUMNS = ["id", "url", "title", "company", "salary_min", "salary_max", "salary_period", "salary_basis",
           "cities", "city", "days_ago", "category"]


def main():
    con = connect()
    day = con.execute("SELECT MAX(last_seen) FROM jobs WHERE active=1").fetchone()[0]
    rows = con.execute(f"SELECT {','.join(COLUMNS)} FROM jobs WHERE active=1 AND last_seen=? ORDER BY id", (day,)).fetchall()
    if any(r["category"] is None for r in rows):
        import ai  # occupations come from an LLM; needs the DeepSeek key saved in the app
        if not ai.has_key():
            raise SystemExit("Some ads have no occupation yet and no DeepSeek key is set: add it in the app (streamlit run app.py) first.")
        print("Categorising ads by occupation with DeepSeek…")
        ai.categorise(con)
        rows = con.execute(f"SELECT {','.join(COLUMNS)} FROM jobs WHERE active=1 AND last_seen=? ORDER BY id", (day,)).fetchall()
    out = ROOT / "data" / f"cvbankas_listings_{day}.csv"
    out.parent.mkdir(exist_ok=True)
    with out.open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(COLUMNS)
        w.writerows([tuple(r) for r in rows])
    print(f"{len(rows):,} ads from {day} -> {out.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
