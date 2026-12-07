# phylogenetic QC snakemake pipeline
current version can take your protein sequences in *.fasta format and produce:
- combined file (if the sequences were in separate files)
- alignment (using mafft)
- alignment statistics
- phylogenetic tree (using IQ-TREE2)

input:
- if you have separate *.fasta files place them in: data/aa_sep
- if you have one *.fasta file with multiple protein sequences place them in: data/aa_cat

Github repository was structured based on Miglės BacPhylo and <a href="https://slides.com/johanneskoester/snakemake-tutorial#/60" > Snakemakes provided slides </a>
