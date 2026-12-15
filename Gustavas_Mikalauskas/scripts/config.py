from pathlib import Path  
base_dir = Path(__file__).resolve().parent.parent
data_dir = base_dir / "data" / "raw"
output_dir = base_dir / "data" / "processed"

col = "Mutation(s)_cleaned"
muts = r"^([A-Z])([A-Za-z0-9])(-?\d+[A-Za-z]?)([A-Z])$"
 
amino_names = {
      "A": "alanine",       "R": "arginine",     "N": "asparagine",
      "D": "aspartate",     "C": "cysteine",     "E": "glutamate",
      "Q": "glutamine",     "G": "glycine",      "H": "histidine",
      "I": "isoleucine",    "L": "leucine",      "K": "lysine",
      "M": "methionine",    "F": "phenylalanine","P": "proline",
      "S": "serine",        "T": "threonine",    "W": "tryptophan",
      "Y": "tyrosine",      "V": "valine",
}

R = 0.001987   # (mol K)
T = 298        # temperatura 
