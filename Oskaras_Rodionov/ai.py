"""DeepSeek calls: categorise ads, score them against your profile, draft cover letters.

DeepSeek speaks the OpenAI API, so the openai package is used with DeepSeek's base URL.
Settings come from .env: DEEPSEEK_API_KEY (required), DEEPSEEK_MODEL, APP_LANGUAGE.
"""
import json
import os
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone

import requests
from bs4 import BeautifulSoup
from dotenv import load_dotenv
from openai import OpenAI

from core import ROOT, get_setting, parse_description, profile_hash

load_dotenv(ROOT / ".env")
MODEL = os.getenv("DEEPSEEK_MODEL", "deepseek-chat")
LANGUAGE = os.getenv("APP_LANGUAGE", "English")
LETTER_LANGUAGES = ["Lithuanian", "English"]  # cover letters are written in each, in this order
WORKERS = 8

CATEGORIES = [
    "Sales", "Customer service", "Retail & shop", "Hospitality & food", "Transport & driving", "Logistics & warehouse",
    "Manufacturing & production", "Construction & trades", "IT & software", "Data & analytics", "Engineering",
    "Finance & accounting", "Administration & office", "Marketing & communications", "HR & recruitment",
    "Management", "Healthcare & social care", "Education", "Cleaning & maintenance", "Other",
]


ENV_PATH = ROOT / ".env"


def check_key(key):
    """Ask DeepSeek whether a key works (lists models: free, no tokens used). Returns (ok, message)."""
    try:
        OpenAI(api_key=key, base_url="https://api.deepseek.com", timeout=20).models.list()
        return True, "Key works."
    except Exception as e:  # AuthenticationError, network errors, ...
        msg = str(e)
        if "401" in msg or "auth" in msg.lower():
            return False, "DeepSeek rejected this key. Check that you copied all of it."
        return False, f"Could not reach DeepSeek: {msg[:200]}"


def save_key(key):
    """Save the key in a local .env file (created if missing) and use it right away."""
    global _client
    lines = ENV_PATH.read_text(encoding="utf-8").splitlines() if ENV_PATH.exists() else []
    if any(l.startswith("DEEPSEEK_API_KEY=") for l in lines):
        lines = [f"DEEPSEEK_API_KEY={key}" if l.startswith("DEEPSEEK_API_KEY=") else l for l in lines]
    else:
        lines.append(f"DEEPSEEK_API_KEY={key}")
    ENV_PATH.write_text("\n".join(lines) + "\n", encoding="utf-8")
    ENV_PATH.chmod(0o600)  # readable only by you
    os.environ["DEEPSEEK_API_KEY"] = key
    _client = None


def masked_key():
    k = os.getenv("DEEPSEEK_API_KEY", "")
    return f"{k[:3]}…{k[-4:]}" if len(k) > 8 else ""


def has_key():
    return bool(os.getenv("DEEPSEEK_API_KEY"))


_client = None


def client():
    global _client
    if _client is None:
        _client = OpenAI(api_key=os.environ["DEEPSEEK_API_KEY"], base_url="https://api.deepseek.com")
    return _client


def chat_json(system, user, retries=2):
    for attempt in range(retries + 1):
        try:
            r = client().chat.completions.create(
                model=MODEL, temperature=0, response_format={"type": "json_object"},
                messages=[{"role": "system", "content": system}, {"role": "user", "content": user}],
            )
            return json.loads(r.choices[0].message.content)
        except (json.JSONDecodeError, Exception):
            if attempt == retries:
                raise
            time.sleep(2 * (attempt + 1))


def run_batches(batches, fn, progress=None):
    """Call fn(batch) in parallel threads; yield results in completion order."""
    done = 0
    with ThreadPoolExecutor(WORKERS) as pool:
        futures = [pool.submit(fn, b) for b in batches]
        for f in as_completed(futures):
            done += 1
            if progress:
                progress(done / len(batches))
            try:
                yield f.result()
            except Exception as e:  # one failed batch shouldn't kill the run
                print("batch failed:", e)


def chunks(rows, n):
    return [rows[i:i + n] for i in range(0, len(rows), n)]


def salary_text(j):
    if not (j["salary_min"] or j["salary_max"]):
        return "salary not stated"
    rng = "-".join(str(int(x)) for x in (j["salary_min"], j["salary_max"]) if x)
    return f"{rng} €/{'month' if j['salary_period'] == 'month' else 'hour'} {j['salary_basis']}"


# ---------- 1. categories (profile-independent, run once) ----------

