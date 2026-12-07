# Wordle Answer Research

This project explores ways to improve Wordle guessing strategies. Its data-processing scripts filter a word list, analyze letter frequency by position, and generate a visual summary of the results.

## Word list

The source list is based on the [Oxford 3000 and 5000 word lists](https://www.oxfordlearnersdictionaries.com/wordlists/oxford3000-5000). The words were copied into `data/raw/words.csv`.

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

The sorting script reads `data/raw/words.csv` and keeps entries containing exactly five lowercase English letters. It writes two CSV files to `data/processed/`:

- `data/processed/possible_answers.csv` contains the filtered words.
- `data/processed/possible_answers_by_position.csv` contains one letter per column, with numeric headers `1` through `5` for the letter positions. For example, `break` is written as `b,r,e,a,k`.

The statistics script reads `data/processed/possible_answers_by_position.csv`, counts each letter at each position, and writes counts and percentages to `data/processed/letter_position_statistics.csv`. It includes all letters from `a` to `z`, including letters with zero occurrences at a position.

The strategy comparison script ranks each candidate word as an opening guess by expected distinct-letter hits and by expected same-position matches. It reports how many candidate answers contain at least one guessed letter, compares valid guesses with an independent best-letter-per-position baseline, and writes full rankings to `data/processed/opening_strategy_rankings.csv`. It uses this project's candidate list as both the possible-answer set and the allowed-guess set, so results are estimates for this list rather than official Wordle strategy scores.

The visual-deck script combines the letter statistics and strategy rankings into `results/letter_position_visual_deck.html`, a self-contained HTML presentation with top-five summaries, top-10 frequency charts, and opening-guess rankings for both comparison strategies. Run the strategy comparison script before generating the deck. Open the deck in a browser; use the finding buttons to jump to a position or the opening-guess comparison, or use keyboard arrows and scrolling to navigate. You can also print it to PDF.

## Project structure

```text
data/
├── processed/
│   ├── letter_position_statistics.csv
│   ├── opening_strategy_rankings.csv
│   ├── possible_answers.csv
│   └── possible_answers_by_position.csv
└── raw/
    └── words.csv
results/
├── letter_position_visual_deck.html
scripts/
├── compare_opening_strategies.py
├── create_visual_deck.py
├── letter_position_statistics.py
└── sort.py
requirements.txt
```
