"""Reproduce a quarterly US recession-risk prediction study from bundled real data."""
from pathlib import Path
import argparse
import json
import sys
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import Pipeline
from sklearn.linear_model import LogisticRegression
from sklearn.dummy import DummyClassifier
from sklearn.metrics import (
    roc_auc_score, average_precision_score, brier_score_loss,
    confusion_matrix, ConfusionMatrixDisplay, roc_curve,
    precision_recall_curve, precision_score, recall_score, f1_score,
    classification_report
)
from sklearn.calibration import calibration_curve

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"
RESULTS_DIR = ROOT / "results"
MACRO_FILE = DATA_DIR / "us_macro_quarterly.csv"
RECESSION_FILE = DATA_DIR / "nber_recession_dates.csv"
EXTENDED_PLOT_FILE = DATA_DIR / "fred_extended_quarterly.csv"
EXTENDED_RECESSION_FILE = DATA_DIR / "fred_extended_recession_dates.csv"

FEATURES = [
    "real_gdp_growth_qoq_annualized",
    "real_gdp_growth_yoy",
    "unemployment_rate",
    "unemployment_change_yoy",
    "cpi_inflation_yoy",
    "three_month_tbill_rate",
]


def load_inputs():
    if not MACRO_FILE.exists() or not RECESSION_FILE.exists():
        raise FileNotFoundError(
            "Bundled input files are missing. Expected data/us_macro_quarterly.csv "
            "and data/nber_recession_dates.csv. Restore them from the project folder."
        )
    macro = pd.read_csv(MACRO_FILE, parse_dates=["date"]).set_index("date").sort_index()
    recession_dates = pd.read_csv(RECESSION_FILE, parse_dates=["nber_peak_month", "nber_trough_month"])
    required = {"realgdp", "cpi", "tbilrate", "unemp"}
    missing = required.difference(macro.columns)
    if missing:
        raise ValueError(f"Macro dataset missing required columns: {sorted(missing)}")
    return macro, recession_dates


def label_nber_recessions(quarterly_index, recession_dates):
    """Flag a quarter if any month in it falls after an NBER peak through its trough.

    NBER convention: the peak month is the last month of expansion. The contraction
    starts in the following month and includes the trough month.
    """
    flag = pd.Series(0, index=quarterly_index, dtype=int, name="nber_recession")
    for row in recession_dates.itertuples(index=False):
        start = row.nber_peak_month + pd.offsets.MonthBegin(1)
        end = row.nber_trough_month
        # Quarter-end timestamps are the index; overlap by checking quarter's start/end.
        for quarter_end in quarterly_index:
            quarter = quarter_end.to_period("Q")
            quarter_start = quarter.start_time.normalize()
            quarter_end_date = quarter.end_time.normalize()
            if quarter_start <= end and quarter_end_date >= start:
                flag.loc[quarter_end] = 1
    return flag


def build_model_frame(macro, recession_dates, horizon_quarters):
    d = macro.copy()
    d["nber_recession"] = label_nber_recessions(d.index, recession_dates)
    d["real_gdp_growth_qoq_annualized"] = 400 * np.log(d["realgdp"] / d["realgdp"].shift(1))
    d["real_gdp_growth_yoy"] = 100 * np.log(d["realgdp"] / d["realgdp"].shift(4))
    d["unemployment_rate"] = d["unemp"]
    d["unemployment_change_yoy"] = d["unemp"] - d["unemp"].shift(4)
    d["cpi_inflation_yoy"] = 100 * np.log(d["cpi"] / d["cpi"].shift(4))
    d["three_month_tbill_rate"] = d["tbilrate"]

    future_flags = pd.concat(
        [d["nber_recession"].shift(-step).rename(f"future_q{step}")
         for step in range(1, horizon_quarters + 1)], axis=1
    )
    d["target"] = (future_flags.max(axis=1) > 0).astype(float)
    # The current quarter must be an expansion; exclude ongoing recessions.
    d.loc[d["nber_recession"] == 1, "target"] = np.nan
    # Do not silently classify truncated future windows as negative cases.
    d.loc[future_flags.notna().sum(axis=1) < horizon_quarters, "target"] = np.nan
    frame = d[FEATURES + ["nber_recession", "target"]].dropna(subset=FEATURES + ["target"]).copy()
    frame["target"] = frame["target"].astype(int)
    return d, frame


def add_recession_bands(ax, recession_dates):
    first = True
    for row in recession_dates.itertuples(index=False):
        start = row.nber_peak_month + pd.offsets.MonthBegin(1)
        end = row.nber_trough_month + pd.offsets.MonthEnd(0)
        ax.axvspan(start, end, color="grey", alpha=0.20,
                   label="NBER recession" if first else None)
        first = False


