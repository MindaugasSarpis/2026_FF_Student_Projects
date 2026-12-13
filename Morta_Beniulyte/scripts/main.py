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




for experiment in list(paths_json.keys()):
        for rep in list(paths_json[experiment].keys()):
                for file in (paths_json[experiment][rep]):

                        had_negative_cntrl_errors = False
                        had_technical_threshold_errors = False
                        had_less_technical_replicates_than_2 = False

                        try:    
                            pcr.check_negative_cntrl(file)    
                        except ValueError as e:
                                print(f"{CONFIG["ERROR_COLOR"]}!Issue:{CONFIG["RENEW_COLOR"]} {e}", file = sys.stderr)
                                had_negative_cntrl_errors = True
                        try:
                            pcr.check_technical_rep(file, names_json)
                        except ValueError as e:
                                error_str = str(e)
                                print(f"{CONFIG["ERROR_COLOR"]}!Issue:{CONFIG["RENEW_COLOR"]} {e}", file = sys.stderr)
                                if error_str.startswith("Ct SD"):
                                        had_technical_threshold_errors = True
                                if error_str.startswith("Less"):
                                        had_less_technical_replicates_than_2 = True
                        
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

        deldel_Ct_values_for_fc = pcr.make_deldel_Ct_values_for_fc(blank_summary)

        fc_values = pcr.make_fc_values(deldel_Ct_values_for_fc)

        pcr.save_fc_values_for_visuals(fc_values, experiment)
                                 
        answer = input("Do you want to use the data for visualisation? [y/n]\n").strip().lower()  
        if answer in ("y", "yes"):

                pcr.visualise(fc_values)

                




