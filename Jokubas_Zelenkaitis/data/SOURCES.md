# Data sources and provenance

## 2026 release snapshot (bundled)

The project contains current-release observations that were available by **14 December 2026**. For Cleveland Fed figures the page provides an access date only. The release date is left blank. Each row in `current_macro_snapshot.csv` records the observation period, publication date when available, source URL and a note on units or caveats. Different series have different latest available periods; the file is a release snapshot, not a synchronized real-time panel.

- **GDP:** U.S. Bureau of Economic Analysis, Q3 2026 second estimate, released 25 November 2026. Latest quarter available by the cutoff is Q3; Q4 is not yet a published observation. https://www.bea.gov/news/2026/gdp-second-estimate-and-corporate-profits-3rd-quarter-2026
- **Personal income and spending:** BEA, October 2026, released 25 November 2026. https://www.bea.gov/news/2026/personal-income-and-outlays-october-2026
- **Employment:** U.S. Bureau of Labor Statistics, November 2026 Employment Situation, released 4 December 2026. https://www.bls.gov/news.release/empsit.nr0.htm
- **CPI:** BLS, November 2026 CPI release, published 10 December 2026. The chart uses monthly changes in CPIAUCSL and CPILFESL from January to November. Annual changes use CPIAUCNS. October lacks a year-earlier comparison. https://www.bls.gov/news.release/cpi.htm
- **Real earnings:** BLS, November 2026 real earnings, released 10 December 2026. https://www.bls.gov/news.release/realer.nr0.htm
- **Productivity and unit labour costs:** BLS, Q3 2026, released 8 December 2026. https://www.bls.gov/news.release/prod2.nr0.htm
- **Daily par yields** through 14 December from [Treasury](https://home.treasury.gov/resource-center/data-chart-center/interest-rates/TextView?type=daily_treasury_yield_curve&field_tdr_date_value=2026). Effective funds rate through 11 December from [EFFR](https://fred.stlouisfed.org/series/EFFR). GDP history uses [A191RL1Q225SBEA](https://fred.stlouisfed.org/series/A191RL1Q225SBEA). Older GDP rows are revised series values with no vintage date.
- **Monetary policy:** Federal Reserve FOMC statement, 9 December 2026. https://www.federalreserve.gov/newsevents/pressreleases/monetary20261209a.htm
- **FOMC projections:** December 9, 2026 Summary of Economic Projections. 2027 median GDP growth = 2.5%; median PCE inflation = 2.4%. https://www.federalreserve.gov/monetarypolicy/fomcprojtabl20261209.htm
- **Retail sales:** U.S. Census Bureau, October 2026 advance estimate, released 17 November 2026. The estimate's 90% confidence interval includes zero and nominal sales are not price-adjusted. https://www.census.gov/retail/sales.html
- **Cleveland Fed recession-risk estimate:** November 2026 one-year yield-curve probability (13.2%) and predicted GDP growth (2.9%). https://www.clevelandfed.org/indicators-and-data/yield-curve-and-predicted-gdp-growth
- **New York Fed recession-risk estimate:** Treasury-spread model, updated 4 December 2026; forecast through November 2027 using data through November 2026. https://www.newyorkfed.org/medialibrary/media/research/capital_markets/Prob_Rec.pdf

## Long-run series for the first two figures and Historical Data page

These are downloaded by `src/refresh_plot_history.py` from the public FRED graph CSV endpoint (no API key). The script is designed to retrieve the latest observations available when the user runs it. It saves the complete quarterly panel, monthly panel, recession intervals and retrieval metadata under `data/`. The chart data are revised historical series, not ALFRED real-time vintages.

Core series: `GDPC1` (real GDP), `UNRATE` (unemployment), `CPIAUCSL` (CPI), `TB3MS` (3-month Treasury bill), `USREC` (NBER-based recession indicator). Additional series: `FEDFUNDS`, `GS2`, `GS10`, `T10Y2Y`, `INDPRO`, `PAYEMS`, `RSAFS`, `M2SL`, `PCEC96`, and `DSPIC96`.

FRED: https://fred.stlouisfed.org/

## Historical course-model dataset

`us_macro_quarterly.csv` is the Statsmodels U.S. macroeconomic teaching dataset (1959 Q1–2009 Q3). `nber_recession_dates.csv` provides historical cycle dates, based on the NBER chronology. This old sample is retained so the original course experiment remains reproducible; it is not used to calculate the 2026 recession-risk conclusion.

- Statsmodels macrodata documentation: https://www.statsmodels.org/stable/datasets/generated/macrodata.html
- NBER business-cycle dates: https://www.nber.org/research/data/us-business-cycle-expansions-and-contractions
