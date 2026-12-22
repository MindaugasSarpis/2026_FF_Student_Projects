import re
import sys
import traceback

EXTENSIONS = re.compile(r"\.(cif|mmcif|pdb)(\.gz)?$", re.IGNORECASE)
CHAIN_SUFFIX = re.compile(r"_[A-Za-z0-9]$")


def read_names(path):
    """accession -> full name, from aa_full_names.txt (accession<TAB>full name)."""
    names = {}
    with open(path) as handle:
        for line in handle:
            line = line.rstrip("\n")
            if not line:
                continue
            accession, _, full_name = line.partition("\t")
            if not full_name:
                raise ValueError(f"Line without a tab in {path}: '{line}'")
            names[accession] = full_name
    return names


def candidates(name):
    """Possible accessions for a name in the alignment. FoldMason names the
    sequences after the structure files, possibly with the extension or a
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


def find_full_name(name, names, lower_names):
    for candidate in candidates(name):
        if candidate in names:
            return names[candidate]
    for candidate in candidates(name):
        matches = lower_names.get(candidate.lower(), [])
        if len(matches) == 1:
            return matches[0]
    return None


def main(alignment_path, names_path, output_path):
    names = read_names(names_path)
    lower_names = {}
    for accession, full_name in names.items():
        lower_names.setdefault(accession.lower(), []).append(full_name)

    n_renamed = 0
    n_missing = 0
    with open(alignment_path) as source, open(output_path, "w") as target:
        for line in source:
            if line.startswith(">"):
                name = line[1:].strip()
                full_name = find_full_name(name, names, lower_names)
                if full_name is None:
                    print(f"WARNING: no full name found for '{name}', kept as it is",
                          file=sys.stderr)
                    n_missing += 1
                else:
                    line = f">{full_name}\n"
                    n_renamed += 1
            target.write(line)
    print(f"Renamed {n_renamed} sequences, {n_missing} without a full name", file=sys.stderr)


if __name__ == "__main__":
    with open(snakemake.log[0], "w") as log:
        sys.stderr = log
        try:
            main(snakemake.input.aln, snakemake.input.names, snakemake.output[0])
        except Exception:
            traceback.print_exc()
            sys.exit(1)
