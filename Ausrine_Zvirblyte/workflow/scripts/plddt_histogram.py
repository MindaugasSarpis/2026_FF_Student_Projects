import csv
import sys
import traceback
from pathlib import Path

import matplotlib as mpl
import numpy as np

mpl.use("Agg")
import matplotlib.pyplot as plt

mpl.rcParams.update({
    "font.family": "sans-serif",
    "font.sans-serif": ["Helvetica Neue", "Helvetica", "Arial", "DejaVu Sans"],
    "pdf.fonttype": 42,
    "text.usetex": False,
})

BAR_COLOUR = "#5a5c7b" #"#6f8fb5"
LOW_COLOUR = "#ea6757"#"#c0392b"
NAMES_PER_COLUMN = 40


def best_structures(plddt_file, set_dir, best_dir):
    """(accession, best structure name, average pLDDT) for every protein. The best
    structure is the file in best_structures with the same name as one of the
    replicates in the protein folder."""
    set_dir, best_dir = Path(set_dir), Path(best_dir)
    best_files = sorted(best_dir.glob("*.cif"))
    rows = []
    with open(plddt_file) as handle:
        for line in handle:
            line = line.rstrip("\n")
            if not line:
                continue
            protein, _, score = line.partition("\t")
            replicate_names = {path.name for path in (set_dir / protein).glob("*.cif")}
            matches = [path.stem for path in best_files if path.name in replicate_names]
            if len(matches) != 1:
                raise ValueError(
                    f"Expected one best structure for {protein} in {best_dir}, found {len(matches)}"
                )
            rows.append((protein, matches[0], float(score)))
    if not rows:
        raise ValueError(f"No proteins found in {plddt_file}")
    return rows


def plot(rows, threshold, bin_width, pdf_path):
    scores = np.array([row[2] for row in rows])
    low = sorted((row for row in rows if row[2] < threshold), key=lambda row: row[2])

    edges = np.arange(0, 100 + bin_width, bin_width)
    counts, edges = np.histogram(scores, bins=edges)

    columns = max(1, -(-len(low) // NAMES_PER_COLUMN))
    height = max(5.0, min(len(low), NAMES_PER_COLUMN) * 0.2 + 1.5)
    fig, (ax, names) = plt.subplots(
        1, 2, figsize=(9 + 2.6 * columns, height),
        gridspec_kw={"width_ratios": [9, 2.6 * columns], "wspace": 0.05},
    )

    colours = [LOW_COLOUR if right <= threshold else BAR_COLOUR for right in edges[1:]]
    ax.bar(edges[:-1], counts, width=bin_width, align="edge", color=colours, edgecolor="black", linewidth=0.8)
    ax.axvline(threshold, color="black", linestyle="--", linewidth=1.2)
    ax.text(threshold, 1.01, f"{threshold:g}", transform=ax.get_xaxis_transform(), ha="center", va="bottom")
    ax.set_xlim(0, 100)
    ax.set_ylim(0, max(counts.max(), 1) * 1.1)
    ax.yaxis.get_major_locator().set_params(integer=True)
    ax.set_xlabel("Average pLDDT of the best structure", fontsize=12)
    ax.set_ylabel("Number of structures", fontsize=12)
    ax.set_title(f"Average pLDDT of the best structures ({len(rows)} proteins)", pad=18, fontsize=14)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)

    names.axis("off")
    names.set_xlim(0, columns)
    names.set_ylim(0, 1)
    names.text(0, 1, f"pLDDT below {threshold:g} ({len(low)})", va="top", fontweight="bold", fontsize=11,
               transform=names.transData)
    if not low:
        names.text(0, 0.93, "none", va="top", fontsize=10, color="#555")
    for k, (protein, name, score) in enumerate(low):
        column, line = divmod(k, NAMES_PER_COLUMN)
        names.text(column, 0.93 - line * 0.2 / height, f"{name}  ({score:.1f})",
                   va="top", fontsize=9, color=LOW_COLOUR)

    fig.savefig(pdf_path, bbox_inches="tight")
    plt.close(fig)


def main(plddt_file, set_dir, best_dir, threshold, bin_width, pdf_path, csv_path):
    rows = best_structures(plddt_file, set_dir, best_dir)
    with open(csv_path, "w", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(["protein", "best_structure", "avg_plddt"])
        writer.writerows((protein, name, f"{score:.2f}") for protein, name, score in rows)
    plot(rows, threshold, bin_width, pdf_path)
    low = sum(1 for row in rows if row[2] < threshold)
    print(f"{len(rows)} structures, {low} with an average pLDDT below {threshold}", file=sys.stderr)


if __name__ == "__main__":
    with open(snakemake.log[0], "w") as log:
        sys.stderr = log
        try:
            main(
                snakemake.input.plddt,
                snakemake.params.set_dir,
                snakemake.input.best_dir,
                snakemake.params.threshold,
                snakemake.params.bin_width,
                snakemake.output.pdf,
                snakemake.output.csv,
            )
        except Exception:
            traceback.print_exc()
            sys.exit(1)