def save_figures(raw, test, y_test, probabilities, horizon_quarters, recession_dates, model,
                 chart_data=None, chart_recession_dates=None):
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    plt.style.use("seaborn-v0_8-whitegrid")

    # Figures 01 and 02 use the extended FRED chart series when available.
    # The model training/evaluation sample below remains the original historical sample.
    chart_data = raw if chart_data is None else chart_data
    chart_recession_dates = (recession_dates if chart_recession_dates is None
                             else chart_recession_dates)
    chart_start = chart_data.index.min().to_period("Q")
    chart_end = chart_data.index.max().to_period("Q")
    chart_span = f"{chart_start}–{chart_end}"

    # 1. Real GDP growth and official recession dates.
    fig, ax = plt.subplots(figsize=(13, 5.2))
    add_recession_bands(ax, chart_recession_dates)
    ax.plot(chart_data.index, chart_data["real_gdp_growth_qoq_annualized"], lw=1.3,
            label="Real GDP growth (annualized q/q)")
    ax.axhline(0, color="black", lw=0.8)
    ax.set(title=f"U.S. real GDP growth and NBER recession periods ({chart_span})",
           ylabel="Percent, annualized", xlabel="Quarter")
    ax.legend(loc="best")
    fig.tight_layout()
    fig.savefig(RESULTS_DIR / "01_gdp_growth_and_recessions.png", dpi=180)
    plt.close(fig)

    # 2. Macro indicators. These are quarterly averages (CPI is year-on-year).
    fig, axes = plt.subplots(3, 1, figsize=(13, 9), sharex=True)
    indicator_specs = [
        ("unemployment_rate", "Unemployment rate", "Percent"),
        ("cpi_inflation_yoy", "CPI inflation (year over year)", "Percent"),
        ("three_month_tbill_rate", "3-month Treasury bill rate", "Percent"),
    ]
    for ax, (column, label, unit) in zip(axes, indicator_specs):
        add_recession_bands(ax, chart_recession_dates)
        ax.plot(chart_data.index, chart_data[column], lw=1.15, label=label)
        ax.set_ylabel(unit)
        ax.legend(loc="upper left")
    axes[-1].set_xlabel("Quarter")
    fig.suptitle(f"Selected U.S. macroeconomic indicators ({chart_span})")
    fig.tight_layout()
    fig.savefig(RESULTS_DIR / "02_macro_indicators.png", dpi=180)
    plt.close(fig)

    # 3. ROC.
    fpr, tpr, _ = roc_curve(y_test, probabilities)
    auc = roc_auc_score(y_test, probabilities)
    fig, ax = plt.subplots(figsize=(6.6, 5.6))
    ax.plot(fpr, tpr, lw=2, label=f"Logistic regression (AUC = {auc:.3f})")
    ax.plot([0, 1], [0, 1], "--", color="grey", label="No-skill reference")
    ax.set(xlabel="False positive rate", ylabel="True positive rate",
           title="ROC curve — chronological holdout")
    ax.legend()
    fig.tight_layout()
    fig.savefig(RESULTS_DIR / "03_roc_curve.png", dpi=180)
    plt.close(fig)

    # 4. Precision-recall.
    precision, recall, _ = precision_recall_curve(y_test, probabilities)
    prevalence = float(np.mean(y_test))
    fig, ax = plt.subplots(figsize=(6.6, 5.6))
    ax.plot(recall, precision, lw=2, label="Logistic regression")
    ax.axhline(prevalence, linestyle="--", color="grey",
               label=f"Test positive prevalence = {prevalence:.3f}")
    ax.set(xlabel="Recall", ylabel="Precision", title="Precision–recall curve — chronological holdout")
    ax.legend()
    fig.tight_layout()
    fig.savefig(RESULTS_DIR / "04_precision_recall_curve.png", dpi=180)
    plt.close(fig)

    # 5. Held-out probability vs realized forward outcome.
    fig, ax = plt.subplots(figsize=(13, 5.3))
    ax.plot(test.index, probabilities, marker="o", ms=3.5, lw=1.4,
            label=f"Predicted probability of NBER recession in next {horizon_quarters} quarters")
    ax.step(test.index, y_test.to_numpy(), where="mid", alpha=0.65, lw=1.2,
            label="Realized forward-window outcome (0/1)")
    ax.axhline(0.5, linestyle="--", color="grey", label="Illustrative 0.50 threshold")
    ax.set(ylim=(-0.04, 1.04), ylabel="Probability / binary outcome",
           title="Recession-risk predictions — chronological holdout")
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.15),
              ncol=3, frameon=False)
    fig.subplots_adjust(bottom=0.23)
    fig.savefig(RESULTS_DIR / "05_holdout_recession_risk.png", dpi=180,
                bbox_inches="tight")
    plt.close(fig)

    # 6. Confusion matrix.
    cm = confusion_matrix(y_test, probabilities >= 0.5, labels=[0, 1])
    fig, ax = plt.subplots(figsize=(5.8, 5.2))
    ConfusionMatrixDisplay(cm, display_labels=["No recession", "Recession risk"]).plot(
        ax=ax, colorbar=False, values_format="d"
    )
    ax.set_title("Confusion matrix — illustrative threshold 0.50")
    fig.tight_layout()
    fig.savefig(RESULTS_DIR / "06_confusion_matrix.png", dpi=180)
    plt.close(fig)

    # 7. Standardized coefficient chart.
    coef = model.named_steps["logistic_regression"].coef_[0]
    coef_frame = pd.DataFrame({"feature": FEATURES, "coefficient": coef}).sort_values("coefficient")
    fig, ax = plt.subplots(figsize=(9, 5.7))
    ax.barh(coef_frame["feature"], coef_frame["coefficient"])
    ax.axvline(0, color="black", lw=0.8)
    ax.set(title="Standardized logistic-regression coefficients",
           xlabel="Coefficient (standardized predictors)")
    fig.tight_layout()
    fig.savefig(RESULTS_DIR / "07_model_coefficients.png", dpi=180)
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--horizon", type=int, default=4,
                        help="Forecast horizon in quarters (default 4 = 12 months).")
    parser.add_argument("--test-fraction", type=float, default=0.20,
                        help="Chronological holdout fraction (default 0.20).")
    parser.add_argument("--refresh-plot-data", action="store_true",
                        help="Download the latest FRED observations before regenerating figures 01 and 02.")
    args = parser.parse_args()
    if args.horizon < 1:
        raise ValueError("Horizon must be at least one quarter.")
    if not 0.1 <= args.test_fraction <= 0.4:
        raise ValueError("test-fraction must be between 0.10 and 0.40.")

    RESULTS_DIR.mkdir(parents=True, exist_ok=True)

    # Fetch the long-run chart extension once, then reuse the local CSV on later runs.
    if args.refresh_plot_data or not EXTENDED_PLOT_FILE.exists():
        try:
            from refresh_plot_history import refresh_plot_history
            refresh_plot_history()
        except Exception as exc:
            if not EXTENDED_PLOT_FILE.exists():
                raise RuntimeError(
                    "The extended chart data are missing. Connect to the internet and run "
                    "python src/refresh_plot_history.py, then rerun this script. "
                    f"Original download error: {exc}"
                ) from exc
            if args.refresh_plot_data:
                raise RuntimeError(f"Could not refresh FRED chart data: {exc}") from exc
            print(f"WARNING: Could not refresh FRED; using the previously downloaded chart data: {exc}")

    macro, recession_dates = load_inputs()
    raw, frame = build_model_frame(macro, recession_dates, args.horizon)
    if len(frame) < 80 or frame["target"].nunique() < 2:
        raise RuntimeError("Not enough usable observations or outcome classes to fit the model.")

    split = int(len(frame) * (1 - args.test_fraction))
    train, test = frame.iloc[:split], frame.iloc[split:]
    X_train, y_train = train[FEATURES], train["target"]
    X_test, y_test = test[FEATURES], test["target"]
    if y_test.nunique() < 2:
        raise RuntimeError("The chronological holdout contains only one outcome class; change the holdout fraction.")

    model = Pipeline([
        ("imputer", SimpleImputer(strategy="median")),
        ("scaler", StandardScaler()),
        ("logistic_regression", LogisticRegression(max_iter=3000, C=1.0, class_weight=None)),
    ])
    model.fit(X_train, y_train)
    probabilities = model.predict_proba(X_test)[:, 1]
    predictions = (probabilities >= 0.5).astype(int)

    baseline = DummyClassifier(strategy="prior")
    baseline.fit(X_train, y_train)
    baseline_probabilities = baseline.predict_proba(X_test)[:, 1]

    metrics = {
        "research_question": "Can quarterly US macroeconomic indicators predict an NBER-dated recession within the next 12 months?",
        "forecast_horizon_quarters": args.horizon,
        "forecast_horizon_months": args.horizon * 3,
        "data_start": str(macro.index.min().date()),
        "data_end": str(macro.index.max().date()),
        "model_sample_start": str(frame.index.min().date()),
        "model_sample_end": str(frame.index.max().date()),
        "train_start": str(train.index.min().date()),
        "train_end": str(train.index.max().date()),
        "test_start": str(test.index.min().date()),
        "test_end": str(test.index.max().date()),
        "observations_model_sample": int(len(frame)),
        "observations_train": int(len(train)),
        "observations_test": int(len(test)),
        "positive_rate_train": float(y_train.mean()),
        "positive_rate_test": float(y_test.mean()),
        "roc_auc_logistic": float(roc_auc_score(y_test, probabilities)),
        "average_precision_logistic": float(average_precision_score(y_test, probabilities)),
        "brier_score_logistic": float(brier_score_loss(y_test, probabilities)),
        "average_precision_prior_baseline": float(average_precision_score(y_test, baseline_probabilities)),
        "brier_score_prior_baseline": float(brier_score_loss(y_test, baseline_probabilities)),
        "precision_at_0_50": float(precision_score(y_test, predictions, zero_division=0)),
        "recall_at_0_50": float(recall_score(y_test, predictions, zero_division=0)),
        "f1_at_0_50": float(f1_score(y_test, predictions, zero_division=0)),
        "threshold": 0.5,
        "data_vintage_note": "Historical dataset distributed with statsmodels; source compilation accessed 2009-12-15. It is not a current or real-time data vintage.",
    }

    predictions_frame = pd.DataFrame({
        "actual_recession_within_horizon": y_test,
        "predicted_probability": probabilities,
        "predicted_class_at_0_50": predictions,
    }, index=test.index)
    predictions_frame.index.name = "quarter_end"
    predictions_frame.to_csv(RESULTS_DIR / "test_predictions.csv")

    # Show the precision/recall trade-off at several fixed thresholds. These are
    # descriptive test-set evaluations; the thresholds are not tuned on the test set.
    threshold_rows = []
    for threshold in [0.10, 0.15, 0.20, 0.25, 0.50]:
        threshold_predictions = (probabilities >= threshold).astype(int)
        tn, fp, fn, tp = confusion_matrix(y_test, threshold_predictions, labels=[0, 1]).ravel()
        threshold_rows.append({
            "threshold": threshold,
            "true_negatives": int(tn), "false_positives": int(fp),
            "false_negatives": int(fn), "true_positives": int(tp),
            "precision": float(precision_score(y_test, threshold_predictions, zero_division=0)),
            "recall": float(recall_score(y_test, threshold_predictions, zero_division=0)),
            "f1": float(f1_score(y_test, threshold_predictions, zero_division=0)),
        })
    pd.DataFrame(threshold_rows).to_csv(RESULTS_DIR / "threshold_sensitivity.csv", index=False)

    coefficients = pd.DataFrame({
        "feature": FEATURES,
        "standardized_logit_coefficient": model.named_steps["logistic_regression"].coef_[0],
    }).sort_values("standardized_logit_coefficient", ascending=False)
    coefficients.to_csv(RESULTS_DIR / "model_coefficients.csv", index=False)

    report = classification_report(y_test, predictions, labels=[0, 1],
                                   target_names=["No recession within horizon", "Recession within horizon"],
                                   output_dict=True, zero_division=0)
    pd.DataFrame(report).transpose().to_csv(RESULTS_DIR / "classification_report.csv")

    with open(RESULTS_DIR / "metrics.json", "w", encoding="utf-8") as f:
        json.dump(metrics, f, indent=2)

    chart_data = raw
    chart_recession_dates = recession_dates
    if EXTENDED_PLOT_FILE.exists():
        chart_data = pd.read_csv(EXTENDED_PLOT_FILE, parse_dates=["date"]).set_index("date").sort_index()
        if EXTENDED_RECESSION_FILE.exists():
            chart_recession_dates = pd.read_csv(
                EXTENDED_RECESSION_FILE,
                parse_dates=["nber_peak_month", "nber_trough_month"],
            )
    save_figures(raw, test, y_test, probabilities, args.horizon, recession_dates, model,
                 chart_data=chart_data, chart_recession_dates=chart_recession_dates)

    print("\nCHRONOLOGICAL HOLDOUT RESULTS")
    for key, value in metrics.items():
        print(f"{key}: {value}")
    print("\nConfusion matrix [ [TN, FP], [FN, TP] ] at threshold 0.50:")
    print(confusion_matrix(y_test, predictions, labels=[0, 1]))
    print(f"\nOutputs written to: {RESULTS_DIR}")
    print("\nFigures 01 and 02 use the extended FRED chart data through "
          f"{chart_data.index.max().to_period('Q')}; model diagnostics (figures 03–07) "
          "remain based on the historical training sample ending in 2009Q3.")
    print("Interpretation warning: the model is not a current recession forecast.")

if __name__ == "__main__":
    try:
        main()
        from current_figures import render
        render()
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        raise
