#!/bin/sh
# Resumable download of statewide MOD-IV zips (270 MB each). Re-run until all six complete, then run 03_register_modiv.py.
cd "$(dirname "$0")/../data/raw/nj_taxation/modiv" || exit 1
for y in 2021 2022 2023 2024 2025 2026; do
  [ -f modiv-$y.zip ] || curl -sS -L -C - -A 'Mozilla/5.0' -o modiv-$y.zip.part https://www.nj.gov/treasury/taxation/pdf/lpt/modiv-$y.zip &
done; wait
