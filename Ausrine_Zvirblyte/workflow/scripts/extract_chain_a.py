import sys
import traceback
from pathlib import Path

from Bio.PDB import MMCIFIO, MMCIFParser, Select

CHAIN = "A"


class ChainSelect(Select):
    def accept_chain(self, chain):
        return chain.id == CHAIN


def find_best_file(protein_dir, best_dir):
    """The best structure of a protein is the file in best_structures that has
    the same name as one of the replicates in the protein folder."""
    replicate_names = {path.name for path in protein_dir.glob("*.cif")}
    matches = [path for path in sorted(best_dir.glob("*.cif")) if path.name in replicate_names]
    if len(matches) != 1:
        raise ValueError(
            f"Expected one best structure for {protein_dir.name} in {best_dir}, "
            f"found {len(matches)}"
        )
    return matches[0]


def extract_chain(cif_path, output_path, protein):
    structure = MMCIFParser(QUIET=True).get_structure(protein, str(cif_path))
    chain_ids = [chain.id for chain in structure[0]]
    if CHAIN not in chain_ids:
        raise ValueError(f"{cif_path} has no chain {CHAIN} (chains: {', '.join(chain_ids)})")

    io = MMCIFIO()
    io.set_structure(structure)
    io.save(str(output_path), select=ChainSelect())


def main(best_dir, set_dir, output_dir):
    best_dir = Path(best_dir)
    set_dir = Path(set_dir)
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    protein_dirs = sorted(path for path in set_dir.iterdir() if path.is_dir())
    if not protein_dirs:
        raise ValueError(f"No protein folders found in {set_dir}")

    for protein_dir in protein_dirs:
        protein = protein_dir.name
        best = find_best_file(protein_dir, best_dir)
        extract_chain(best, output_dir / f"{protein}.cif", protein)
        print(f"{protein}: chain {CHAIN} of {best.name}", file=sys.stderr)


if __name__ == "__main__":
    with open(snakemake.log[0], "w") as log:
        sys.stderr = log
        try:
            main(snakemake.input[0], snakemake.params.set_dir, snakemake.output[0])
        except Exception:
            traceback.print_exc()
            sys.exit(1)
