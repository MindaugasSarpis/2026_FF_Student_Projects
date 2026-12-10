
import json
from pathlib import Path

import matplotlib

# Use a non-interactive backend for reproducible
# figure generation, including automated rebuilds.
matplotlib.use("Agg")

import matplotlib.pyplot as plt
import pandas as pd


# --------------------------------------------------
# 1. Load configuration and analytical dataset
# --------------------------------------------------

ROOT = Path(__file__).resolve().parents[1]

with open(ROOT / "config.json", encoding="utf-8") as file:
    config = json.load(file)

YEAR = config["analysis_year"]

PROCESSED = ROOT / config["processed_data_directory"]
FIGURES = ROOT / config["figures_directory"]

FIGURES.mkdir(parents=True, exist_ok=True)

df = pd.read_csv(
    PROCESSED / "analysis_dataset.csv"
)

OUTCOME = config["outcome"]
PRIMARY = config["primary_exposure"]

EXPOSURES = [
    PRIMARY,
    *config["secondary_exposures"]
]

VARIABLES = [
    OUTCOME,
    *EXPOSURES
]

N = len(df)

assert df["year"].eq(YEAR).all()
assert df["geo"].is_unique
assert df[VARIABLES].notna().all().all()


# --------------------------------------------------
# 2. Figure labels and styling
# --------------------------------------------------

LABELS = {
    "chlamydia_rate":
        "Chlamydia notification rate",
    "health_pct_gdp":
        "Healthcare expenditure (% GDP)",
    "health_eur_capita":
        "Healthcare expenditure per capita",
    "gdp_eur_capita":
        "GDP per capita"
}

AXIS_LABELS = {
    "chlamydia_rate":
        "Notifications per 100,000 population",
    "health_pct_gdp":
        "Healthcare expenditure (% GDP)",
    "health_eur_capita":
        "Healthcare expenditure (EUR per inhabitant)",
    "gdp_eur_capita":
        "GDP (EUR per inhabitant)"
}

SOURCE = (
    "Sources: ECDC Annual Epidemiological Report "
    "2024, Table 1; Eurostat tps00207 and nama_10_pc."
)

SUBTITLE = (
    f"EU/EEA complete-case dataset | "
    f"{YEAR} | n = {N} countries"
)

plt.rcParams.update({
    "font.size": 10,
    "axes.titlesize": 12,
    "axes.labelsize": 10,
    "figure.titlesize": 15,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "savefig.dpi": 300
})

generated_files = []


# --------------------------------------------------
# 3. Reusable figure-saving function
# --------------------------------------------------

def save_figure(fig, filename, title):

    fig.suptitle(
        title,
        fontweight="bold",
        y=0.99
    )

    fig.text(
        0.5,
        0.915,
        SUBTITLE,
        ha="center",
        fontsize=9
    )

    fig.text(
        0.02,
        0.015,
        SOURCE,
        fontsize=8,
        ha="left",
        wrap=True
    )

    fig.tight_layout(
        rect=[0, 0.055, 1, 0.87]
    )

    for extension in ["png", "pdf"]:

        path = FIGURES / (
            f"{filename}.{extension}"
        )
        metadata = (
            {
            "CreationDate": None,
            "ModDate": None,
            }
        )
        fig.savefig(
            path,
            dpi=300,
            bbox_inches="tight",
            facecolor="white",
            metadata=metadata,
        )

        generated_files.append(path)

        print("Generated:", path.name)

    plt.close(fig)


# --------------------------------------------------
# 4. Figure 1: Histograms
# --------------------------------------------------

fig, axes = plt.subplots(
    2,
    2,
    figsize=(12, 9)
)

for ax, variable in zip(
    axes.flat,
    VARIABLES
):

    values = df[variable]

    ax.hist(
        values,
        bins=7,
        edgecolor="white",
        alpha=0.85
    )

    ax.axvline(
        values.mean(),
        color="#B45309",
        linestyle="--",
        linewidth=1.8,
        label=f"Mean: {values.mean():,.2f}"
    )

    ax.axvline(
        values.median(),
        color="#1F2937",
        linestyle=":",
        linewidth=2,
        label=f"Median: {values.median():,.2f}"
    )

    ax.set_title(LABELS[variable])

    ax.set_xlabel(AXIS_LABELS[variable])
    ax.set_ylabel("Number of countries")

    ax.legend(fontsize=8)

    ax.grid(
        axis="y",
        alpha=0.2
    )

save_figure(
    fig,
    "01_distributions",
    "Distributions of analytical variables"
)


# --------------------------------------------------
# 5. Figure 2: Box plots
# --------------------------------------------------

fig, axes = plt.subplots(
    2,
    2,
    figsize=(12, 8)
)

for ax, variable in zip(
    axes.flat,
    VARIABLES
):

    values = df[variable]

    ax.boxplot(
        values,
        orientation="horizontal",
        whis=1.5,
        showmeans=True,
        patch_artist=True,
        widths=0.4
    )

    ax.set_title(LABELS[variable])

    ax.set_xlabel(AXIS_LABELS[variable])

    ax.set_yticks([])

    ax.grid(
        axis="x",
        alpha=0.2
    )
