import sys
import traceback
from pathlib import Path

from Bio.PDB import MMCIFIO, MMCIFParser, Select

CHAIN = "A"


class ChainSelect(Select):
    def accept_chain(self, chain):
        return chain.id == CHAIN


def main(cif_paths, output_dir):
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    seen = {}
    for path in sorted(map(Path, cif_paths)):
        if path.name in seen:
            raise ValueError(f"{path} and {seen[path.name]} have the same file name")
        seen[path.name] = path

        structure = MMCIFParser(QUIET=True).get_structure(path.stem, str(path))
        chain_ids = [chain.id for chain in structure[0]]
        if CHAIN not in chain_ids:
            raise ValueError(f"{path} has no chain {CHAIN} (chains: {', '.join(chain_ids)})")

        io = MMCIFIO()
        io.set_structure(structure)
        io.save(str(output_dir / path.name), select=ChainSelect())
        print(f"{path.name}: chain {CHAIN}", file=sys.stderr)


if __name__ == "__main__":
    with open(snakemake.log[0], "w") as log:
        sys.stderr = log
        try:
            main(list(snakemake.input), snakemake.output[0])
        except Exception:
            traceback.print_exc()
            sys.exit(1)