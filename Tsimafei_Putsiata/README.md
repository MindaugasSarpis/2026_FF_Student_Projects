# Wordle Answer Research

This project explores ways to improve Wordle guessing strategies. Its current data-processing script filters a word list to create a set of five-letter candidate answers.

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
```

The script reads `data/raw/words.csv`, keeps entries containing exactly five lowercase English letters, and writes the results to `data/processed/possible_answers.csv`.

## Project structure

```text
data/
├── processed/
│   └── possible_answers.csv
└── raw/
    └── words.csv
scripts/
└── sort.py
requirements.txt
```
