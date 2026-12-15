# README

## Analysis of qPCR data

### Summary:

This tool analyses qPCR data. It calculates and evaluates the quantity of mRNA transcripts [in relative units] of different genes and produces a dotplot chart from the results of analysis.

### Data: 

Example data can be found in folder data/raw. This data was collected by the author of the project.

### How to run:

From 2026_FF_Student_Projects/Morta_Beniulyte folder run

```bash
conda env create -f environment.yml
conda activate project
```

To analyse example data:

```bash
./rebuild.sh paths_file.json names.json
```
Answer y to all of three questions of the script.

If terminal says 'Permission denied', run

```bash
chmod +x rebuild.sh
```

To analyse different data:

```bash
./rebuild.sh FILE1 FILE2
```

| Argument | Description |
|----------| ---------------------------------------|
|FILE1     | JSON file with paths to the data files |
|FILE2     | JSON file with the names the samples and genes |

### Results

* A Fold Change JSON file for visualising and an md file for viewing
  * JSON file has Fold Change values for genes in a sample and can be used for the dotplot
  * Saved in folder data/processed
  * Link: [Fold_Change_JSON](data/processed/Experiment1_fc_values.json)
  * Link for viewing: [Fold_Change_md](data/processed/Experiment1_fc_values.md)


* A dotplot 
  * Produced from the results of analysis [the Fold Change table]
  * Saved in folder results/
  * Link [Fold_Change_dotplot](results/Experiment1_graph.png)

![Fold_Change_dotplot](results/Experiment1_graph.png)

If a dotplot is produced:

* A log of issues which arose during analysis
  * Saved in folder results/
  * Link [Experiment_log](results/Experiment1_log.csv)

## Video link

[Watch the video](https://youtu.be/iAHokxx-JnY)

