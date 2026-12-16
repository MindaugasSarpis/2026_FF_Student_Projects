"""Local research dashboard for US recession risk research.
Run from the project root: streamlit run app.py
"""
from __future__ import annotations
import sys
from pathlib import Path

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
RESULTS = ROOT / "results"
sys.path.insert(0, str(ROOT / "src"))
from dashboard_data import (  # noqa: E402
    EXTENDED_INDICATORS, LEGACY_INDICATORS, EXTENDED_PATH,
    load_historical_data, load_current_assets, load_json, METRICS_PATH,
)
st.set_page_config(page_title="U.S. Economic Monitor", layout="wide")
st.markdown("""<style>
.block-container{max-width:1450px;padding:3.75rem 3.5vw 3rem}
[data-testid="stSidebar"]{background:#f3f6fa;border-right:1px solid #dce3ed}
[data-testid="stSidebarUserContent"]{padding-top:2rem}
[data-testid="stSidebar"] [role=radiogroup]{gap:5px}
[data-testid="stSidebar"] [role=radiogroup] label{padding:10px 12px;border-radius:7px;width:100%;margin:0}
[data-testid="stSidebar"] [role=radiogroup] label:hover{background:#e5ecf7}
[data-testid="stSidebar"] [role=radiogroup] label:has(input:checked){background:#dce8ff;color:#113e99;font-weight:700}
[data-testid="stSidebar"] label:focus-within{outline:2px solid #134fc7}
[data-testid="stSidebar"] [role=radiogroup] label>div:first-child{position:absolute;opacity:0}
.brand{font-size:21px;font-weight:750;display:flex;align-items:center;gap:11px;letter-spacing:-.6px;margin-bottom:26px}
.brand svg{background:#164fc3;border-radius:9px;padding:7px}
.kicker,.stamp{font-size:12px;letter-spacing:1.55px;font-weight:750;text-transform:uppercase;color:#2054ad}
.stamp{color:#51647a}
h1,.heading{font-family:Georgia,'Times New Roman',serif!important;letter-spacing:-1.3px;font-weight:500!important;line-height:1.14;font-size:clamp(33px,3.2vw,52px);margin:7px 0 0;padding:0!important}
.grid{display:grid;grid-template-columns:repeat(4,1fr);gap:14px;margin:6px 0}
.tile,.risk{border:1px solid #d6dfeb;border-radius:12px;padding:clamp(13px,1.4vw,25px)}
.tile{display:flex;flex-direction:column;justify-content:space-between}
.tile b,.label{font-size:16px;font-weight:650;line-height:1.3}
.big{font-size:clamp(27px,2.4vw,39px);line-height:1.25;font-weight:650;letter-spacing:-1px;margin:6px 0;font-variant-numeric:tabular-nums}
.sub,[data-testid="stCaptionContainer"] p,[data-testid="stCaptionContainer"],[data-testid="stCaptionContainer"] * {color:#40546c!important;font-size:14px;line-height:1.5}
.tile svg{width:100%;height:38px;margin-top:12px}
.risk{background:#102849;color:white;border:0;min-height:360px;display:flex;flex-direction:column;justify-content:space-between;gap:14px;padding:25px}
.risk .kicker{color:#8fdddb}
.risk .label{font-size:23px}
.risk .sub{color:#d8e6fa!important}
.risk .pair{display:flex;align-items:center;justify-content:space-between;gap:8px;border-bottom:1px solid #425675;padding:7px 0}
.pair strong{font-size:27px;font-weight:600}
[data-testid="stVerticalBlockBorderWrapper"]{border-radius:12px}
@media(max-width:1100px){.grid{grid-template-columns:repeat(2,1fr)}}
@media(max-width:640px){.block-container{padding:4rem 16px 2rem}.grid{gap:9px}.tile b{font-size:15px}.tile .sub{font-size:13px}}
</style>""",unsafe_allow_html=True)

@st.cache_data(show_spinner=False)
def get_bundle():
    return (*load_historical_data(), *load_current_assets())

historical, recessions, has_extended, snapshot, gdp, cpi, yields, outlook = get_bundle()
metrics = load_json(METRICS_PATH, {})
pred_path = RESULTS / "test_predictions.csv"
coef_path = RESULTS / "model_coefficients.csv"
thresh_path = RESULTS / "threshold_sensitivity.csv"
blue, teal, purple = "#164FCA", "#00776F", "#863B91"
cutoff = pd.Timestamp(outlook["cutoff_date"])
latest = yields.iloc[-1]
primary, secondary = (outlook[k+"_probability_pct"] for k in ("primary","secondary"))
monthly = pd.read_csv(DATA/"fred_extended_monthly.csv",parse_dates=["date"]).set_index("date")
values = snapshot.drop_duplicates("indicator").set_index("indicator").value

