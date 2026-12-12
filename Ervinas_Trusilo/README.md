# Zero, Protein, Light: do food labels keep their promise?

Semester project for *Best Research and Data Analysis Practices from CERN* (Vilnius University, autumn 2026), Ervinas Trusilo.

> **Status: work in progress.** Step 1 (data download) is done; cleaning, analysis, figures and the report follow.

## Question

Supermarket shelves are full of products whose name makes a promise: **"zero"** (no sugar), **"protein"** (more protein), **"light"** (less fat or fewer calories). Do these products really differ from ordinary products of the same kind, and what do they give up in return?

- Do *zero* and *diet* sodas really contain no sugar and no calories, and **which sweeteners replace the sugar**?
- Do *protein* yogurts, breakfast cereals and bars have more protein, and do they also have more sugar or more calories than ordinary ones?
- Do *light* yogurts have less fat, and is the fat replaced by sugar?

Every comparison is made **within one category** (protein yogurt against ordinary yogurt, never protein bar against chicken), so that a difference comes from the claim and not from the kind of food.

## Data

[Open Food Facts](https://world.openfoodfacts.org), a free, open database of food products filled in by volunteers, licensed under the [Open Database License](https://opendatacommons.org/licenses/odbl/1-0/) (data) and [Database Contents License](https://opendatacommons.org/licenses/dbcl/1-0/).

- `scripts/download.py` asks the Open Food Facts search for each category in `config.json` (sodas, yogurts, breakfast cereals, cereal bars, protein bars), once for all products of the category and once for each claim word (`zero`, `protein`, `light`). The most scanned (most bought) products come first.
- The answers are saved **exactly as received** in `data/raw/` (one JSON file per query), with the date and address of every query in `data/raw/download_info.json`. This snapshot is committed, so the analysis always gives the same numbers, even if the database changes or the server is down.
- Limits of the source, found while building the project: the server gives an anonymous user **at most 1000 products per query**, often answers `503 Service Unavailable` when busy, and products sold in Lithuania alone were too sparsely documented (only 6 % had a category), so the project uses the whole database.

## How to run (so far)

You need [Miniforge](https://github.com/conda-forge/miniforge) (conda) and Git. On Windows use Git Bash.

```bash
git clone https://github.com/MindaugasSarpis/2026_FF_Student_Projects.git
cd 2026_FF_Student_Projects/Ervinas_Trusilo

conda env create -f environment.yml     # once
conda activate food-claims              # every time

python scripts/download.py              # step 1: keeps files already in data/raw/
```

All parameters (categories, claim words, the rules that recognise a claim in a product name) are in `config.json`.

## Plan

| Step | Script | Status |
|---|---|---|
| 1 | `scripts/download.py`: raw data from Open Food Facts | done |
| 2 | `scripts/clean.py`: duplicates, missing and impossible values, claim labels | in progress |
| 3 | `scripts/analyze.py`: medians, bootstrap intervals, Mann-Whitney test, figures | planned |
| 4 | `scripts/rebuild.sh`: one command for the whole pipeline; one-page report | planned |

## Use of AI

The code was written with the help of an AI assistant (Claude); the question, the choices made and the interpretation of the results are mine, and I can explain every step.
