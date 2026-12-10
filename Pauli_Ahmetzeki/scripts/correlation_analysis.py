
"""
Correlation and sensitivity analysis.

This script investigates associations between
reported chlamydia notification rates and
national economic and healthcare expenditure
indicators across EU/EEA countries.
"""

# ============================================================
# 1. Import required libraries
# ============================================================

import json
from pathlib import Path

import numpy as np
import pandas as pd

from scipy.stats import pearsonr, spearmanr, rankdata


# ============================================================
# 2. Load project configuration
# ============================================================

ROOT = Path(__file__).resolve().parents[1]

with open(ROOT / "config.json", encoding="utf-8") as file:
    config = json.load(file)

YEAR = config["analysis_year"]

PROCESSED = ROOT / config["processed_data_directory"]
RESULTS = ROOT / config["results_directory"]

RESULTS.mkdir(parents=True, exist_ok=True)

OUTCOME = config["outcome"]
PRIMARY = config["primary_exposure"]

EXPOSURES = [
    PRIMARY,
    *config["secondary_exposures"]
]

STATISTICS = config["statistical_analysis"]
SENSITIVITY = config["sensitivity_analysis"]

METHODS = [
    STATISTICS["primary_method"],
    STATISTICS["complementary_method"]
]

ALPHA = STATISTICS["alpha"]
CONFIDENCE = STATISTICS["confidence_level"]
ALTERNATIVE = STATISTICS["alternative"]
ITERATIONS = STATISTICS["bootstrap_iterations"]
SEED = STATISTICS["random_seed"]


# ============================================================
# 3. Load and validate analytical dataset
# ============================================================

def load_dataset():

    df = pd.read_csv(
        PROCESSED / "analysis_dataset.csv"
    )

    required = [
        "country",
        "geo",
        "year",
        OUTCOME,
        *EXPOSURES
    ]

    assert set(required).issubset(df.columns)

    assert df["year"].eq(YEAR).all()

    assert df["geo"].is_unique

    assert df[required].notna().all().all()

    assert np.isfinite(
        df[[OUTCOME, *EXPOSURES]].to_numpy()
    ).all()

    assert len(df) >= 4

    return df.sort_values("geo").reset_index(drop=True)


# ============================================================
# 4. Calculate correlation coefficients and p-values
# ============================================================

def calculate_correlation(x, y, method):

    x = np.asarray(x, dtype=float)
    y = np.asarray(y, dtype=float)

    if len(x) != len(y):
        raise ValueError("Paired arrays must have equal lengths.")

    if len(x) < 3:
        raise ValueError("At least three observations are required.")

    if not np.isfinite(x).all() or not np.isfinite(y).all():
        raise ValueError("Non-finite observations detected.")

    if np.ptp(x) == 0 or np.ptp(y) == 0:
        raise ValueError("Correlation requires non-constant variables.")

    if method == "pearson":

        result = pearsonr(
            x,
            y,
            alternative=ALTERNATIVE
        )

    elif method == "spearman":

        result = spearmanr(
            x,
            y,
            alternative=ALTERNATIVE
        )

    else:

        raise ValueError(
            f"Unsupported correlation method: {method}"
        )

    return (
        float(result.statistic),
        float(result.pvalue)
    )


# ============================================================
# 5. Paired bootstrap confidence intervals
# ============================================================

def bootstrap_interval(
    x,
    y,
    method,
    iterations=ITERATIONS,
    confidence=CONFIDENCE,
    seed=SEED
):

    x = np.asarray(x, dtype=float)
    y = np.asarray(y, dtype=float)

    if len(x) != len(y) or len(x) < 3:
        raise ValueError("Invalid paired bootstrap input.")

    if not np.isfinite(x).all() or not np.isfinite(y).all():
        raise ValueError("Non-finite bootstrap input.")

    if iterations < 1 or not 0 < confidence < 1:
        raise ValueError("Invalid bootstrap parameters.")

    rng = np.random.default_rng(seed)

    n = len(x)

    indices = rng.integers(
        0,
        n,
        size=(iterations, n)
    )

    x_samples = x[indices]
    y_samples = y[indices]

    if method == "spearman":

        x_samples = rankdata(
            x_samples,
            axis=1
        )

        y_samples = rankdata(
            y_samples,
            axis=1
        )

    elif method != "pearson":

        raise ValueError(
            f"Unsupported bootstrap method: {method}"
        )

    x_centered = (
        x_samples
        - x_samples.mean(axis=1, keepdims=True)
    )

    y_centered = (
        y_samples
        - y_samples.mean(axis=1, keepdims=True)
    )

    numerator = np.sum(
        x_centered * y_centered,
        axis=1
    )

    denominator = np.sqrt(
        np.sum(x_centered ** 2, axis=1)
        * np.sum(y_centered ** 2, axis=1)
    )

    estimates = np.full(
        iterations,
        np.nan,
        dtype=float
    )

    np.divide(
        numerator,
        denominator,
        out=estimates,
        where=denominator > 0
    )

    valid = estimates[np.isfinite(estimates)]

    valid = np.clip(valid, -1.0, 1.0)

    invalid_count = iterations - len(valid)

    if len(valid) < 2:
        raise ValueError(
            "Insufficient valid bootstrap estimates."
        )

    tail = (1 - confidence) / 2

    lower, upper = np.quantile(
        valid,
        [tail, 1 - tail]
    )

    return (
        float(lower),
        float(upper),
        int(len(valid)),
        int(invalid_count)
    )


