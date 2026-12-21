
# Primate COX1 DNA Sequence Analysis

## 1. Project Overview

### Research Question

**Can evolutionary relationships between organisms be determined using DNA sequences?**

### Summary

This project investigates evolutionary relationships among eight primate species using mitochondrial DNA sequences of the **cytochrome c oxidase subunit I (COX1/COI) gene**.

The sequences were obtained from the NCBI GenBank database. The project applies descriptive statistics, multiple sequence alignment, pairwise genetic distance calculations, and phylogenetic analysis to investigate genetic similarities and differences between the selected species.

The results are compared with established primate systematics to evaluate whether DNA sequence data can reflect known evolutionary relationships.

### Species Included

| Species | Common name | GenBank accession |
|---|---|---|
| *Homo sapiens* | Human | [PZ630908](https://www.ncbi.nlm.nih.gov/nuccore/PZ630908) |
| *Pan troglodytes* | Chimpanzee | [NC_001643](https://www.ncbi.nlm.nih.gov/nuccore/NC_001643) |
| *Pan paniscus* | Bonobo | [NC_001644](https://www.ncbi.nlm.nih.gov/nuccore/NC_001644) |
| *Gorilla gorilla* | Gorilla | [NC_001645](https://www.ncbi.nlm.nih.gov/nuccore/NC_001645) |
| *Pongo abelii* | Sumatran orangutan | [NC_002083](https://www.ncbi.nlm.nih.gov/nuccore/NC_002083) |
| *Macaca mulatta* | Rhesus macaque | [NC_005943](https://www.ncbi.nlm.nih.gov/nuccore/NC_005943) |
| *Papio hamadryas* | Hamadryas baboon | [NC_001992](https://www.ncbi.nlm.nih.gov/nuccore/NC_001992) |
| *Lemur catta* | Ring-tailed lemur | [NC_059325](https://www.ncbi.nlm.nih.gov/nuccore/NC_059325) |

### Project Report

The complete project report is available here:

[Download the project report (PDF)](report.pdf)

---

## 2. Data

### Data Source

All nucleotide sequences were obtained from **[NCBI GenBank](https://www.ncbi.nlm.nih.gov/genbank/)**, a public database of nucleotide sequences.

One COX1 sequence was selected for each of the eight species. The sequences were downloaded in FASTA format and combined into a single file:

`data/raw/sequences.fasta`

The corresponding metadata, including organism names, common names, accession numbers, gene names, and sequence lengths, is stored in:

`data/species_metadata.csv`

### Data Processing

The project uses the following data-processing steps:

1. **Data validation:** FASTA records are checked and matched with their corresponding metadata using GenBank accession numbers.
2. **Descriptive statistics:** Sequence lengths, nucleotide frequencies, GC content, and ambiguous nucleotide counts are calculated.
3. **Multiple Sequence Alignment:** The eight sequences are aligned using [MAFFT](https://mafft.cbrc.jp/alignment/server/). The resulting alignment is stored in `results/alignments/aligned_sequences.fasta`.
4. **Genetic distance calculation:** Pairwise p-distances and Kimura 2-parameter (K2P) distances are calculated from the aligned sequences.
5. **Phylogenetic analysis:** An UPGMA dendrogram is constructed using the pairwise genetic distance matrix.

---

## 3. Project Structure

```text
Evelina_Koval/
│
├── data/
│   ├── raw/
│   │   ├── bonobo.fasta
│   │   ├── chimpanzee.fasta
│   │   ├── gorilla.fasta
│   │   ├── hamadrydas_baboon.fasta
│   │   ├── human.fasta
│   │   ├── orangutan.fasta
│   │   ├── rhesus_macaque.fasta
│   │   ├── ring-tailed_lemur.fasta
│   │   └── sequences.fasta
│   └── species_metadata.csv
│
├── src/
│   ├── calculate_distances.py
│   ├── combine_sequences.py
│   ├── inspect_data.py
│   └── upgma_tree.py
│
├── results/
│   ├── alignments/
│   │   └── aligned_sequences.fasta
│   │
│   ├── tables/
│   │   ├── comparable_sites_matrix.csv
│   │   ├── k2p_distance_matrix.csv
│   │   ├── p_distance_matrix.csv
│   │   ├── pairwise_genetic_distances.csv
│   │   └── sequence_summary.csv
│   │
│   └── figures/
│       ├── gc_content.png
│       ├── nucleotide_composition.png
│       ├── p_distance_heatmap.png
│       ├── k2p_distance_heatmap.png
│       └── upgma_tree.png
│
├── requirements.txt
├── report.pdf
└── README.md
```

---

## 4. How to Run

### Requirements

Python 3 and the libraries listed in `requirements.txt` are required.

The project uses Python libraries for:
- Combining sequances into the single file.
- Reading and processing FASTA and CSV data.
- Numerical calculations and statistical analysis.
- Generating graphs and heatmaps.
- Constructing phylogenetic trees.

### Step 1. Clone the Repository

```bash
git clone https://github.com/MindaugasSarpis/2026_FF_Student_Projects.git 
cd 2026_FF_Student_Projects/Evelina_Koval
```

### Step 2. Create and Activate a Virtual Environment

On Windows (PowerShell):

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

On macOS / Linux (Terminal):

```terminal
python3 -m venv .venv
source .venv/bin/activate
```

### Step 3. Install Dependencies

```bash
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

### Step 4. Combining Sequences 

Run:

```bash
python src/combine_sequences.py
```

Generated file:

- `data/raw/sequences.fasta`

### Step 5. Validate Data and Calculate Descriptive Statistics

Run:

```bash
python src/inspect_data.py
```

This script:
- Reads the raw FASTA sequences.
- Matches sequence accessions with the metadata.
- Calculates sequence lengths and nucleotide composition.
- Calculates GC content and ambiguous nucleotide counts.
- Saves the descriptive statistics table and corresponding figures.

Generated files:

- `results/tables/sequence_summary.csv`
- `results/figures/gc_content.png`
- `results/figures/nucleotide_composition.png`

### Step 6. Perform Multiple Sequence Alignment

Multiple Sequence Alignment is performed using the MAFFT online server:

[MAFFT online server](https://mafft.cbrc.jp/alignment/server/)

1. Upload `data/raw/sequences.fasta`.
2. Run the alignment.
3. Download the aligned FASTA file.
4. Save it as:

```text
results/alignments/aligned_sequences.fasta
```

**Important:** This step was completed before calculating genetic distances.

### Step 7. Calculate Pairwise Genetic Distances

Run:

```bash
python src/calculate_distances.py
```

The script calculates:
- p-distance: the proportion of different nucleotide sites between two sequences.
- Kimura 2-parameter distance: a corrected evolutionary distance that distinguishes between transitions and transversions.

The resulting distance matrices and heatmaps are saved in the `results/` directory.

### Step 8. Construct the Phylogenetic Tree

After calculating the genetic distances, run:

```bash
python src/upgma_tree.py
```

The script uses the p-distance matrix and the UPGMA (Unweighted Pair Group Method with Arithmetic Mean) clustering method to construct a phylogenetic dendrogram.

The resulting figure is saved as:

`results/figures/upgma_tree.png`

---

## 5. Results

### 5.1. Descriptive Statistics

The dataset contains eight mitochondrial COX1 sequences. The descriptive analysis investigates sequence length, nucleotide composition, and GC content.

The following figures illustrate the results:

**GC content:**

![GC content](results/figures/gc_content.png)

**Nucleotide composition:**

![Nucleotide composition](results/figures/nucleotide_composition.png)

The complete numerical results are available in [sequence_summary.csv](results/tables/sequence_summary.csv).

### 5.2. Pairwise Genetic Distances

Pairwise genetic distances were calculated using two methods: p-distance and the Kimura 2-parameter model.

The p-distance matrix represents the proportion of nucleotide differences between each pair of species. The K2P matrix accounts for differences between transitions and transversions.

**p-distance heatmap:**

![p-distance heatmap](results/figures/p_distance_heatmap.png)

**K2P heatmap:**

![K2P heatmap](results/figures/k2p_distance_heatmap.png)

The numerical matrices are available in:

- [p_distance_matrix.csv](results/tables/p_distance_matrix.csv)
- [k2p_distance_matrix.csv](results/tables/k2p_distance_matrix.csv)

Among the previously examined p-distance results, the smallest distance was observed between *Pan paniscus* and *Pan troglodytes* (0.0389), while the distance between *Lemur catta* and *Papio hamadryas* was the largest (0.2263).

### 5.3. Phylogenetic Analysis

An UPGMA dendrogram was constructed using the p-distance matrix to visualize the genetic relationships among the eight primate species.

![UPGMA phylogenetic tree](results/figures/upgma_tree.png)

The resulting tree provides an estimate of evolutionary relationships based on the selected mitochondrial gene.

### 5.4. Biological Interpretation

The UPGMA dendrogram shows that *Pan paniscus* and *Pan troglodytes* form the closest cluster, which is subsequently joined by *Homo sapiens*, followed by *Gorilla gorilla* and *Pongo abelii*. *Macaca mulatta* and *Papio hamadryas* also form a separate cluster, while *Lemur catta* occupies the most distant position in the tree. Overall, the resulting topology broadly agrees with established primate evolutionary relationships, although the analysis is based on a single mitochondrial gene (COX1) and therefore does not necessarily represent the complete evolutionary history of these species.

---

## 6. Limitations

- Only eight primate species are included in the analysis.
- The investigation is based on a single mitochondrial gene (COX1), rather than the complete nuclear genome.
- Genetic distances depend on the selected substitution model and the alignment quality.
- UPGMA assumes approximately constant evolutionary rates across the lineages being compared.
- The UPGMA analysis does not independently establish statistical support for branches; bootstrap support would require an additional resampling analysis.

Therefore, the resulting tree should be interpreted as a gene-based estimate of evolutionary relationships, rather than a definitive species phylogeny.

---

## 7. Conclusion

This project investigates whether evolutionary relationships between organisms can be inferred from DNA sequence data.

By combining descriptive statistics, multiple sequence alignment, genetic distance calculations, and phylogenetic clustering, the analysis demonstrates how nucleotide sequence similarities and differences can be used to investigate evolutionary relationships.

The comparison with established primate systematics provides a biological context for evaluating the results and the limitations of this approach.
