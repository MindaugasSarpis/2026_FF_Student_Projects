
from pathlib import Path

import matplotlib
matplotlib.use("Agg")  # Do not open a separate plotting window

import matplotlib.pyplot as plt
import pandas as pd

from scipy.cluster.hierarchy import linkage, dendrogram
from scipy.spatial.distance import squareform


# --------------------------------------------------
# 1. Define project paths
# --------------------------------------------------

PROJECT_DIR = Path(__file__).resolve().parent.parent

INPUT_FILE = PROJECT_DIR / "results" / "tables" / "p_distance_matrix.csv"
OUTPUT_DIR = PROJECT_DIR / "results" / "figures"
OUTPUT_FILE = OUTPUT_DIR / "upgma_tree.png"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


# --------------------------------------------------
# 2. Load the distance matrix
# --------------------------------------------------

df = pd.read_csv(INPUT_FILE, index_col=0)

# Make sure rows and columns have the same order
df = df.loc[df.index, df.index]

# Convert values to numeric
df = df.astype(float)

# Check the matrix
if df.isna().any().any():
    raise ValueError("The distance matrix contains missing values (NaN).")

if not (df.values == df.values.T).all():
    raise ValueError("The distance matrix is not symmetric.")

if not (df.values.diagonal() == 0).all():
    raise ValueError("The diagonal of the distance matrix must contain zeros.")

print("Distance matrix loaded successfully.")
print(df)


# --------------------------------------------------
# 3. Convert the matrix to condensed form
# --------------------------------------------------

distances = squareform(df.values)


# --------------------------------------------------
# 4. Perform UPGMA clustering
# --------------------------------------------------

Z = linkage(distances, method="average")


# --------------------------------------------------
# 5. Prepare species labels
# --------------------------------------------------

labels = [
    name.split(" ", 1)[1].split(" mitochondrion")[0]
    if " " in name else name
    for name in df.index
]


# --------------------------------------------------
# 6. Plot the phylogenetic tree
# --------------------------------------------------

fig, ax = plt.subplots(figsize=(12, 8))

dendrogram(
    Z,
    labels=labels,
    orientation="right",
    leaf_font_size=9,
    color_threshold=0,
    above_threshold_color="black",
    ax=ax
)

ax.set_title("UPGMA Phylogenetic Tree", fontsize=14)
ax.set_xlabel("Evolutionary distance (p-distance)")
ax.set_ylabel("Species")

ax.grid(axis="x", linestyle="--", alpha=0.4)

fig.tight_layout()


# --------------------------------------------------
# 7. Save the figure
# --------------------------------------------------

fig.savefig(
    OUTPUT_FILE,
    dpi=300,
    bbox_inches="tight",
    facecolor="white"
)

plt.close(fig)

print(f"\nUPGMA tree successfully saved to:\n{OUTPUT_FILE}")
