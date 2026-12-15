# Job Copilot: what does the Lithuanian job market look like, and can AI make job searching easier?

Oskaras Rodionov · December 2026

**▶ Demo video (1 min):** https://youtu.be/cfmIDmlnmpk

[![Job Copilot demo video](https://img.youtube.com/vi/cfmIDmlnmpk/hqdefault.jpg)](https://youtu.be/cfmIDmlnmpk)

CVbankas.lt, the largest Lithuanian job site, lists about 6,000 live ads on any given day: far too many to read.
**Job Copilot** is a Streamlit app that reads all of them, ranks every ad against your CV with an LLM (DeepSeek),
explains each match, writes cover letters in Lithuanian and English, and tracks your applications.
The same data answers a second question: **where are the jobs, what do they pay, and how is pay advertised?**

## How to run

With Python 3.11 or newer:

```bash
git clone https://github.com/MindaugasSarpis/2026_FF_Student_Projects.git
cd 2026_FF_Student_Projects/Oskaras_Rodionov
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/streamlit run app.py
```

On Windows, use `python` instead of `python3` and `.venv\Scripts\` instead of `.venv/bin/`.

The website opens in your browser. Follow the steps in its sidebar: add a
[DeepSeek API key](https://platform.deepseek.com) (scoring all ads costs a few cents), load the ads, add your CV.

**To redraw the figures in `results/`**, after the app has loaded the ads and saved your key, run:

```bash
.venv/bin/python export_snapshot.py    # saves the live ads to data/ and sorts them into occupations (~1 min)
.venv/bin/python rebuild.py            # draws the figures and numbers into results/
```

## What the app does

| Tab | What it does |
|---|---|
| 🎯 **Matches** | Every live ad scored 0–100 against your CV, best first, with filters for city, keyword and minimum salary. **Analyse in detail** reads the full ad and lists what you have and what you lack. **Cover letter** writes it in Lithuanian and English in a "you ask for X – I have X" style. |
| 📋 **My applications** | Tracker (Saved → Applied → Interview → Offer / Rejected) that flags applications with no answer after 7 days. Letters can be edited by hand or rewritten by the AI with your own instructions. |
| 📊 **Job market** | Live charts: ads by city, employer and occupation, salary distribution. |
| 👤 **Profile** / ⚙️ **Settings** | Your CV; the API key and the cover-letter prompt, both editable. |

## Data

- **Source:** the public result pages of [cvbankas.lt](https://www.cvbankas.lt), read by `scrape.py` (the app's
  🔄 Refresh button): every result page, one per second. Only pages that the site's robots.txt allows for all user agents are read.
- **Not committed:** the ads change every day, so the data is downloaded when you run the app. `export_snapshot.py`
  saves the live ads to `data/cvbankas_listings_<date>.csv`: link, title, company, salary range, gross or net,
  monthly or hourly, location and occupation. Full ad texts are never exported, because they can contain recruiters'
  names and contacts.
- **Parsing** (`core.py`): salary, gross/net and location come from each ad's listing line. Lithuanian place names are
  converted from the locative case ("Vilniuje") to the dictionary form ("Vilnius").
- **Occupation** is not given by the site. Each ad's title and company are sorted into one of 20 occupations by an LLM
  (DeepSeek, temperature 0).

## Results

Snapshot of **15 December 2026, 6,195 live ads**; every number is in [results/numbers.md](results/numbers.md).
A run on another day downloads that day's ads, so its numbers will differ somewhat. Given the same snapshot,
`rebuild.py` gives identical output (the bootstrap uses a fixed seed).
"±" is one standard error: bootstrap (2,000 resamples) for medians, binomial for shares. Salary comparisons use only
the 3,642 ads that state a **gross monthly** salary, so gross and net pay are never mixed.

<p>
  <img src="results/fig1_ads_by_city.png" alt="Ads by location" width="49%">
  <img src="results/fig3_salary_by_occupation.png" alt="Median gross salary by occupation" width="49%">
</p>

- **Two thirds of the jobs are in Vilnius or Kaunas** (Vilnius 41.3 %, together 64.8 %). Only 40 ads are remote.
- **Median advertised gross salary: 2,250 ± 20 €/month.** Vilnius pays most (2,500 ± 33 €), 420 ± 62 € more than Kaunas.
- **Occupation matters most:** IT (3,750 ± 168 €) and management (3,650 ± 100 €) pay about 2.5 times more than retail
  (1,465 ± 18 €) and cleaning (1,445 ± 93 €).

<img src="results/fig6_net_pay_by_occupation.png" alt="Share of ads quoting net pay, by occupation" width="60%">

- **Blue-collar ads quote take-home pay:** 37 % of salary ads quote net pay, but 60 ± 3 % in transport against
  15 ± 3 % in IT. Comparing a driver's and an analyst's ad at face value mixes two different numbers.

All six figures are in [results/](results/).

**Limitations.** These are advertised salaries on one site on one day, not what people earn. Occupations come from an
LLM reading only the title. City medians are not adjusted for the mix of occupations in each city.

## Files

| File | What it does |
|---|---|
| `app.py` | The Streamlit app |
| `ai.py` | DeepSeek calls: occupation categories, scoring, detailed analysis, cover letters and rewrites |
| `scrape.py` | Reads all CVbankas result pages into a local database; also the app's 🔄 Refresh button |
| `core.py` | Database, parsing rules (salary, gross/net, location) and settings |
| `export_snapshot.py` | Saves the live ads to a dated CSV in `data/` |
| `rebuild.py` | Draws every figure and number in `results/` from the newest snapshot |

## Data protection and ethics

- The scraper reads only public pages that robots.txt allows for all user agents, identifies itself (`JobCopilot/1.0`)
  and waits 1 second between pages. CVbankas' robots.txt blocks AI training crawlers; this tool does not crawl for
  training, but your CV and the text of ads you analyse are sent to DeepSeek.
- No scraped data is committed.
- Your CV, API key, local database and settings stay on your computer and are never committed.
