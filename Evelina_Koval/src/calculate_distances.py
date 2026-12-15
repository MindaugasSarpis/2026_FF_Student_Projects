
from pathlib import Path
from collections import Counter
import math
import re

import numpy as np
import pandas as pd

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt


# --------------------------------------------------
# 1. PROJECT PATHS
# --------------------------------------------------

PROJECT_DIR = Path(__file__).resolve().parent.parent

INPUT_FASTA = (
    PROJECT_DIR
    / "results"
    / "alignments"
    / "aligned_sequences.fasta"
)

METADATA_FILE = (
    PROJECT_DIR
    / "data"
    / "species_metadata.csv"
)

TABLES_DIR = PROJECT_DIR / "results" / "tables"
FIGURES_DIR = PROJECT_DIR / "results" / "figures"

TABLES_DIR.mkdir(parents=True, exist_ok=True)
FIGURES_DIR.mkdir(parents=True, exist_ok=True)


# --------------------------------------------------
# 2. READ FASTA
# --------------------------------------------------

def read_fasta(file_path):
    sequences = {}
    current_name = None
    current_sequence = []

    with open(file_path, "r", encoding="utf-8-sig") as file:
        for line in file:
            line = line.strip()

            if not line:
                continue

            if line.startswith(">"):
                if current_name is not None:
                    sequences[current_name] = "".join(
                        current_sequence
                    ).upper()

                current_name = line[1:].strip()
                current_sequence = []

                if current_name in sequences:
                    raise ValueError(
                        f"Duplicate FASTA header: {current_name}"
                    )

            else:
                if current_name is None:
                    raise ValueError(
                        "Sequence data found before the first FASTA header."
                    )

                current_sequence.append("".join(line.split()))

        if current_name is not None:
            sequences[current_name] = "".join(
                current_sequence
            ).upper()

    return sequences


# --------------------------------------------------
# 3. READ METADATA
# --------------------------------------------------

def read_metadata(file_path):
    metadata = pd.read_csv(file_path, skipinitialspace=True)

    metadata.columns = metadata.columns.str.strip()

    for column in metadata.select_dtypes(include="object").columns:
        metadata[column] = metadata[column].str.strip()

    required = {"organism", "name", "accession"}

    missing = required - set(metadata.columns)

    if missing:
        raise ValueError(
            f"Missing metadata columns: {missing}"
        )

    metadata["accession_clean"] = (
        metadata["accession"]
        .str.replace(r"\.\d+$", "", regex=True)
    )

    metadata["organism_id"] = (
        metadata["organism"]
        .str.replace(" ", "_", regex=False)
    )

    return metadata


# --------------------------------------------------
# 4. MATCH FASTA HEADERS TO METADATA
# --------------------------------------------------

def identify_species(header, metadata):

    # First try to find a GenBank accession in the header.
    accession_match = re.search(
        r"([A-Z]{1,3}_?\d+)(?:\.\d+)?",
        header
    )

    if accession_match:
        accession = accession_match.group(1)

        match = metadata[
            metadata["accession_clean"] == accession
        ]

        if len(match) == 1:
            return match.iloc[0]

    # Otherwise try the species identifier.
    first_word = header.split()[0]

    match = metadata[
        metadata["organism_id"] == first_word
    ]

    if len(match) == 1:
        return match.iloc[0]

    # Last attempt: search for the scientific name in the header.
    for _, row in metadata.iterrows():
        if row["organism"] in header:
            return row

    raise ValueError(
        f"Could not match FASTA header to metadata:\n{header}"
    )


# --------------------------------------------------
# 5. LOAD INPUT DATA
# --------------------------------------------------

if not INPUT_FASTA.exists():
    raise FileNotFoundError(INPUT_FASTA)

if not METADATA_FILE.exists():
    raise FileNotFoundError(METADATA_FILE)

sequences = read_fasta(INPUT_FASTA)
metadata = read_metadata(METADATA_FILE)

if len(sequences) < 2:
    raise ValueError("At least two sequences are required.")

sequence_names = list(sequences.keys())
sequence_list = list(sequences.values())

