# Wordle Answer Research

This project compares Wordle **opening guesses** by how many distinct letters they reveal across a list of possible solutions. It is an exploratory letter-discovery analysis, not a simulation of complete Wordle games.

## Word list

The source lists are `data/raw/valid_guesses.csv` and `data/raw/valid_solutions.csv`. Both contain a `word` column with five-letter words. The valid-guesses list supplies possible opening guesses; the valid-solutions list is the set of possible answers each guess is scored against. The lists are sourced from the [Wordle Valid Words dataset on Kaggle](https://www.kaggle.com/datasets/bcruise/wordle-valid-words/code). The older `data/raw/words.csv` list is no longer used.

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

The opening-guess analysis scores every word in `data/raw/valid_guesses.csv` against the possible solutions in `data/raw/valid_solutions.csv`. Its primary metric is **average distinct letters found per solution**: for each solution, it counts how many different letters from the guess appear anywhere in that solution, then averages that count over the solution list. Repeated copies of a guessed letter count once. The secondary context, **percentage of solutions containing at least one distinct guessed letter**, is reported alongside the primary ranking; the guesses are not separately ranked by that percentage.

The analysis also reports exact-position letter matches as a separate measure, with an independent position-wise baseline for comparison. These scores describe letter discovery for one opening guess only: they do not model Wordle feedback or later guesses and do not measure solve rate or guesses needed to solve.

The visual-deck script combines solution-list letter statistics and opening-guess rankings into `results/letter_position_visual_deck.html`, a self-contained HTML presentation with the headline result, metric definitions, dataset roles, limitations, and letter-position charts. Run the strategy comparison script before generating the deck. Open the deck in a browser; use the finding buttons to jump to the opening analysis or a letter position, or use keyboard arrows and scrolling to navigate. You can also print it to PDF.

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
