"""Load config/config.yaml and find the project folders (paths relative to the project, work on any computer)."""
import math
import sys
from pathlib import Path

import yaml

#Lithuanian stop names must print on any computer (Windows consoles do not use utf-8 by default)
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

ROOT = Path(__file__).resolve().parents[2]  #the project folder (two folders up from this file)
PROCESSED = ROOT / "data" / "processed"
RESULTS = ROOT / "results"
FIGURES = RESULTS / "figures"


def load_config():
    with open(ROOT / "config" / "config.yaml", encoding="utf-8") as f:
        return yaml.safe_load(f)


def hhmm_to_s(text):
    #'08:30' -> seconds after midnight
    h, m = text.split(":")[:2]
    return int(h) * 3600 + int(m) * 60


def s_to_hhmm(seconds):
    #seconds after midnight -> '08:30'
    seconds = int(round(seconds))
    return "{:02d}:{:02d}".format(seconds // 3600, (seconds % 3600) // 60)


def s_to_hhmmss(seconds):
    #seconds after midnight -> '08:30:15'
    seconds = int(round(seconds))
    return "{:02d}:{:02d}:{:02d}".format(seconds // 3600, seconds % 3600 // 60, seconds % 60)


def round_half_up(x):
    #26.5 -> 27 (python's round() would give 26)
    return int(math.floor(x + 0.5))


def ensure_dirs():
    #make the output folders if they are not there yet
    for d in [PROCESSED, RESULTS, FIGURES]:
        d.mkdir(parents=True, exist_ok=True)
