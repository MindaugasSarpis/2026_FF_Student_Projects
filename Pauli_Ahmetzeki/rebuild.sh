
#!/usr/bin/env bash

# Reproduce the analysis using the committed data snapshots.
# Do not download or replace the original raw data.

set -euo pipefail

# Run from the project directory, regardless of the starting directory.
cd "$(dirname "${BASH_SOURCE[0]}")"

# Allow an alternative Python executable if required.
PYTHON="${PYTHON:-python}"

echo "=========================================="
echo "Chlamydia and Healthcare Expenditure"
echo "Automated Project Rebuild"
echo "=========================================="

echo
echo "[1/12] Checking Python environment"
"$PYTHON" --version
"$PYTHON" -m pip check

echo
echo "[2/12] Verifying original data checksums"

if command -v sha256sum >/dev/null 2>&1; then
    sha256sum -c data/raw/SHA256SUMS.txt
    sha256sum -c data/reference/SHA256SUMS.txt
elif command -v shasum >/dev/null 2>&1; then
    shasum -a 256 -c data/raw/SHA256SUMS.txt
    shasum -a 256 -c data/reference/SHA256SUMS.txt
else
    echo "ERROR: No SHA-256 checksum utility found."
    exit 1
fi

echo
echo "[3/12] Checking data coverage"
"$PYTHON" scripts/check_coverage.py

echo
echo "[4/12] Validating ECDC data"
"$PYTHON" scripts/validate_ecdc.py

echo
echo "[5/12] Cleaning and merging datasets"
"$PYTHON" scripts/clean_data.py

echo
echo "[6/12] Calculating descriptive statistics"
"$PYTHON" scripts/descriptive_statistics.py

echo
echo "[7/12] Creating descriptive visualisations"
"$PYTHON" scripts/create_visualisations.py

echo
echo "[8/12] Running correlation and sensitivity analyses"
"$PYTHON" scripts/correlation_analysis.py

echo
echo "[9/12] Creating statistical visualisations"
"$PYTHON" scripts/create_statistical_visualisations.py

echo
echo "[10/12] Running permutation analysis"
"$PYTHON" scripts/permutation_analysis.py

echo
echo "[11/12] Running supplementary year analysis"
"$PYTHON" scripts/supplementary_year_analysis.py

echo
echo "[12/12] Running automated tests"
"$PYTHON" -m pytest tests/ -q

echo
echo "=========================================="
echo "REBUILD COMPLETED SUCCESSFULLY"
echo "=========================================="
echo "Processed data: data/processed/"
echo "Statistical results: results/"
echo "Figures: results/figures/"