# Match every sequence to its metadata row.
species_info = [
    identify_species(name, metadata)
    for name in sequence_names
]

# Use readable labels for the graphs.
labels = [
    f"{row['name']}\n{row['organism']}"
    for row in species_info
]

alignment_lengths = {
    len(sequence) for sequence in sequence_list
}

if len(alignment_lengths) != 1:
    raise ValueError(
        "Sequences have different lengths. "
        "Check the alignment before calculating distances."
    )

alignment_length = alignment_lengths.pop()

print(f"Sequences loaded: {len(sequences)}")
print(f"Alignment length: {alignment_length} sites")


# --------------------------------------------------
# 6. CALCULATE PAIRWISE DISTANCES
# --------------------------------------------------

VALID_BASES = {"A", "T", "G", "C"}

TRANSITIONS = {
    ("A", "G"), ("G", "A"),
    ("C", "T"), ("T", "C")
}


def calculate_pairwise(seq1, seq2):

    comparable_sites = 0
    differences = 0
    transitions = 0
    transversions = 0

    for base1, base2 in zip(seq1, seq2):

        # Exclude gaps and ambiguous nucleotides.
        if base1 not in VALID_BASES or base2 not in VALID_BASES:
            continue

        comparable_sites += 1

        if base1 != base2:
            differences += 1

            if (base1, base2) in TRANSITIONS:
                transitions += 1
            else:
                transversions += 1

    if comparable_sites == 0:
        return {
            "Compared_sites": 0,
            "Differences": differences,
            "Transitions": transitions,
            "Transversions": transversions,
            "P_distance": np.nan,
            "K2P_distance": np.nan
        }

    p_distance = differences / comparable_sites

    P = transitions / comparable_sites
    Q = transversions / comparable_sites

    # Kimura two-parameter model.
    term1 = 1 - 2 * P - Q
    term2 = 1 - 2 * Q

    if term1 > 0 and term2 > 0:
        k2p_distance = (
            -0.5 * math.log(term1)
            -0.25 * math.log(term2)
        )
    else:
        # The K2P formula is undefined for these values.
        k2p_distance = np.nan

    return {
        "Compared_sites": comparable_sites,
        "Differences": differences,
        "Transitions": transitions,
        "Transversions": transversions,
        "P_distance": p_distance,
        "K2P_distance": k2p_distance
    }


# --------------------------------------------------
# 7. CALCULATE DISTANCE MATRICES
# --------------------------------------------------

n = len(sequence_names)

p_matrix = np.full((n, n), np.nan)
k2p_matrix = np.full((n, n), np.nan)
sites_matrix = np.zeros((n, n), dtype=int)

np.fill_diagonal(p_matrix, 0)
np.fill_diagonal(k2p_matrix, 0)

pairwise_results = []

for i in range(n):

    for j in range(i + 1, n):

        result = calculate_pairwise(
            sequence_list[i],
            sequence_list[j]
        )

        p_matrix[i, j] = result["P_distance"]
        p_matrix[j, i] = result["P_distance"]

        k2p_matrix[i, j] = result["K2P_distance"]
        k2p_matrix[j, i] = result["K2P_distance"]

        sites_matrix[i, j] = result["Compared_sites"]
        sites_matrix[j, i] = result["Compared_sites"]

        pairwise_results.append({
            "Species_1": species_info[i]["organism"],
            "Species_2": species_info[j]["organism"],
            **result
        })


# --------------------------------------------------
# 8. SAVE TABLES
# --------------------------------------------------

pairwise_df = pd.DataFrame(pairwise_results)

pairwise_df["P_distance_percent"] = (
    pairwise_df["P_distance"] * 100
)

pairwise_df.to_csv(
    TABLES_DIR / "pairwise_genetic_distances.csv",
    index=False
)

p_df = pd.DataFrame(
    p_matrix,
    index=labels,
    columns=labels
)

k2p_df = pd.DataFrame(
    k2p_matrix,
    index=labels,
    columns=labels
)

sites_df = pd.DataFrame(
    sites_matrix,
    index=labels,
    columns=labels
)

