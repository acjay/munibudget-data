#!/usr/bin/env python3
"""Assemble data/tidy/ratables.csv (base rows + property-class rows) and data/tidy/avg_residential_bill.csv.
 class rows: DLGS NNlirateables.xls (2016-2022, 'Property Value Classification') and MOD-IV tax lists (2021-2026, data/interim/modiv_class_YYYY.csv from 12_modiv_aggregate.py).
 avg residential: DLGS NNtaxes.xls (2016-2022) + Taxation 'Average Residential Statistics' PDFs (2022-2026)."""
import pandas as pd, numpy as np, xlrd, re, os, pdfplumber, warnings
warnings.filterwarnings('ignore')
RAW = 'data/raw'; OUT = 'data/tidy'; INT = 'data/interim'
muni = pd.read_csv(f'{OUT}/municipalities.csv', dtype=str)
by_dlgs = set(muni.muni_code); tax2dlgs = muni.set_index('tax_cd_code').muni_code.to_dict()
rows = []
# ---- DLGS lirateables ----
CLS = [('1', 'Vacant Land Parcels', 'Vacant Land Value'), ('2', 'Residential Parcels', 'Residential Value'), ('3A', 'Farm Homestead Parcels', 'Farm Homestead Value'),
       ('3B', 'Farm Land Parcels', 'Farm Land Value'), ('4A', 'Commercial Parcels', 'Commercial Value'), ('4B', 'Industrial Parcels', 'Industrial Value'),
       ('4C', 'Apartment Parcels', 'Apartment Value')]
for yy in range(16, 23):
    f = f'dlgs/property_tax/{yy}lirateables.xls'; sh = xlrd.open_workbook(f'{RAW}/{f}').sheet_by_index(0)
    hd = [str(v).strip() for v in sh.row_values(1)]
    ix = {h: i for i, h in enumerate(hd)}
    for r in range(2, sh.nrows):
        row = sh.row_values(r); code = str(row[0]).strip()
        if code not in by_dlgs: continue
        for cl, pc, vc in CLS:
            p, v = row[ix[pc]], row[ix[vc]]
            rows.append((code, 2000 + yy, cl, p if p != '' else np.nan, v if v != '' else np.nan, f, f'{sh.name}|row {r+1}|{pc} / {vc}'))
# ---- MOD-IV ----
for y in range(2021, 2027):
    d = pd.read_csv(f'{INT}/modiv_class_{y}.csv', dtype={'muni_tax_code': str, 'property_class': str})
    d['muni_code'] = d.muni_tax_code.map(tax2dlgs)
    miss = d[d.muni_code.isna()].muni_tax_code.unique()
    if len(miss): print(y, 'MOD-IV codes without municipality:', list(miss)[:10])
    d = d.dropna(subset=['muni_code'])
    for _, r in d.iterrows():
        rows.append((r.muni_code, y, r.property_class, r.parcels, r.net_value, f'nj_taxation/modiv/modiv-{y}.zip', f'sum of NET-VALUE (cols 439-447) over records with PROPERTY-CLASS={r.property_class}; COUNTY-DISTRICT={r.muni_tax_code}; via data/interim/modiv_class_{y}.csv'))
cls = pd.DataFrame(rows, columns=['muni_code', 'year', 'property_class', 'parcel_count', 'assessed_value', 'source_file', 'source_locator'])
base = pd.read_csv(f'{INT}/ratables_base.csv', dtype={'muni_code': str})
rat = pd.concat([base, cls], ignore_index=True)[['muni_code', 'year', 'property_class', 'parcel_count', 'assessed_value', 'source_file', 'source_locator']]
rat.sort_values(['muni_code', 'year', 'property_class', 'source_file']).to_csv(f'{OUT}/ratables.csv', index=False)
print('ratables', len(rat), rat.property_class.value_counts().to_dict())
# ---- average residential ----
av = pd.read_csv(f'{INT}/avg_residential_dlgs.csv', dtype={'muni_code': str})
av['avg_res_line_items'] = np.nan; av['n_sales'] = np.nan; av['avg_sales_price'] = np.nan
pdf_rows = []
pat6 = re.compile(r'^(\d{4})\s+(.+?)\s+([\d,]+)\s+\$([\d,]+)\s+\$([\d,]+)\s+([\d,]+)\s+\$([\d,\.]+)$')
pat5 = re.compile(r'^(\d{4})\s+(.+?)\s+([\d,]+)\s+\$([\d,]+)\s+([\d,]+)\s+\$([\d,\.]+)$')
fx = lambda s: float(s.replace(',', ''))
for y in range(2022, 2027):
    f = f'nj_taxation/avg_residential/{y}AvgResStat.pdf'
    with pdfplumber.open(f'{RAW}/{f}') as pdf:
        for pn, pg in enumerate(pdf.pages, 1):
            for ln in (pg.extract_text() or '').split('\n'):
                m = pat6.match(ln.strip())
                if m: pdf_rows.append((tax2dlgs.get(m[1]), y, fx(m[4]), fx(m[5]), fx(m[3]), fx(m[6]), fx(m[7]), f, f'p.{pn}|{ln.strip()[:60]}')); continue
                m = pat5.match(ln.strip())
                if m: pdf_rows.append((tax2dlgs.get(m[1]), y, fx(m[4]), np.nan, fx(m[3]), fx(m[5]), fx(m[6]), f, f'p.{pn}|{ln.strip()[:60]}'))
pr = pd.DataFrame(pdf_rows, columns=['muni_code', 'year', 'avg_assessed_value', 'avg_tax_bill', 'avg_res_line_items', 'n_sales', 'avg_sales_price', 'source_file', 'source_locator'])
print('avg PDF rows by year', pr.groupby('year').size().to_dict(), 'unmapped', pr.muni_code.isna().sum())
pr = pr.dropna(subset=['muni_code'])
allav = pd.concat([av, pr], ignore_index=True)[['muni_code', 'year', 'avg_assessed_value', 'avg_tax_bill', 'avg_res_line_items', 'n_sales', 'avg_sales_price', 'source_file', 'source_locator']]
allav.sort_values(['muni_code', 'year', 'source_file']).to_csv(f'{OUT}/avg_residential_bill.csv', index=False)
print('avg_residential_bill', len(allav))
