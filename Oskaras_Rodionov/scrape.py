#!/usr/bin/env python3
"""Refresh job ads from CVbankas.lt into jobs.db.

Reads every public result page (about 120 pages, 1 page per second, so ~2-3 minutes).
Only the listing pages are read here; full ad pages are fetched one at a time by the app,
when you click Analyse or Cover letter. Pages allowed for all user agents in robots.txt.

Usage: .venv/bin/python scrape.py      (or the "Refresh ads" button in the app)
"""
import json
import re
import time
from datetime import date

import requests
from lxml import html

from core import connect, parse_listing

BASE = "https://www.cvbankas.lt/"
USER_AGENT = "JobCopilot/1.0 (personal job search tool; 1 request per second)"
DELAY_SECONDS = 1.0


def _has_class(cls):
    return f'contains(concat(" ", normalize-space(@class), " "), " {cls} ")'


def parse_page(text):
    """One result page -> (ads the site says exist in total, number of pages, ads on this page)."""
    doc = html.fromstring(text)
    stat = doc.xpath(f"//*[{_has_class('filter_statistics')}]")
    if not stat:
        raise ValueError("This doesn't look like a CVbankas result page (the site layout may have changed).")
    total = int(re.sub(r"\D", "", re.search(r"Rodom\w*\s+([\d\s\xa0]+)", stat[0].text_content())[1]))
    pages = max([1] + [int(m[1]) for a in doc.xpath('//a[contains(@href,"page=")]')
                       if (m := re.search(r"[?&]page=(\d+)", a.get("href")))])
    ads = []
    for art in doc.xpath(f"//article[{_has_class('list_article')}]"):
        links, titles = art.xpath(f".//a[{_has_class('list_a')}]"), art.xpath(".//h3")
        if not links or not titles:
            continue
        m = re.search(r"/(?:\d+)-(\d+)", links[0].get("href", ""))
        if not m:
            continue
        company = art.xpath(f".//*[{_has_class('heading_secondary')}]")
        text_of = lambda node: " ".join(node.text_content().split())
        ads.append({"id": m[1], "url": links[0].get("href").split("?")[0], "title": text_of(titles[0]),
                    "company": text_of(company[0]) if company else "", "listing_text": text_of(art)})
    return total, pages, ads


def http_fetcher():
    session = requests.Session()
    session.headers["User-Agent"] = USER_AGENT

    def fetch(url):
        for attempt in range(3):
            try:
                r = session.get(url, timeout=20)
                r.raise_for_status()
                return r.text
            except requests.RequestException:
                if attempt == 2:
                    raise
                time.sleep(5 * (attempt + 1))
    return fetch


def refresh(con, progress=None, fetch=None, delay=DELAY_SECONDS):
    """Read all result pages and update the jobs table. Returns a summary dict.

    Ads no longer on the site are marked inactive, but only if the pass was complete,
    so a network hiccup can never wipe the database.
    """
    fetch = fetch or http_fetcher()
    site_total, pages, ads = parse_page(fetch(BASE))
    found = {a["id"]: a for a in ads}
    for page in range(2, pages + 1):
        if progress:
            progress((page - 1) / pages, f"Reading page {page} of {pages}…")
        time.sleep(delay)
        found.update((a["id"], a) for a in parse_page(fetch(f"{BASE}?page={page}"))[2])
    if progress:
        progress(1.0, "Saving…")

    today = date.today().isoformat()
    known = {r[0] for r in con.execute("SELECT id FROM jobs")}
    cols = ["id", "url", "title", "company", "salary_min", "salary_max", "salary_period", "salary_basis",
            "cities", "city", "days_ago", "age_text", "first_seen", "last_seen", "active"]
    rows = [{**a, **parse_listing(a["listing_text"]), "first_seen": today, "last_seen": today, "active": 1}
            for a in found.values()]
    con.executemany(
        f"INSERT INTO jobs ({','.join(cols)}) VALUES ({','.join('?' * len(cols))}) ON CONFLICT(id) DO UPDATE SET "
        + ",".join(f"{c}=excluded.{c}" for c in cols if c not in ("id", "first_seen")),  # first_seen is kept
        [[r[c] for c in cols] for r in rows])

    complete = len(found) >= 0.95 * site_total
    gone = 0
    if complete:
        gone = con.execute("UPDATE jobs SET active=0 WHERE active=1 AND id NOT IN (SELECT value FROM json_each(?))",
                           (json.dumps(list(found)),)).rowcount
    con.commit()
    return {"site_total": site_total, "found": len(found), "new": len(found.keys() - known), "gone": gone,
            "complete": complete}


if __name__ == "__main__":
    def show(p, msg):
        print(f"\r{msg} {p:.0%}   ", end="", flush=True)
    result = refresh(connect(), progress=show)
    print("\n" + json.dumps(result))
