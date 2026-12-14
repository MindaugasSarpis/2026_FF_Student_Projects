# README

## Analysis of qPCR data

### Summary:

This tool analyses qPCR data. It calculates and evaluates the quantity of mRNA transcripts [in relative units] of different genes and produces a dotplot chart from the results of analysis.

### Data: 

Example data can be found in folder data/raw. This data was collected by the author of the project.

### How to run:

```bash
rebuild.sh FILE1 FILE2
```

| Argument | Description |
|----------| ---------------------------------------|
|FILE1     | JSON file with paths to the data files |
|FILE2     | JSON file with the names the samples and genes |

To analyse example data:

From 2026_FF_Student_Projects/Morta_Beniulyte folder run

```bash
./rebuild.sh paths_file.json names.json
```

If terminal says 'Permission denied', run

```bash
chmod +x rebuild.sh
```

### Results:

* A Fold Change table
  has Fold Change values for genes in a sample and can be used for the dotplot in folder data/processed
* A dotplot
  from the results of analysis [the Fold Change table] in folder results/

If a dotplot is produced:

* A log of issues which arose during analysis





