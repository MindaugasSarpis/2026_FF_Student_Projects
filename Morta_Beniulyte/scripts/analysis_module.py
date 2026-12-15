import json
import sys
from decimal import Decimal
from constant import CONFIG
import statistics as stats
import matplotlib.pyplot as plt
import re

def load_json(file_name):
    try:
        with open(file_name, "r") as file:
                json_file = json.load(file)
    except FileNotFoundError:
            print(f"File {file_name} not found", file = sys.stderr)
            sys.exit(1)
    except json.JSONDecodeError as e:
            print(f"Error while decoding JSON in file {file_name}: {e}", file = sys.stderr)
            sys.exit(1)
    except OSError as e:
            print(f"Unable to read file {file_name}: {e}", file = sys.stderr)
            sys.exit(1)
    return json_file

def check_negative_cntrl(file_name):

    with open(file_name, "r") as file:
        lines = file.read().splitlines() 

        ls_problems = []

        for line in lines[8:]:
            data = line.split(",") 

            if not data[0]:
                break

            gene_name = data[2]
        
            if gene_name == CONFIG["NEGATIVE_CNTRL"] and data[9] != CONFIG["UNDETERMINED"]:
                ls_problems.append(f"In file: {file_name}, Ct is {data[9]}")

        if ls_problems:
            ls_problems = "\n".join(ls_problems)
            raise ValueError(f"{ls_problems}")

    return    

def check_technical_rep_for_rep(file_name, names_json):

    with open(file_name, "r") as file:

            rep_problems = []

            lines = file.read().splitlines()

            Ct_table = {}

            for line in lines[8:]:
                data = line.split(",")
    
                if not data[0]:
                    break

                sample_name = data[1]
                gene_name = data[2]

                samples = {}
                for key in list(names_json["Sample"].keys()):
                    for value in names_json["Sample"][key]:
                        samples[value] = key
                             
                if sample_name in samples.keys():
                    sample_name = samples[sample_name]
                    if sample_name not in Ct_table:
                        Ct_table[sample_name] = {}
                        
                    analysed_genes = set(names_json["Genes"]) | {CONFIG["HOUSEKEEPING_GENE"]}
                    if gene_name in analysed_genes and gene_name not in Ct_table[sample_name]:
                        Ct_table[sample_name][gene_name] = []       
                    if gene_name in analysed_genes and data[9] != CONFIG["UNDETERMINED"]:
                        Ct = Decimal(data[9])
                        Ct_table[sample_name][gene_name].append(Ct) 
                    
            for sample in Ct_table:
                 for gene in Ct_table[sample]:
                      if len(Ct_table[sample][gene]) < 2:
                           rep_problems.append(f"In file: {file_name}, sample: {sample}, gene: {gene}, values: {Ct_table[sample][gene]}")
                           
    if rep_problems:
        rep_problems = "\n".join(rep_problems)
        raise ValueError (f"{rep_problems}")
                                     
    return

def check_technical_rep_for_sd(file_name, names_json):

    with open(file_name, "r") as file:

            sd_problems = []

            lines = file.read().splitlines()

            sd_table = {}
            Ct_table = {}

            for line in lines[8:]:
                data = line.split(",")
    
                if not data[0]:
                    break

                sample_name = data[1]
                gene_name = data[2]

                samples = {}
                for key in list(names_json["Sample"].keys()):
                    for value in names_json["Sample"][key]:
                        samples[value] = key
                             
                if sample_name in samples.keys():
                    sample_name = samples[sample_name]
                    if sample_name not in Ct_table:
                        sd_table[sample_name] = {}
                        Ct_table[sample_name] = {}
                        
                    analysed_genes = set(names_json["Genes"]) | {CONFIG["HOUSEKEEPING_GENE"]}
                    if gene_name in analysed_genes and gene_name not in Ct_table[sample_name]:
                        Ct_table[sample_name][gene_name] = []  
                    if gene_name in analysed_genes and gene_name not in sd_table[sample_name]:
                        delCt_technical_sd = Decimal(data[11])
                        sd_table[sample_name][gene_name] = delCt_technical_sd
                    if gene_name in analysed_genes and data[9] != CONFIG["UNDETERMINED"]:
                        Ct = Decimal(data[9])
                        Ct_table[sample_name][gene_name].append(Ct) 
           
            for sample in sd_table:
                for genes in sd_table[sample]:
                    sd = sd_table[sample][genes]
                    threshold = Decimal(CONFIG["TECHNICAL_THRESHOLD"])
                    if sd > threshold :
                        sd_problems.append(f"In file: {file_name}, sample: {sample}, gene: {genes}, Ct SD is {sd}, values: {Ct_table[sample][genes]}")   
                              
    if sd_problems:
        sd_problems = "\n".join(sd_problems)
        raise ValueError (f"{sd_problems}")
                     
    return
                                          
