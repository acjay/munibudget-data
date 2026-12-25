#!/bin/bash
# usage: run_mb.sh <out_name> <pdf path under data/raw> <year>
cd "$(dirname "$0")/.."
python3 -I scripts/60_munibudget_lines.py "data/raw/$2" $3 data/interim/munibudget/${1}_raw.json && python3 -I scripts/61_munibudget_build.py data/interim/munibudget/${1}_raw.json data/interim/munibudget/${1}_lines.json "$2" | cut -c1-330
