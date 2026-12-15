
from pathlib import Path
from collections import Counter
import re

import pandas as pd
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt


# --------------------------------------------------
# 1. PROJECT PATHS
# --------------------------------------------------

PROJECT_DIR = Path(__file__).resolve().parent.parent

INPUT_FASTA = PROJECT_DIR / "data" / "raw" / "sequences.fasta"
METADATA_FILE = PROJECT_DIR / "data" / "species_metadata.csv"

TABLE_DIR = PROJECT_DIR / "results" / "tables"
FIGURE_DIR = PROJECT_DIR / "results" / "figures"

TABLE_DIR.mkdir(parents=True, exist_ok=True)
FIGURE_DIR.mkdir(parents=True, exist_ok=True)


# --------------------------------------------------
# 2. READ FASTA
# --------------------------------------------------

def read_fasta(file_path):
    records = {}
    current_id = None
    sequence_parts = []

    with open(file_path, "r", encoding="utf-8-sig") as file:
        for line in file:
            line = line.strip()

            if not line:
                continue

            if line.startswith(">"):

                if current_id is not None:
                    records[current_id] = "".join(sequence_parts).upper()

                # Use the first element of the FASTA header
                current_id = line[1:].split()[0]
                sequence_parts = []

                if current_id in records:
                    raise ValueError(
                        f"Duplicate FASTA ID: {current_id}"
                    )

            else:
                if current_id is None:
                    raise ValueError(
                        "Sequence found before first FASTA header."
                    )

                sequence_parts.append("".join(line.split()))

        if current_id is not None:
            records[current_id] = "".join(sequence_parts).upper()

    return records


# --------------------------------------------------
# 3. NORMALIZE GENBANK ACCESSIONS
# --------------------------------------------------

def normalize_accession(identifier):
    """
    Extract the accession from a FASTA ID.

    Examples:
        NC_001644.1:5322-6863 -> NC_001644
        NC_001643.1           -> NC_001643
        PZ630908.1:...        -> PZ630908
    """

    match = re.match(
        r"([A-Z]{1,3}_?\d+)",
        str(identifier).strip()
    )

    if match:
        return match.group(1)

    raise ValueError(
        f"Could not extract accession from FASTA ID: {identifier}"
    )


# --------------------------------------------------
# 4. READ AND CLEAN METADATA
# --------------------------------------------------

def read_metadata(file_path):

    metadata = pd.read_csv(
        file_path,
        skipinitialspace=True
    )

    metadata.columns = metadata.columns.str.strip()

    for column in metadata.select_dtypes(include="object").columns:
        metadata[column] = metadata[column].str.strip()

    required = {
        "organism",
        "name",
        "accession",
        "gene"
    }

    missing = required - set(metadata.columns)

    if missing:
        raise ValueError(
            f"Missing metadata columns: {missing}"
        )

    # Normalize accessions in metadata too
    metadata["accession_normalized"] = (
        metadata["accession"]
        .astype(str)
        .str.strip()
        .str.extract(r"^([A-Z]{1,3}_?\d+)", expand=False)
    )

    if metadata["accession_normalized"].isna().any():
        invalid = metadata.loc[
            metadata["accession_normalized"].isna(),
            "accession"
        ].tolist()

        raise ValueError(
            f"Could not normalize metadata accessions: {invalid}"
        )

    # Accessions must uniquely identify the metadata rows
    if metadata["accession_normalized"].duplicated().any():
        duplicates = metadata.loc[
            metadata["accession_normalized"].duplicated(keep=False),
            "accession"
        ].tolist()

        raise ValueError(
            f"Duplicate accessions in metadata: {duplicates}"
        )

    return metadata.set_index("accession_normalized")


# --------------------------------------------------
# 5. LOAD DATA
# --------------------------------------------------

if not INPUT_FASTA.exists():
    raise FileNotFoundError(
        f"FASTA file not found: {INPUT_FASTA}"
    )

if not METADATA_FILE.exists():
    raise FileNotFoundError(
        f"Metadata file not found: {METADATA_FILE}"
    )

sequences = read_fasta(INPUT_FASTA)
metadata = read_metadata(METADATA_FILE)

print(f"Sequences loaded: {len(sequences)}")
print(f"Metadata records loaded: {len(metadata)}")


# --------------------------------------------------
# 6. CALCULATE SEQUENCE STATISTICS
# --------------------------------------------------

results = []

for sequence_id, sequence in sequences.items():

    # Extract accession from the FASTA header
    accession = normalize_accession(sequence_id)

    # Match accession with metadata
    if accession not in metadata.index:
        raise ValueError(
            f"No metadata found for accession: {accession} "
            f"(FASTA ID: {sequence_id})"
        )

    info = metadata.loc[accession]

    # Count nucleotides
    counts = Counter(sequence)

    A = counts["A"]
    T = counts["T"]
    G = counts["G"]
    C = counts["C"]

    length = len(sequence)

    canonical_count = A + T + G + C
    ambiguous_count = length - canonical_count

    if canonical_count == 0:
        raise ValueError(
            f"No valid nucleotides in {sequence_id}"
        )

    # Calculate percentages
    results.append({

        "Sequence_ID": sequence_id,
        "Organism": info["organism"],
        "Common_name": info["name"],
        "Accession": info["accession"],
        "Gene": info["gene"],

        "Length_bp": length,

        "A_count": A,
        "T_count": T,
        "G_count": G,
        "C_count": C,

        "Ambiguous_bases": ambiguous_count,

        "A_percent": A / canonical_count * 100,
        "T_percent": T / canonical_count * 100,
        "G_percent": G / canonical_count * 100,
        "C_percent": C / canonical_count * 100,

        "GC_percent": (G + C) / canonical_count * 100

    })