def make_mean_table_of_file(file_name, names_json):

    """Creates a dictionary where each sample has its own dictionary where gene names are keys and mean Ct value is the value"""

    with open(file_name, "r") as file:
        lines = file.read().splitlines()

    mean_table = {}

    for line in lines[8:]:
        data = line.split(",")

        if not data[0]:
            break

        sample_name = data[1]
        gene_name = data[2]

        samples = {}
        for key in list(names_json["Sample"].keys()):
             for value in names_json["Sample"][key]:
                samples[value] = key
                #
             
        if sample_name in samples.keys():
                sample_name = samples[sample_name]
                if sample_name not in mean_table:
                    mean_table[sample_name] = {}
                analysed_genes = set(names_json["Genes"]) | {CONFIG["HOUSEKEEPING_GENE"]}
                if gene_name in analysed_genes and not gene_name in mean_table[sample_name] and gene_name != CONFIG["NEGATIVE_CNTRL"]:
                    mean_table[sample_name][gene_name] = Decimal(data[10])
                    

                     

    return mean_table

def make_mean_minus_hk_table_of_file(mean_table):  

    """ Creates a dictionary where each sample has its own dictionary where gene names are keys and difference between Ct value of the gene and Ct 
    value of the chosen housekeeping gene"""
    
    mean_table_minus_hk_gene = {}

    for sample in list(mean_table.keys()):

        mean_table_minus_hk_gene[sample] = {}

        for gene in mean_table[sample]:
                
            if gene == CONFIG["HOUSEKEEPING_GENE"]:
                continue
            else:
                mean_table_minus_hk_gene[sample][gene] = mean_table[sample][gene] - mean_table[sample][CONFIG["HOUSEKEEPING_GENE"]]

    return mean_table_minus_hk_gene

def make_deldel_Ct_table_of_file(mean_table_minus_hk_gene):
    
    deldel_Ct_table = {}   

    for sample in list(mean_table_minus_hk_gene.keys()):

        if sample != CONFIG["CNTRL_SAMPLE"]:
            deldel_Ct_table[sample] = {}

            for gene in mean_table_minus_hk_gene[sample]:
                 deldel_Ct_table[sample][gene] = mean_table_minus_hk_gene[sample][gene] - mean_table_minus_hk_gene[CONFIG["CNTRL_SAMPLE"]][gene]

    return deldel_Ct_table

def make_blank_summary(paths_json, names_json):
    summary = {}
    for experiment in list(paths_json.keys()):
         summary[experiment] = {}
         for sample in list(names_json["Sample"].keys()):
            if sample != CONFIG["CNTRL_SAMPLE"]:
                summary[experiment][sample] = {}
                for gene in names_json["Genes"]:
                    summary[experiment][sample][gene] = {}
    return summary

def make_deldelCt_summary(paths_json, names_json, summary):
    combined_deldelCt_table = {}
    for experiment in list(paths_json.keys()):
            combined_deldelCt_table[experiment] = {}
            for rep in list(paths_json[experiment].keys()):
                    combined_deldelCt_table[experiment][rep] = {}
                    file_nr = 1
                    for file in (paths_json[experiment][rep]):

                        combined_deldelCt_table[experiment][rep][file_nr] = {}
                        
                        mean_table = make_mean_table_of_file(file, names_json)  
                        mean_table_minus_hk_gene = make_mean_minus_hk_table_of_file(mean_table)      
                        deldel_Ct_table_of_file = make_deldel_Ct_table_of_file(mean_table_minus_hk_gene)
                        combined_deldelCt_table[experiment][rep][file_nr] = deldel_Ct_table_of_file
                          
                        file_nr += 1 

                        for sample in list(deldel_Ct_table_of_file.keys()):
                            for gene in list(deldel_Ct_table_of_file[sample].keys()):
                                summary[experiment][sample][gene][rep] = deldel_Ct_table_of_file[sample][gene]
    return summary

def make_deldel_Ct_values_for_fc(summary):
    deldel_Ct_values_for_fc = {}
    for experiment in summary:
            deldel_Ct_values_for_fc[experiment] = {}
            for sample in summary[experiment]:
                deldel_Ct_values_for_fc[experiment][sample] = {}
                for gene, reps in summary[experiment][sample].items():   
                    sd = stats.stdev(list(reps.values()))
                    if sd < float(CONFIG["BIOLOGICAL_THRESHOLD"]) and len(reps) >= 3:
                        mean_value = sum(reps.values()) / len(reps)
                        deldel_Ct_values_for_fc[experiment][sample][gene] = {}
                        deldel_Ct_values_for_fc[experiment][sample][gene]["mean_value"] = mean_value
                        deldel_Ct_values_for_fc[experiment][sample][gene]["lower_error_bar"] = mean_value + sd
                        deldel_Ct_values_for_fc[experiment][sample][gene]["upper_error_bar"] = mean_value - sd
                        

    return deldel_Ct_values_for_fc

