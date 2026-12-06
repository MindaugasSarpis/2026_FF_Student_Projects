#!/usr/bin/env bash
# Rebuild everything in data/processed/ and results/ from data/raw/ with one command.
# Run from the project folder:  ./scripts/rebuild.sh
# (data/raw/ is never changed; downloading it again is a separate step: scripts/oura_script.py)
set -euo pipefail
cd "$(dirname "$0")/.."
PY="${PYTHON:-python3}"

"$PY" scripts/clean.py
"$PY" scripts/analyse.py
"$PY" scripts/model.py
"$PY" scripts/naps.py
"$PY" scripts/plots.py
"$PY" scripts/report.py