def caption(message):
    st.markdown(f'<div class="sub">{message}</div>', unsafe_allow_html=True)

def chart_style(fig,height=295):
    title=fig.layout.title.text
    if title:
        st.markdown(f"**{title}**")
    fig.update_layout(template="plotly_white",title=None,height=height,
        font=dict(family="Arial, sans-serif",size=14,color="#203954"),
        margin=dict(t=10,b=10,l=10,r=10),hovermode="x unified",
        hoverlabel=dict(bgcolor="white",font_color="#10233f"),
        legend=dict(orientation="h",y=1.03,yanchor="bottom",title=None,font_size=13))
    fig.update_xaxes(showgrid=False,automargin=True,nticks=6)
    fig.update_yaxes(gridcolor="#DFE6EF",zerolinecolor="#77889C",automargin=True)
    return fig

def plot(fig,height=280):
    st.plotly_chart(chart_style(fig,height),theme=None,config={"displaylogo":False,"scrollZoom":False})

def spark(series,color):
    v=series.dropna().tolist()
    lo,hi=min(v),max(v)
    pts=" ".join(f"{i*196/(len(v)-1):.2f},{34-30*(y-lo)/(hi-lo or 1):.2f}" for i,y in enumerate(v))
    return f'<svg aria-hidden="true" viewBox="0 0 196 38" preserveAspectRatio="none"><polygon points="0,38 {pts} 196,38" fill="{color}" opacity=".09"/><polyline points="{pts}" stroke="{color}" fill="none" stroke-width="2.3" vector-effect="non-scaling-stroke" stroke-linejoin="round"/></svg>'

def cards():
    items=[
        ("Real GDP growth",f"{gdp.iloc[-1,1]:.1f}%","Q3 2026 · Annualized",gdp.iloc[:,1],blue),
        ("Unemployment",f"{values['Unemployment rate']:.1f}%","Nov 2026 · Labor force",monthly.UNRATE.loc[:'2026-11'].tail(12),teal),
        ("CPI inflation",f"{values['CPI inflation (year-on-year)']:.1f}%","Nov 2026 · Year over year",pd.read_csv(DATA/'cpi_annual.csv').inflation,blue),
        ("10Y − 2Y spread",f"{latest.ten_year_minus_two_year*100:+.0f} bp",f"{latest.date:%d %b %Y} · Treasury",yields.ten_year_minus_two_year,teal)]
    tiles=''.join(f'<div class="tile"><b>{name}</b><div class="big">{val}</div><div class="sub">{note}</div>{spark(s,col)}</div>' for name,val,note,s,col in items)
    st.markdown(f'<div class="grid">{tiles}</div>',unsafe_allow_html=True)

def risk():
    st.markdown(f"""<div class="risk"><div class="kicker">Recession outlook</div>
<div class="label">One-year probability</div>
<div class="sub">Based on November 2026 data</div>
<div><div class="pair">Cleveland Fed <strong>{primary:.1f}%</strong></div>
<div class="pair">New York Fed <strong>{secondary:.1f}%</strong></div></div>
<div class="sub">Both models use Treasury yields. The estimates share much of the same evidence and should be read together.</div></div>""",unsafe_allow_html=True)

def treasury():
    with st.container(border=True):
        st.markdown("**Treasury yields**")
        caption("Daily par yields · 2026")
        fig=go.Figure()
        for col,name,color,dash in [('ten_year_yield','10-year',blue,'solid'),('two_year_yield','2-year',teal,'dash'),('three_month_yield','3-month',purple,'dot')]:
            fig.add_scatter(x=yields.date,y=yields[col],name=name,mode='lines',line=dict(color=color,width=2.3,dash=dash))
        fig.update_yaxes(ticksuffix='%')
        fig.update_xaxes(tickformat='%b')
        plot(fig,260)