def check_biological_replicates_for_nr(summary):
    nr_problems = []
    for experiment in summary:
            for sample in summary[experiment]:
                for gene, reps in summary[experiment][sample].items():
                    if len(reps) < 3:
                        nr_problems.append(f"In sample: {sample}, gene: {gene}")                    
    if nr_problems: 
        nr_problems = "\n".join(nr_problems)              
        raise ValueError (f"{nr_problems}")
    return

def check_biological_replicates_for_sd(summary):
    sd_problems = []
    for experiment in summary:
            for sample in summary[experiment]:
                for gene, reps in summary[experiment][sample].items():
                    sd = stats.stdev(list(reps.values()))
                    if sd > float(CONFIG["BIOLOGICAL_THRESHOLD"]):
                         sd_problems.append(f"In sample: {sample}, gene: {gene} SD is {f"{sd:.6g}"}, values: {reps}")                  
    if sd_problems:
        sd_problems = "\n".join(sd_problems)
        raise ValueError(f"{sd_problems}")
    return


def make_fc_values(deldel_Ct_values_for_fc):
    fc_values = {}
    for experiment in deldel_Ct_values_for_fc:
        fc_values[experiment] = {}
        for sample in deldel_Ct_values_for_fc[experiment]:
            fc_values[experiment][sample] = {}
            for gene in deldel_Ct_values_for_fc[experiment][sample]:
                fc_values[experiment][sample][gene] = {}
                for value_name, value in deldel_Ct_values_for_fc[experiment][sample][gene].items():
                    fc_value = pow(2, -deldel_Ct_values_for_fc[experiment][sample][gene][value_name])
                    fc_values[experiment][sample][gene][value_name] = float(f"{fc_value:.2g}")

    return fc_values

def visualise(fc_values_filename):

    try:
        with open(fc_values_filename, "r") as file:
            fc_values = json.load(file)
    except FileNotFoundError:
            print(f"File {fc_values_filename} not found", file = sys.stderr)
            sys.exit(1)
    except json.JSONDecodeError as e:
            print(f"Error while decoding JSON in file {fc_values_filename}: {e}", file = sys.stderr)
            sys.exit(1)
    except OSError as e:
            print(f"Unable to read file {fc_values_filename}: {e}", file = sys.stderr)
            sys.exit(1)
    for experiment in fc_values: 
        fig, ax = plt.subplots()
        for sample in fc_values[experiment]:
            genes = []
            mean_values = []
            upper = []
            lower = []
     
            for gene, values in fc_values[experiment][sample].items():
                genes.append(gene)
                mean_values.append(float(values["mean_value"]))
                lower.append(float(values["mean_value"] - values["lower_error_bar"]))
                upper.append(float(values["upper_error_bar"] - values["mean_value"]))
     
                x = list(range(len(genes)))
                
            ax.errorbar(
                x,
                mean_values, 
                yerr = [lower, upper],
                fmt = "o",
                capsize = 5,
                markerfacecolor = CONFIG["DOT_COLOR"],
                markeredgecolor = CONFIG["DOT_COLOR"],
                ecolor = CONFIG["ERROR_BAR_COLOR"])
            ax.set_xticks(x)
            ax.set_xticklabels(genes, rotation = 50)
            ax.set_ylabel('Fold change, relative units')
            ax.axhline(y = 0.5, color = "blue", linestyle = "--", linewidth = 1.2)
            ax.axhline(y = 2, color = "blue", linestyle = "--", linewidth = 1.2)
    return fig

def save_fc_values_for_visuals(fc_values, experiment):

    file_name = f"data/processed/{experiment}_fc_values.json"
    with open(file_name, 'w') as file:
          json.dump(fc_values, file, default=str)
    
    return file_name

def save_fc_values_for_viewing(fc_values, experiment):
    filename = f"data/processed/{experiment}_fc_values.md"
    with open(filename, "w") as f:
        for exp, samples in fc_values.items():
            for sample, genes in samples.items():
                f.write(f"In {exp} sample {sample}:\n")
                f.write("|Gene name| Mean fold change | Range |\n")
                f.write("|---------|------------------|-------|\n")
                for gene, stats in genes.items():
                    mean_val = stats["mean_value"]
                    low = stats["lower_error_bar"]
                    high = stats["upper_error_bar"]
                    f.write(f"|{gene}|{mean_val}|({low}, {high}) |\n")
                f.write("\n")
    return filename

def save_graph(graph, experiment):

    graph.tight_layout()
    filename = f"results/{experiment}_graph.png"
    graph.savefig(f"{filename}", dpi = 300)

    return filename

def save_log(errors, experiment):

    filename = f"results/{experiment}_log.csv"
    errors = "\n".join(errors)
    with open(filename, "w") as file:
        file.write(errors)
    
    return filename

def print_and_save(error_message, errors):
    print(error_message, file = sys.stderr)
    ansi_escape = re.compile(r"\x1b\[[0-9;]*m")
    clean_error_message = ansi_escape.sub("", error_message)
    errors.append(clean_error_message)
    return