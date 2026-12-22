# World Happiness Data Projects (2015-2019)

A set of small Python programs that turn five yearly World Happiness Report CSV files (`2015.csv` to `2019.csv`) into interactive pages you open in your browser. Each program reads the CSVs, checks its own results, writes an `.html` file next to them and opens it.

## What's in this folder

| File | What it makes |
|---|---|
| `worldMap.py` | A world map coloured by happiness (deep green = happiest, deep red = unhappiest) with a slider for each year |
| `trust_ranking.py` | A train-station "departures board": 5 most trusted countries, Lithuania and Latvia, 5 least trusted, for each year |
| `countrytwins.py` | The "Country Twin Passport": enter a country and get its most similar country on every other continent |
| `USAranking.py` | "Where's the gold?": where the USA places in each category, each year, on a running track, a report card table and a podium |
| `higherorlowergame.py` | A card game: guess whether a country's number is higher or lower than the one on the other card |
| `2015.csv` ... `2019.csv` | The data (not changed by any program) |

Each program writes its page to the same folder: `happiness_map.html`, `trust_ranking.html`, `country_twins.html`, `usa_scoreboard.html`, `higher_or_lower.html`. You can reopen these any time by double-clicking them. No Python needed after they have been created.

## Setup

You need Python 3.12 or newer (tested with Python 3.13.5). (and a Python version compatible with the pinned dependencies). From the repository root, create a virtual environment and install the pinned dependencies (macOS/Linux):

