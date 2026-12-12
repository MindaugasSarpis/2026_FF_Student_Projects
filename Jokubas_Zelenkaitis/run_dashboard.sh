#!/usr/bin/env bash
set -e
cd "$(dirname "$0")"
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
if [ ! -f "data/fred_extended_quarterly.csv" ]; then
  python src/refresh_plot_history.py
fi
streamlit run app.py
