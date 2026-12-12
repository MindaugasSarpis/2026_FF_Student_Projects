# Data sources and coverage

## Bundled historical training dataset

- `us_macro_quarterly.csv`: U.S. macrodata sample distributed with Statsmodels, 203 quarterly rows, 1959 Q1–2009 Q3. Source compilation accessed 2009-12-15. It is not current data.
- `nber_recession_dates.csv`: NBER U.S. business-cycle peaks and troughs. A recession starts in the month after the peak and continues through the trough.

## Current-release snapshot (updated for releases available by 2026-12-13)

The current files are a compact, explicitly dated teaching snapshot—not a continuously updating feed:

- `current_macro_snapshot.csv`: selected key statistics and source/release dates.
- `current_gdp_growth.csv`: quarterly real GDP growth rates reported in the BEA 2026 Q3 second-estimate release (published 2026-11-25).
- `current_cpi_monthly.csv`: monthly CPI-U percentage changes transcribed from the BLS November 2026 CPI release chart (published 2026-12-10).
- `current_treasury_yields.csv`: 3-month, 2-year and 10-year constant-maturity Treasury rates from the Federal Reserve H.15 release dated 2026-12-11; latest observations in the table are for 2026-12-10. The 10y–2y spread is calculated from the two yields.
- `current_conclusions.json`: short scenario assessment based on the cited releases.

Primary references:

1. BEA, [GDP Q3 2026 second estimate](https://www.bea.gov/news/2026/gdp-second-estimate-and-corporate-profits-3rd-quarter-2026/).
2. BLS, [Employment Situation, November 2026](https://www.bls.gov/news.release/empsit.nr0.htm).
3. BLS, [CPI, November 2026](https://www.bls.gov/news.release/pdf/cpi.pdf).
4. Federal Reserve, [H.15 Selected Interest Rates, 2026-12-11](https://www.federalreserve.gov/releases/H15/).
5. Federal Reserve, [FOMC statement, 2026-12-09](https://www.federalreserve.gov/newsevents/pressreleases/monetary20261209a.htm).
6. U.S. Census Bureau, [Monthly Retail Trade, October 2026](https://www.census.gov/retail/sales.html).
7. Statsmodels, [United States Macroeconomic data](https://www.statsmodels.org/stable/datasets/generated/macrodata.html).
8. NBER, [U.S. business-cycle expansions and contractions](https://www.nber.org/research/data/us-business-cycle-expansions-and-contractions).

**Important:** indicators have different observation periods and publication dates. The snapshot reports each period separately. It is not a real-time synchronous dataset. Some values are estimates and may be revised. The current snapshot is descriptive and is not used to fit or score the historical recession model.


## Long-run chart extension (refreshed locally from FRED)

The first two existing charts are regenerated from a separate extended chart panel. Run `python src/refresh_plot_history.py` to retrieve the following public FRED series from 1959 onward (the endpoint requires internet access but no API key):

- `GDPC1` — Real Gross Domestic Product, quarterly, seasonally adjusted annual rate, sourced from the U.S. Bureau of Economic Analysis.
- `UNRATE` — Civilian unemployment rate, monthly, seasonally adjusted, sourced from the U.S. Bureau of Labor Statistics.
- `CPIAUCSL` — CPI for All Urban Consumers, monthly, seasonally adjusted, sourced from the U.S. Bureau of Labor Statistics.
- `TB3MS` — 3-month Treasury bill secondary-market rate, monthly, not seasonally adjusted, sourced from the Federal Reserve Board.
- `USREC` — NBER-based U.S. recession indicator, monthly.

Monthly values are averaged within each calendar quarter. GDP growth is calculated as the annualized quarter-over-quarter log change; CPI inflation is calculated as the year-over-year log change in quarterly-average CPI. Recession shading is built from contiguous monthly `USREC=1` periods. The extended chart panel is not used to retrain the historical model.

Series pages: [GDPC1](https://fred.stlouisfed.org/series/GDPC1), [UNRATE](https://fred.stlouisfed.org/series/UNRATE), [CPIAUCSL](https://fred.stlouisfed.org/series/CPIAUCSL), [TB3MS](https://fred.stlouisfed.org/series/TB3MS), [USREC](https://fred.stlouisfed.org/series/USREC). Public CSV download endpoint: https://fred.stlouisfed.org/graph/fredgraph.csv

**Latest-date rule:** the chart panel ends at the latest quarter for which GDP, unemployment, CPI and the 3-month Treasury series are all available. As of 13 December 2026, FRED reports GDP through 2026 Q3 (released 25 November 2026). Thus, 2026 Q4 should not be plotted before its release.