p_df.to_csv(TABLES_DIR / "p_distance_matrix.csv")
k2p_df.to_csv(TABLES_DIR / "k2p_distance_matrix.csv")
sites_df.to_csv(TABLES_DIR / "comparable_sites_matrix.csv")

print("Distance matrices and pairwise table saved.")


# --------------------------------------------------
# 9. CREATE HEATMAPS
# --------------------------------------------------

def create_heatmap(
    matrix,
    title,
    filename,
    cmap,
    colorbar_label,
    number_format
):

    fig, ax = plt.subplots(figsize=(10, 8))

    # Mask undefined values.
    masked_matrix = np.ma.masked_invalid(matrix)

    finite_values = matrix[np.isfinite(matrix)]

    if len(finite_values) == 0:
        raise ValueError(
            f"No valid distances available for {filename}"
        )

    vmax = np.max(finite_values)

    if vmax == 0:
        vmax = 1

    image = ax.imshow(
        masked_matrix,
        cmap=cmap,
        interpolation="nearest",
        vmin=0,
        vmax=vmax
    )

    ax.set_xticks(range(n))
    ax.set_yticks(range(n))

    ax.set_xticklabels(
        labels,
        rotation=45,
        ha="right",
        fontsize=8
    )

    ax.set_yticklabels(labels, fontsize=8)

    ax.set_title(
        title,
        fontsize=14,
        fontweight="bold",
        pad=18
    )

    ax.set_xlabel("Species")
    ax.set_ylabel("Species")

    colorbar = fig.colorbar(
        image,
        ax=ax,
        fraction=0.046,
        pad=0.04
    )

    colorbar.set_label(colorbar_label)

    # Add values inside the cells.
    for i in range(n):
        for j in range(n):

            value = matrix[i, j]

            if np.isfinite(value):
                text_color = (
                    "white" if value > vmax * 0.5 else "black"
                )

                ax.text(
                    j,
                    i,
                    number_format.format(value),
                    ha="center",
                    va="center",
                    fontsize=8,
                    color=text_color
                )

            else:
                ax.text(
                    j,
                    i,
                    "NA",
                    ha="center",
                    va="center",
                    fontsize=8,
                    color="black"
                )

    # Add cell boundaries for readability.
    ax.set_xticks(
        np.arange(-0.5, n, 1),
        minor=True
    )

    ax.set_yticks(
        np.arange(-0.5, n, 1),
        minor=True
    )

    ax.grid(
        which="minor",
        color="white",
        linestyle="-",
        linewidth=1
    )

    ax.tick_params(which="minor", bottom=False, left=False)

    fig.tight_layout()

    output_path = FIGURES_DIR / filename

    fig.savefig(
        output_path,
        dpi=300,
        bbox_inches="tight",
        facecolor="white"
    )

    plt.close(fig)

    print("Heatmap saved:", output_path)


# p-distance: percentage difference between sequences.
create_heatmap(
    p_matrix * 100,
    title="Pairwise p-distance Between Primate COX1 Sequences",
    filename="p_distance_heatmap.png",
    cmap="YlGnBu",
    colorbar_label="Different nucleotides (%)",
    number_format="{:.2f}"
)

# K2P: model-corrected substitutions per site.
create_heatmap(
    k2p_matrix,
    title="Kimura 2-Parameter Genetic Distances",
    filename="k2p_distance_heatmap.png",
    cmap="magma",
    colorbar_label="Substitutions per site",
    number_format="{:.4f}"
)


# --------------------------------------------------
# 10. FINAL SUMMARY
# --------------------------------------------------

expected_comparisons = n * (n - 1) // 2

print("\nAnalysis completed successfully.")
print(f"Species: {n}")
print(f"Pairwise comparisons: {expected_comparisons}")
print(f"Alignment length: {alignment_length} sites")

print("\nComparable sites per pair:")
print(
    pd.Series(
        [x["Compared_sites"] for x in pairwise_results]
    ).describe()
)

print("\nResults saved in:")
print(TABLES_DIR)
print(FIGURES_DIR)
