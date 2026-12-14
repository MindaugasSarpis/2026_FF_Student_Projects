#!/usr/bin/env bash

set -euo pipefail

if [ $# -ne 2 ]; then
echo "Usage: $0 <file1> <file2>"

exit 1
fi

FILE1="$1"
FILE2="$2"

PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$PROJECT_DIR"

python3 scripts/main.py "$FILE1" "$FILE2"


echo "Done"