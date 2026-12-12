"""Local interactive dashboard for the Economic Crisis Prediction project.

Run from the project root with: streamlit run app.py
"""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))
from dashboard_data import (  # noqa: E402
    INDICATORS, FRED_PATH, METRICS_PATH, RESULTS_DIR,
    load_fred_extended, load_historical_data, load_json, latest_summary,
)

st.set_page_config(
    page_title="Recession Monitor | Economic Crisis Prediction",
    page_icon="📉",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Lightweight custom styling: local Streamlit app, no external front-end framework.
st.markdown("""
<style>
:root { --ink:#17243a; --muted:#66758b; --line:#e7edf4; --blue:#2864dc; }
.block-container { padding-top: 1.8rem; padding-bottom: 3rem; max-width: 1440px; }
[data-testid="stAppViewContainer"] { background: #f5f7fb; }
[data-testid="stSidebar"] { background: #101b2d; }
[data-testid="stSidebar"] * { color: #e7edf7 !important; }
.hero { background: linear-gradient(120deg,#11233f 0%,#1d4478 60%,#2d6c9c 100%); color: white; padding: 1.55rem 1.8rem; border-radius: 18px; margin-bottom: 1.25rem; box-shadow: 0 12px 30px rgba(20,45,80,.12); }
.hero h1 { color:white; font-size:2rem; margin:0 0 .35rem 0; letter-spacing:-.03em; }
.hero p { color:#d5e4f7; margin:0; font-size:1rem; }
.eyebrow { color:#a9c8ef; font-size:.72rem; font-weight:700; letter-spacing:.12em; text-transform:uppercase; margin-bottom:.45rem; }
.section-title { color:#17243a; font-size:1.13rem; font-weight:750; margin:.45rem 0 .8rem 0; }
.metric-card { background:#fff; border:1px solid #e6ecf4; border-radius:14px; padding:1rem 1.05rem; box-shadow:0 3px 12px rgba(24,44,74,.035); min-height:112px; }
.metric-label { color:#738197; font-size:.78rem; font-weight:650; margin-bottom:.5rem; }
.metric-value { color:#17243a; font-size:1.65rem; line-height:1.25; font-weight:760; }
.metric-note { color:#8290a3; font-size:.72rem; margin-top:.32rem; }
.panel { background:white; border:1px solid #e6ecf4; border-radius:16px; padding:1rem 1.1rem; }
.small-note { color:#66758b; font-size:.83rem; }
div[data-testid="stMetric"] { background:#fff; border:1px solid #e6ecf4; border-radius:14px; padding:12px 14px; }
.stTabs [data-baseweb="tab-list"] { gap:8px; }
.stTabs [data-baseweb="tab"] { background:#e9eef6; border-radius:9px 9px 0 0; padding:9px 16px; }
.stTabs [aria-selected="true"] { background:white !important; }
footer { visibility:hidden; }
</style>
""", unsafe_allow_html=True)


def money_or_percent(value, suffix="%", decimals=2):
    if pd.isna(value):
        return "—"
    return f"{value:,.{decimals}f}{suffix}"


def add_recession_bands(fig: go.Figure, recessions: pd.DataFrame):
    for row in recessions.itertuples(index=False):
        start = row.nber_peak_month + pd.offsets.MonthBegin(1)
        end = row.nber_trough_month + pd.offsets.MonthEnd(0)
        fig.add_vrect(x0=start, x1=end, fillcolor="#9aa8bb", opacity=0.16,
                      line_width=0, layer="below")
    return fig


def style_chart(fig, height=360):
    fig.update_layout(
        height=height,
        margin=dict(l=12, r=12, t=48, b=14),
        paper_bgcolor="white", plot_bgcolor="white",
        font=dict(family="Inter, Arial, sans-serif", color="#35445a", size=12),
        title=dict(font=dict(size=15, color="#17243a"), x=0.02),
        hovermode="x unified",
        legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0),
        xaxis=dict(showgrid=False, linecolor="#dfe6ef"),
        yaxis=dict(gridcolor="#edf1f6", zerolinecolor="#dfe6ef"),
    )
    return fig