def categorise(con, progress=None, batch_size=80):
    rows = con.execute("SELECT id, title, company FROM jobs WHERE category IS NULL").fetchall()
    system = ("You classify Lithuanian job ads by occupation. Use exactly one of these categories: "
              + "; ".join(CATEGORIES) + '. Reply as JSON: {"categories": {"<id>": "<category>", ...}}')

    def work(batch):
        lines = "\n".join(f'{r["id"]} | {r["title"]} | {r["company"]}' for r in batch)
        return chat_json(system, "id | title | company\n" + lines).get("categories", {})

    n = 0
    for result in run_batches(chunks(rows, batch_size), work, progress):
        pairs = [(c if c in CATEGORIES else "Other", i) for i, c in result.items()]
        con.executemany("UPDATE jobs SET category=? WHERE id=?", pairs)
        con.commit()
        n += len(pairs)
    return n


# ---------- 2. quick score: every live ad, title-level ----------

def quick_score(con, profile, progress=None, batch_size=60):
    ph = profile_hash(profile)
    rows = con.execute(
        "SELECT * FROM jobs WHERE active=1 AND id NOT IN (SELECT job_id FROM scores WHERE profile_hash=? AND quick_score IS NOT NULL)",
        (ph,)).fetchall()
    system = (
        "You help a job seeker in Lithuania triage job ads. Given their profile and a list of ads "
        "(title, company, city, salary), rate how well each ad fits the profile from 0 to 100. "
        "Respect hard requirements in the profile (city, minimum salary, field) strictly: ads that break them score below 20. "
        f"Give a reason of at most 12 words in {LANGUAGE}. "
        'Reply as JSON: {"scores": [{"id": "<id>", "score": <int>, "reason": "<text>"}, ...]} covering every ad.'
    )

    def work(batch):
        lines = "\n".join(f'{j["id"]} | {j["title"]} | {j["company"]} | {j["cities"] or "?"} | {salary_text(j)}' for j in batch)
        reply = chat_json(system, f"PROFILE:\n{profile}\n\nADS (id | title | company | city | salary):\n{lines}")
        return normalise_scores(reply, {j["id"] for j in batch})

    now = datetime.now(timezone.utc).isoformat()
    n = 0
    # Second pass: the model now and then skips an ad or answers in another shape; retry those in small batches.
    for attempt, size in enumerate((batch_size, 10)):
        if attempt:
            done = {r[0] for r in con.execute("SELECT job_id FROM scores WHERE profile_hash=? AND quick_score IS NOT NULL", (ph,))}
            rows = [j for j in rows if j["id"] not in done]
            if not rows:
                break
        for vals in run_batches(chunks(rows, size), work, progress):
            con.executemany(
                "INSERT INTO scores (job_id, profile_hash, quick_score, quick_reason, scored_at) VALUES (?,?,?,?,?) "
                "ON CONFLICT(job_id, profile_hash) DO UPDATE SET quick_score=excluded.quick_score, quick_reason=excluded.quick_reason",
                [(i, ph, sc, reason, now) for i, sc, reason in vals])
            con.commit()
            n += len(vals)
    return n


def normalise_scores(reply, wanted_ids):
    """Accept the shapes the model actually returns; keep only ids we asked about. -> [(id, score, reason)]"""
    items = reply.get("scores", reply) if isinstance(reply, dict) else reply
    if isinstance(items, dict):  # {"<id>": {...}} or {"<id>": 85}
        items = [{"id": k, **v} if isinstance(v, dict) else {"id": k, "score": v} for k, v in items.items()]
    out = []
    for it in items if isinstance(items, list) else []:
        if not isinstance(it, dict) or str(it.get("id")) not in wanted_ids:
            continue
        try:
            score = max(0, min(100, int(float(it.get("score")))))
        except (TypeError, ValueError):
            continue
        out.append((str(it["id"]), score, str(it.get("reason", ""))))
    return out


# ---------- 3. deep score: one ad, full description ----------

UA = "JobCopilot/1.0 (personal job search tool; one page per click)"


def stored_description(job):
    """The ad's saved full text, or None. Rows from pandas hold NaN (a float) when there is none."""
    d = job["description"]
    return d if isinstance(d, str) and d.strip() else None


def fetch_description(con, job):
    """Download one ad page (only when the user asks for it) and store its description."""
    r = requests.get(job["url"], headers={"User-Agent": UA}, timeout=15)
    r.raise_for_status()
    s = BeautifulSoup(r.text, "lxml")
    node = s.select_one("#jobad_content_main") or s.select_one("#jobad_content")
    if not node:
        raise ValueError("Could not find the job description on the page (ad may have expired).")
    d = parse_description(node.get_text("\n", strip=True))
    con.execute("UPDATE jobs SET description=?, views=?, applicants=? WHERE id=?",
                (d["description"], d["views"], d["applicants"], job["id"]))
    con.commit()
    return d["description"]


