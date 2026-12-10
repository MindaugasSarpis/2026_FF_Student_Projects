
"""
Supplementary permutation-based verification of Spearman
rank correlations.

The original country-level outcome pairings are randomly
permuted to approximate the null distribution.

The main correlation analysis remains unchanged.
"""

import json
from pathlib import Path

import numpy as np
import pandas as pd

from scipy.stats import rankdata, spearmanr


# ============================================================
# 1. Load configuration
# ============================================================

ROOT = Path(__file__).resolve().parents[1]

with open(ROOT / "config.json", encoding="utf-8") as file:
    CONFIG = json.load(file)

YEAR = CONFIG["analysis_year"]

PROCESSED = ROOT / CONFIG["processed_data_directory"]
RESULTS = ROOT / CONFIG["results_directory"]

OUTCOME = CONFIG["outcome"]
PRIMARY = CONFIG["primary_exposure"]

EXPOSURES = [
    PRIMARY,
    *CONFIG["secondary_exposures"]
]

STATISTICS = CONFIG["statistical_analysis"]

ITERATIONS = STATISTICS["permutation_iterations"]
SEED = STATISTICS["random_seed"]
ALPHA = STATISTICS["alpha"]


# ============================================================
# 2. Rank transformation
# ============================================================

def normalised_ranks(values):

    values = np.asarray(values, dtype=float)

    if values.ndim != 1 or len(values) < 3:

        raise ValueError(
            "At least three one-dimensional observations "
            "are required."
        )

    if not np.isfinite(values).all():

        raise ValueError(
            "Observations must be finite."
        )

    ranks = rankdata(
        values,
        method="average"
    )

    centred = ranks - ranks.mean()

    norm = np.linalg.norm(centred)

    if norm == 0:

        raise ValueError(
            "Correlation is undefined for constant data."
        )

    return centred / norm


# ============================================================
# 3. Generate random permutations
# ============================================================

def generate_permutation_indices(
    n,
    iterations,
    seed
):

    if n < 3 or iterations < 1:

        raise ValueError(
            "Invalid permutation parameters."
        )

    rng = np.random.default_rng(seed)

    indices = np.empty(
        (iterations, n),
        dtype=np.int64
    )

    for i in range(iterations):

        indices[i] = rng.permutation(n)

    return indices


# ============================================================
# 4. Calculate permutation p-value
# ============================================================

def permutation_p_value(
    x,
    y,
    permutation_indices
):

    x_ranks = normalised_ranks(x)
    y_ranks = normalised_ranks(y)

    if len(x_ranks) != len(y_ranks):

        raise ValueError(
            "Paired variables must have equal lengths."
        )

    if (
        permutation_indices.ndim != 2
        or permutation_indices.shape[1] != len(y_ranks)
        or len(permutation_indices) == 0
    ):

        raise ValueError(
            "Invalid permutation index dimensions."
        )

    observed = float(
        np.dot(x_ranks, y_ranks)
    )

    permuted_outcomes = y_ranks[
        permutation_indices
    ]

    null_coefficients = (
        permuted_outcomes @ x_ranks
    )

    # Small tolerance prevents floating-point rounding
    # from incorrectly excluding equivalent coefficients.

    tolerance = 1e-12

    extreme_count = int(
        np.count_nonzero(
            np.abs(null_coefficients)
            >= abs(observed) - tolerance
        )
    )

    iterations = len(null_coefficients)

    p_value = (
        (extreme_count + 1)
        / (iterations + 1)
    )

    return {
        "coefficient": observed,
        "extreme_count": extreme_count,
        "permutations": iterations,
        "permutation_p_value": float(p_value),
        "null_mean": float(
            null_coefficients.mean()
        ),
        "null_standard_deviation": float(
            null_coefficients.std(ddof=1)
        )
    }


# ============================================================
# 5. Main analysis
# ============================================================

