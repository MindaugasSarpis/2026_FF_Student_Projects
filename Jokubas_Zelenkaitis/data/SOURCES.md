# Data sources and series notes

## Bundled quarterly dataset

`us_macro_quarterly.csv` is the US macroeconomic dataset distributed with the Python `statsmodels` package (`statsmodels.datasets.macrodata`). It contains 203 quarterly observations from 1959 Q1 through 2009 Q3. It includes real GDP, real consumption, real investment, real government spending, real disposable personal income, CPI, M1, the 3-month Treasury bill rate, unemployment, population, inflation and real interest rate.

Documentation: https://www.statsmodels.org/stable/datasets/generated/macrodata.html

The project derives additional growth rates from these original columns. These are calculations from the supplied data, not separately downloaded observations.

## Recession chronology

`nber_recession_dates.csv` records NBER business-cycle peak and trough months. The peak month is the final month of an expansion; the contraction begins in the following month and ends in the trough month.

Source: https://www.nber.org/research/business-cycle-dating

The file includes the February 2020 peak and April 2020 trough. This does not extend the bundled quarterly macroeconomic observations beyond 2009 Q3; it maintains the full chronology for reference and for the optional recent FRED feed.

## Optional expanded monthly FRED dataset

Run `python src/update_fred_data.py` or use the button in the local dashboard to download `fred_extended_monthly.csv`. This dataset is generated on the user's computer at retrieval time and is not included in the repository by default. It uses FRED's public CSV graph endpoint and does not require an API key.

| FRED series | Description | Frequency in downloaded file | Source |
|---|---|---|---|
| `USREC` | NBER-based US recession indicator | Monthly | https://fred.stlouisfed.org/series/USREC |
| `UNRATE` | Civilian unemployment rate | Monthly | https://fred.stlouisfed.org/series/UNRATE |
| `CPIAUCSL` | CPI for all urban consumers | Monthly | https://fred.stlouisfed.org/series/CPIAUCSL |
| `INDPRO` | Industrial production index | Monthly | https://fred.stlouisfed.org/series/INDPRO |
| `FEDFUNDS` | Effective federal funds rate | Monthly | https://fred.stlouisfed.org/series/FEDFUNDS |
| `TB3MS` | 3-month Treasury bill rate | Monthly | https://fred.stlouisfed.org/series/TB3MS |
| `T10Y2Y` | 10-year Treasury minus 2-year Treasury spread | Daily observations averaged to month | https://fred.stlouisfed.org/series/T10Y2Y |
| `PAYEMS` | Total nonfarm payroll employment | Monthly | https://fred.stlouisfed.org/series/PAYEMS |
| `M2SL` | M2 money stock | Monthly | https://fred.stlouisfed.org/series/M2SL |
| `RSAFS` | Advance retail sales: retail and food services | Monthly | https://fred.stlouisfed.org/series/RSAFS |

FRED may revise historical observations. The retrieved file records a retrieval timestamp in `fred_refresh_metadata.json`. The monthly FRED data are deliberately kept separate from the bundled quarterly training sample because frequencies, publication timing and data vintages differ.