def metric_card(label, value, note):
    st.markdown(
        f'<div class="metric-card"><div class="metric-label">{label}</div>'
        f'<div class="metric-value">{value}</div><div class="metric-note">{note}</div></div>',
        unsafe_allow_html=True,
    )


try:
    historical, recessions = load_historical_data()
except Exception as exc:
    st.error(f"Could not load the bundled project data: {exc}")
    st.stop()

summary = latest_summary(historical)
metrics = load_json(METRICS_PATH, {})
predictions_path = RESULTS_DIR / "test_predictions.csv"
coefficients_path = RESULTS_DIR / "model_coefficients.csv"
threshold_path = RESULTS_DIR / "threshold_sensitivity.csv"

with st.sidebar:
    st.markdown("## 📉 Recession Monitor")
    st.caption("Economic Crisis Prediction · Student project")
    page = st.radio("NAVIGATION", ["Overview", "Economic indicators", "Model performance", "Latest FRED data", "About & sources"], label_visibility="visible")
    st.divider()
    st.markdown("**Bundled dataset**")
    st.write(f"{historical.index.min().year} Q{historical.index.min().quarter} – {historical.index.max().year} Q{historical.index.max().quarter}")
    st.caption(f"{len(historical)} quarterly observations")
    st.markdown("**Forecast horizon**")
    st.write("Next 4 quarters (12 months)")
    st.caption("Historical teaching model · not an investment signal")

st.markdown(
    '<div class="hero"><div class="eyebrow">MACROECONOMIC RESEARCH DASHBOARD</div>'
    '<h1>Can we see a recession coming?</h1>'
    '<p>Explore economic warning indicators, historical recession periods and model diagnostics.</p></div>',
    unsafe_allow_html=True,
)

if page == "Overview":
    st.markdown('<div class="section-title">Historical snapshot</div>', unsafe_allow_html=True)
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        metric_card("DATA THROUGH", summary["latest_quarter"], "Bundled historical data ends here")
    with c2:
        metric_card("REAL GDP GROWTH", money_or_percent(summary["gdp_growth_qoq_annualized"]), "Quarter-on-quarter, annualized")
    with c3:
        metric_card("UNEMPLOYMENT", money_or_percent(summary["unemployment_rate"]), "Percent of the labour force")
    with c4:
        metric_card("CPI INFLATION", money_or_percent(summary["cpi_inflation_yoy"]), "Year-on-year change")

    st.markdown("<br>", unsafe_allow_html=True)
    left, right = st.columns([1.55, 1])
    with left:
        fig = px.line(historical.reset_index(), x="date", y="gdp_growth_qoq_annualized",
                      labels={"date": "Quarter", "gdp_growth_qoq_annualized": "Percent, annualized"},
                      title="Real GDP growth and NBER recessions")
        fig.add_hline(y=0, line_dash="dash", line_color="#7f8da3")
        add_recession_bands(fig, recessions)
        st.plotly_chart(style_chart(fig, 400), use_container_width=True)
    with right:
        latest_rows = pd.DataFrame({
            "Indicator": ["GDP growth (annualized)", "Unemployment", "CPI inflation", "3-month T-bill", "Real interest rate"],
            "Latest value": [
                money_or_percent(summary["gdp_growth_qoq_annualized"]),
                money_or_percent(summary["unemployment_rate"]),
                money_or_percent(summary["cpi_inflation_yoy"]),
                money_or_percent(summary["three_month_tbill_rate"]),
                money_or_percent(historical.iloc[-1]["real_interest_rate"]),
            ],
        })
        st.markdown('<div class="section-title">Latest available readings</div>', unsafe_allow_html=True)
        st.dataframe(latest_rows, use_container_width=True, hide_index=True)
        st.markdown('<div class="small-note">These values are historical observations from the bundled dataset, not current 2026 economic conditions.</div>', unsafe_allow_html=True)

    st.markdown('<div class="section-title">A wider view of the economy</div>', unsafe_allow_html=True)
    comp = historical.reset_index().melt(
        id_vars="date",
        value_vars=["consumption_growth_yoy", "investment_growth_yoy", "government_growth_yoy", "income_growth_yoy"],
        var_name="series", value_name="growth",
    )
    names = {"consumption_growth_yoy": "Real consumption", "investment_growth_yoy": "Real private investment",
             "government_growth_yoy": "Real government spending", "income_growth_yoy": "Real disposable income"}
    comp["series"] = comp["series"].map(names)
    fig = px.line(comp, x="date", y="growth", color="series", labels={"date": "Quarter", "growth": "Year-on-year growth (%)", "series": "Series"}, title="Growth in GDP components and household income")
    add_recession_bands(fig, recessions)
    st.plotly_chart(style_chart(fig, 380), use_container_width=True)

    st.info("The bundled teaching dataset ends in 2009 Q3. Visit **Latest FRED data** to download a broader monthly dataset through the latest observations available from FRED.")

