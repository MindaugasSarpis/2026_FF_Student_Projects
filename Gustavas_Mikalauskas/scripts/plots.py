import numpy as np
import seaborn  as sb
import matplotlib
matplotlib.use("agg")
import matplotlib.pyplot as mplot

##graphical representation of the data
def heatmap(Data_table, output_dir, file):
    fig, axis = mplot.subplots(figsize=(10, 8))
    sb.heatmap(Data_table, annot=True, fmt="d", cmap="viridis", ax=axis)
    axis.set_xlabel("Mutant residue")
    axis.set_ylabel("Wild-type residue")
    axis.set_title(f"Substitution amount in dataframe {file.name}")
    fig.tight_layout()
    fig.savefig(output_dir / "substitution_heatmap.png", dpi = 300)
    mplot.close(fig)

def affinity_histograms(parsed, output_dir):
    affinity_data = parsed[["wt", "mut", "af_mut", "af_wt"]].dropna()
    affinity_data = affinity_data[(affinity_data["af_mut"] > 0) & (affinity_data["af_wt"] > 0)]

    for wt, group in affinity_data.groupby("wt"):
        fig, axis = mplot.subplots(figsize=(10,8))
        sb.histplot(np.log10(group["af_mut"]), bins=40, color="tab:orange", alpha = 0.7, label="Mutant", ax=axis)
        sb.histplot(np.log10(group["af_wt"]), bins=40, color="tab:blue", alpha = 0.7, label="Wild type", ax=axis)
        axis.set_xlabel("log10 Kd (mol/L)")
        axis.set_ylabel("Count")
        axis.set_title(f"Binding affinity of mutationts from {wt}")
        axis.legend()
        fig.savefig(output_dir /f"hist_affinity_from_{wt}.png", dpi = 300)
        mplot.close(fig)