def deep_score(con, job, profile):
    desc = stored_description(job) or fetch_description(con, job)
    system = (
        "You are a frank career advisor. Compare the job ad with the candidate profile. "
        f"Write in {LANGUAGE}. Reply as JSON: "
        '{"score": <0-100>, "summary": "<one sentence verdict>", "matches": ["<requirement they meet>", ...], '
        '"gaps": ["<requirement they lack>", ...], "tips": "<one sentence on what to emphasise when applying>"}'
    )
    result = chat_json(system, f"PROFILE:\n{profile}\n\nJOB: {job['title']} at {job['company']} ({salary_text(job)})\n\n{desc[:8000]}")
    ph = profile_hash(profile)
    con.execute(
        "INSERT INTO scores (job_id, profile_hash, deep_score, deep_json, scored_at) VALUES (?,?,?,?,?) "
        "ON CONFLICT(job_id, profile_hash) DO UPDATE SET deep_score=excluded.deep_score, deep_json=excluded.deep_json",
        (job["id"], ph, int(result.get("score", 0)), json.dumps(result, ensure_ascii=False), datetime.now(timezone.utc).isoformat()))
    con.commit()
    return result


# ---------- 4. cover letter ----------

DEFAULT_LETTER_PROMPT = """Write a cover letter in {language}. Style: "You ask for X, I have X". No filler, straight to the point.

Structure:
1. Greeting, then one sentence naming the position I am applying for.
2. The ad's 3-5 most important requirements, one bullet each, in the form:
   • <what the ad asks for> – <what I have: a concrete course, project, job, tool or number of years>
3. Skip requirements my profile does not cover. Never pretend to have them.
4. One closing sentence asking for an interview.

Rules:
- Use only facts from my profile. Never invent experience, skills, results or personal qualities.
- No clichés or empty phrases ("I am passionate", "dynamic team", "I believe I would be a great fit"). Every sentence must carry a fact.
- Maximum 150 words.
- Lithuanian letters: natural native Lithuanian (not a translation), formal „Jūs“, start with „Laba diena,“ and end with „Pagarbiai,“ + my name.
- English letters: start with "Good afternoon," and end with "Kind regards," + my name.
- If my name is not in the profile, write [Vardas Pavardė] / [Name].
- Reply with the letter only."""


def letter_prompt():
    return get_setting("letter_prompt") or DEFAULT_LETTER_PROMPT


def _letter_messages(job, profile, language):
    system = letter_prompt().replace("{language}", language)
    return [{"role": "system", "content": system},
            {"role": "user", "content": f"MY PROFILE:\n{profile}\n\nJOB AD: {job['title']} at {job['company']}\n\n{(job['description'] or '')[:8000]}"
                                        f"\n\n{language_rule(language)}"}]


def language_rule(language):
    # Kept in code (not only in the editable prompt): with a Lithuanian ad the model otherwise drifts into Lithuanian.
    return (f"IMPORTANT: write the whole letter in {language}, even though the ad may be in another language. "
            f"Translate the requirements you quote into {language}.")


LT_LETTERS = set("ąčęėįšųūžĄČĘĖĮŠŲŪŽ")


def looks_lithuanian(text):
    """Lithuanian-specific letters make up a clear share of the letters in Lithuanian text, ~0 in English."""
    letters = [c for c in text if c.isalpha()]
    return bool(letters) and sum(c in LT_LETTERS for c in letters) / len(letters) > 0.01


def wrong_language(text, language):
    return (language == "English" and looks_lithuanian(text)) or (language == "Lithuanian" and not looks_lithuanian(text))


def cover_letters(con, job, profile):
    """One letter per language in LETTER_LANGUAGES, written in parallel. Returns {language: text}."""
    desc = stored_description(job) or fetch_description(con, job)  # fetch once, in this thread (sqlite)
    job = {**dict(job), "description": desc}
    with ThreadPoolExecutor(len(LETTER_LANGUAGES)) as pool:
        texts = pool.map(lambda lang: cover_letter(job, profile, lang), LETTER_LANGUAGES)
    return dict(zip(LETTER_LANGUAGES, texts))


def cover_letter(job, profile, language):
    for _ in range(2):  # one retry if the letter comes back in the wrong language
        r = client().chat.completions.create(model=MODEL, temperature=0.5, messages=_letter_messages(job, profile, language))
        text = r.choices[0].message.content.strip()
        if not wrong_language(text, language):
            break
    return text


def refine_letter(job, profile, language, current, instruction):
    """Rewrite an existing letter following the user's instruction, keeping the letter rules."""
    messages = _letter_messages(job, profile, language) + [
        {"role": "assistant", "content": current},
        {"role": "user", "content": f"Rewrite the letter above. My instruction: {instruction}\n"
                                    "Keep following the rules unless my instruction overrides them. Reply with the full letter only. "
                                    + (language_rule(language) if language in LETTER_LANGUAGES else "")},
    ]
    r = client().chat.completions.create(model=MODEL, temperature=0.5, messages=messages)
    return r.choices[0].message.content.strip()