def activity():
    x,y=st.columns(2)
    with x,st.container(border=True):
        st.markdown("**Real GDP growth**")
        caption("Quarterly change · Annualized")
        fig=go.Figure(go.Bar(x=gdp.quarter,y=gdp.real_gdp_growth_saar,marker_color=blue))
        fig.update_yaxes(ticksuffix='%')
        fig.update_xaxes(tickvals=gdp.quarter.iloc[1::3].tolist())
        plot(fig,240)
    with y,st.container(border=True):
        st.markdown("**Consumer prices**")
        caption("Monthly change · Seasonally adjusted · 2026")
        fig=go.Figure()
        months=pd.to_datetime(cpi.month).dt.strftime('%b')
        fig.add_bar(x=months,y=cpi.iloc[:,1],name="Headline",marker_color=teal)
        fig.add_scatter(x=months,y=cpi.iloc[:,2],name="Core",mode="lines+markers",line_color=blue)
        fig.update_yaxes(ticksuffix='%')
        plot(fig,240)

with st.sidebar:
    st.markdown('<div class="brand"><svg width="37" height="37" viewBox="0 0 24 24"><path stroke="white" stroke-width="3.5" d="M4 21V12M12 21V3M20 21V8"/></svg>Economic Monitor</div><div class="stamp">Workspace</div>',unsafe_allow_html=True)
    page=st.radio("Navigation",["Overview","Current indicators","Historical data","Recession outlook","Historical model","About & sources"],label_visibility="collapsed")
    st.divider()
    caption(f"Release snapshot  ·  {cutoff:%d %b %Y}")
    caption(f"Quarterly history  ·  {historical.index.min():%Y} – {historical.index.max().to_period('Q')}")
    if st.button("Refresh FRED history",width="stretch"):
        try:
            from refresh_plot_history import refresh_plot_history
            with st.spinner("Updating historical series…"):
                refresh_plot_history()
            st.cache_data.clear()
            st.rerun()
        except Exception as exc:
            st.error(str(exc))
    caption("Updates historical series only. The release snapshot stays fixed.")

title="U.S. economic overview" if page=="Overview" else page
st.markdown(f'<div class="kicker">United States &nbsp; / &nbsp; {cutoff:%d %B %Y}</div><h1>{title}</h1>',unsafe_allow_html=True)
if page=="Overview":
    cards()
    left,right=st.columns([1.7,1])
    with left: treasury()
    with right: risk()
    activity()
    caption("Trend lines cover 12 quarters of GDP, 12 monthly unemployment readings, available 2026 annual inflation rates and 2026 daily spreads. One basis point (bp) is 0.01 percentage points.")
elif page=="Current indicators":
    st.write(f"Federal funds target range **{values['Federal funds target lower bound']:.2f}–{values['Federal funds target upper bound']:.2f}%** · Effective rate **{values['Effective federal funds rate']:.2f}%** on 11 December")
    activity()
    treasury()
    fig=go.Figure(go.Scatter(x=yields.date,y=yields.ten_year_minus_two_year*100,line_color=teal))
    fig.update_layout(title="10-year minus 2-year spread · Basis points")
    fig.add_hline(y=0,line_dash="dash")
    plot(fig)
    st.subheader("Releases and projections")
    st.dataframe(snapshot,hide_index=True,column_config={"source_url":st.column_config.LinkColumn("Source",display_text="Open")})
    for name in ['current_macro_snapshot','current_treasury_yields','current_gdp_growth','current_cpi_monthly','cpi_annual']:
        st.download_button("Download "+name.replace('_',' ')+" (CSV)",(DATA/f'{name}.csv').read_bytes(),f'{name}.csv','text/csv')
elif page=="Historical data":
    caption("Shaded periods show NBER recessions. Quarterly averages use available observations. Yearly growth uses log changes.")
    options=EXTENDED_INDICATORS if has_extended else LEGACY_INDICATORS
    selected=st.multiselect("Indicators",list(options),default=list(options)[2:4] if has_extended else list(options)[:2])
    start=st.slider("Start year",int(historical.index.year.min()),int(historical.index.year.max())-1,2000)
    if selected:
        subset=historical.loc[str(start):,[options[k] for k in selected]]
        fig=go.Figure()
        for i,k in enumerate(selected):
            fig.add_scatter(x=subset.index,y=subset[options[k]],name=k,mode="lines",line=dict(color=[blue,teal,purple,"#AA4800"][i%4],dash=["solid","dash","dot","dashdot"][i%4]))
        for row in recessions.itertuples():
            if row.nber_trough_month.year>=start:
                fig.add_vrect(x0=row.nber_peak_month+pd.offsets.MonthBegin(),x1=row.nber_trough_month+pd.offsets.MonthEnd(),fillcolor="#93A6BE",opacity=.25,line_width=0,layer='below')
        plot(fig,440)
        st.dataframe(subset.sort_index(ascending=False))
    for freq in ["quarterly","monthly"]:
        file=DATA/f"fred_extended_{freq}.csv"
        st.download_button(f"Download {freq} history",file.read_bytes(),file.name,"text/csv")
    caption("The last monthly row can be partial. Blank cells indicate unavailable observations.")