df = pd.DataFrame(results)


# --------------------------------------------------
# 7. SORT RESULTS BY METADATA ORDER
# --------------------------------------------------

metadata_order = list(metadata.index)

df["sort_order"] = df["Accession"].map(
    lambda x: metadata_order.index(
        normalize_accession(x)
    )
)

df = (
    df.sort_values("sort_order")
    .drop(columns="sort_order")
    .reset_index(drop=True)
)


# --------------------------------------------------
# 8. SAVE STATISTICS TABLE
# --------------------------------------------------

table_path = TABLE_DIR / "sequence_summary.csv"

df.to_csv(
    table_path,
    index=False
)

print("\nSEQUENCE STATISTICS")

print(
    df[
        [
            "Organism",
            "Length_bp",
            "GC_percent",
            "Ambiguous_bases"
        ]
    ].to_string(index=False)
)

print("\nStatistics table saved:", table_path)


# --------------------------------------------------
# 9. PREPARE GRAPH LABELS
# --------------------------------------------------

df["Graph_label"] = (
    df["Common_name"]
    + "\n"
    + df["Organism"]
)


# --------------------------------------------------
# 10. GRAPH 1: GC CONTENT
# --------------------------------------------------

gc_df = df.sort_values(
    "GC_percent",
    ascending=True
)

fig, ax = plt.subplots(figsize=(10, 6))

bars = ax.barh(
    gc_df["Graph_label"],
    gc_df["GC_percent"],
    height=0.65,
    color="#4C8C85",
    edgecolor="black",
    linewidth=0.5
)

for bar, value in zip(bars, gc_df["GC_percent"]):

    ax.text(
        value + 0.25,
        bar.get_y() + bar.get_height() / 2,
        f"{value:.2f}%",
        va="center",
        fontsize=9
    )

ax.set_title(
    "GC Content of Primate COX1 Sequences",
    fontsize=14,
    fontweight="bold",
    pad=15
)

ax.set_xlabel("GC content (%)")
ax.set_ylabel("Species")

ax.set_xlim(
    0,
    max(gc_df["GC_percent"]) + 7
)

ax.grid(
    axis="x",
    linestyle="--",
    alpha=0.35
)

ax.set_axisbelow(True)

fig.tight_layout()

gc_path = FIGURE_DIR / "gc_content.png"

fig.savefig(
    gc_path,
    dpi=300,
    bbox_inches="tight",
    facecolor="white"
)

plt.close(fig)

print("\nGC content graph saved:", gc_path)


# --------------------------------------------------
# 11. GRAPH 2: NUCLEOTIDE COMPOSITION
# --------------------------------------------------

composition = df.set_index("Graph_label")[
    [
        "A_percent",
        "T_percent",
        "G_percent",
        "C_percent"
    ]
]

fig, ax = plt.subplots(figsize=(10, 6))

colors = [
    "#4C78A8",  # A
    "#F2CF5B",  # T
    "#59A14F",  # G
    "#E07B67"   # C
]

composition.plot(
    kind="barh",
    stacked=True,
    ax=ax,
    color=colors,
    width=0.7,
    edgecolor="white",
    linewidth=0.5
)

ax.set_title(
    "Nucleotide Composition of Primate COX1 Sequences",
    fontsize=14,
    fontweight="bold",
    pad=15
)

ax.set_xlabel("Nucleotide frequency (%)")
ax.set_ylabel("Species")

ax.set_xlim(0, 100)

ax.legend(
    [
        "Adenine (A)",
        "Thymine (T)",
        "Guanine (G)",
        "Cytosine (C)"
    ],
    title="Nucleotide",
    loc="lower center",
    bbox_to_anchor=(0.5, -0.22),
    ncol=4,
    frameon=False
)

ax.grid(
    axis="x",
    linestyle="--",
    alpha=0.3
)

ax.set_axisbelow(True)

fig.tight_layout()

composition_path = (
    FIGURE_DIR / "nucleotide_composition.png"
)

fig.savefig(
    composition_path,
    dpi=300,
    bbox_inches="tight",
    facecolor="white"
)

plt.close(fig)

print("Nucleotide composition graph saved:", composition_path)


# --------------------------------------------------
# 12. FINISH
# --------------------------------------------------

print("\nAnalysis completed successfully.")

print(f"Sequences analysed: {len(df)}")

print(
    "All results saved in:",
    TABLE_DIR,
    "and",
    FIGURE_DIR
)
