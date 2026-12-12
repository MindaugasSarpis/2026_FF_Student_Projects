#!/usr/bin/env bash
# Rebuild everything in data/processed/ and results/ from data/raw/ with one command:
#   bash rebuild.sh        (or, on any system: python rebuild.py)
set -euo pipefail
cd "$(dirname "$0")"
if command -v python3 >/dev/null 2>&1; then PY=python3; else PY=python; fi
"$PY" rebuild.py