# ============================================================
# 6. Analyse all exposure-outcome associations
# ============================================================

def analyse_dataset(
    df,
    scenario,
    excluded_countries=None
):

    if excluded_countries is None:
        excluded_countries = []

    records = []

    for exposure in EXPOSURES:

        x = df[exposure].to_numpy(dtype=float)
        y = df[OUTCOME].to_numpy(dtype=float)

        for method in METHODS:

            coefficient, p_value = calculate_correlation(
                x,
                y,
                method
            )

            lower, upper, valid, invalid = bootstrap_interval(
                x,
                y,
                method
            )

            records.append({
                "year": YEAR,
                "scenario": scenario,
                "exposure": exposure,
                "outcome": OUTCOME,
                "method": method,
                "n": len(df),
                "coefficient": coefficient,
                "p_value": p_value,
                "ci_lower": lower,
                "ci_upper": upper,
                "confidence_level": CONFIDENCE,
                "bootstrap_iterations": ITERATIONS,
                "bootstrap_valid": valid,
                "bootstrap_invalid": invalid,
                "significant": p_value < ALPHA,
                "excluded_countries": ";".join(
                    sorted(excluded_countries)
                )
            })

    return pd.DataFrame(records)


# ============================================================
# 7. Main analysis
# ============================================================

def run_main_analysis(df):

    return analyse_dataset(
        df,
        scenario="main"
    )


# ============================================================
# 8. Outlier sensitivity analyses
# ============================================================

def run_sensitivity_analysis(df):

    outcome_outliers = set(
        SENSITIVITY["outcome_outlier_countries"]
    )

    gdp_outliers = set(
        SENSITIVITY["gdp_outlier_countries"]
    )

    scenarios = {
        "exclude_outcome_outliers": outcome_outliers,
        "exclude_gdp_outliers": gdp_outliers,
        "exclude_all_outliers": (
            outcome_outliers | gdp_outliers
        )
    }

    results = []

    for scenario, excluded in scenarios.items():

        actual_exclusions = (
            excluded & set(df["geo"])
        )

        subset = df.loc[
            ~df["geo"].isin(actual_exclusions)
        ].copy()

        result = analyse_dataset(
            subset,
            scenario=scenario,
            excluded_countries=actual_exclusions
        )

        results.append(result)

    return pd.concat(
        results,
        ignore_index=True
    )


# ============================================================
# 9. Leave-one-out analysis
# ============================================================

def run_leave_one_out(df, main_results):

    records = []

    for _, country in df.iterrows():

        subset = df.loc[
            df["geo"] != country["geo"]
        ]

        for exposure in EXPOSURES:

            for method in METHODS:

                coefficient, p_value = calculate_correlation(
                    subset[exposure],
                    subset[OUTCOME],
                    method
                )

                reference = main_results.loc[
                    (main_results["exposure"] == exposure)
                    & (main_results["method"] == method),
                    "coefficient"
                ].iloc[0]

                change = coefficient - reference

                records.append({
                    "year": YEAR,
                    "exposure": exposure,
                    "outcome": OUTCOME,
                    "method": method,
                    "excluded_country": country["country"],
                    "excluded_geo": country["geo"],
                    "n": len(subset),
                    "coefficient": coefficient,
                    "p_value": p_value,
                    "main_coefficient": reference,
                    "change_from_main": change,
                    "absolute_change": abs(change)
                })

    return pd.DataFrame(records)


# ============================================================
# 10. Summarise leave-one-out results
# ============================================================

def summarise_leave_one_out(results):

    records = []

    for (exposure, method), group in results.groupby(
        ["exposure", "method"],
        sort=False
    ):

        influential = group.loc[
            group["absolute_change"].idxmax()
        ]

        records.append({
            "year": YEAR,
            "exposure": exposure,
            "method": method,
            "iterations": len(group),
            "main_coefficient": group[
                "main_coefficient"
            ].iloc[0],
            "minimum_coefficient": group[
                "coefficient"
            ].min(),
            "maximum_coefficient": group[
                "coefficient"
            ].max(),
            "maximum_absolute_change": influential[
                "absolute_change"
            ],
            "most_influential_country": influential[
                "excluded_country"
            ],
            "most_influential_geo": influential[
                "excluded_geo"
            ]
        })

    return pd.DataFrame(records)


# ============================================================
# 11. Validate generated statistical results
# ============================================================

def validate_results(results):

    assert results["coefficient"].between(
        -1, 1
    ).all()

    assert results["p_value"].between(
        0, 1
    ).all()

    assert results["ci_lower"].between(
        -1, 1
    ).all()

    assert results["ci_upper"].between(
        -1, 1
    ).all()

    assert (
        results["ci_lower"]
        <= results["ci_upper"]
    ).all()

    assert (
        results["bootstrap_valid"]
        + results["bootstrap_invalid"]
        == results["bootstrap_iterations"]
    ).all()

    assert (
        results["significant"]
        == (results["p_value"] < ALPHA)
    ).all()


