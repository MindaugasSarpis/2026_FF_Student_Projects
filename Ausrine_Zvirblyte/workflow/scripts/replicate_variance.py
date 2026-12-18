import math
import re
import sys
import traceback
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import cmcrameri.cm as cmc
import matplotlib.pyplot as plt
import pandas as pd
from Bio.PDB.MMCIF2Dict import MMCIF2Dict

GAPS = ("-", ".")
EXTENSIONS = re.compile(r"\.(cif|mmcif|pdb)(\.gz)?$", re.IGNORECASE)
CHAIN_SUFFIX = re.compile(r"_[A-Za-z0-9]$")
#N_COLUMNS = 5  # panels per row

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
        EXTENSIONS.sub("", without_chain),  # fold_x_model_0.cif_A
        CHAIN_SUFFIX.sub("", without_ext),  # fold_x_model_0_A.cif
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
# plot
# ----------------------------------------------------------------------------
def plot(table, pdf_path, columns):
    proteins = list(dict.fromkeys(table["protein"]))
    max_unique = int(table["n_unique_3di"].max())
    y_ticks = list(range(1, max_unique + 1))

    #n_rows = math.ceil(len(proteins) / N_COLUMNS)
    #fig, axes = plt.subplots(n_rows, N_COLUMNS, figsize=(25, 4 * n_rows), squeeze=False)
    n_rows = math.ceil(len(proteins) / columns)
    fig, axes = plt.subplots(n_rows, columns, figsize=(5 * columns, 4 * n_rows), squeeze=False)
    axes_flat = axes.flatten()
    cmap = cmc.lipari.copy()

    for ax, protein in zip(axes_flat, proteins):
        data = table[table["protein"] == protein]
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)

        scatter = ax.scatter(
            data["mean_plddt"], data["n_unique_3di"], c=data["position"],
            cmap=cmap, alpha=0.75, edgecolors="none", s=35,
        )
        colorbar = fig.colorbar(scatter, ax=ax, extend="both", orientation="vertical")
        colorbar.ax.tick_params(labelsize=7)
        colorbar.ax.yaxis.set_label_position("left")
        colorbar.set_label("Position number", size=8, labelpad=2)

        ax.set_title(protein, fontsize=11, fontweight="bold", pad=8)
        ax.set_xlabel("Avg pLDDT", fontsize=9, labelpad=4)
        ax.set_ylabel("Unique 3Di characters", fontsize=9, labelpad=4)
        ax.tick_params(axis="both", labelsize=8)
        ax.set_xlim(1, 100)
        ax.set_xticks([20, 40, 60, 80, 100])
        ax.set_yticks(y_ticks)
        ax.set_ylim(0.5, max_unique + 0.5)
        ax.grid(axis="x", linestyle="--", alpha=0.3)

    for ax in axes_flat[len(proteins):]:
        fig.delaxes(ax)

    fig.tight_layout()
    fig.savefig(pdf_path)
    plt.close(fig)


# ----------------------------------------------------------------------------
# main
# ----------------------------------------------------------------------------
def main(alignment_path, structure_dir, pdf_path, csv_path, replicate_pattern, columns=5):
    pattern = re.compile(replicate_pattern)

    records = read_fasta(alignment_path)
    if not records:
        raise ValueError(f"No sequences found in {alignment_path}")
    names = [name for name, _ in records]
    duplicates = sorted({name for name in names if names.count(name) > 1})
    if duplicates:
        raise ValueError(f"Duplicate names in {alignment_path}: {', '.join(duplicates)}")

    structure_files = sorted(Path(structure_dir).glob("*.cif"))
    if not structure_files:
        raise ValueError(f"No .cif files found in {structure_dir}")
    stems = {path.stem: path for path in structure_files}
    lower_stems = {}
    for path in structure_files:
        lower_stems.setdefault(path.stem.lower(), []).append(path)

    # 3Di letters of every replicate: the alignment sequence without the gaps,
    # so that letter i belongs to residue i
    letters = {}
    for name, sequence in records:
        path = find_structure(name, stems, lower_stems)
        if path is None:
            print(f"WARNING: '{name}' excluded: no structure file with this name", file=sys.stderr)
            continue
        if path in letters:
            raise ValueError(f"Two sequences in the alignment match {path.name}")
        letters[path] = "".join(letter for letter in sequence if letter not in GAPS)
    for path in structure_files:
        if path not in letters:
            print(f"WARNING: {path.name} matches no sequence in the alignment", file=sys.stderr)

    # replicates of one protein: the files with the same name after the pattern is removed
    groups = {}
    for path in letters:
        groups.setdefault(pattern.sub("", path.stem), []).append(path)

    rows = []
    for protein, paths in sorted(groups.items()):
        paths = sorted(paths, key=lambda p: p.name)
        if len(paths) < 2:
            print(f"WARNING: {protein} skipped: only one replicate ({paths[0].name})", file=sys.stderr)
            continue

        plddt = {path: ca_plddt(path) for path in paths}
        problem = None
        for path in paths:
            if len(letters[path]) != len(plddt[path]):
                problem = (f"{path.name} has {len(letters[path])} 3Di letters "
                           f"but {len(plddt[path])} C-alpha residues")
                break
        if problem is None and len({len(plddt[path]) for path in paths}) != 1:
            problem = "the replicates have different numbers of residues"
        if problem:
            print(f"WARNING: {protein} skipped: {problem}", file=sys.stderr)
            continue

        for i in range(len(plddt[paths[0]])):
            column = [letters[path][i] for path in paths]
            values = [plddt[path][i] for path in paths]
            rows.append({
                "protein": protein,
                "position": i + 1,
                "n_replicates": len(paths),
                "n_unique_3di": len(set(column)),
                "mean_plddt": sum(values) / len(values),
                "letters_3di": "".join(column),
            })
        print(f"{protein}: {len(paths)} replicates, {len(plddt[paths[0]])} residues", file=sys.stderr)

    if not rows:
        raise ValueError(
            "No protein with at least 2 usable replicates. Check replicate_pattern "
            f"('{replicate_pattern}') and the warnings above"
        )

    table = pd.DataFrame(rows)
    table.to_csv(csv_path, index=False, float_format="%.4f")
    plot(table, pdf_path, columns)


if __name__ == "__main__":
    with open(snakemake.log[0], "w") as log:
        sys.stderr = log
        try:
            main(
                snakemake.input.aln,
                snakemake.input.structures,
                snakemake.output.pdf,
                snakemake.output.csv,
                snakemake.params.replicate_pattern,
                snakemake.params.columns,
            )
        except Exception:
            traceback.print_exc()
            sys.exit(1)