elif page=="Recession outlook":
    left,right=st.columns([1,1.6])
    with left: risk()
    with right:
        st.write(outlook["bottom_line"])
        for key,label in [("supportive_signals","Evidence for expansion"),("warning_signals","Risks to growth"),("watch_list","Upcoming releases")]:
            st.markdown(f"**{label}**")
            for item in outlook[key]: st.markdown("- "+item)
    for source in outlook['sources'][:2]:
        st.markdown("[{name}]({url})".format(**source))
elif page == "Historical model":
    st.markdown("<div class='section'>Course project's logistic-regression experiment</div>", unsafe_allow_html=True)
    st.warning("This model is an academic exercise using a historical dataset ending in 2009 Q3. It is not the source of the current 13.2% / 15.7% outlook and must not be presented as a 2026 model.")
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("ROC AUC", f"{metrics.get('roc_auc_logistic', float('nan')):.3f}")
    m2.metric("Average precision", f"{metrics.get('average_precision_logistic', float('nan')):.3f}")
    m3.metric("Brier score", f"{metrics.get('brier_score_logistic', float('nan')):.3f}")
    m4.metric("Test observations", str(metrics.get("observations_test", "—")))
    caption(f"Train: {metrics.get('train_start','—')} to {metrics.get('train_end','—')} · Test: {metrics.get('test_start','—')} to {metrics.get('test_end','—')}")
    if pred_path.exists():
        pred = pd.read_csv(pred_path, parse_dates=["quarter_end"])
        fig = go.Figure()
        fig.add_trace(go.Scatter(x=pred.quarter_end, y=pred.predicted_probability, mode="lines+markers", name="Predicted probability", line=dict(color="#164FCA")))
        fig.add_trace(go.Scatter(x=pred.quarter_end, y=pred.actual_recession_within_horizon, mode="lines", name="Actual future outcome", line=dict(color="#00776F", dash="dot")))
        fig.add_hline(y=.5, line_dash="dash", line_color="#7B6B58", annotation_text="0.50 threshold")
        fig.update_yaxes(range=[0,1], title="Probability / outcome")
        st.plotly_chart(chart_style(fig, 360), width="stretch")
    if coef_path.exists():
        coeff = pd.read_csv(coef_path).sort_values("standardized_logit_coefficient")
        fig = px.bar(coeff, x="standardized_logit_coefficient", y="feature", orientation="h", title="Standardized logistic-regression coefficients", color_discrete_sequence=["#164FCA"])
        fig.add_vline(x=0, line_color="#7B6B58")
        st.plotly_chart(chart_style(fig, 330), width="stretch")
    if thresh_path.exists():
        st.markdown("**Classification threshold sensitivity**")
        st.dataframe(pd.read_csv(thresh_path), width="stretch", hide_index=True)
    st.markdown("**Historical result**")
    st.write("The model ranks recession-warning windows better than the prior-rate baseline (ROC AUC 0.855; average precision 0.704 versus 0.242). Its Brier score is 0.181 versus 0.192 for the baseline. However, at a 0.50 cutoff it predicts no positive test cases and misses the recession-warning windows. The test period is small, so these numbers are illustrative rather than definitive.")
    st.markdown("**Current outlook**")
    st.write(outlook["bottom_line"])

else:
    st.write("The dashboard compares U.S. growth, prices, employment and financial conditions with two published recession models. The historical regression is a separate classroom experiment.")
    st.markdown("**Sources by indicator**")
    caption("A blank release date means the publisher did not specify one. Checked on records the snapshot date.")
    st.dataframe(snapshot[['indicator','observation_period','release_date','checked_on','source_url']],hide_index=True,column_config={'source_url':st.column_config.LinkColumn('Source',display_text='Open')})
    st.markdown("**Historical series**")
    st.write("Quarterly GDP growth is compounded at an annual rate. The monthly panel contains available observations, including partial months. Series may be revised after publication.")
    st.markdown("[NBER business cycles](https://www.nber.org/research/data/us-business-cycle-expansions-and-contractions)")
    for name in load_json(DATA/'fred_plot_history_metadata.json')['series']:
        st.markdown(f"[{name}](https://fred.stlouisfed.org/series/{name})")
