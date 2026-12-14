import argparse
import analysis_module as pcr
from pprint import pprint
import sys
from constant import CONFIG

parser = argparse.ArgumentParser(description = 
"Process qPCR files of experiments and biological replicates using a config file")

parser.add_argument("paths", help = "The path to JSON file which contains the paths to the datafiles")

parser.add_argument("names", help = "The path to JSON file which contains the names of treatment and of genes")

args = parser.parse_args()

paths_json = pcr.load_json(args.paths)
names_json = pcr.load_json(args.names)

experiment = list(paths_json.keys())[0]
for rep in list(paths_json[experiment].keys()):

        had_negative_cntrl_errors = False
        had_technical_threshold_errors = False
        had_less_technical_replicates_than_2 = False
                
        for file in (paths_json[experiment][rep]):
                try:    
                    pcr.check_negative_cntrl(file)    
                except ValueError as e:
                        print(f"{CONFIG["ERROR_COLOR"]}!Issue: Negative control issue\n{CONFIG["RENEW_COLOR"]} {e}", file = sys.stderr)
                        had_negative_cntrl_errors = True
                try:
                    pcr.check_technical_rep_for_rep(file, names_json)
                except ValueError as e:
                        print(f"{CONFIG["ERROR_COLOR"]}!Issue: < 2 technical replicates\n{CONFIG["RENEW_COLOR"]}{e}", file = sys.stderr)
                        had_less_technical_replicates_than_2 = True
                try:
                    pcr.check_technical_rep_for_sd(file, names_json)
                except ValueError as e:
                        print(f"{CONFIG["ERROR_COLOR"]}!Issue: technical replicates SD > {CONFIG["TECHNICAL_THRESHOLD"]}\n{CONFIG["RENEW_COLOR"]}{e}", file = sys.stderr)
                        had_technical_threshold_errors= True
                
if not had_negative_cntrl_errors:
        print(f"{CONFIG["NO_ERROR_COLOR"]}No negative control issues{CONFIG["RENEW_COLOR"]}")

if not had_technical_threshold_errors:
       print(f"{CONFIG["NO_ERROR_COLOR"]}No technical replicates SD issues{CONFIG["RENEW_COLOR"]}")

if not had_less_technical_replicates_than_2:
       print(f"{CONFIG["NO_ERROR_COLOR"]}No missing technical replicates issues{CONFIG["RENEW_COLOR"]}")

answer = input("Do you want to use the data for analysis? [y/n]\n").strip().lower()  
if answer in ("y", "yes"):
        
        blank_summary = pcr.make_blank_summary(paths_json, names_json)

        combined_deldelCt_table = pcr.make_deldelCt_summary(paths_json, names_json, blank_summary)

        try:
                pcr.check_biological_replicates_for_nr(combined_deldelCt_table)
        except ValueError as e:
                print(f"{CONFIG["ERROR_COLOR"]}!Issue: < 3 biological replicates\n{CONFIG["RENEW_COLOR"]}{e}", file = sys.stderr)

        try: 
                pcr.check_biological_replicates_for_sd(combined_deldelCt_table)
        except ValueError as e:
                print(f"{CONFIG["ERROR_COLOR"]}!Issue: biological replicates SD > CONFIG{["BIOLOGICAL_THRESHOLD"]}\n{CONFIG["RENEW_COLOR"]}{e}", file = sys.stderr)
                       
                answer = input("Do you want to make a Fold_Change_table? If there are issues of missing biological replicates or their SD, the genes will be skipped. [y/n]\n").strip().lower()  
                if answer in ("y", "yes"):
                       
                        deldel_Ct_values_for_fc = pcr.make_deldel_Ct_values_for_fc(combined_deldelCt_table)
        
                        fc_values = pcr.make_fc_values(deldel_Ct_values_for_fc)

                        fc_value_filename = pcr.save_fc_values_for_visuals(fc_values, experiment)

                        filename = fc_value_filename 

                        print(f"Fold_Change_table is saved: {filename}")
                                 
                        answer = input("Do you want to use the data for visualisation and save the graph? [y/n]\n").strip().lower()  
                        if answer in ("y", "yes"):

                                graph = pcr.visualise(fc_value_filename)
                                filename = pcr.save_graph(graph, experiment) 
                                print(f"Graph is saved: {filename}")
                




