#!/usr/bin/env python3
"""ACS 5-year table-based summary files (keyless www2.census.gov) -> data/tidy/demographics.csv for NJ county subdivisions (summary level 060).
Years present: 2021-2024 5-year files (periods 2017-2021 ... 2020-2024). Labels from the 2024 Table Shells (line numbers for these tables are stable 2021-2024).
Estimates/MOE <0 are Census annotation codes (e.g. -555555555 = not applicable/controlled) and are written as blank."""
import pandas as pd, numpy as np, openpyxl, re, os
RAW = 'data/raw/census_acs'; OUT = 'data/tidy'
muni = pd.read_csv(f'{OUT}/municipalities.csv', dtype=str); g2m = muni.set_index('census_geoid').muni_code.to_dict()
TABLES = ['b01003', 'b19013', 'b25003', 'b25024', 'b25064', 'b25077', 'b25002', 'b25004', 'b11001', 'b01001']
wb = openpyxl.load_workbook(f'{RAW}/2024/ACS2024_Table_Shells.xlsx', read_only=True); ws = wb.worksheets[0]
lab, title = {}, {}
for r in ws.iter_rows(values_only=True):
    t = str(r[0]) if r[0] else ''
    if t.lower() in TABLES:
        if r[1] is None and r[4] == '1,5' or (r[1] is None and not str(r[3]).startswith('Universe')): title[t.lower()] = str(r[3])
        elif r[1] is not None: lab[(t.lower(), int(r[1]))] = str(r[3]).strip()
rows = []
for y in (2021, 2022, 2023, 2024):
    per = f'{y-4}-{y}'
    for t in TABLES:
        f = f'{RAW}/{y}/acsdt5y{y}-{t}.dat'
        if not os.path.exists(f): print('missing', f); continue
        d = pd.read_csv(f, sep='|', dtype=str); d = d[d.GEO_ID.str.startswith('0600000US34')].copy()
        d['geoid'] = d.GEO_ID.str[-10:]; d['muni_code'] = d.geoid.map(g2m)
        unm = d[d.muni_code.isna()]
        if len(unm): print(y, t, 'unmatched geoids:', unm.geoid.tolist()[:5])
        d = d.dropna(subset=['muni_code'])
        for c in [c for c in d.columns if re.fullmatch(rf'{t.upper()}_E\d+', c)]:
            ln = int(c.split('_E')[1]); m = f'{t.upper()}_{ln:03d}'
            est = pd.to_numeric(d[c], errors='coerce'); moe = pd.to_numeric(d[c.replace('_E', '_M')], errors='coerce')
            label = f'{title.get(t, t.upper())}: {lab.get((t, ln), "")}'
            for i, (mc, e, mo, gid) in enumerate(zip(d.muni_code, est, moe, d.GEO_ID)):
                rows.append((mc, per, f'{m} {label}', e if e >= 0 else np.nan, mo if mo >= 0 else np.nan, f'census_acs/{y}/acsdt5y{y}-{t}.dat', f'GEO_ID={gid}; columns {c}/{c.replace("_E","_M")}'))
dem = pd.DataFrame(rows, columns=['muni_code', 'acs_period', 'measure', 'estimate', 'margin_of_error', 'source_file', 'source_locator'])
dem.sort_values(['muni_code', 'acs_period', 'measure']).to_csv(f'{OUT}/demographics.csv', index=False)
print(len(dem), dem.acs_period.value_counts().to_dict(), dem.muni_code.nunique())
