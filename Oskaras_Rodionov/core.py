"""Shared pieces: database schema and parsing of CVbankas listing text."""
import hashlib
import json
import os
import re
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DB_PATH = Path(os.getenv("JOBS_DB", ROOT / "jobs.db"))  # JOBS_DB lets tests use a copy
PROFILE_PATH = ROOT / "profile.md"

SCHEMA = """
CREATE TABLE IF NOT EXISTS jobs (
    id TEXT PRIMARY KEY,
    url TEXT, title TEXT, company TEXT,
    salary_min REAL, salary_max REAL,
    salary_period TEXT,          -- month | hour
    salary_basis TEXT,           -- gross | net
    cities TEXT, city TEXT,      -- all cities / first city (nominative)
    days_ago INTEGER, age_text TEXT,
    description TEXT,
    views INTEGER, applicants INTEGER,
    category TEXT,
    first_seen TEXT, last_seen TEXT,
    active INTEGER DEFAULT 1
);
CREATE TABLE IF NOT EXISTS scores (
    job_id TEXT, profile_hash TEXT,
    quick_score INTEGER, quick_reason TEXT,
    deep_score INTEGER, deep_json TEXT,
    scored_at TEXT,
    PRIMARY KEY (job_id, profile_hash)
);
CREATE TABLE IF NOT EXISTS applications (
    job_id TEXT PRIMARY KEY,
    status TEXT,                 -- Saved | Applied | Interview | Offer | Rejected | Dismissed
    applied_on TEXT, updated_at TEXT,
    notes TEXT, cover_letter TEXT
);
"""

STATUSES = ["Saved", "Applied", "Interview", "Offer", "Rejected", "Dismissed"]


def connect():
    # Streamlit runs widget callbacks on a different thread than the script run that opened the connection.
    con = sqlite3.connect(DB_PATH, check_same_thread=False, timeout=10)
    con.row_factory = sqlite3.Row
    con.executescript(SCHEMA)
    return con


def profile_text():
    return PROFILE_PATH.read_text(encoding="utf-8") if PROFILE_PATH.exists() else ""


def profile_hash(text=None):
    return hashlib.sha256((text if text is not None else profile_text()).encode()).hexdigest()[:12]


# ---------- parsing ----------

SALARY = re.compile(r"(Nuo\s+|Iki\s+)?(\d[\d\s]*(?:,\d+)?)(?:\s*-\s*(\d[\d\s]*(?:,\d+)?))?\s*€/(mėn|val)\.")
BASIS_PREFIX = re.compile(r"^\s*(Neatskaičius mokesčių(\s*Skaičiuoti\s*»\s*Į rankas per mėn\.)?|Į rankas)\s*")
AGE_SUFFIX = re.compile(r"\s*(prieš\s+\d+\s*\w+\.?|Liko\s+\d+\s+\w+|Šiandien|Vakar|Paskutinė diena|Liko mažiau nei.*)\s*$")
DAYS_AGO = re.compile(r"prieš\s+(\d+)\s*(d|val|min)\.")

CITY_EXCEPTIONS = {"Vievyje": "Vievis", "Panevėžyje": "Panevėžys", "Širvintose": "Širvintos", "Pasvalyje": "Pasvalys",
                   "Naujojoje Akmenėje": "Naujoji Akmenė", "Visoje Lietuvoje": "Visa Lietuva",
                   "Darbas namuose": "Remote (from home)", "Nuotolinis darbas": "Remote (from home)"}


def num(s):
    return float(s.replace(" ", "").replace("\xa0", "").replace(",", ".")) if s else None


def nominative(city):
    """Turn a Lithuanian locative city name (Vilniuje) into the nominative (Vilnius)."""
    city = city.strip()
    if city in CITY_EXCEPTIONS:
        return CITY_EXCEPTIONS[city]
    for end, repl in (("uose", "ai"), ("iuje", "ius"), ("uje", "us"), ("yje", "is"), ("ėje", "ė"), ("oje", "a"), ("yse", "ys"), ("e", "as")):
        if city.endswith(end):
            return city[: -len(end)] + repl
    return city


def parse_listing(text):
    """Pull salary, basis, cities and age out of the one-line listing text."""
    out = {"salary_min": None, "salary_max": None, "salary_period": None, "salary_basis": None,
           "cities": "", "city": None, "days_ago": None, "age_text": None}
    matches = list(SALARY.finditer(text))
    m = matches[-1] if matches else None  # last one: titles sometimes contain numbers too
    if m:
        lo, hi = num(m[2]), num(m[3])
        if m[1] and m[1].startswith("Iki"):
            lo, hi = None, lo
        out.update(salary_min=lo, salary_max=hi, salary_period="month" if m[4] == "mėn" else "hour")
        rest = text[m.end():]
        out["salary_basis"] = "gross" if rest.lstrip().startswith("Neatskaičius") else "net"
        rest = BASIS_PREFIX.sub("", rest)
    else:
        rest = ""
    age = AGE_SUFFIX.search(rest or text)
    if age:
        out["age_text"] = age[1]
        d = DAYS_AGO.search(age[1])
        out["days_ago"] = (int(d[1]) if d[2] == "d" else 0) if d else (0 if age[1] == "Šiandien" else 1 if age[1] == "Vakar" else None)
        if rest:
            rest = rest[: age.start()]
    cities = [nominative(c) for c in rest.split(",") if c.strip()] if rest else []
    out["cities"] = ", ".join(cities)
    out["city"] = cities[0] if cities else None
    return out


VIEWS = re.compile(r"(\d+)\s*\n\s*peržiūrėjo")
APPLICANTS = re.compile(r"(\d+)\s*\n\s*(?:kandidatavo|Paspaudė)")


def parse_description(role_text):
    text = role_text.replace("‌", "")
    v, a = VIEWS.search(text), APPLICANTS.search(text)
    return {"description": text.strip(), "views": int(v[1]) if v else None, "applicants": int(a[1]) if a else None}


def salary_mid(row):
    lo, hi = row["salary_min"], row["salary_max"]
    vals = [x for x in (lo, hi) if x]
    return sum(vals) / len(vals) if vals else None


# ---------- app settings (settings.json, editable in the app) ----------

SETTINGS_PATH = ROOT / "settings.json"


def get_setting(name, default=None):
    if SETTINGS_PATH.exists():
        return json.loads(SETTINGS_PATH.read_text(encoding="utf-8")).get(name, default)
    return default


def save_setting(name, value):
    data = json.loads(SETTINGS_PATH.read_text(encoding="utf-8")) if SETTINGS_PATH.exists() else {}
    if value is None:
        data.pop(name, None)
    else:
        data[name] = value
    SETTINGS_PATH.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
