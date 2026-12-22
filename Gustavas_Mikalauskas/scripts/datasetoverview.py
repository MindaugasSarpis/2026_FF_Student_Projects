import numpy as
import seaborn  as sb
import pandas as pd
import matplotlib
matplotlib.use("agg")
import matplotlib.pyplot as mplot
from itertools import permutations
from pathlib import Path
##Counts the number of mutations in the file (excludes the header line)
##Pasidaryti kad veiktu per history file, kad veiktu jeigu paleista butu is kitos direktorijos
base_dir = Path(__file__).resolve().parent.parent
data_dir = base_dir /"data"/"raw"
output_dir = base_dir /"data/processed"
for file in data_dir.glob("*.csv"):
    with open (file) as f:
        next(f)
        mutcount = sum(1 for line in f)
    print(f"{file.name}: {mutcount}")	
if not data_dir.is_dir():
    raise FileNotFoundError(f"Data directory not found: {data_dir}")
	
print("Total mutation count is:", mutcount)

df = pd.read_csv(file, sep=";", on_bad_lines="skip")

col = "Mutation(s)_cleaned"

muts = df[col].dropna().str.split(",").explode().str.strip()

#Splits mutation data into categories (wildtype, chain, position, mutant, mutant-affinity, wildtype-affinity)
parsed = muts.str.extract(r"^([A-Z])([A-Za-z0-9])(-?\d+[A-Za-z]?)([A-Z])$")
parsed.columns = ["wt", "chain", "pos", "mut"]

parsed = parsed.dropna()
### First iteration of testing parsing
###to_ga = parsed["mut"].isin(["G", "A"]).sum()
###to_gt = parsed["mut"].isin(["G", "T"]).sum()
###to_gc = parsed["mut"].isin(["G", "C"]).sum()
###to_ag = parsed["mut"].isin(["A", "G"]).sum()
###to_ac = parsed["mut"].isin(["A", "C"]).sum()
###to_at = parsed["mut"].isin(["A", "T"]).sum()
###to_cg = parsed["mut"].isin(["C", "G"]).sum()
###to_ca = parsed["mut"].isin(["C", "A"]).sum()
###to_ct = parsed["mut"].isin(["C", "T"]).sum()
###to_tg = parsed["mut"].isin(["T", "G"]).sum()
###to_ta = parsed["mut"].isin(["T", "A"]).sum()
###to_tc = parsed["mut"].isin(["T", "C"]).sum()

###print(f"Mutations from glycine to: {to_ga}")
###print(f"Mutations from glycine to: {to_gt}")
###print(f"Mutations from glycine to: {to_gc}")
###print(f"Mutations from adenosine to: {to_ag}")
###print(f"Mutations from adenine to: {to_ac}")
###print(f"Mutations from adenine to: {to_at}")
###print(f"Mutations from cytosine to: {to_cg}")
###print(f"Mutations from cytosine to: {to_ca}")
###print(f"Mutations from cytosine to: {to_ct}")
###print(f"Mutations from thymine to: {to_tg}")
###print(f"Mutations from thymine to: {to_ta}")
###print(f"Mutations from thymine to: {to_tc}")

##second iteration of testing parsing using a for loop for 4 separate amino acids

###names = {"G": "glycine", "A": "alanine", "C": "cysteine", "T": "threonine"}

###for a, b in permutations(names, 2):
   ### n = ((parsed["wt"] == a) & (parsed["mut"] == b)).sum()
    ###print(f"Mutations from {names[a]} to {names[b]}: {n}")

amino_names ={
    "A": "alanine",       "R": "arginine",     "N": "asparagine",
    "D": "aspartate",     "C": "cysteine",     "E": "glutamate",
    "Q": "glutamine",     "G": "glycine",      "H": "histidine",
    "I": "isoleucine",    "L": "leucine",      "K": "lysine",
    "M": "methionine",    "F": "phenylalanine","P": "proline",
    "S": "serine",        "T": "threonine",    "W": "tryptophan",
    "Y": "tyrosine",      "V": "valine",
}

