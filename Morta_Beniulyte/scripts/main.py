import argparse
import analysis_module as pcr
from pprint import pprint
import sys
import statistics as stats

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
        
        summary = pcr.make_summary(paths_json, names_json)
        combined_deldelCt_table = {}
        for experiment in list(paths_json.keys()):
                combined_deldelCt_table[experiment] = {}
                for rep in list(paths_json[experiment].keys()):
                        combined_deldelCt_table[experiment][rep] = {}
                        file_nr = 1
                        for file in (paths_json[experiment][rep]):

                                combined_deldelCt_table[experiment][rep][file_nr] = {}  

                                mean_table = pcr.make_mean_table(file, names_json)  
                                mean_table_minus_hk_gene = pcr.make_mean_minus_hk_table(mean_table)      
                                deldel_Ct_table = pcr.make_deldel_Ct_table(mean_table_minus_hk_gene)
                                combined_deldelCt_table[experiment][rep][file_nr] = deldel_Ct_table   
                                #relative_table = pcr.make_results_relative_uni_table(deldel_Ct_table)   
                
                                file_nr += 1 

                                for sample in list(deldel_Ct_table.keys()):
                                        for gene in list(deldel_Ct_table[sample].keys()):
                                                summary[experiment][sample][gene][rep] = deldel_Ct_table[sample][gene]
                                        
                                


        #,printf"{file}" 
        # 
        # print 
        # # 
        # pprint(summary)print(sd)

        deldel_Ct_values_for_fc = {}
        for experiment in summary:
                deldel_Ct_values_for_fc[experiment] = {}
                for sample in summary[experiment]:
                        deldel_Ct_values_for_fc[experiment][sample] = {}
                        for gene, reps in summary[experiment][sample].items():
                                deldel_Ct_values_for_fc[experiment][sample][gene] = {}
                                mean_value = sum(reps.values()) / len(reps)
                                deldel_Ct_values_for_fc[experiment][sample][gene]["mean_value"] = mean_value
                                sd = stats.stdev(list(reps.values()))
                                deldel_Ct_values_for_fc[experiment][sample][gene]["lower_error_bar"] = mean_value - sd
                                deldel_Ct_values_for_fc[experiment][sample][gene]["upper_error_bar"] = mean_value + sd

        fc_values = {}
        for experiment in deldel_Ct_values_for_fc:
                fc_values[experiment] = {}
                for sample in deldel_Ct_values_for_fc[experiment]:
                        fc_values[experiment][sample] = {}
                        for gene in deldel_Ct_values_for_fc[experiment][sample]:
                                fc_values[experiment][sample][gene] = {}
                                for value_name, value in deldel_Ct_values_for_fc[experiment][sample][gene].items():
                                        fc_values[experiment][sample][gene][value_name] = pow(2, -deldel_Ct_values_for_fc[experiment][sample][gene][value_name])
                                
                                                        
        pprint(fc_values)







