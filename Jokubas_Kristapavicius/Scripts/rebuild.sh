#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"
cd "$REPO_ROOT"

FULL_REBUILD=false
MOCK_REBUILD=false
FORCE_INSTALL=false
PKL_PATH="./Data/Processed/processed_image_data.pkl"
REQ_FILE="./requirements.txt"

for arg in "$@"; do
    case "$arg" in
        --full|-f)
            FULL_REBUILD=true
            ;;
        --install|-i)
            FORCE_INSTALL=true
            ;;
        --mock|-m)
            MOCK_REBUILD=true
            ;;
        --help|-h)
            echo "Usage: ./Scripts/rebuild.sh [--full] [--mock] [--install]"
            echo "  (default)      Create .venv if missing, install deps if needed, and run analysis on $PKL_PATH"
            echo "  --full, -f     Re-extract EXIF & dominant colours from raw images before running analysis"
            echo "  --install, -i  Force re-installation of packages from $REQ_FILE"
            echo "  --mock, -m     Uses Mock data to do full rebuild"
            exit 0
            ;;
        *)
            echo "Unknown option: $arg (use --help for usage)"
            exit 1
            ;;
    esac
done

echo "=== Starting Project Rebuild (Full raw extraction: $FULL_REBUILD) ==="

if command -v python3 >/dev/null 2>&1; then
    SYS_PYTHON="python3"
elif command -v python >/dev/null 2>&1; then
    SYS_PYTHON="python"
else
    echo "Error: Python is not installed or not in PATH." >&2
    exit 1
fi

NEW_VENV=false
if [ ! -d ".venv" ] && [ ! -d "venv" ]; then
    echo "[0/2] No virtual environment found. Creating .venv..."
    if ! "$SYS_PYTHON" -m venv .venv; then
        rm -rf .venv
        echo "Error: Failed to create .venv (on Debian/Ubuntu, install python3-venv)." >&2
        exit 1
    fi
    NEW_VENV=true
fi

VENV_DIR=""
if [ -f ".venv/bin/activate" ]; then
    source .venv/bin/activate
    VENV_DIR=".venv"
elif [ -f ".venv/Scripts/activate" ]; then
    source .venv/Scripts/activate
    VENV_DIR=".venv"
elif [ -f "venv/bin/activate" ]; then
    source venv/bin/activate
    VENV_DIR="venv"
elif [ -f "venv/Scripts/activate" ]; then
    source venv/Scripts/activate
    VENV_DIR="venv"
else
    echo "Error: Virtual environment folder exists, but no activation script was found. Remove .venv and re-run." >&2
    exit 1
fi

STAMP_FILE="$VENV_DIR/.deps_installed"
if [ -f "$REQ_FILE" ]; then
    if [ "$NEW_VENV" = true ] || [ "$FORCE_INSTALL" = true ] || [ ! -f "$STAMP_FILE" ] || [ "$REQ_FILE" -nt "$STAMP_FILE" ]; then
        echo "[0/2] Installing dependencies from $REQ_FILE..."
        python -m pip install --upgrade pip
        python -m pip install -r "$REQ_FILE"
        touch "$STAMP_FILE"
    fi
else
    echo "Warning: $REQ_FILE not found; skipping dependency installation." >&2
fi  

rm -rf ./Results/Plots/*
mkdir -p ./Data/Processed ./Results/Plots

if [ "$FULL_REBUILD" = true ]; then
    echo "[1/2] Full rebuild: wiping processed data and extracting from raw images..."
    rm -rf ./Data/Processed/*
    python ./Scripts/Raw_Image_Analysis.py
elif [ "$MOCK_REBUILD" = true ]; then
    echo "[1/2] Mock rebuild: NOT wiping data and extracting from MOCK raw images(NOTE:All data generated has enging {*MOCK*})..."\n"no updates on REAME.md nor presentation.md"
    rm -rf ./Data/Processed/*MOCK.png
    python ./Scripts/Raw_Image_Analysis_MOCK.py
else
    echo "[1/2] Fast rebuild: skipping raw image extraction (using cached .pkl)..."
    if [ ! -f "$PKL_PATH" ]; then
        echo "Error: $PKL_PATH not found." >&2
        echo "Run './Scripts/rebuild.sh --full' if you have the raw image directories, or restore the .pkl file." >&2
        exit 1
    fi
fi

echo "[2/2] Running statistical analysis, Monte Carlo simulations, and updating Markdown..."
if [ "$MOCK_REBUILD" = true ]; then
    echo "MOCK MODE DATA ANALYSIS"
    python ./Scripts/Processed_Data_Analysis_MOCK.py
else
    python ./Scripts/Processed_Data_Analysis.py
fi
echo "=== Rebuild Complete! ==="
