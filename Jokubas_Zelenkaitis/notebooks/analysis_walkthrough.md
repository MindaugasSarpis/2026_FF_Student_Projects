# Analysis walkthrough and dashboard guide

## What the baseline project does

The baseline research model uses quarterly macroeconomic indicators and NBER historical recession dates to predict a recession occurring in the next four quarters. See `src/run_analysis.py` for the full implementation and `results/analysis_report.md` for measured historical results and limitations.

## Expanded historical indicator set

The Streamlit dashboard derives and plots additional variables from columns already included in `data/us_macro_quarterly.csv`:

- Real consumption growth year over year.
- Real private investment growth year over year.
- Real government spending growth year over year.
- Real disposable personal income growth year over year.
- M1 money growth year over year.
- Real interest rate.
- Population growth year over year.

These variables increase the breadth of the exploratory analysis. They are kept separate from the predictors in the committed baseline model, so the existing model metrics remain unchanged.

## Refreshing recent data

Run `python src/update_fred_data.py` or use the button on the dashboard's **Latest FRED data** page. The updater downloads ten FRED series into `data/fred_extended_monthly.csv`. It records the retrieval timestamp and coverage in `data/fred_refresh_metadata.json`.

The extended dataset is monthly, whereas the baseline training data are quarterly. The two data products are intentionally shown separately. The FRED dataset is refreshed from public FRED CSV endpoints and requires internet access at refresh time.

## Starting the local dashboard

From the project root:

```bash
pip install -r requirements.txt
streamlit run app.py
```

Open `http://localhost:8501` in your browser. The app is local to your computer. It is not deployed publicly.
