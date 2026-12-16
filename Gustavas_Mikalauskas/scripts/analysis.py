import numpy as np
import pandas as pd
from config import R, T

def substitution_table(parsed):
    Data_table =  pd.crosstab(parsed["wt"], parsed["mut"])
    return Data_table

def print_counts(parsed):
    counts =  parsed.groupby(["wt", "mut"]).size()
    for wt, group in parsed.groupby("wt"):
        print(f"\nfrom {wt}:")
        for mut, n in group["mut"].value_counts().sort_index().items():
            print(f"{wt}  ->  {mut}: {n}")

def add_ddg(parsed):
    parsed = parsed[(parsed["af_mut"] > 0) & (parsed["af_wt"] > 0)].copy()
    parsed["ΔΔG"] = R * T * np.log(parsed["af_mut"] / parsed["af_wt"])
    return parsed

def summarize_ddg(parsed):
    summary = (
        parsed.dropna(subset=["ΔΔG"])
        .groupby(["wt", "mut"])["ΔΔG"]
        .agg(["count", "mean", "median", "std"])
    )
    return summary
