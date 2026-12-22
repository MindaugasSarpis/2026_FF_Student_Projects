# Phylogenetic QC pipeline

A Snakemake pipeline for primary quality contol and phylogenetic analysis of protein sequences and their AlphaFold3 structures

## What the current version of pipline does:
**Amino acid sequences:**
- Combines the *.fasta sequences into one file (if they were given as separate files)
- Multiple sequence alignment (MAFFT)
- Alignment statistics (length, number of sequences, pairwise identity, identical sites, min/max sequence length), calculated with Biopython in the same way as in Geneious Prime
- Pphylogenetic tree from the produced alignment (IQ-TREE2)
- Extracts full sequence names to `aa_full_names.txt`
- JSON files for AlphaFold3 server, with or without custom MSA
	- sequences to be used as custom MSA should be placed in one *.fasta file in `data/af3_msa`
	- if `data/af3_msa` has no FASTA file, the MSA is made from the input amino acid sequences

**Structures:**
- Picks the best AlphaFold3 replicate of each protein based on highest mean pLDDT of the Cα atoms
- Extracts chainA of each best structure
- Etructural alignment of the chainA structures using the 3Di alphabet (FoldMason)
	- if amino acid input is enabled, sequence names in the alignment are replaced with the full names from `aa_full_names.txt`
- Phylogenetic tree of the 3Di alignment (IQ-TREE 3) with the Q.3Di.AF substitution matrix (+G4)
- pLDDT variance between different proteins is calculated
- pLDDT variance between the replicates of single protein is calculated

## Data
Input files go in `data/`. Paths are relative to the repository folder.
Currently uploaded input sequences are either from NCBI or assembled by me. Uploaded structures were predicted with AlphaFold3.

> **AlphaFold Server output.** The structures in `data/structures.zip` were predicted on AlphaFold Server. They and everything derived from them in this folder (the pLDDT values, the structure alignments and trees in `results/` and `examples/`) are provided under and subject to the AlphaFold Server Output Terms of Use, found at [alphafoldserver.com/output-terms](https://alphafoldserver.com/output-terms): non-commercial use only. The terms are also in the zip, as `terms_of_use.md`.

| What | Where |
|---|---|
| Separate `*.fasta` files, one per protein | `data/aa_sep/` |
| One `*.fasta` file with several protein sequences | `data/aa_cat/`|
| Optional: sequences for AlphaFold3 custom MSA (one `*.fasta` file) | `data/af3_msa/` |
| AlphaFold3 structures (`*.cif`)<br> place the downloaded AlphaFold3 folder with proteins here:    | `data/structures/` |
| 3Di substitution matrix | `data/substitution_matrix/Q.3Di.AF` |

Important:
- AlphaFold3 structures have to be predicted by you (for example with the JSON files this pipeline writes to `results/af3/`, submitted on the AlphaFold Server) and placed in `data/structures/` manually.
- The Q.3Di.AF matrix is from Garg, S. G., & Hochberg, G. K. A. (2025). A general substitution matrix for structural phylogenetics. *Molecular Biology and Evolution*, 42(6), msaf124. https://doi.org/10.1093/molbev/msaf124. It can be downloaded from https://edmond.mpg.de/api/access/datafile/311466.

## How to run:
1. Clone the repository and go to project folder
   ```
   git clone https://github.com/<your-username>/2026_FF_Student_Projects.git
   cd 2026_FF_Student_Projects/Ausrine_Zvirblyte
   ```
2. Download Snakemake (this pipeline was tested with 9.27.1 version but it should also work with older ones) with conda/mamba. All other packages will be automatically by Snakemake
   ```
   conda create -n snakemake -c conda-forge -c bioconda snakemake
   conda activate snakemake
   ```
3. Place input files in `data` as described (if running with the provided files unzip structures.zip in `data`)
4. Open `configs/config.yaml` and configure the pipeline by enabling/disabling rules
5. Run dry run to check what rules will be run
   ```
   snakemake -n -p --cores <number of max cores you want snakemake to use> --use-conda
   ```
6. Run pipeline
   ```
   snakemake --cores 8 --use-conda 
   ```

## Results:

All results are written to `results/`, however some result files were not uploaded to the repository due to their size. The report lists the most important files in its "Result files" section.

| Main results | File |
|---|---|
| Report | `results/report.html`, `results/report.pdf` |
| JSON files to upload to the AlphaFold Server | `results/af3/af3_w_msa_json` (`af3_json` without custom MSA) |
| Amino acid alignment | `results/amino_acids/aligned.fasta` |
| Alignment statistics | `results/amino_acids/aln_stats.csv` |
| Amino acid tree | `results/amino_acids/tree/aa_tree.treefile` |
| Best structures | `results/structures/<set>/best_structures` |
| Average pLDDT of the best structures | `results/structures/<set>/best_struct_avg_plddt.txt` |
| 3Di alignment of the best structures | `results/structures/<set>/alignment/<set>_3di_alignment.fasta` |
| 3Di tree | `results/structures/<set>/tree/<set>_3di.treefile` |
| Tanglegram of the two trees | `results/structures/<set>/tree/<set>_tanglegram.pdf` |

`<set>` is the name of a folder in `data/structures/`.



## What you can expect to find in the report:

Alignment statistics:
![Report](examples/aln_stat.png)

Amino acid tree:
![Report](examples/aa_tree.png)

Average pLDDT of the best structures:
![Report](examples/folds_2026_12_04_11_10_plddt_histogram.png)

3Di tree:
![Report](examples/folds_2026_12_04_11_10_3di_tree.png)

Amino acid and 3Di tanglegram:
![Report](examples/folds_2026_12_04_11_10_tanglegram.png)

Average pLDDT and 3Di entropy variance between the best structures:
![Report](examples/folds_2026_12_04_11_10_plddt_entropy.png)

Average pLDDT and 3Di character variance between the replicates of a single protein:
![Report](examples/folds_2026_12_04_11_10_replicate_variance.png)

Github repository was structured based on Miglės BacPhylo and <a href="https://slides.com/johanneskoester/snakemake-tutorial#/60" > Snakemakes provided slides </a>

Link to the 30s screen capture video: https://drive.google.com/file/d/1VdZQA4y5Nbqq9lOwZppOQEVFaBiw7Q00/view?usp=sharing
