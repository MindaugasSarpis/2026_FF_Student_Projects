"""Local, offline-first U.S. economic dashboard. Run: streamlit run app.py"""
from __future__ import annotations
import sys
from pathlib import Path
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/'src'))
from dashboard_data import (INDICATORS, METRICS_PATH, RESULTS_DIR, load_historical_data,
    load_json, latest_summary, load_current_assets)

st.set_page_config(page_title='Economic Crisis Monitor',page_icon='📊',layout='wide')
st.markdown("""<style>
.block-container{max-width:1450px;padding-top:1.6rem;padding-bottom:3rem}
[data-testid="stAppViewContainer"]{background:#f5f7fb}
[data-testid="stSidebar"]{background:#132238}
[data-testid="stSidebar"] *{color:#eef4fc!important}
.hero{background:linear-gradient(120deg,#10233f,#24527e);color:white;padding:1.5rem 1.8rem;border-radius:16px;margin-bottom:1.1rem}
.hero h1{color:white;margin:0 0 .35rem 0;font-size:2rem}.hero p{color:#d8e6f4;margin:0}
.section{font-size:1.12rem;font-weight:750;color:#18263c;margin:.6rem 0 .8rem}
.note{color:#68788e;font-size:.86rem}
div[data-testid="stMetric"]{background:white;border:1px solid #e4eaf2;border-radius:12px;padding:12px}
</style>""",unsafe_allow_html=True)

@st.cache_data
def get_all_data():
    hist, recessions=load_historical_data()
    snapshot,gdp,cpi,yields,conclusions=load_current_assets()
    return hist,recessions,snapshot,gdp,cpi,yields,conclusions

try:
    historical,recessions,snapshot,gdp,cpi,yields,conclusions=get_all_data()
except Exception as exc:
    st.error(f'Data could not be loaded: {exc}')
    st.stop()
metrics=load_json(METRICS_PATH,{})
pred_path=RESULTS_DIR/'test_predictions.csv'
coef_path=RESULTS_DIR/'model_coefficients.csv'
thresh_path=RESULTS_DIR/'threshold_sensitivity.csv'

def chart_style(fig,height=360):
    fig.update_layout(height=height,margin=dict(l=12,r=12,t=52,b=12),paper_bgcolor='white',plot_bgcolor='white',
        font=dict(family='Arial',color='#34445a',size=12),title=dict(font=dict(size=16,color='#18263c'),x=.02),
        hovermode='x unified',legend=dict(orientation='h',y=1.02,x=0),xaxis=dict(showgrid=False),
        yaxis=dict(gridcolor='#edf1f6'))
    return fig

def recession_bands(fig):
    for r in recessions.itertuples(index=False):
        start=r.nber_peak_month+pd.offsets.MonthBegin(1)
        end=r.nber_trough_month+pd.offsets.MonthEnd(0)
        fig.add_vrect(x0=start,x1=end,fillcolor='#94a3b8',opacity=.16,line_width=0,layer='below')
    return fig

with st.sidebar:
    st.markdown('## 📊 Economic Crisis Monitor')
    st.caption('U.S. macroeconomic indicators and recession research')
    page=st.radio('PAGES',['Overview','Current indicators','Historical data','Model & predictions','About & sources'])
    st.divider()
    st.markdown('**Current snapshot**')
    st.write('Official releases available by 13 Dec 2026')
    latest_historical_quarter = historical.index.max().to_period('Q')
    st.caption(f'Core chart data: 1959 Q1–{latest_historical_quarter}')
    st.caption('Model validation sample remains historical (through 2009 Q3).')

st.markdown('<div class="hero"><h1>Can we see a recession coming?</h1><p>Real economic releases, historical recession patterns and transparent model diagnostics.</p></div>',unsafe_allow_html=True)

