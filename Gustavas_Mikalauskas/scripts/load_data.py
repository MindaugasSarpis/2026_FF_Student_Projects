import pandas as pd
from config import col

##Counts the number of mutations in the file (excludes the header line)
def count_rows(file):
    with open (file) as f:
        next(f)
        mutcount = sum(1 for line in f)
    return mutcount

def load_skempi(file):
    return pd.read_csv(file, sep=";", on_bad_lines="skip")

def parse_mutations(df):
    muts = df[col].dropna().str.split(",").explode().str.strip()

    #Splits mutation data into categories (wildtype, chain, position, mutant, mutant-affinity, wildtype-affinity)
    parsed = muts.str.extract(r"^([A-Z])([A-Za-z0-9])(-?\d+[A-Za-z]?)([A-Z])$")
    parsed.columns = ["wt", "chain", "pos", "mut"]

    parsed = parsed.dropna()

    #The parse below
    parsed = parsed.join(df[["Affinity_mut_parsed", "Affinity_wt_parsed"]])
    parsed = parsed.rename(columns={"Affinity_mut_parsed": "af_mut",
                                    "Affinity_wt_parsed": "af_wt"})
    parsed["af_mut"] = pd.to_numeric(parsed["af_mut"], errors="coerce")
    parsed["af_wt"] = pd.to_numeric(parsed["af_wt"], errors="coerce")
    parsed["substitution"] = parsed["wt"] + " -> " + parsed["mut"]
    parsed = parsed.sort_values(["wt", "mut"])
    return parsed
