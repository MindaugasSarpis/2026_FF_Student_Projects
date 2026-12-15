
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parents[1]

RAW_DIR = PROJECT_DIR / "data" / "raw"
OUTPUT_FILE = RAW_DIR / "sequences.fasta"

# Individual FASTA files
fasta_files = [
    file for file in RAW_DIR.glob("*.fasta")
    if file.name != "sequences.fasta"
]

if not fasta_files:
    raise FileNotFoundError("No individual FASTA files found!")

with open(OUTPUT_FILE, "w", encoding="utf-8") as output:
    for fasta_file in sorted(fasta_files):
        with open(fasta_file, "r", encoding="utf-8-sig") as source:
            content = source.read().strip()

        if content:
            output.write(content + "\n")

print("Combined FASTA file created!")
print("Files combined:", len(fasta_files))
print("Output:", OUTPUT_FILE)
