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