elif page == "Economic indicators":
    st.markdown('<div class="section-title">Explore the full historical dataset</div>', unsafe_allow_html=True)
    selected = st.multiselect(
        "Choose indicators to compare",
        options=list(INDICATORS.keys()),
        default=["Unemployment rate", "CPI inflation (year-on-year)", "3-month Treasury bill rate"],
    )
    if selected:
        columns = [INDICATORS[label] for label in selected]
        long = historical[columns].rename(columns={INDICATORS[label]: label for label in selected}).reset_index().melt(id_vars="date", var_name="indicator", value_name="value")
        fig = px.line(long, x="date", y="value", color="indicator", title="Selected macroeconomic indicators", labels={"date": "Quarter", "value": "Value", "indicator": "Indicator"})
        add_recession_bands(fig, recessions)
        st.plotly_chart(style_chart(fig, 450), use_container_width=True)
    else:
        st.caption("Choose at least one indicator to display a chart.")

    st.markdown('<div class="section-title">Indicator data table</div>', unsafe_allow_html=True)
    chosen_cols = [INDICATORS[label] for label in selected] if selected else list(INDICATORS.values())
    view = historical[chosen_cols].tail(24).rename(columns={INDICATORS[label]: label for label in selected})
    st.dataframe(view.sort_index(ascending=False).style.format("{:.2f}"), use_container_width=True)
    st.download_button("Download quarterly indicators as CSV", historical.reset_index().to_csv(index=False).encode("utf-8"), "historical_macro_indicators.csv", "text/csv")