if page=='Overview':
    st.markdown('<div class="section">United States — latest available indicators</div>',unsafe_allow_html=True)
    a,b,c,d,e=st.columns(5)
    a.metric('REAL GDP · Q3 2026','4.3%','annualized growth')
    b.metric('UNEMPLOYMENT · NOV 2026','4.0%','4.5% one year earlier')
    c.metric('CPI INFLATION · NOV 2026','3.7%','year over year')
    d.metric('10Y–2Y SPREAD · DEC 10','+0.15 pp','positive, not inverted')
    e.metric('FED TARGET','4.00–4.25%','raised Dec 9')
    st.caption('As of 13 December 2026. Each indicator has its own observation and release date; this is not a synchronized real-time panel.')

    left,right=st.columns(2)
    with left:
        fig=px.line(gdp,x='quarter',y='real_gdp_growth_saar',markers=True,title='Real GDP growth · recent quarters',labels={'quarter':'Quarter','real_gdp_growth_saar':'Growth (% annualized)'})
        fig.add_hline(y=0,line_dash='dash',line_color='#8794a7')
        st.plotly_chart(chart_style(fig,350),use_container_width=True)
    with right:
        fig=px.bar(cpi,x='month',y='cpi_monthly_change_sa',title='Monthly CPI change · Dec 2025–Nov 2026',labels={'month':'Month','cpi_monthly_change_sa':'Monthly change (%)'})
        fig.add_hline(y=0,line_color='#68788e')
        st.plotly_chart(chart_style(fig,350),use_container_width=True)

    st.markdown('<div class="section">What the indicators suggest</div>',unsafe_allow_html=True)
    st.info('BASELINE VIEW — '+conclusions['baseline'])
    pos,neg=st.columns(2)
    with pos:
        st.markdown('**Supportive signals**')
        for item in conclusions['positive_signals']: st.markdown(f'- {item}')
    with neg:
        st.markdown('**Risks to monitor**')
        for item in conclusions['warning_signals']: st.markdown(f'- {item}')
    st.caption('This is a qualitative assessment of the cited releases, not a probability generated by the historical model.')

elif page=='Current indicators':
    st.markdown('<div class="section">Current official-release data</div>',unsafe_allow_html=True)
    st.write('These observations are bundled with the project, so the charts are populated without needing to press a download button or have an internet connection.')
    g1,g2=st.columns(2)
    with g1:
        fig=px.line(gdp,x='quarter',y='real_gdp_growth_saar',markers=True,title='Real GDP growth · annualized',labels={'quarter':'Quarter','real_gdp_growth_saar':'Percent'})
        fig.add_hline(y=0,line_dash='dash',line_color='#8794a7')
        st.plotly_chart(chart_style(fig,360),use_container_width=True)
        st.caption('Source: BEA Q3 2026 second estimate, released 25 Nov 2026.')
    with g2:
        fig=px.bar(cpi,x='month',y='cpi_monthly_change_sa',title='CPI monthly change · seasonally adjusted',labels={'month':'Month','cpi_monthly_change_sa':'Percent'})
        fig.add_hline(y=0,line_color='#8794a7')
        st.plotly_chart(chart_style(fig,360),use_container_width=True)
        st.caption('Source: BLS November 2026 CPI release, published 10 Dec 2026.')
    fig=go.Figure()
    fig.add_trace(go.Scatter(x=yields.date,y=yields.three_month_yield,mode='lines+markers',name='3-month'))
    fig.add_trace(go.Scatter(x=yields.date,y=yields.two_year_yield,mode='lines+markers',name='2-year'))
    fig.add_trace(go.Scatter(x=yields.date,y=yields.ten_year_yield,mode='lines+markers',name='10-year'))
    fig.update_layout(title='U.S. Treasury constant-maturity yields · Dec 4–10, 2026',yaxis_title='Yield (%)')
    st.plotly_chart(chart_style(fig,360),use_container_width=True)
    st.caption('Source: Federal Reserve H.15, released 11 Dec 2026; latest plotted observation is 10 Dec.')
    spread_fig=px.line(yields,x='date',y='ten_year_minus_two_year',markers=True,title='10-year minus 2-year Treasury spread',labels={'date':'Date','ten_year_minus_two_year':'Spread (percentage points)'})
    spread_fig.add_hline(y=0,line_dash='dash',line_color='#b45309',annotation_text='Inversion threshold')
    st.plotly_chart(chart_style(spread_fig,300),use_container_width=True)
    st.markdown('<div class="section">Latest observations and release dates</div>',unsafe_allow_html=True)
    display=snapshot[['indicator','value','unit','observation_period','release_date','notes','source_url']].copy()
    st.dataframe(display,use_container_width=True,hide_index=True)
    dl1,dl2,dl3,dl4=st.columns(4)
    dl1.download_button('Download snapshot CSV',snapshot.to_csv(index=False).encode(),file_name='current_macro_snapshot.csv',mime='text/csv')
    dl2.download_button('Download GDP CSV',gdp.to_csv(index=False).encode(),file_name='current_gdp_growth.csv',mime='text/csv')
    dl3.download_button('Download CPI CSV',cpi.to_csv(index=False).encode(),file_name='current_cpi_monthly.csv',mime='text/csv')
    dl4.download_button('Download yields CSV',yields.to_csv(index=False).encode(),file_name='current_treasury_yields.csv',mime='text/csv')

