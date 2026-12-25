#!/usr/bin/env python3
"""DLGS 'State Aid Property Tax Offset Calculator' workbooks (2016-2023) are 'read-only recommended' (default write-protect key, not a secret): decrypt in memory with the
standard Excel default and read sheet 'Raw Data' -> data/tidy/muni_state_aid.csv (muni_code, year, aid_type, amount, rate_per_100, source_file, source_locator)."""
import sys, glob, site, io, re, warnings
sys.path.append(site.getusersitepackages())
import msoffcrypto, xlrd, pandas as pd, numpy as np
warnings.filterwarnings('ignore')
RAW = 'data/raw'; OUT = 'data/tidy'
muni = pd.read_csv(f'{OUT}/municipalities.csv', dtype=str); codes = set(muni.muni_code)
rows = []
for f in sorted(glob.glob(f'{RAW}/dlgs/property_tax/*aid*.xls')):
    year = int(re.match(r'(\d{4})', f.split('/')[-1]).group(1))
    of = msoffcrypto.OfficeFile(open(f, 'rb')); buf = io.BytesIO()
    try: of.load_key(password='VelvetSweatshop'); of.decrypt(buf)
    except Exception as e: print(f, 'not decryptable:', str(e)[:60]); continue
    b = xlrd.open_workbook(file_contents=buf.getvalue()); s = b.sheet_by_name('Raw Data')
    hdr = None
    for r in range(0, 6):
        v = [str(x).strip() for x in s.row_values(r)]
        if 'Municipal Aid' in v and 'School Aid' in v: hdr = r; break
    if hdr is None: print(f, 'header not found'); continue
    h = [str(x).strip() for x in s.row_values(hdr)]
    amt = [i for i, x in enumerate(h) if x.endswith('Aid')][:5]
    rate = [i for i, x in enumerate(h) if x.endswith('Aid')][5:10]
    ci = [i for i, x in enumerate(h) if x.lower().startswith('muni-')][0]
    for r in range(hdr + 1, s.nrows):
        row = s.row_values(r); code = str(row[ci]).strip()
        if code not in codes: continue
        for k, a in enumerate(amt):
            v = row[a]
            if v in ('', None) or isinstance(v, str): continue
            rt = row[rate[k]] if k < len(rate) and row[rate[k]] not in ('', None) else np.nan
            rows.append((code, year, h[a].lower().replace(' aid', '').strip() or 'total', float(v), rt, f'dlgs/property_tax/{f.split("/")[-1]}', f'Raw Data|row {r+1}|{h[a]}'))
d = pd.DataFrame(rows, columns=['muni_code', 'year', 'aid_type', 'amount', 'rate_per_100_of_taxable_valuation', 'source_file', 'source_locator'])
d.to_csv(f'{OUT}/muni_state_aid.csv', index=False)
print(len(d), d.groupby('year').muni_code.nunique().to_dict())
