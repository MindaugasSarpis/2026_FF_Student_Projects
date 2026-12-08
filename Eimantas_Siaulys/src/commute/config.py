"""Load config/config.yaml and resolve paths relative to the project folder."""
import math
import sys
from pathlib import Path

import yaml

# Lithuanian stop names must print on any system (Windows consoles default to cp1252).
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

ROOT = Path(__file__).resolve().parents[2]
PROCESSED = ROOT / "data" / "processed"
RESULTS = ROOT / "results"
FIGURES = RESULTS / "figures"


def load_config():
    with open(ROOT / "config" / "config.yaml", encoding="utf-8") as f:
        return yaml.safe_load(f)


def hhmm_to_s(text):
    """'08:30' -> seconds after midnight."""
    h, m = text.split(":")[:2]
    return int(h) * 3600 + int(m) * 60


def s_to_hhmm(seconds):
    """Seconds after midnight -> '08:30'."""
    seconds = int(round(seconds))
    return f"{seconds // 3600:02d}:{(seconds % 3600) // 60:02d}"


def s_to_hhmmss(seconds):
    """Seconds after midnight -> '08:30:15'."""
    seconds = int(round(seconds))
    return f"{seconds // 3600:02d}:{seconds % 3600 // 60:02d}:{seconds % 60:02d}"


def round_half_up(x):
    """26.5 -> 27 (Python's round() would give 26)."""
    return int(math.floor(x + 0.5))


def ensure_dirs():
    for d in (PROCESSED, RESULTS, FIGURES):
        d.mkdir(parents=True, exist_ok=True)