###for a, b in permutations(amino_names, 2):
   ###n = ((parsed["wt"] == a) & (parsed["mut"] == b)).sum()
   ##if n > 0:
     #  print(f"Mutations from {amino_names[a]} to {amino_names[b]}: {n}")


##graphical representation of the data

Data_table =  pd.crosstab(parsed["wt"], parsed["mut"])
fig, axis = mplot.subplots(figsize=(10, 8))
sb.heatmap(Data_table, annot=True, fmt="d", cmap="viridis", ax=axis)
axis.set_xlabel("Mutant residue")
axis.set_ylabel("Wild-type residue")
axis.set_title("Substitution amount in dataframe {file}")
fig.tight_layout()
fig.savefig(output_dir / "substitution_heatmap.png", dpi = 300)
mplot.close(fig)

#The parse below
parsed = parsed.join(df[["Affinity_mut_parsed", "Affinity_wt_parsed"]])
parsed = parsed.rename(columns={"Affinity_mut_parsed": "af_mut",
                                "Affinity_wt_parsed": "af_wt"})
parsed["substitution"] = parsed["wt"] + " -> " + parsed["mut"]
parsed = parsed.sort_values(["wt", "mut"])

counts =  parsed.groupby(["wt", "mut"]).size()
for wt, group in parsed.groupby("wt"):
    print(f"\nfrom {wt}:")
    for mut, n in parsed.groupby("mut").value_counts().sort_index().items():
        print(f"{wt}  ->  {mut}")

R = 0.001987   # (mol K)
T = 298        # temperatura

parsed["ΔΔG"] = R * T * np.log(parsed["af_mut"] / parsed["af_wt"])

summary = (
    parsed.dropna(subset=["ΔΔG"])
    .groupby(["wt", "mut"])["ΔΔG"]
    .agg(["count", "mean", "median", "std"])
)
summary.to_csv(output_dir / "ΔΔG_substitution.csv")


affinity_data = parsed[["wt", "mut", "af_mut", "af_wt"]].dropna()

for wt, group in affinity_data.groupby("wt"):
    fig, axis = mplot.subplots(figsize=(10,8))
    sb.histplot(np.log10(affinity_data["af_mut"]), bins=40, color="tab:orange", alpha = 0.7, label="Mutant", ax=axis)
    sb.histplot(np.log10(affinity_data["af_wt"]), bins=40, color="tab:blue", alpha = 0.7, label="Wild type", ax=axis)
    axis.set_xlabel("log10 Kd (mol/L)")
    axis.set_ylabel("Count")
    axis.set_title(f"Binding affinity of mutationts from {wt}")
    axis.legend()
    fig.savefig(output_dir /f"hist_affinity_from_{wt}", dpi = 300)
    mplot.close(fig)
### Write to external file (pasirašyti, pasižiūrėti templatea)
### Query for ID and to print the values from columns associated with the row
### Histograms and other graphs. 

#Selected data

# Argument parsing#
# Graphing affinity, 
# Voronoita, geometric descriptors
# Apsiskaičiuoti tesselations su vornoita (use-hbplus) dokumentacija bus voronota site, pasižieti ar pasitaiko [tags] colume ar yra H-bonds
#Vandens molekules tarp chainu saveikauja
#vandeniliniai rysiai stablilizuoja saveika
#Pasiskaityti apie vandeni labai sitoje vietoje 
#kaip dažnai pasitaiko vanduo molekulėse ir t.t, nes tai gali nulemti modeliavimą (ar 1/10000 kartų ar žymiai dažniau lemia ar ignoruoti)
#pasizoieti per vornota galima pervadinant vandeni paciam pdb faile
#sed irankis?
#istraukti molekules kurios viduje istrigusios
#automate replacing water name"
