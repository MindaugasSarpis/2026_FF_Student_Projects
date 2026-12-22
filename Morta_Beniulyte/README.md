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

In Experiment1 sample Nirogacestatas:
|Gene name| Mean fold change | Range |
|---------|------------------|-------|
|HES1|0.43|(0.34, 0.53) |
|NEDD4|9.8|(8.4, 12.0) |
|P21|2.1|(1.5, 2.9) |
|FM129A|9.7|(7.5, 13.0) |
|TRB3|18.0|(14.0, 22.0) |

* A dotplot 
  * Produced from the results of analysis [the Fold Change table]
  * Saved in folder results/
  * Link [Fold_Change_dotplot](results/Experiment1_graph.png)

![Fold_Change_dotplot](results/Experiment1_graph.png)

Skipped genes :

!Issue: < 3 biological replicates
In sample: Nirogacestatas, gene: WNT2B
!Issue: biological replicates SD > 0.6
In sample: Nirogacestatas, gene: GDF15 
In sample: Nirogacestatas, gene: CD82 
In sample: Nirogacestatas, gene: GADD45A 
In sample: Nirogacestatas, gene: NEURL1 
In sample: Nirogacestatas, gene: WNT2B

If a dotplot is produced:

* A log of issues which arose during analysis
  * Saved in folder results/
  * Link [Experiment_log](results/Experiment1_log.csv)

!Issue: technical replicates SD > 0.5
In file: data/raw/Example_I_II.csv, sample: K, gene: FM129A, Ct SD is 0.634634793, values: [Decimal('23.92056847'), Decimal('22.87080574'), Decimal('24.01357269')]
!Issue: technical replicates SD > 0.5
In file: data/raw/Example_III.csv, sample: K, gene: NEDD4, Ct SD is 0.524490237, values: [Decimal('22.16181183'), Decimal('22.90355301')]
No negative control issues
No missing technical replicates issues
!Issue: < 3 biological replicates
In sample: Nirogacestatas, gene: WNT2B
!Issue: biological replicates SD > 0.6
In sample: Nirogacestatas, gene: GDF15 SD is 0.970712, values: {'replicate1': Decimal('-7.01350021'), 'replicate2': Decimal('-5.48870849'), 'replicate3': Decimal('-5.21038246')}
In sample: Nirogacestatas, gene: CD82 SD is 1.56448, values: {'replicate1': Decimal('4.00101852'), 'replicate2': Decimal('5.68537712'), 'replicate3': Decimal('2.55956649')}
In sample: Nirogacestatas, gene: GADD45A SD is 1.79222, values: {'replicate1': Decimal('-3.85146333'), 'replicate2': Decimal('-4.33064652'), 'replicate3': Decimal('-1.01469803')}
In sample: Nirogacestatas, gene: NEURL1 SD is 0.853888, values: {'replicate1': Decimal('-3.93706132'), 'replicate2': Decimal('-2.39006424'), 'replicate3': Decimal('-2.53708649')}
In sample: Nirogacestatas, gene: WNT2B SD is 0.830649, values: {'replicate2': Decimal('5.70025444'), 'replicate3': Decimal('4.52553940')}

## Video link

[Watch the video](https://youtu.be/iAHokxx-JnY)

