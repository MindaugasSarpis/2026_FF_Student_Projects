# Economic Crisis Prediction — Local Dashboard

## Research question

Can macroeconomic indicators help identify the risk of a U.S. recession? This project combines (1) a historical logistic-regression experiment and (2) a small local dashboard with a separately sourced snapshot of recent U.S. economic releases.



## Project contents

```text
Jokubas\\\_Zelenkaitis/
├── README.md
├── app.py
├── requirements.txt
├── run\\\_dashboard.bat
├── run\\\_dashboard.sh
├── refresh\\\_graphs.bat
├── .gitignore
├── data/
├── notebooks/
├── src/
├── tests/
└── results/
Run the dashboard locally

Python 3.10 or newer is recommended.

### Windows PowerShell

```powershell
py -3 -m venv .venv
.venv\\\\Scripts\\\\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
streamlit run app.py
```

Or double-click `run\\\_dashboard.bat`.

### macOS / Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
streamlit run app.py
```

Or run `./run\\\_dashboard.sh`.

The browser opens at `http://localhost:8501`. The site runs on your computer; it is not publicly hosted.

## Dashboard pages

1. **Overview:** latest available GDP, unemployment, CPI, yield spread and Fed target-rate indicators; two populated charts; concise supporting and warning signals.
2. **Current indicators:** recent GDP and CPI charts, Treasury yields and the 10-year/2-year spread, a sourced data table, and downloadable CSV files.
3. **Historical data:** compare up to 13 derived quarterly indicators across 1959 Q1–2009 Q3, with NBER recession shading.
4. **Model \& predictions:** chronological holdout metrics, historical predicted-versus-realized risk, model coefficients, threshold sensitivity and qualitative 2027 scenarios.
5. **About \& sources:** methodology, data vintages, references and limitations.

## Current-data conclusions and scenarios

See `results/current\\\_conclusions.md` or the **Model \& predictions** page. In brief, the latest sourced indicators favour continued expansion over an immediate recession, but inflation, recent Fed tightening and soft November payrolls are downside risks. Three 2027 scenarios (baseline, downside and upside) are provided, with their evidence and uncertainty stated.

**No current numerical recession probability is claimed.** The stored logistic-regression model uses the old 1959–2009 quarterly sample and has not been retrained or validated on 2026 data. A numeric 2027 probability from that model would be misleading.

## Historical model design and measured results

* Forecast origin: quarter *t*.
* Target: whether an NBER-dated recession occurs in any of the following four quarters.
* Forecast origins already in recession are excluded.
* Predictors: annualized quarterly real GDP growth, year-on-year GDP growth, unemployment rate, year-on-year unemployment change, year-on-year CPI inflation and 3-month Treasury bill rate.
* Chronological 80/20 split; rows are not shuffled.

The test window is 1999 Q1–2007 Q4 (33 observations, 8 positive forward recession windows). The stored results are ROC AUC 0.855, average precision 0.704, and Brier score 0.181. The prior-rate benchmark average precision is 0.242 and Brier score 0.192. At the conventional 0.50 threshold the model predicts no positive test cases; therefore it misses the recession-warning windows. Interpret the metrics cautiously because the holdout is small and the data are revised historical values.

## Extend the first two graphs through the latest available data

The original model dataset ends in 2009 Q3. Do not append current observations to the model-training file: doing so would change the historical experiment and its evaluation results. Instead, refresh a separate chart dataset from FRED.

Run these commands in order (an internet connection is required for the first command):

```bash
python src/refresh\\\_plot\\\_history.py
python src/run\\\_analysis.py
python -m unittest discover -s tests -v
```

On Windows, you can instead double-click `refresh\\\_graphs.bat`; it creates/activates the local environment, installs the requirements, downloads the FRED data, and regenerates the same two chart files.

The first command downloads `GDPC1`, `UNRATE`, `CPIAUCSL`, `TB3MS` and `USREC` from FRED and creates `data/fred\\\_extended\\\_quarterly.csv` plus its recession intervals and metadata. The second command regenerates the **same existing** `results/01\\\_gdp\\\_growth\\\_and\\\_recessions.png` and `results/02\\\_macro\\\_indicators.png`; it does not add more charts. Figures 03–07 remain historical model diagnostics from the original 1959–2009 model sample. After a successful refresh, commit `data/fred\\\_extended\\\_quarterly.csv`, `data/fred\\\_extended\\\_recession\\\_dates.csv`, `data/fred\\\_plot\\\_history\\\_metadata.json`, and the two regenerated PNGs so the updated charts are included in your GitHub submission.

Use `python src/run\\\_analysis.py --refresh-plot-data` to force a fresh download and regenerate the two graphs in one command. FRED revises historical observations, so the precise values can change between downloads. The last point is the latest quarter for which all four plotted series are available; as of 13 December 2026, the latest published GDP quarter is 2026 Q3. GDP Q4 2026 cannot appear before it is released.

The dashboard Historical data page reads this same refreshed file. Restart the dashboard after downloading it. If the file is absent, the page displays the refresh command instead of pretending that the 2009 data are current.

The unit tests verify historical model data/labels, current snapshot values, chart inputs and the date/frequency handling in the FRED chart-extension code.

## Optional wider monthly FRED download

`python src/update\\\_fred\\\_data.py` downloads a broader monthly set of FRED series when an internet connection is available. It writes `data/fred\\\_extended\\\_monthly.csv` and `data/fred\\\_refresh\\\_metadata.json`. This optional dataset is separate from the chart extension, historical quarterly model and bundled current-release snapshot. It does not automatically retrain the historical model.

## References

Full data provenance and source URLs are in `data/SOURCES.md`. Key sources include Statsmodels/FRED historical macrodata, NBER business-cycle dates, BEA GDP, BLS CPI and employment releases, the Federal Reserve H.15 and FOMC statements, and U.S. Census retail sales.