elif page=='Historical data':
    latest_quarter = historical.index.max().to_period('Q')
    st.markdown(f'<div class="section">Long-run quarterly data · 1959 Q1–{latest_quarter}</div>',unsafe_allow_html=True)
    if (ROOT / 'data' / 'fred_extended_quarterly.csv').exists():
        st.success(f'Core chart series have been extended with FRED data through {latest_quarter}. GDP, unemployment, CPI inflation and 3-month Treasury rates continue beyond 2009.')
        st.caption('The model-training sample is intentionally unchanged and still ends in 2009 Q3. Other academic-only indicators (consumption, investment, income, M1 and population) retain their original source coverage.')
    else:
        st.warning('The long-run chart extension has not been downloaded yet. Run `python src/refresh_plot_history.py` and restart the dashboard to extend GDP, unemployment, CPI inflation and Treasury rates beyond 2009.')
    selected=st.multiselect('Select historical series',list(INDICATORS.keys()),default=['Real GDP growth (quarter-on-quarter, annualized)','Unemployment rate','CPI inflation (year-on-year)'])
    if selected:
        cols=[INDICATORS[x] for x in selected]
        long=historical[cols].rename(columns={INDICATORS[x]:x for x in selected}).reset_index().melt(id_vars='date',var_name='indicator',value_name='value')
        fig=px.line(long,x='date',y='value',color='indicator',title='Selected historical macroeconomic indicators')
        recession_bands(fig)
        st.plotly_chart(chart_style(fig,450),use_container_width=True)
        st.dataframe(historical[cols].tail(20).sort_index(ascending=False),use_container_width=True)
        st.download_button('Download historical macro data',historical.reset_index().to_csv(index=False).encode(),file_name='historical_macro_indicators.csv',mime='text/csv')
    else: st.info('Select at least one series to plot.')
    gdp_hist=px.line(historical.reset_index(),x='date',y='gdp_growth_qoq_annualized',title='Historical real GDP growth with NBER recession shading')
    recession_bands(gdp_hist); gdp_hist.add_hline(y=0,line_dash='dash',line_color='#8794a7')
    st.plotly_chart(chart_style(gdp_hist,360),use_container_width=True)

