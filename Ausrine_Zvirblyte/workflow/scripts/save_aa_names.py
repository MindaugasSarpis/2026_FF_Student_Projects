import sys
import traceback


def read_headers(path):
    with open(path) as handle:
        for line in handle:
            if line.startswith(">"):
                header = line[1:].strip()
                if header:
                    yield header


def accession(header):
    """Header text before the first '|', then before the first '.'."""
    return header.split()[0].split("|")[0].split(".")[0]


def main(fasta_path, output_path):
    names = {}
    for header in read_headers(fasta_path):
        acc = accession(header)
        if acc in names:
            raise ValueError(
                f"Accession '{acc}' is used by more than one sequence: "
                f"'{names[acc]}' and '{header}'"
            )
        names[acc] = header
    if not names:
        raise ValueError(f"No sequences found in {fasta_path}")

    with open(output_path, "w") as handle:
        for acc, header in names.items():
            handle.write(f"{acc}\t{header}\n")
    print(f"Saved {len(names)} names", file=sys.stderr)


if __name__ == "__main__":
    with open(snakemake.log[0], "w") as log:
        sys.stderr = log
        try:
            main(snakemake.input[0], snakemake.output[0])
        except Exception:
            traceback.print_exc()
            sys.exit(1)