elif page == "Model performance":
    st.markdown('<div class="section-title">Chronological holdout evaluation</div>', unsafe_allow_html=True)
    st.caption("The model was trained on earlier quarters and evaluated on a later holdout. This is a historical experiment, not a live forecast.")
    if metrics:
        a, b, c, d = st.columns(4)
        with a: metric_card("ROC AUC", f"{metrics.get('roc_auc_logistic', float('nan')):.3f}", "Discrimination / ranking")
        with b: metric_card("AVERAGE PRECISION", f"{metrics.get('average_precision_logistic', float('nan')):.3f}", "Compared with positive prevalence")
        with c: metric_card("BRIER SCORE", f"{metrics.get('brier_score_logistic', float('nan')):.3f}", "Lower is better")
        with d: metric_card("TEST OBSERVATIONS", str(metrics.get("observations_test", "—")), "Chronological holdout")
        st.caption(f"Train: {metrics.get('train_start', '—')} to {metrics.get('train_end', '—')} · Test: {metrics.get('test_start', '—')} to {metrics.get('test_end', '—')}")
    if predictions_path.exists():
        pred = pd.read_csv(predictions_path, parse_dates=["quarter_end"]).set_index("quarter_end")
        fig = go.Figure()
        fig.add_trace(go.Scatter(x=pred.index, y=pred["predicted_probability"], mode="lines+markers", name="Predicted probability", line=dict(color="#2864dc", width=2)))
        fig.add_trace(go.Scatter(x=pred.index, y=pred["actual_recession_within_horizon"], mode="lines", name="Realized forward outcome", line=dict(color="#d97736", dash="dot", width=2)))
        fig.add_hline(y=0.5, line_dash="dash", line_color="#9aa8bb", annotation_text="0.50 threshold")
        fig.update_yaxes(range=[0, 1], title="Probability / binary outcome")
        fig.update_layout(title="Predicted recession risk versus realized outcome")
        st.plotly_chart(style_chart(fig, 380), use_container_width=True)
        st.dataframe(pred, use_container_width=True)
        st.download_button("Download test predictions", pred.to_csv().encode("utf-8"), "test_predictions.csv", "text/csv")
    if coefficients_path.exists():
        coeff = pd.read_csv(coefficients_path).sort_values("standardized_logit_coefficient")
        fig = px.bar(coeff, x="standardized_logit_coefficient", y="feature", orientation="h", title="Standardized logistic regression coefficients", labels={"standardized_logit_coefficient": "Coefficient", "feature": "Predictor"})
        fig.add_vline(x=0, line_color="#6b7280")
        st.plotly_chart(style_chart(fig, 350), use_container_width=True)
    if threshold_path.exists():
        st.markdown('<div class="section-title">Threshold sensitivity</div>', unsafe_allow_html=True)
        st.caption("A 0.50 cutoff can miss rare events. This table shows the trade-offs observed at several fixed cutoffs; it does not select an optimal threshold.")
        thresholds = pd.read_csv(threshold_path)
        st.dataframe(thresholds, use_container_width=True, hide_index=True)
    st.warning("The model's historical sample ends in 2009 Q3. A current-looking dashboard does not make this trained model a current recession forecast.")

elif page == "Latest FRED data":
    st.markdown('<div class="section-title">Expanded monthly economic indicators</div>', unsafe_allow_html=True)
    st.write("This optional dataset broadens the project with monthly labour-market, price, production, interest-rate, money-supply, payroll and retail-sales indicators.")
    live = load_fred_extended()
    if live is None:
        st.info("No expanded FRED dataset has been downloaded yet. The rest of the dashboard works offline using the bundled historical data.")
    else:
        c1, c2, c3 = st.columns(3)
        c1.metric("MONTHLY OBSERVATIONS", f"{len(live):,}")
        c2.metric("START", f"{live.index.min():%b %Y}")
        c3.metric("LATEST OBSERVATION", f"{live.index.max():%b %Y}")
        metadata = load_json(ROOT / "data" / "fred_refresh_metadata.json", {})
        if metadata:
            st.caption(f"Retrieved {metadata.get('retrieved_at_utc', 'unknown')} · series: {len(metadata.get('series', {}))}")
        live_labels = {
            "UNRATE": "Unemployment rate", "CPIAUCSL": "CPI index", "INDPRO": "Industrial production",
            "FEDFUNDS": "Federal funds rate", "TB3MS": "3-month Treasury bill", "T10Y2Y": "10y–2y yield spread",
            "PAYEMS": "Nonfarm payrolls", "M2SL": "M2 money stock", "RSAFS": "Retail sales", "USREC": "NBER recession indicator",
        }
        available = [s for s in live_labels if s in live.columns and live[s].notna().any()]
        chosen = st.selectbox("Choose a monthly series", available, format_func=lambda x: live_labels[x])
        chart = live[[chosen]].dropna().reset_index()
        fig = px.line(chart, x="date", y=chosen, title=f"{live_labels[chosen]} · monthly FRED observations", labels={"date": "Month", chosen: live_labels[chosen]})
        if chosen == "USREC":
            fig.update_yaxes(tickvals=[0, 1], ticktext=["Expansion", "Recession"])
        st.plotly_chart(style_chart(fig, 400), use_container_width=True)
        st.dataframe(live.tail(12).sort_index(ascending=False), use_container_width=True)
        st.download_button("Download expanded FRED dataset", live.reset_index().to_csv(index=False).encode("utf-8"), "fred_extended_monthly.csv", "text/csv")

    if st.button("⬇ Download / refresh latest FRED data", type="primary"):
        with st.spinner("Downloading monthly observations from FRED. This may take a little while..."):
            try:
                script = ROOT / "src" / "update_fred_data.py"
                completed = subprocess.run([sys.executable, str(script)], cwd=ROOT, capture_output=True, text=True, timeout=360, check=True)
                st.success("FRED dataset downloaded successfully.")
                st.code(completed.stdout)
                st.rerun()
            except subprocess.CalledProcessError as exc:
                st.error("The FRED download failed. Check your internet connection and try again.")
                st.code((exc.stderr or exc.stdout or str(exc))[-4000:])
            except Exception as exc:
                st.error(f"Could not refresh FRED data: {exc}")
    st.caption("FRED observations can be revised after publication. The refreshed monthly dataset is shown separately from the older quarterly training dataset, because their frequencies and vintages differ.")

