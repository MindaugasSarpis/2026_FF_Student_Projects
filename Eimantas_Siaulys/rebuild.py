"""Rebuild everything (data/processed and results) from data/raw with one command.

Works on Windows, macOS and Linux:   python rebuild.py
(rebuild.sh does the same thing for bash users.)
"""
import os
import subprocess
import sys
import time
from pathlib import Path

root = Path(__file__).resolve().parent
env = os.environ.copy()
env["PYTHONIOENCODING"] = "utf-8"  #Lithuanian names print on any console
start = time.time()
for script in sorted((root / "scripts").glob("0*.py")):
    print("=== {}".format(script.relative_to(root)), flush=True)
    subprocess.run([sys.executable, str(script)], cwd=root, check=True, env=env)
print("=== tests", flush=True)
subprocess.run([sys.executable, "-m", "pytest", "-q", "tests"], cwd=root, check=True, env=env)
print("Done in {:.0f} s. Figures in results/figures/, numbers in results/*.txt and *.csv".format(time.time() - start))
