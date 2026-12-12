# Can We See a Recession Coming? — Economic Crisis Prediction Dashboard

## Project summary

This project explores whether U.S. macroeconomic indicators can help identify elevated recession risk. It combines a reproducible historical logistic-regression exercise with a simple local website for exploring economic indicators and model diagnostics.

**Research question:** Can quarterly U.S. macroeconomic indicators predict an NBER-dated recession occurring in the following four quarters (12 months)?

The project is a teaching exercise, not an official recession forecast or investment tool.

## What is included

- **Historical data:** 203 quarterly observations from 1959 Q1 to 2009 Q3, with GDP, consumption, investment, government spending, disposable income, CPI, M1, Treasury bill rate, unemployment, population, inflation and real interest rate.
- **Additional derived indicators:** GDP, consumption, investment, government spending, disposable income, M1 and population growth rates; unemployment changes; CPI inflation; and the real interest rate.
- **Optional expanded recent dataset:** a downloader for ten monthly FRED series, including unemployment, CPI, industrial production, policy rates, the yield-curve spread, payroll employment, M2, retail sales and the NBER-based recession indicator.
- **Prediction analysis:** logistic regression, chronological holdout evaluation, threshold sensitivity and seven output figures.
- **Local website:** an interactive Streamlit dashboard with overview cards, interactive charts, model diagnostics, CSV downloads and an optional FRED data refresh button.

## Important data coverage note

The bundled quarterly teaching dataset ends at **2009 Q3**. It is not a current dataset and does not include the 2020 or later macroeconomic observations. The NBER chronology file includes the February–April 2020 recession dates, but that does not create missing quarterly macroeconomic observations.

To obtain more recent observations, use the dashboard's **Latest FRED data** page and click **Download / refresh latest FRED data**, or run:

```bash
python src/update_fred_data.py
```

This downloads `data/fred_extended_monthly.csv` and writes `data/fred_refresh_metadata.json`. It requires an internet connection and does not require an API key. The expanded monthly series are shown separately in the dashboard; they are not silently merged into or used to retrain the historical quarterly model. This separation avoids mixing different frequencies and data vintages.

## Folder structure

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
│   └── nber_recession_dates.csv
├── notebooks/
│   └── analysis_walkthrough.md
├── src/
│   ├── dashboard_data.py
│   ├── download_data.py
│   ├── run_analysis.py
│   └── update_fred_data.py
├── tests/
│   ├── test_analysis.py
│   └── test_dashboard_data.py
└── results/
    ├── seven PNG figures
    ├── analysis_report.md
    ├── metrics.json
    ├── test_predictions.csv
    ├── model_coefficients.csv
    ├── classification_report.csv
    └── threshold_sensitivity.csv
```

## Run the analysis

Use Python 3.10 or newer.

### Windows PowerShell

```powershell
py -3 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
python src/run_analysis.py
python -m unittest discover -s tests -v
```

### macOS / Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
python src/run_analysis.py
python -m unittest discover -s tests -v
```

The analysis reads the bundled data and writes charts and metrics into `results/`.

## Run the local website

After installing requirements, from the project root run:

```bash
streamlit run app.py
```

Streamlit will start a local server and normally open the dashboard in your browser at:

`http://localhost:8501`

On Windows, you can alternatively double-click `run_dashboard.bat`. It creates a virtual environment if needed, installs dependencies and starts the dashboard. On macOS/Linux, run `./run_dashboard.sh`.

The website runs on your own computer. It does not publish the dashboard to the internet. The historical pages work offline; only the optional FRED refresh requires an internet connection.

## Dashboard pages

1. **Overview:** historical GDP growth, recession shading, latest bundled values, and growth in consumption, investment, government spending and disposable income.
2. **Economic indicators:** choose and compare up to 13 derived/observed quarterly indicators and download the table as CSV.
3. **Model performance:** holdout metrics, predicted probabilities, coefficients, threshold sensitivity and test predictions.
4. **Latest FRED data:** optional download and interactive plots for ten monthly indicators. The downloaded data is cached locally.
5. **About & sources:** methodology, data definitions and source links.

## Model design

- Unit of analysis: U.S. quarter.
- Forecast origin: quarter t.
- Target: 1 if an NBER-dated recession occurs in any of the following four quarters; 0 otherwise.
- Forecast origins already in recession are excluded.
- The final four quarters are excluded because their complete forward outcome is not known in the bundled sample.
- Predictors in the original fitted model: annualized quarterly real GDP growth, year-on-year GDP growth, unemployment rate, year-on-year unemployment change, year-on-year CPI inflation and the 3-month Treasury bill rate.
- A chronological 80/20 split is used; observations are not randomly shuffled.
- The model pipeline imputes missing values, standardizes predictors and fits logistic regression using the training portion only.

Additional quarterly variables are explored in the website but are not added to the stored baseline model. The optional monthly FRED dataset is also kept separate from the training dataset. This makes the original evaluation results reproducible and avoids claiming that refreshed monthly data have been used to refit a quarterly model.

## Stored baseline results

The committed `results/metrics.json` and `results/analysis_report.md` describe the baseline run using the bundled sample. The evaluation window is 1999 Q1–2007 Q4 with 33 observations, 8 positive forward recession windows, ROC AUC 0.855, average precision 0.704 and Brier score 0.181. The 0.50 threshold misses all positive cases in this test set; see `threshold_sensitivity.csv` for the trade-off at other fixed thresholds.

These metrics are based on a small historical sample with revised data. They should not be presented as evidence of current predictive accuracy.

## References

- Statsmodels macrodata documentation: https://www.statsmodels.org/stable/datasets/generated/macrodata.html
- NBER Business Cycle Dating: https://www.nber.org/research/business-cycle-dating
- FRED: https://fred.stlouisfed.org/
- Series details and definitions are listed in `data/SOURCES.md`.

## Before submitting

1. Rename the outer folder using the course's `Name_Lastname` ASCII naming rule.
2. Keep the whole project folder inside your own fork of `2026_FF_Student_Projects`.
3. Run the analysis and tests on your computer.
4. Start the dashboard and check that all pages load.
5. Optionally refresh the FRED monthly data and include the downloaded CSV and metadata if you want to commit that snapshot. Do not commit credentials.
6. Commit and push only your student folder, then update the existing pull request or open a new one as instructed by the lecturer. If you have refreshed FRED data, decide whether to commit `data/fred_extended_monthly.csv` and `data/fred_refresh_metadata.json` as a reproducible snapshot.