else:  # About & sources
    st.markdown('<div class="section-title">Research design</div>', unsafe_allow_html=True)
    st.write("The study estimates whether quarterly US macroeconomic indicators are associated with an NBER-dated recession occurring in the next four quarters. It uses logistic regression and a chronological 80/20 train/test split.")
    st.markdown("**Additional indicators explored in the dashboard**")
    st.write("Real consumption, private investment, government spending, disposable personal income, M1 money growth, real interest rates and population growth. These are derived from additional columns already supplied in the historical quarterly dataset.")
    st.markdown("**Data sources**")
    st.markdown("""
    - [Statsmodels macrodata documentation](https://www.statsmodels.org/stable/datasets/generated/macrodata.html) — bundled quarterly historical macroeconomic dataset.
    - [NBER Business Cycle Dating](https://www.nber.org/research/business-cycle-dating) — official US business-cycle peak and trough chronology.
    - [FRED](https://fred.stlouisfed.org/) — optional expanded monthly data download.
    - [UNRATE — Unemployment rate](https://fred.stlouisfed.org/series/UNRATE)
    - [CPIAUCSL — Consumer Price Index](https://fred.stlouisfed.org/series/CPIAUCSL)
    - [INDPRO — Industrial Production](https://fred.stlouisfed.org/series/INDPRO)
    - [FEDFUNDS — Effective Federal Funds Rate](https://fred.stlouisfed.org/series/FEDFUNDS)
    - [T10Y2Y — 10-year minus 2-year Treasury spread](https://fred.stlouisfed.org/series/T10Y2Y)
    - [PAYEMS — Total Nonfarm Payrolls](https://fred.stlouisfed.org/series/PAYEMS)
    - [M2SL — M2 Money Stock](https://fred.stlouisfed.org/series/M2SL)
    - [RSAFS — Advance Retail Sales](https://fred.stlouisfed.org/series/RSAFS)
    """)
    st.markdown("**Important limitations**")
    st.write("The main fitted model and its stored evaluation metrics use the bundled quarterly data ending 2009 Q3. The live FRED download is an additional descriptive dataset; it is not automatically used to retrain the model. The project is for education and is not an official recession forecast or investment recommendation.")

st.markdown("<br><hr><div class='small-note'>Economic Crisis Prediction · Local student research dashboard · All charts run on your computer.</div>", unsafe_allow_html=True)
