# Economic Crisis Prediction — Local Dashboard

## Research question

Can macroeconomic indicators help identify the risk of a U.S. recession? This project combines (1) a historical logistic-regression experiment and (2) a small local dashboard with a separately sourced snapshot of recent U.S. economic releases.

This is a student research project, not an official economic forecast or an investment tool.

## Why the dashboard is now populated

The app no longer relies on clicking a refresh button just to see data. The ZIP/repository includes the CSV files used by each current chart. The app loads those files locally, so the charts appear offline as soon as the dependencies are installed.

There are two deliberately separate data windows:

- **Historical modelling sample:** 203 quarterly observations from 1959 Q1 to 2009 Q3 (`data/us_macro_quarterly.csv`) with NBER recession dates (`data/nber_recession_dates.csv`).
- **Recent economic snapshot:** selected official releases available by 13 December 2026. These include GDP through 2026 Q3, CPI through November 2026, employment through November 2026, retail sales through October 2026 and Treasury yields through 10 December 2026.

The recent snapshot is not a continuous, synchronized real-time panel. Each chart/table labels its observation period and source release date.

## Project contents

```text
Name_Lastname/
├── README.md
├── app.py
├── requirements.txt
├── run_dashboard.bat
├── run_dashboard.sh
├── .gitignore
├── data/
│   ├── SOURCES.md
│   ├── us_macro_quarterly.csv
│   ├── nber_recession_dates.csv
│   ├── current_macro_snapshot.csv
│   ├── current_gdp_growth.csv
│   ├── current_cpi_monthly.csv
│   ├── current_treasury_yields.csv
│   └── current_conclusions.json
├── notebooks/
│   └── analysis_walkthrough.md
├── src/
│   ├── dashboard_data.py
│   ├── download_data.py
│   ├── generate_current_figures.py
│   ├── run_analysis.py
│   └── update_fred_data.py
├── tests/
│   ├── test_analysis.py
│   ├── test_dashboard_data.py
│   └── test_current_dashboard_assets.py
└── results/
    ├── 01–07 historical/model figures (.png)
    ├── 08_current_gdp_growth.png
    ├── 09_current_cpi_monthly_change.png
    ├── 10_current_treasury_yields.png
    ├── 11_current_yield_spread.png
    ├── analysis_report.md
    ├── current_conclusions.md
    ├── metrics.json
    ├── test_predictions.csv
    ├── model_coefficients.csv
    ├── classification_report.csv
    └── threshold_sensitivity.csv
```

## Run the dashboard locally

Python 3.10 or newer is recommended.

### Windows PowerShell

```powershell
py -3 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
streamlit run app.py
```

Or double-click `run_dashboard.bat`.

### macOS / Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
streamlit run app.py
```

Or run `./run_dashboard.sh`.

The browser opens at `http://localhost:8501`. The site runs on your computer; it is not publicly hosted.

## Dashboard pages

1. **Overview:** latest available GDP, unemployment, CPI, yield spread and Fed target-rate indicators; two populated charts; concise supporting and warning signals.
2. **Current indicators:** recent GDP and CPI charts, Treasury yields and the 10-year/2-year spread, a sourced data table, and downloadable CSV files.
3. **Historical data:** compare up to 13 derived quarterly indicators across 1959 Q1–2009 Q3, with NBER recession shading.
4. **Model & predictions:** chronological holdout metrics, historical predicted-versus-realized risk, model coefficients, threshold sensitivity and qualitative 2027 scenarios.
5. **About & sources:** methodology, data vintages, references and limitations.

## Current-data conclusions and scenarios

See `results/current_conclusions.md` or the **Model & predictions** page. In brief, the latest sourced indicators favour continued expansion over an immediate recession, but inflation, recent Fed tightening and soft November payrolls are downside risks. Three 2027 scenarios (baseline, downside and upside) are provided, with their evidence and uncertainty stated.

**No current numerical recession probability is claimed.** The stored logistic-regression model uses the old 1959–2009 quarterly sample and has not been retrained or validated on 2026 data. A numeric 2027 probability from that model would be misleading.

## Historical model design and measured results

- Forecast origin: quarter *t*.
- Target: whether an NBER-dated recession occurs in any of the following four quarters.
- Forecast origins already in recession are excluded.
- Predictors: annualized quarterly real GDP growth, year-on-year GDP growth, unemployment rate, year-on-year unemployment change, year-on-year CPI inflation and 3-month Treasury bill rate.
- Chronological 80/20 split; rows are not shuffled.

The test window is 1999 Q1–2007 Q4 (33 observations, 8 positive forward recession windows). The stored results are ROC AUC 0.855, average precision 0.704, and Brier score 0.181. The prior-rate benchmark average precision is 0.242 and Brier score 0.192. At the conventional 0.50 threshold the model predicts no positive test cases; therefore it misses the recession-warning windows. Interpret the metrics cautiously because the holdout is small and the data are revised historical values.

## Regenerate outputs and run tests

```bash
python src/run_analysis.py
python src/generate_current_figures.py
python -m unittest discover -s tests -v
```

The unit tests verify historical data/labels, current snapshot values, source links, chart inputs and generated current chart files.

## Optional wider FRED download

`python src/update_fred_data.py` downloads a broader monthly set of FRED series when an internet connection is available. It writes `data/fred_extended_monthly.csv` and `data/fred_refresh_metadata.json`. This optional dataset is separate from both the historical quarterly model and the bundled current-release snapshot. It does not automatically retrain the historical model.

## References

Full data provenance and source URLs are in `data/SOURCES.md`. Key sources include Statsmodels/FRED historical macrodata, NBER business-cycle dates, BEA GDP, BLS CPI and employment releases, the Federal Reserve H.15 and FOMC statements, and U.S. Census retail sales.
