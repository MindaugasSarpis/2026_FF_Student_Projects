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
python scripts/create_visual_deck.py
```

The sorting script reads `data/raw/words.csv` and keeps entries containing exactly five lowercase English letters. It writes two CSV files to `data/processed/`:

- `data/processed/possible_answers.csv` contains the filtered words.
- `data/processed/possible_answers_by_position.csv` contains one letter per column, with numeric headers `1` through `5` for the letter positions. For example, `break` is written as `b,r,e,a,k`.

The statistics script reads `data/processed/possible_answers_by_position.csv`, counts each letter at each position, and writes counts and percentages to `data/processed/letter_position_statistics.csv`. It includes all letters from `a` to `z`, including letters with zero occurrences at a position.

The visual-deck script turns those statistics into `results/letter_position_visual_deck.html`, a self-contained, interactive HTML presentation with top-five summaries and larger frequency charts of the top 10 letters for each position. Open it in a browser; use the arrow buttons or keyboard arrow keys to navigate, or print it to PDF.

## Project structure

```text
data/
├── processed/
│   ├── letter_position_statistics.csv
│   ├── possible_answers.csv
│   └── possible_answers_by_position.csv
└── raw/
    └── words.csv
results/
├── letter_position_visual_deck.html
scripts/
├── create_visual_deck.py
├── letter_position_statistics.py
└── sort.py
requirements.txt
```
