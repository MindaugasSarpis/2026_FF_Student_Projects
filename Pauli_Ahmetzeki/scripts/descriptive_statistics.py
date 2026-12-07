
import json
from pathlib import Path

import pandas as pd


# --------------------------------------------------
# 1. Locate project files and load configuration
# --------------------------------------------------

ROOT = Path(__file__).resolve().parents[1]

with open(ROOT / "config.json", encoding="utf-8") as file:
    config = json.load(file)

YEAR = config["analysis_year"]

PROCESSED = ROOT / config["processed_data_directory"]
RESULTS = ROOT / config["results_directory"]

RESULTS.mkdir(parents=True, exist_ok=True)

VARIABLES = [
    config["outcome"],
    config["primary_exposure"],
    *config["secondary_exposures"]
]

LABELS = {
    "chlamydia_rate": "Chlamydia notification rate",
    "health_pct_gdp": "Healthcare expenditure (% GDP)",
    "health_eur_capita": "Healthcare expenditure per capita",
    "gdp_eur_capita": "GDP per capita"
}

UNITS = {
    "chlamydia_rate": "Notifications per 100,000 population",
    "health_pct_gdp": "% GDP",
    "health_eur_capita": "EUR per inhabitant",
    "gdp_eur_capita": "EUR per inhabitant"
}


# --------------------------------------------------
# 2. Load the analytical dataset
# --------------------------------------------------

df = pd.read_csv(
    PROCESSED / "analysis_dataset.csv"
)

assert df["year"].eq(YEAR).all()
assert df["geo"].is_unique
assert df[VARIABLES].notna().all().all()


# --------------------------------------------------
# 3. Calculate descriptive statistics
# --------------------------------------------------

summary_rows = []

for variable in VARIABLES:

    values = df[variable]

    q1 = values.quantile(0.25)
    q3 = values.quantile(0.75)

    iqr = q3 - q1

    lower_fence = q1 - 1.5 * iqr
    upper_fence = q3 + 1.5 * iqr

    summary_rows.append({
        "variable": variable,
        "label": LABELS[variable],
        "unit": UNITS[variable],
        "n": values.count(),
        "mean": values.mean(),
        "median": values.median(),
        "standard_deviation": values.std(ddof=1),
        "minimum": values.min(),
        "q1": q1,
        "q3": q3,
        "maximum": values.max(),
        "range": values.max() - values.min(),
        "iqr": iqr,
        "skewness": values.skew(),
        "lower_fence": lower_fence,
        "upper_fence": upper_fence
    })

summary = pd.DataFrame(summary_rows)

summary.to_csv(
    RESULTS / "descriptive_statistics.csv",
    index=False
)


# --------------------------------------------------
# 4. Generate country rankings
# --------------------------------------------------

ranking_tables = []

for variable in VARIABLES:

    ranking = df[
        ["country", "geo", "year", variable]
    ].copy()

    ranking = ranking.rename(
        columns={variable: "value"}
    )

    ranking["variable"] = variable
    ranking["unit"] = UNITS[variable]

    ranking["rank"] = ranking["value"].rank(
        method="min",
        ascending=False
    ).astype(int)

    ranking = ranking.sort_values(
        ["rank", "country"]
    )

    ranking = ranking[
        [
            "variable",
            "rank",
            "country",
            "geo",
            "year",
            "value",
            "unit"
        ]
    ]

    ranking_tables.append(ranking)

rankings = pd.concat(
    ranking_tables,
    ignore_index=True
)

rankings.to_csv(
    RESULTS / "country_rankings.csv",
    index=False
)


# --------------------------------------------------
# 5. Identify potential outliers
# --------------------------------------------------

outlier_rows = []

for variable in VARIABLES:

    statistics = summary.loc[
        summary["variable"] == variable
    ].iloc[0]

    lower = statistics["lower_fence"]
    upper = statistics["upper_fence"]

    mask = (
        (df[variable] < lower)
        | (df[variable] > upper)
    )

    for _, row in df.loc[mask].iterrows():

        direction = (
            "Low" if row[variable] < lower else "High"
        )

        outlier_rows.append({
            "variable": variable,
            "country": row["country"],
            "geo": row["geo"],
            "year": YEAR,
            "value": row[variable],
            "lower_fence": lower,
            "upper_fence": upper,
            "direction": direction
        })

outliers = pd.DataFrame(
    outlier_rows,
    columns=[
        "variable",
        "country",
        "geo",
        "year",
        "value",
        "lower_fence",
        "upper_fence",
        "direction"
    ]
)

outliers.to_csv(
    RESULTS / "potential_outliers.csv",
    index=False
)


# --------------------------------------------------
# 6. Generate a readable statistical report
# --------------------------------------------------

report_lines = [
    "DESCRIPTIVE STATISTICAL ANALYSIS",
    "=" * 60,
    f"Analysis year: {YEAR}",
    f"Countries included: {len(df)}",
    "",
    "Unit of analysis: country",
    "Statistics are unweighted across countries.",
    "Standard deviation uses n-1 (ddof=1).",
    "Potential outliers use the 1.5 x IQR rule.",
    "Potential outliers are retained in the dataset.",
    ""
]

for _, row in summary.iterrows():

    report_lines.extend([
        row["label"],
        "-" * 60,
        f"Unit: {row['unit']}",
        f"Count: {row['n']}",
        f"Mean: {row['mean']:.2f}",
        f"Median: {row['median']:.2f}",
        f"Standard deviation: {row['standard_deviation']:.2f}",
        f"Minimum: {row['minimum']:.2f}",
        f"Q1: {row['q1']:.2f}",
        f"Q3: {row['q3']:.2f}",
        f"Maximum: {row['maximum']:.2f}",
        f"Range: {row['range']:.2f}",
        f"IQR: {row['iqr']:.2f}",
        f"Skewness: {row['skewness']:.3f}",
        f"Lower fence: {row['lower_fence']:.2f}",
        f"Upper fence: {row['upper_fence']:.2f}",
        ""
    ])

report_lines.extend([
    "POTENTIAL OUTLIERS",
    "=" * 60
])

if outliers.empty:

    report_lines.append(
        "No potential outliers identified."
    )

else:

    report_lines.append(
        outliers.to_string(index=False)
    )

report_lines.extend([
    "",
    "INTERPRETATION NOTES",
    "=" * 60,
    "Country-level averages are not population-weighted.",
    "Notification rates do not measure true prevalence.",
    "Potential outliers are not necessarily data errors.",
    "Descriptive statistics do not establish causality."
])

report = "\n".join(report_lines) + "\n"

(RESULTS / "descriptive_summary.txt").write_text(
    report,
    encoding="utf-8"
)

print()
print(report)


# --------------------------------------------------
# 7. Validate generated results
# --------------------------------------------------

assert len(summary) == len(VARIABLES)

assert summary["n"].eq(len(df)).all()

assert len(rankings) == len(df) * len(VARIABLES)

assert (summary["iqr"] >= 0).all()

assert (summary["standard_deviation"] >= 0).all()

print("Generated files:")

for filename in [
    "descriptive_statistics.csv",
    "country_rankings.csv",
    "potential_outliers.csv",
    "descriptive_summary.txt"
]:

    print(RESULTS / filename)

print("\nDescriptive statistical analysis completed.")