def main():

    RESULTS.mkdir(
        parents=True,
        exist_ok=True
    )

    df = pd.read_csv(
        PROCESSED / "analysis_dataset.csv"
    )

    main_results = pd.read_csv(
        RESULTS / "correlation_results.csv"
    )

    variables = [
        OUTCOME,
        *EXPOSURES
    ]

    assert df["year"].eq(YEAR).all()
    assert df["geo"].is_unique
    assert df[variables].notna().all().all()
    assert np.isfinite(
        df[variables].to_numpy(dtype=float)
    ).all()

    assert STATISTICS["alternative"] == "two-sided"
    assert STATISTICS["primary_method"] == "spearman"
    assert ITERATIONS >= 2

    n = len(df)

    indices = generate_permutation_indices(
        n,
        ITERATIONS,
        SEED
    )

    rows = []

    for exposure in EXPOSURES:

        x = df[exposure].to_numpy(dtype=float)

        y = df[OUTCOME].to_numpy(dtype=float)

        reference = spearmanr(
            x,
            y,
            alternative="two-sided"
        )

        permutation = permutation_p_value(
            x,
            y,
            indices
        )

        recorded = main_results.loc[
            (main_results["year"] == YEAR)
            & (main_results["exposure"] == exposure)
            & (main_results["method"] == "spearman")
            & (main_results["scenario"] == "main")
        ]

        assert len(recorded) == 1

        recorded = recorded.iloc[0]

        assert int(recorded["n"]) == n

        assert np.isclose(
            permutation["coefficient"],
            reference.statistic,
            atol=1e-12,
            rtol=0
        )

        assert np.isclose(
            permutation["coefficient"],
            recorded["coefficient"],
            atol=1e-12,
            rtol=0
        )

        asymptotic_p = float(
            reference.pvalue
        )

        assert np.isclose(
            asymptotic_p,
            recorded["p_value"],
            atol=1e-12,
            rtol=1e-9
        )

        permutation_p = permutation[
            "permutation_p_value"
        ]

        asymptotic_significant = (
            asymptotic_p < ALPHA
        )

        permutation_significant = (
            permutation_p < ALPHA
        )

        rows.append({
            "year": YEAR,
            "exposure": exposure,
            "outcome": OUTCOME,
            "method": "spearman",
            "alternative": "two-sided",
            "n": n,
            "coefficient": permutation["coefficient"],
            "asymptotic_p_value": asymptotic_p,
            "permutation_p_value": permutation_p,
            "absolute_p_value_difference": abs(
                asymptotic_p - permutation_p
            ),
            "permutations": ITERATIONS,
            "extreme_count": permutation["extreme_count"],
            "random_seed": SEED,
            "null_mean": permutation["null_mean"],
            "null_standard_deviation": (
                permutation["null_standard_deviation"]
            ),
            "alpha": ALPHA,
            "asymptotic_significant": (
                asymptotic_significant
            ),
            "permutation_significant": (
                permutation_significant
            ),
            "significance_agreement": (
                asymptotic_significant
                == permutation_significant
            )
        })

    results = pd.DataFrame(rows)

    assert len(results) == len(EXPOSURES)

    assert results["permutation_p_value"].between(
        1 / (ITERATIONS + 1),
        1
    ).all()

    assert results["extreme_count"].between(
        0,
        ITERATIONS
    ).all()

    csv_path = RESULTS / "permutation_results.csv"

    results.to_csv(
        csv_path,
        index=False
    )


    # ========================================================
    # 6. Human-readable report
    # ========================================================

    lines = [
        "=" * 70,
        "PERMUTATION-BASED STATISTICAL VERIFICATION",
        "=" * 70,
        f"Analysis year: {YEAR}",
        f"Countries included: {n}",
        "Method: Spearman rank correlation",
        "Alternative hypothesis: two-sided",
        f"Permutations per association: {ITERATIONS}",
        f"Random seed: {SEED}",
        f"Significance threshold: {ALPHA}",
        (
            "Minimum reportable permutation p-value: "
            f"{1 / (ITERATIONS + 1):.10f}"
        ),
        "",
        "RESULTS",
        "-" * 70
    ]

    for row in results.itertuples(index=False):

        lines.extend([
            f"Exposure: {row.exposure}",
            f"Sample size: {row.n}",
            f"Coefficient: {row.coefficient:.4f}",
            (
                "Asymptotic p-value: "
                f"{row.asymptotic_p_value:.8g}"
            ),
            (
                "Permutation p-value: "
                f"{row.permutation_p_value:.8g}"
            ),
            (
                "Extreme permutations: "
                f"{row.extreme_count}"
            ),
            (
                "Null distribution mean: "
                f"{row.null_mean:.6f}"
            ),
            (
                "Null distribution standard deviation: "
                f"{row.null_standard_deviation:.6f}"
            ),
            (
                "Significance classification agreement: "
                f"{row.significance_agreement}"
            ),
            ""
        ])

    lines.extend([
        "INTERPRETATION NOTES",
        "-" * 70,
        "Permutation p-values use the plus-one correction.",
        "The same outcome permutations are used for all exposures.",
        "The primary analysis remains unchanged.",
        "Permutation testing is supplementary.",
        "P-values are not adjusted for multiple comparisons.",
        "Permutation inference assumes exchangeability.",
        "Countries may not be statistically independent.",
        "Notification rates may reflect testing and surveillance.",
        "Country-level association does not establish causation.",
        "",
        "Permutation analysis completed successfully."
    ])

    report = "\n".join(lines) + "\n"

    report_path = RESULTS / "permutation_summary.txt"

    report_path.write_text(
        report,
        encoding="utf-8"
    )

    print(report)

    print("Generated:", csv_path.name)
    print("Generated:", report_path.name)


# ============================================================
# 7. Script entry point
# ============================================================

if __name__ == "__main__":

    main()
