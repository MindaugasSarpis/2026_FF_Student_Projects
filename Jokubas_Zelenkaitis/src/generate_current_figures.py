"""Regenerate the current-release charts from bundled CSV inputs."""
from pathlib import Path
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
ROOT=Path(__file__).resolve().parents[1]; DATA=ROOT/'data'; OUT=ROOT/'results'; OUT.mkdir(exist_ok=True)
gdp=pd.read_csv(DATA/'current_gdp_growth.csv'); cpi=pd.read_csv(DATA/'current_cpi_monthly.csv'); yields=pd.read_csv(DATA/'current_treasury_yields.csv',parse_dates=['date'])
plt.style.use('seaborn-v0_8-whitegrid')
fig,ax=plt.subplots(figsize=(10,4.8)); ax.plot(gdp.quarter,gdp.real_gdp_growth_saar,marker='o',linewidth=2); ax.axhline(0,color='black',linewidth=.8); ax.set(title='U.S. real GDP growth · 2025 Q2–2026 Q3',ylabel='Percent, seasonally adjusted annual rate',xlabel='Quarter'); fig.tight_layout(); fig.savefig(OUT/'08_current_gdp_growth.png',dpi=180); plt.close(fig)
fig,ax=plt.subplots(figsize=(10,4.8)); ax.bar(cpi.month,cpi.cpi_monthly_change_sa); ax.axhline(0,color='black',linewidth=.8); ax.set(title='U.S. CPI monthly change · Dec 2025–Nov 2026',ylabel='Percent, seasonally adjusted',xlabel='Month'); ax.tick_params(axis='x',rotation=40); fig.tight_layout(); fig.savefig(OUT/'09_current_cpi_monthly_change.png',dpi=180); plt.close(fig)
fig,ax=plt.subplots(figsize=(10,4.8)); ax.plot(yields.date,yields.three_month_yield,marker='o',label='3-month'); ax.plot(yields.date,yields.two_year_yield,marker='o',label='2-year'); ax.plot(yields.date,yields.ten_year_yield,marker='o',label='10-year'); ax.set(title='U.S. Treasury yields · Dec 4–10, 2026',ylabel='Percent per annum',xlabel='Date'); ax.legend(); fig.tight_layout(); fig.savefig(OUT/'10_current_treasury_yields.png',dpi=180); plt.close(fig)
fig,ax=plt.subplots(figsize=(10,4.4)); ax.plot(yields.date,yields.ten_year_minus_two_year,marker='o',linewidth=2); ax.axhline(0,color='firebrick',linestyle='--',label='Inversion threshold'); ax.set(title='10-year minus 2-year Treasury spread · Dec 4–10, 2026',ylabel='Percentage points',xlabel='Date'); ax.legend(); fig.tight_layout(); fig.savefig(OUT/'11_current_yield_spread.png',dpi=180); plt.close(fig)
print('Generated 4 current-release figures in results/.')