fig.text(
    0.5,
    0.875,
    "Orange line: median | Green triangle: mean | "
    "Circles: potential outliers",
    ha="center",
    fontsize=9
)
save_figure(
    fig,
    "02_boxplots",
    "Variability and potential outliers"
)


# --------------------------------------------------
# 6. Reusable country-ranking function
# --------------------------------------------------

def country_ranking(
    variable,
    filename,
    title
):

    ranked = df.sort_values(
        variable,
        ascending=True
    )

    fig, ax = plt.subplots(
        figsize=(11, 10)
    )

    bars = ax.barh(
        ranked["country"],
        ranked[variable]
    )

    # Highlight Lithuania for local context.
    for bar, geo in zip(
        bars,
        ranked["geo"]
    ):

        if geo == "LT":

            bar.set_hatch("///")
            bar.set_edgecolor("black")

    numberformat = (
        "%.2f" if variable == PRIMARY else "%.1f"
    )
    ax.bar_label(
        bars,
        fmt=numberformat,
        padding=3,
        fontsize=8
    )

    ax.set_xlabel(
        AXIS_LABELS[variable]
    )

    ax.set_xlim(
        0,
        ranked[variable].max() * 1.18
    )

    ax.grid(
        axis="x",
        alpha=0.2
    )

    ax.set_axisbelow(True)

    save_figure(
        fig,
        filename,
        title
    )


# --------------------------------------------------
# 7. Figure 3: Chlamydia country ranking
# --------------------------------------------------

country_ranking(
    OUTCOME,
    "03_chlamydia_country_ranking",
    "Reported chlamydia notification rates by country"
)


# --------------------------------------------------
# 8. Figure 4: Healthcare expenditure ranking
# --------------------------------------------------

country_ranking(
    PRIMARY,
    "04_health_expenditure_country_ranking",
    "Healthcare expenditure as a percentage of GDP"
)


# --------------------------------------------------
# 9. Reusable scatter plot function
# --------------------------------------------------

def draw_scatter(
    ax,
    exposure,
    label_countries=False
):
    other_countries = df.loc[
        df["geo"] != "LT"
    ] 
    ax.scatter(
        other_countries[exposure],
        other_countries[OUTCOME],
        s=45,
        alpha=0.75
    )

    lithuania = df.loc[
        df["geo"] == "LT"
    ]

    ax.scatter(
        lithuania[exposure],
        lithuania[OUTCOME],
        marker="D",
        s=75,
        edgecolor="black",
        label="Lithuania"
    )

    ax.set_xlabel(
        AXIS_LABELS[exposure]
    )

    ax.set_ylabel(
        AXIS_LABELS[OUTCOME]
    )

    ax.grid(alpha=0.2)

    ax.set_axisbelow(True)

    
    if label_countries:

        selected = [
            "DK",
            "IS",
            "LT",
            "RO",
            "LI",
            "LU",
            "IE",
            "FI",
            "SE"
        ]

        for _, row in df.iterrows():

            if row["geo"] in selected:

                ax.annotate(
                    row["geo"],
                    (
                        row[exposure],
                        row[OUTCOME]
                    ),
                    xytext=(
                        (-16, -14)
                        if row["geo"] == "LT"
                        else (5, 5)
                    ),
                    textcoords="offset points",
                    fontsize=8
                )



# --------------------------------------------------
# 10. Figure 5: All explanatory variables
# --------------------------------------------------

fig, axes = plt.subplots(
    1,
    3,
    figsize=(16, 6)
)

for ax, exposure in zip(
    axes,
    EXPOSURES
):

    draw_scatter(
        ax,
        exposure
    )

    ax.set_title(
        LABELS[exposure]
    )

save_figure(
    fig,
    "05_exposure_scatterplots",
    "Exploratory associations with chlamydia notifications"
)


# --------------------------------------------------
# 11. Figure 6: Primary research question
# --------------------------------------------------

fig, ax = plt.subplots(
    figsize=(10, 7)
)

draw_scatter(
    ax,
    PRIMARY,
    label_countries=True
)

save_figure(
    fig,
    "06_primary_scatterplot",
    "Healthcare expenditure and chlamydia notifications"
)


# --------------------------------------------------
# 12. Figure 7: Supplementary logarithmic scale
# --------------------------------------------------

if (df[OUTCOME] > 0).all():

    fig, ax = plt.subplots(
        figsize=(10, 7)
    )

    draw_scatter(
        ax,
        PRIMARY,
        label_countries=True
    )

    ax.set_yscale("log")

    ax.set_ylabel(
        "Notifications per 100,000 population "
        "(logarithmic scale)"
    )

    save_figure(
        fig,
        "07_primary_scatterplot_log",
        "Healthcare expenditure and chlamydia notifications"
    )

else:

    print(
        "Logarithmic figure skipped: "
        "non-positive notification rates detected."
    )


# --------------------------------------------------
# 13. Validate generated figures
# --------------------------------------------------

for path in generated_files:

    assert path.is_file()
    assert path.stat().st_size > 0

print()
print("=" * 60)
print("VISUALISATION SUMMARY")
print("=" * 60)
print("Analysis year:", YEAR)
print("Countries included:", N)
print("Files generated:", len(generated_files))
print("Output directory:", FIGURES)
print("Visualisation generation completed.")
