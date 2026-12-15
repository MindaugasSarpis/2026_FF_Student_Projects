"""Rebuild every result from the raw prices with one command:
    python rebuild.py
1. skripte/auswertung.py      daten/preise.csv  -> daten/vergleich.csv, daten/billigste_fahrt.csv
2. skripte/kennzahlen.py      daten/vergleich.csv -> grafiken/kennzahlen.md (figures of report and talk)
3. skripte/grafik_reddit.py   daten/vergleich.csv -> grafiken/gleicher_zug_anderer_preis.png
4. skripte/grafik_interrail.py daten/vergleich.csv -> grafiken/interrail_wo_buchen.png
Check: delete daten/vergleich.csv, daten/billigste_fahrt.csv and grafiken/, run this, compare with git.
Querying the websites (taeglich.py) is not part of it: that step cannot be repeated, prices change.
"""
import os
import subprocess
import sys
from pathlib import Path

HIER = Path(__file__).resolve().parent
SCHRITTE = ["auswertung.py", "kennzahlen.py", "grafik_reddit.py", "grafik_interrail.py"]

umgebung = dict(os.environ, PYTHONUTF8="1")  # UTF-8 output also when piped on Windows
for skript in SCHRITTE:
    print(f"== {skript}", flush=True)
    ergebnis = subprocess.run([sys.executable, str(HIER / "skripte" / skript)], cwd=HIER, env=umgebung)
    if ergebnis.returncode != 0:
        sys.exit(f"{skript} failed (exit code {ergebnis.returncode})")
print("== done: daten/vergleich.csv, daten/billigste_fahrt.csv, grafiken/")
