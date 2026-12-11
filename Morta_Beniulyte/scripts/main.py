import argparse
import analysis_module as pcr
import json
from pprint import pprint
import sys

parser = argparse.ArgumentParser(description = 
"Process qPCR files of experiments and biological replicates using a config file")

parser.add_argument("paths", help = "The path to JSON file which contains the paths to the datafiles")

parser.add_argument("names", help = "The path to JSON file which contains the names of treatment and of genes")

args = parser.parse_args()

paths_json = pcr.load_json(args.paths)
names_json = pcr.load_json(args.names)
        
for experiment in list(paths_json.keys()):
        for rep in list(paths_json[experiment].keys()):
                for file in (paths_json[experiment][rep]):

                        had_errors = False

                        try:    
                            pcr.check_file(file)    
                        except ValueError as e:
                                print(f"Error: {e}", file = sys.stderr)
                                had_errors = True
if not had_errors:
         print(f"No negative control errors")

answer = input("Do you want to use the data for analysis and visualisation? [y/n]\n").strip().lower()  
if answer in ("y", "yes"):
                for experiment in list(paths_json.keys()):
                        for rep in list(paths_json[experiment].keys()):
                                for file in (paths_json[experiment][rep]):
                                
                                        mean_table = pcr.make_mean_table(file, names_json)  
                                         
                                        mean_table_minus_hk_gene = pcr.make_mean_minus_hk_table(mean_table)      
                                        deldel_Ct_table = pcr.make_deldel_Ct_table(mean_table_minus_hk_gene)     
                                        #relative_table = pcr.make_results_relative_uni_table(deldel_Ct_table)   
                                        pprint(deldel_Ct_table)

        #,print(f"{file}") 
        # print(mean_table)
        # print(mean_table)


        
        