elif page=='Model & predictions':
    st.markdown('<div class="section">Historical model validation</div>',unsafe_allow_html=True)
    st.caption('Logistic regression, chronological split; the trained model data end in 2009 Q3 and the holdout runs 1999 Q1–2007 Q4.')
    x1,x2,x3,x4=st.columns(4)
    x1.metric('ROC AUC',f"{metrics.get('roc_auc_logistic',float('nan')):.3f}")
    x2.metric('Average precision',f"{metrics.get('average_precision_logistic',float('nan')):.3f}")
    x3.metric('Brier score',f"{metrics.get('brier_score_logistic',float('nan')):.3f}")
    x4.metric('Test observations',str(metrics.get('observations_test','—')))
    st.caption(f"Train: {metrics.get('train_start','—')} to {metrics.get('train_end','—')} · Test: {metrics.get('test_start','—')} to {metrics.get('test_end','—')} · positives in test: {metrics.get('positive_rate_test',0):.1%}")
    if pred_path.exists():
        pred=pd.read_csv(pred_path,parse_dates=['quarter_end'])
        fig=go.Figure()
        fig.add_trace(go.Scatter(x=pred.quarter_end,y=pred.predicted_probability,mode='lines+markers',name='Predicted probability'))
        fig.add_trace(go.Scatter(x=pred.quarter_end,y=pred.actual_recession_within_horizon,mode='lines',name='Actual forward outcome',line=dict(dash='dot')))
        fig.add_hline(y=.5,line_dash='dash',line_color='#b45309',annotation_text='0.50 threshold')
        fig.update_yaxes(range=[0,1],title='Probability / outcome')
        st.plotly_chart(chart_style(fig,390),use_container_width=True)
    st.markdown('**Concise historical conclusion**')
    st.write('The model ranks recession-risk windows better than the prior-rate benchmark (ROC AUC 0.855; average precision 0.704 vs 0.242), and its Brier score is slightly lower (0.181 vs 0.192). However, at a 0.50 cutoff it predicts no positive test cases and therefore misses the recession-warning windows. This is a useful historical demonstration, not a dependable alarm system.')
    if coef_path.exists():
        coeff=pd.read_csv(coef_path).sort_values('standardized_logit_coefficient')
        fig=px.bar(coeff,x='standardized_logit_coefficient',y='feature',orientation='h',title='Standardized logistic regression coefficients')
        fig.add_vline(x=0,line_color='#8794a7')
        st.plotly_chart(chart_style(fig,340),use_container_width=True)
    if thresh_path.exists():
        st.markdown('**Threshold sensitivity**')
        st.dataframe(pd.read_csv(thresh_path),use_container_width=True,hide_index=True)
    st.markdown('<div class="section">Qualitative 2027 scenarios — based on releases available by Dec 13, 2026</div>',unsafe_allow_html=True)
    st.info(conclusions['baseline'])
    for scenario in conclusions['predictions']:
        with st.expander(f"{scenario['scenario']} scenario · {scenario['confidence']}",expanded=True):
            st.write(scenario['assessment'])
            st.caption(scenario['basis'])
    st.warning(conclusions['model_warning'])

else:
    st.markdown('<div class="section">Research design and sources</div>',unsafe_allow_html=True)
    st.write('The project combines a historical quarterly recession-prediction experiment with a separate current-release dashboard. They are intentionally kept separate because their dates, frequencies and data vintages do not match.')
    st.markdown('**Historical model**')
    st.write('The historical logistic regression uses six quarterly predictors, a four-quarter forward NBER recession target, and a chronological 80/20 split. Its source sample ends in 2009 Q3. The extended FRED series are used only for the first two long-run charts and the historical-data page; they do not silently change the model evaluation sample.')
    st.markdown('**Current data**')
    for label,url in [('BEA GDP Q3 2026 second estimate','https://www.bea.gov/news/2026/gdp-second-estimate-and-corporate-profits-3rd-quarter-2026/'),('BLS November 2026 employment','https://www.bls.gov/news.release/empsit.nr0.htm'),('BLS November 2026 CPI','https://www.bls.gov/news.release/pdf/cpi.pdf'),('Federal Reserve H.15 daily interest rates','https://www.federalreserve.gov/releases/H15/'),('Federal Reserve FOMC statement, December 9','https://www.federalreserve.gov/newsevents/pressreleases/monetary20261209a.htm'),('Census retail sales','https://www.census.gov/retail/sales.html'),('NBER recession chronology','https://www.nber.org/research/data/us-business-cycle-expansions-and-contractions')]:
        st.markdown(f'- [{label}]({url})')
    st.markdown('**Limitations**')
    st.write('The current-release panel is a dated snapshot, not an automatically refreshed or synchronized real-time feed. The 2027 outlook is qualitative scenario analysis, not a validated numerical forecast. Economic data are revised; the project does not use real-time ALFRED vintages.')

st.markdown('<hr><div class="note">Economic Crisis Prediction · Local research dashboard · Current snapshot as of 13 December 2026</div>',unsafe_allow_html=True)