# ============================================================
# 12. Create readable statistical report
# ============================================================

def create_summary(
    df,
    main_results,
    sensitivity_results,
    loo_summary
):

    lines = [
        "=" * 70,
        "CORRELATION AND SENSITIVITY ANALYSIS",
        "=" * 70,
        f"Analysis year: {YEAR}",
        f"Countries included: {len(df)}",
        f"Primary exposure: {PRIMARY}",
        f"Outcome: {OUTCOME}",
        f"Primary method: {METHODS[0]}",
        f"Complementary method: {METHODS[1]}",
        f"Significance threshold: {ALPHA}",
        f"Confidence level: {CONFIDENCE:.0%}",
        f"Bootstrap iterations: {ITERATIONS}",
        f"Random seed: {SEED}",
        "",
        "MAIN ANALYSIS",
        "-" * 70
    ]

    for _, row in main_results.iterrows():

        lines.extend([
            f"Exposure: {row['exposure']}",
            f"Method: {row['method']}",
            f"Sample size: {row['n']}",
            f"Coefficient: {row['coefficient']:.4f}",
            f"P-value: {row['p_value']:.6g}",
            (
                f"{CONFIDENCE:.0%} bootstrap CI: "
                f"[{row['ci_lower']:.4f}, "
                f"{row['ci_upper']:.4f}]"
            ),
            (
                "Invalid bootstrap estimates: "
                f"{row['bootstrap_invalid']}"
            ),
            ""
        ])

    lines.extend([
        "OUTLIER SENSITIVITY ANALYSIS",
        "-" * 70
    ])

    for _, row in sensitivity_results.iterrows():

        lines.append(
            f"{row['scenario']} | "
            f"{row['exposure']} | "
            f"{row['method']} | "
            f"n={row['n']} | "
            f"coefficient={row['coefficient']:.4f} | "
            f"p={row['p_value']:.6g} | "
            f"CI=[{row['ci_lower']:.4f}, "
            f"{row['ci_upper']:.4f}]"
        )

    lines.extend([
        "",
        "LEAVE-ONE-OUT SUMMARY",
        "-" * 70
    ])

    for _, row in loo_summary.iterrows():

        lines.append(
            f"{row['exposure']} | "
            f"{row['method']} | "
            f"range=[{row['minimum_coefficient']:.4f}, "
            f"{row['maximum_coefficient']:.4f}] | "
            f"largest change="
            f"{row['maximum_absolute_change']:.4f} | "
            f"country={row['most_influential_country']}"
        )

    lines.extend([
        "",
        "INTERPRETATION NOTES",
        "-" * 70,
        "All complete-case countries are retained in the main analysis.",
        "Sensitivity analyses are supplementary.",
        "Confidence intervals use paired percentile bootstrapping.",
        "Spearman p-values use the SciPy asymptotic approximation.",
        "Secondary and sensitivity comparisons are exploratory.",
        "P-values are not adjusted for multiple comparisons.",
        "Countries are equally weighted.",
        "Country-level association does not establish causation.",
        "Notification rates may reflect testing and surveillance.",
        "Conventional inference assumes independent observations.",
        "Supplementary 2024 analysis is not included in this script run.",
        ""
    ])

    report = "\n".join(lines)

    path = RESULTS / "correlation_summary.txt"

    path.write_text(
        report,
        encoding="utf-8"
    )

    print(report)


# ============================================================
# 13. Main execution function
# ============================================================

def main():

    df = load_dataset()

    main_results = run_main_analysis(df)

    sensitivity_results = run_sensitivity_analysis(df)

    validate_results(main_results)
    validate_results(sensitivity_results)

    assert len(main_results) == (
        len(EXPOSURES) * len(METHODS)
    )

    assert len(sensitivity_results) == (
        3 * len(EXPOSURES) * len(METHODS)
    )

    main_results.to_csv(
        RESULTS / "correlation_results.csv",
        index=False
    )

    sensitivity_results.to_csv(
        RESULTS / "sensitivity_results.csv",
        index=False
    )

    loo_summary = pd.DataFrame()

    if SENSITIVITY["leave_one_out"]:

        loo_results = run_leave_one_out(
            df,
            main_results
        )

        assert len(loo_results) == (
            len(df) * len(EXPOSURES) * len(METHODS)
        )

        loo_summary = summarise_leave_one_out(
            loo_results
        )

        loo_results.to_csv(
            RESULTS / "leave_one_out_results.csv",
            index=False
        )

        loo_summary.to_csv(
            RESULTS / "leave_one_out_summary.csv",
            index=False
        )

    create_summary(
        df,
        main_results,
        sensitivity_results,
        loo_summary
    )

    print("Correlation analysis completed successfully.")


# ============================================================
# 14. Execute script
# ============================================================

if __name__ == "__main__":

    main()
