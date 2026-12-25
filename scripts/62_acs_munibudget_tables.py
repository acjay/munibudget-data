#!/usr/bin/env python3
"""Download ACS 2020-2024 5-year table-based summary-file tables needed by the munibudget request (B25033, B25032, B26001; all US geographies).
usage: 62_acs_munibudget_tables.py b25033 [b25032 b26001]   (same host and path as script 04)"""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from fetch_lib import fetch
y = 2024
for t in sys.argv[1:]:
    B = f'https://www2.census.gov/programs-surveys/acs/summary_file/{y}/table-based-SF/'
    print(t, fetch(B + f'data/5YRData/acsdt5y{y}-{t}.dat', 'census_acs', f'{y}/acsdt5y{y}-{t}.dat',
                   f'ACS {y} 5-year table-based summary file, table {t.upper()}, all US geographies (munibudget request item 6)', max_mb=400))
