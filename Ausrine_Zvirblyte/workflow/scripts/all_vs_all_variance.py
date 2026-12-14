import math
import re
import sys
import traceback
from collections import Counter
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import cmcrameri.cm as cmc
import matplotlib as mpl
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from Bio.PDB.MMCIF2Dict import MMCIF2Dict
from matplotlib.ticker import MultipleLocator
from mpl_toolkits.axes_grid1.inset_locator import inset_axes

ALPHABET_SIZE = 20  # size of the 3Di alphabet
GAPS = ("-", ".")
EXTENSIONS = re.compile(r"\.(cif|mmcif|pdb)(\.gz)?$", re.IGNORECASE)
CHAIN_SUFFIX = re.compile(r"_[A-Za-z0-9]$")

# fonts that are not installed are skipped, DejaVu Sans always exists
plt.rcParams.update({
    "text.usetex": False,
    "font.family": "sans-serif",
    "font.sans-serif": ["Helvetica Neue", "Helvetica", "Arial", "DejaVu Sans"],
    "font.size": 12,
    "pdf.fonttype": 42,
})


# ----------------------------------------------------------------------------
# input
# ----------------------------------------------------------------------------
def read_fasta(path):
    """List of (name, sequence); the sequence is upper case."""
    records, name, chunks = [], None, []
    with open(path) as handle:
        for line in handle:
            line = line.strip()
            if not line:
                continue
            if line.startswith(">"):
                if name is not None:
                    records.append((name, "".join(chunks).upper()))
                name, chunks = line[1:].strip(), []
            else:
                chunks.append(line)
    if name is not None:
        records.append((name, "".join(chunks).upper()))
    return records


def candidates(name):
    """Possible structure names for a name in the alignment. FoldMason names
    the sequences after the structure files, possibly with the extension or a
    chain suffix, so those are stripped as well."""
    without_ext = EXTENSIONS.sub("", name)
    without_chain = CHAIN_SUFFIX.sub("", name)
    return [
        name,
        without_ext,
        EXTENSIONS.sub("", without_chain),  # AAF69255.cif_A
        CHAIN_SUFFIX.sub("", without_ext),  # AAF69255_A.cif
        without_chain,
    ]


def find_structure(name, stems, lower_stems):
    for candidate in candidates(name):
        if candidate in stems:
            return stems[candidate]
    for candidate in candidates(name):
        matches = lower_stems.get(candidate.lower(), [])
        if len(matches) == 1:
            return matches[0]
    return None


def as_list(value):
    return [value] if isinstance(value, str) else list(value)


def ca_plddt(path):
    """pLDDT of every protein C-alpha atom of the first model, in residue order
    (AlphaFold 3 stores pLDDT as the B-factor)."""
    cif = MMCIF2Dict(str(path))
    groups = as_list(cif["_atom_site.group_PDB"])
    atoms = as_list(cif["_atom_site.label_atom_id"])
    bfactors = as_list(cif["_atom_site.B_iso_or_equiv"])
    models = as_list(cif.get("_atom_site.pdbx_PDB_model_num", ["1"] * len(groups)))
    first_model = models[0]
    return [
        float(bfactor)
        for group, atom, bfactor, model in zip(groups, atoms, bfactors, models)
        if group == "ATOM" and atom == "CA" and model == first_model
    ]


# ----------------------------------------------------------------------------
# statistics
# ----------------------------------------------------------------------------
def column_entropy(letters, norm):
    """Shannon entropy of the 3Di letters of one column (gaps already removed).
    norm 'alphabet': H / log2(20), norm 'column': H / log2(residues in column)."""
    n = len(letters)
    if n <= 1:
        return np.nan
    entropy = 0.0
    for count in Counter(letters).values():
        p = count / n
        entropy -= p * math.log2(p)
    denominator = math.log2(ALPHABET_SIZE) if norm == "alphabet" else math.log2(n)
    return entropy / denominator


def smooth(values, window):
    """Centred rolling mean that skips NaN; longer stretches of NaN are
    interpolated across so that the line is continuous."""
    smoothed = pd.Series(values, dtype=float).rolling(window=window, min_periods=1, center=True).mean()
    return smoothed.interpolate(limit_area="inside").tolist()


# ----------------------------------------------------------------------------
# plot
# ----------------------------------------------------------------------------
def plot(table, n_used, norm, window, title, pdf_path):
    fig, ax = plt.subplots(figsize=(14, 6))
    cmap = cmc.lipari.copy()

    # left axis: average pLDDT of each alignment position
    has_plddt = table["mean_plddt"].notna()
    ax.scatter(
        table.loc[has_plddt, "position"],
        table.loc[has_plddt, "mean_plddt"],
        c=table.loc[has_plddt, "mean_plddt"],
        cmap=cmap, vmin=0, vmax=100,
        alpha=1.0, edgecolors="none", s=50,
    )
    ax.set_xlabel("3Di alignment position", fontsize=12, labelpad=8)
    ax.set_ylabel("Average pLDDT per position", fontsize=12, labelpad=8)
    ax.tick_params(axis="both", labelsize=12)
    ax.set_ylim(0, 100)
    ax.set_xlim(0.5, len(table) + 0.5)
    ax.xaxis.set_major_locator(MultipleLocator(100))
    ax.grid(axis="y", linestyle="--", alpha=0.3)
    ax.spines["top"].set_visible(False)

    # right axis: 3Di entropy
    ax2 = ax.twinx()
    ax2.plot(table["position"], table["entropy"], color="#2b2b2b", linewidth=1,
             linestyle="-", alpha=0.3, label="3Di entropy", zorder=4)
    ax2.plot(table["position"], table["entropy_smoothed"], color="black", linewidth=2.2,
             linestyle="-", alpha=1.0, label=f"3Di entropy ({window}-pos smoothed avg)", zorder=4)
    legend = ax2.legend(loc="upper right", frameon=False, fontsize=12,
                        handlelength=2.5, labelspacing=0.4, borderaxespad=0.5)
    legend.set_zorder(50)
    ax2.set_ylabel("Normalised 3Di entropy", fontsize=12, labelpad=8, color="#2b2b2b")
    ax2.set_ylim(0, 1)
    ax2.tick_params(axis="y", labelsize=12, colors="black")
    ax2.spines["top"].set_visible(False)

    ax.set_title(f"{title} ({n_used} structures)", fontweight="bold", pad=15)

    fig.tight_layout()

    # pLDDT colour scale: a gradient strip along the left edge of the plot
    strip = inset_axes(
        ax, width="1%", height="100%", loc="center left",
        bbox_to_anchor=(0.0, 0.0, 1, 1), bbox_transform=ax.transAxes,
        borderpad=0,
    )
    gradient = np.linspace(100, 0, 256).reshape(-1, 1)
    strip.imshow(gradient, aspect="auto", cmap=cmap, norm=mpl.colors.Normalize(vmin=0, vmax=100),
                 extent=[0, 1, ax.get_ylim()[0], ax.get_ylim()[1]])
    strip.set_xticks([])
    strip.set_yticks([])
    for spine in strip.spines.values():
        spine.set_visible(False)

    fig.savefig(pdf_path)
    plt.close(fig)


