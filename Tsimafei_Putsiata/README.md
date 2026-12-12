# Wordle Answer Research

This project explores ways to improve Wordle guessing strategies. Its data-processing scripts analyze the valid solution list, compare allowed guesses against those solutions, and generate a visual summary of the results.

## Word list

The source lists are `data/raw/valid_guesses.csv` and `data/raw/valid_solutions.csv`. Both contain a `word` column with five-letter words. The lists are sourced from the [Wordle Valid Words dataset on Kaggle](https://www.kaggle.com/datasets/bcruise/wordle-valid-words/code). The older `data/raw/words.csv` list is no longer used.

## Setup

Requires Python 3 and pandas. From the project directory, install the dependency with:

```bash
python -m pip install -r requirements.txt
```

## Run

From the project directory, run:

```bash
python scripts/sort.py
python scripts/letter_position_statistics.py
python scripts/compare_opening_strategies.py
python scripts/create_visual_deck.py
```

The preparation script (`scripts/sort.py`) validates both source lists and creates `data/processed/valid_solutions_by_position.csv` from the possible solutions:

- `data/processed/valid_solutions_by_position.csv` contains one solution letter per column, with numeric headers `1` through `5`. For example, `break` is written as `b,r,e,a,k`.

The statistics script reads `data/processed/valid_solutions_by_position.csv`, counts each letter at each position, and writes counts and percentages to `data/processed/letter_position_statistics.csv`. It includes all letters from `a` to `z`, including letters with zero occurrences at a position.

The strategy comparison script scores every word in `data/raw/valid_guesses.csv` against the possible solutions in `data/raw/valid_solutions.csv`. It ranks guesses by expected distinct-letter hits and same-position matches, reports how many solutions contain at least one guessed letter, compares valid guesses with an independent best-letter-per-position baseline, and writes full rankings to `data/processed/opening_strategy_rankings.csv`.

The visual-deck script combines the letter statistics and strategy rankings into `results/letter_position_visual_deck.html`, a self-contained HTML presentation with top-five summaries, top-10 frequency charts, and opening-guess rankings for both comparison strategies. Run the strategy comparison script before generating the deck. Open the deck in a browser; use the finding buttons to jump to a position or the opening-guess comparison, or use keyboard arrows and scrolling to navigate. You can also print it to PDF.

## Project structure

```text
data/
├── processed/
│   ├── letter_position_statistics.csv
│   ├── opening_strategy_rankings.csv
│   └── valid_solutions_by_position.csv
└── raw/
    ├── valid_guesses.csv
    ├── valid_solutions.csv
    └── words.csv (legacy, unused)
results/
├── letter_position_visual_deck.html
scripts/
├── compare_opening_strategies.py
├── create_visual_deck.py
├── letter_position_statistics.py
├── sort.py
└── word_lists.py
requirements.txt
```