```bash
cd Meda_Matekonyte
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Running a program

From the repository root, run the following commands in order. If you have already completed Setup in the same terminal, you are already in the project folder with the environment activated; skip the first three commands and run the Python scripts.

```bash
cd Meda_Matekonyte
source .venv/bin/activate
pip install -r requirements.txt
python worldMap.py
python trust_ranking.py
python countrytwins.py
python USAranking.py
python higherorlowergame.py
```

Each script locates the CSV files relative to its own location. No manual change to `DATA_DIR` is needed. The generated page opens in your browser, or you can open the HTML file directly.

When a program starts it prints a line like `Verified: ... match the CSV files.` and then `Saved: <path>`. If the verification line is replaced by an error, the page is **not** saved. See "How results are checked" below.

## The programs

### `worldMap.py` - world map
- Colours run deep dark red (lowest score) through yellow to deep dark green (highest score).
- Use the slider or the Play button to move between years. Hover over a country for its score and rank.
- The colour scale is the same for every year, so a colour change over time is a real change in score.
- Countries with no data for a year are grey.
- Somaliland and Northern Cyprus are not drawn. They have no separate country code or border on the map.

### `trust_ranking.py` - trust in government
- Pick a year with the buttons or the left/right arrow keys; the letters flip into place.
- Three boards: most trusted, Lithuania and Latvia, least trusted. Each line shows **rank, country, index**.
- The index is the value in the trust column of that year's file. Higher means more trust. Rank 1 is the highest value; tied countries share a rank.
- If Lithuania or Latvia falls inside the top or bottom five, it is shown there (highlighted) and not repeated.
- The footer lists which column was used for each year and any country left out for missing data.

### `countrytwins.py` - Country Twin Passport
- Type a country (or pick it from the suggestions) and press "Stamp it". You get one stamp per other continent: Africa, Asia, Europe, North America, South America (Australia, New Zealand and Antarctica are left out).
- Choose "All years" or a single year. "Compare rank by rank" under each stamp shows the two countries side by side on all seven rankings. Each stamp also lists the next two closest countries.
- **How "similar" is measured:** each year, every country is ranked on seven things: happiness score, GDP per capita, family / social support, healthy life expectancy, freedom, trust in government and generosity. Ranks become percentiles (0 = best, 1 = worst). The distance between two countries is the average gap between their percentiles over the seven rankings. "Alike %" is 100% minus that distance. "All years" averages the distance over the years where both countries have complete data.
- **Not from your files:** the CSVs do not say which continent a country is on. The continent lists are typed into the script (`_CONTINENT_LISTS`). Judgement calls: Russia, Cyprus and Northern Cyprus are in Europe; Turkey, Georgia, Armenia, Azerbaijan, Kazakhstan, Israel and the Palestinian Territories are in Asia; the Caribbean and Central America are in North America. If a country is missing from the lists the script stops and tells you which one.
- Settings at the top: `MERGE_AMERICAS = True` treats North and South America as one continent; `TOP_N` sets how many close matches are kept per continent; delete a line from `METRICS` to leave a ranking out.

### `USAranking.py` - where's the gold?
- **The track:** one lane per category, one dot per year. The closer to the finish line on the right, the better the rank; the gold zone is ranks 1-3. Hover a dot for details; the year chips switch years on and off.
- **The report card:** rank per category and year, the change from 2015 to 2019 and the average place per year.
- **The podium:** click a dot or a table cell to see the real top three countries for that category and year and where the USA finished.
- The headline numbers (gold medals, best finish) are calculated from the data. To run it for another country, change `COUNTRY` (spelled exactly as in the files) and `LABEL` at the top.
- It only covers the seven measures in the files. It does not say anything about other things a country might be good or bad at.

### `higherorlowergame.py` - card game
- Choose a category and a year (it starts on 2015, GDP per capita). The left card shows a country and its number; the right card hides its number.
- Click HIGHER or LOWER (or press the up/down arrow keys). A right answer moves the right card to the left and deals a new one. One wrong answer ends the run; Enter starts again.
- Your best streak for each category and year is saved in the browser (not in a file).
- Countries with no value for that category and year are not dealt. Two cards whose numbers look identical to three decimals are never dealt against each other.

## Results

- **USA:** 0 of 35 category-year comparisons won; best finish was 9th in GDP per capita (2015–2017). Its average rank across seven measures changed from 27.6 in 2015 to 33.7 in 2019.
- **Trust in government:** Lithuania ranked 150th–154th in 2015–2018 and 120th in 2019. Latvia ranked between 88th and 116th. Singapore, Rwanda and Denmark appeared in the top five every year.
- **Country twins:** Across all years, Lithuania's closest matches on the other continents were Algeria (75% alike), Turkey (81%), Jamaica (77%) and Venezuela (85%).

Read the full [REPORT.pdf](REPORT.pdf) or open the interactive pages:

- [happiness_map.html](happiness_map.html)
- [trust_ranking.html](trust_ranking.html)
- [country_twins.html](country_twins.html)
- [usa_scoreboard.html](usa_scoreboard.html)
- [higher_or_lower.html](higher_or_lower.html)

## About the data

The CSV files come from the [World Happiness Report dataset on Kaggle](https://www.kaggle.com/datasets/unsdsn/world-happiness), published by UNSDSN. Kaggle lists the dataset licence as **CC0: Public Domain** ([CC0 1.0 Universal](https://creativecommons.org/publicdomain/zero/1.0/)), which permits redistribution. The underlying data come from the [World Happiness Report](https://www.worldhappiness.report/), based on the Gallup World Poll.

- **Source files:** `2015.csv` to `2019.csv`, one row per country per year (about 155-158 countries each).
- **The seven measures used:** happiness score, GDP per capita, family / social support, healthy life expectancy, freedom, trust in government, generosity. Standard error, confidence bounds, whiskers and "dystopia residual" are not used.
- **What the numbers mean:** apart from the happiness score, these values are the Happiness Report's modelled contribution of each factor to a country's happiness score. For example "GDP per capita" = 1.395 for the USA in 2015 is *not* dollars, and "Trust in government" is *not* a survey percentage.
- **Column names change between years.** The programs treat these as the same measure:
  - `Happiness Score` / `Happiness.Score` / `Score`
  - `Family` (2015-2017) and `Social support` (2018-2019)
  - `Freedom` and `Freedom to make life choices`
  - `Trust (Government Corruption)` / `Trust..Government.Corruption.` / `Perceptions of corruption`
- **Country names change too.** These are merged: Hong Kong S.A.R., China -> Hong Kong; Taiwan Province of China -> Taiwan; Macedonia -> North Macedonia; North Cyprus -> Northern Cyprus; Somaliland Region -> Somaliland region; Trinidad & Tobago -> Trinidad and Tobago.
- **Ranks:** within each year, countries with a value are ranked from highest to lowest (1 = best). Tied countries share the best rank. "Of N" is the number of countries with a value that year.
- **Known gaps in the files:** the United Arab Emirates has no trust value in 2018. Some countries appear in only some years (for example Oman and Djibouti only in 2015, Gambia only in 2019). Missing values are left out, never estimated.

## How results are checked

Every program (except the map) re-reads the CSV files after building its results and recomputes each rank, value and match with a separate, plain-Python method. If anything on the page would differ from the files, it stops with an error instead of saving. `worldMap.py` is simpler: it reads the score column and draws it, and prints a warning for any country name it cannot place on the map.

## Troubleshooting

| Problem | Fix |
|---|---|
| `FileNotFoundError ... 2015.csv` | Keep `2015.csv` to `2019.csv` next to the Python scripts. The scripts locate the CSV files relative to their own location; no manual path configuration is needed. |
| `ModuleNotFoundError: No module named ...` | Run `pip install -r requirements.txt` in the active Python environment. |
| Fonts look plain | The pages load Google Fonts, which needs internet. They fall back to standard fonts when offline; everything still works. |
| Browser doesn't open | Open the `.html` file from the folder. |
| `KeyError: No continent set for: [...]` (country twins) | Add the named country to `_CONTINENT_LISTS` in `countrytwins.py`. |
| A page seems stuck on old data | Run the program again; it rewrites the `.html` file each time. |