# ----------------------------------------------------------------------------
# main
# ----------------------------------------------------------------------------
def main(alignment_path, structure_dir, pdf_path, csv_path,
         min_occupancy, window, norm):
    records = read_fasta(alignment_path)
    if not records:
        raise ValueError(f"No sequences found in {alignment_path}")
    names = [name for name, _ in records]
    duplicates = sorted({name for name in names if names.count(name) > 1})
    if duplicates:
        raise ValueError(f"Duplicate names in {alignment_path}: {', '.join(duplicates)}")
    lengths = {len(sequence) for _, sequence in records}
    if len(lengths) != 1:
        raise ValueError(f"Sequences in {alignment_path} have different lengths: {sorted(lengths)}")
    length = lengths.pop()

    structure_files = sorted(Path(structure_dir).glob("*.cif"))
    if not structure_files:
        raise ValueError(f"No .cif files found in {structure_dir}")
    stems = {path.stem: path for path in structure_files}
    lower_stems = {}
    for path in structure_files:
        lower_stems.setdefault(path.stem.lower(), []).append(path)

    # keep the sequences that have a structure with as many residues as 3Di letters
    used, excluded, used_files = [], [], {}
    for name, sequence in records:
        path = find_structure(name, stems, lower_stems)
        if path is None:
            excluded.append((name, "no structure file with this name"))
            continue
        if path in used_files:
            raise ValueError(f"'{name}' and '{used_files[path]}' both match {path.name}")
        used_files[path] = name
        plddt = ca_plddt(path)
        n_letters = sum(1 for letter in sequence if letter not in GAPS)
        if n_letters != len(plddt):
            excluded.append((name, f"{n_letters} 3Di letters but {len(plddt)} C-alpha residues in {path.name}"))
            continue
        used.append((name, sequence, plddt))

    print(f"{len(records)} sequences in the alignment, {len(used)} used", file=sys.stderr)
    for name, reason in excluded:
        print(f"WARNING: '{name}' excluded: {reason}", file=sys.stderr)
    for path in structure_files:
        if path not in used_files:
            print(f"WARNING: {path.name} matches no sequence in the alignment", file=sys.stderr)
    if len(used) < 2:
        raise ValueError(f"Fewer than 2 usable sequences ({len(used)}); see the warnings above")

    # residue i of a sequence is its i-th letter that is not a gap
    n_used = len(used)
    letters = np.full((n_used, length), "", dtype="U1")
    plddt_matrix = np.full((n_used, length), np.nan)
    for i, (_, sequence, plddt) in enumerate(used):
        columns = [j for j, letter in enumerate(sequence) if letter not in GAPS]
        letters[i, columns] = [sequence[j] for j in columns]
        plddt_matrix[i, columns] = plddt

    n_residues = (~np.isnan(plddt_matrix)).sum(axis=0)
    occupancy = n_residues / n_used
    mean_plddt = np.where(
        n_residues > 0,
        np.nansum(plddt_matrix, axis=0) / np.maximum(n_residues, 1),
        np.nan,
    )
    entropy = [
        column_entropy([letter for letter in letters[:, j] if letter], norm)
        if n_residues[j] > 0 and occupancy[j] >= min_occupancy else np.nan
        for j in range(length)
    ]

    table = pd.DataFrame({
        "position": np.arange(1, length + 1),
        "n_residues": n_residues,
        "occupancy": occupancy,
        "mean_plddt": mean_plddt,
        "entropy": entropy,
        "entropy_smoothed": smooth(entropy, window),
    })
    table.to_csv(csv_path, index=False, float_format="%.4f")
    print(f"{length} alignment positions, {int(table['entropy'].isna().sum())} without entropy "
          f"(occupancy below {min_occupancy:.0%} or a single residue)", file=sys.stderr)

    plot(table, n_used, norm, window,
         "Average pLDDT and 3Di entropy per alignment position", pdf_path)


if __name__ == "__main__":
    with open(snakemake.log[0], "w") as log:
        sys.stderr = log
        try:
            main(
                snakemake.input.aln,
                snakemake.input.structures,
                snakemake.output.pdf,
                snakemake.output.csv,
                snakemake.params.min_occupancy,
                snakemake.params.smooth_window,
                snakemake.params.entropy_norm,
            )
        except Exception:
            traceback.print_exc()
            sys.exit(1)