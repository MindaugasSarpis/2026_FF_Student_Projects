import json
import sys
from decimal import Decimal
from constant import CONFIG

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

def check(file_name):

    with open(file_name, "r") as file:
        lines = file.read().splitlines() 

        for line in lines[8:]:
            data = line.split(",") 

            if not data[0]:
                break

            gene_name = data[2]

            if gene_name == CONFIG["NEGATIVE_CNTRL"] and data[9] != CONFIG["UNDETERMINED"]:
                raise ValueError (f"Negative control issue in file: {file_name}, Ct is {data[9]}")

    return    

def check_II(file_name, names_json):
     
    with open(file_name, "r") as file:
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
                                #
                             
                        if sample_name in samples.keys():
                            sample_name = samples[sample_name]
                            if sample_name not in Ct_table:
                                Ct_table[sample_name] = {}
                            analysed_genes = set(names_json["Genes"]) | {CONFIG["HOUSEKEEPING_GENE"]}
                            Ct_table[sample_name][gene_name] = [Decimal(data[11])]
                            if gene_name in analysed_genes and gene_name != CONFIG["NEGATIVE_CNTRL"]:
                                Ct = Decimal(data[9])
                                Ct_table[sample_name].append(Ct) 

            for sample in Ct_table:
                for genes in Ct_table[sample]:
                    sd = Ct_table[sample][genes][0]
                    if sd > 0.5:    
                        raise ValueError(f"Ct SD > 0.5, issue in file: {file_name}, sample: {sample_name}, gene: {gene_name}, Ct SD is {sd}, values: {Ct_table[sample][genes]}")
    return
                         
                     
def make_mean_table(file_name, names_json):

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
                    #pprint(data[11])

                     

    return mean_table

def make_mean_minus_hk_table(mean_table):  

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

def make_deldel_Ct_table(mean_table_minus_hk_gene):
    
    deldel_Ct_table = {}   

    for sample in list(mean_table_minus_hk_gene.keys()):

        if sample != CONFIG["CNTRL_SAMPLE"]:
            deldel_Ct_table[sample] = {}

            for gene in mean_table_minus_hk_gene[sample]:
                 deldel_Ct_table[sample][gene] = mean_table_minus_hk_gene[sample][gene] - mean_table_minus_hk_gene[CONFIG["CNTRL_SAMPLE"]][gene]

    return deldel_Ct_table

def make_summary(paths_json, names_json):
    summary = {}
    for experiment in list(paths_json.keys()):
         summary[experiment] = {}
         for sample in list(names_json["Sample"].keys()):
            if sample != CONFIG["CNTRL_SAMPLE"]:
                summary[experiment][sample] = {}
                for gene in names_json["Genes"]:
                    summary[experiment][sample][gene] = {}
    return summary