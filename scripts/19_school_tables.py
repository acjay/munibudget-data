#!/usr/bin/env python3
"""Build school_districts, school_finance, school_outcomes tidy tables.
 districts: NJDOE SPR HeaderContact (2024-25) + DLGS 2027 Regional School Reports (regional membership/apportionment) + name match for single-municipality districts.
 finance:   NJDOE TGES (Total Spending 2024-26 editions, CSG1 budgetary cost per pupil 2016-2026 editions, Vital Statistics 2024-26), NJDOE State Aid district details FY17-FY27.
 outcomes:  data/interim/spr_<year>.csv from 18_spr_extract.py.
district_code = NJDOE county code (2) + NJDOE district code (4); year = fiscal/school year END year (2021-22 -> 2022)."""
import pandas as pd, numpy as np, openpyxl, xlrd, zipfile, io, re, glob, os, difflib, csv, sys, warnings
warnings.filterwarnings('ignore')
RAW = 'data/raw'; OUT = 'data/tidy'; INT = 'data/interim'
muni = pd.read_csv(f'{OUT}/municipalities.csv', dtype=str)
def _n(s):
    s = str(s).lower().replace('.', '').replace('-', ' '); s = re.sub(r'\s+', ' ', s).strip()
    s = re.sub(r'\bst\b', 'saint', s); s = re.sub(r'\bmt\b', 'mount', s)
    return s
def stem(s):
    s = _n(s); s = re.sub(r'^(township|borough|city|town|village) of (.*)$', r'\2 \1', s)
    s = re.sub(r'\b(public schools?|school district|district|schools?|board of education|boe|city|borough|boro|township|twp|town|village|elementary|consolidated|k 8|the)\b', ' ', s)
    return re.sub(r'\s+', ' ', s).strip()
muni['stem'] = muni.name.map(lambda x: re.sub(r'\b(city|borough|township|town|village)\b', ' ', _n(x))).str.replace(r'\s+', ' ', regex=True).str.strip()
# ---------------- districts ----------------
wb = openpyxl.load_workbook(f'{RAW}/njdoe_spr/2024-2025/Database_DistrictStateDetail.xlsx', read_only=True, data_only=True)
hc = [r for r in wb['HeaderContact'].iter_rows(values_only=True)]
hi = next(i for i, r in enumerate(hc) if r and r[0] == 'CountyCode')
dist = pd.DataFrame(hc[hi + 1:], columns=[str(c) for c in hc[hi]]).dropna(subset=['CountyCode'])
dist = dist[dist.CountyCode.astype(str).str.fullmatch(r'\d+')]
dist['district_code'] = dist.CountyCode.astype(str).str.zfill(2) + dist.DistrictCode.astype(str).str.zfill(4)
cty_code = dist.drop_duplicates('CountyName').set_index('CountyName').CountyCode.astype(str).str.zfill(2).to_dict()
enr = pd.read_csv(f'{INT}/spr_2024-2025.csv', dtype=str)
enr = enr[(enr.sheet == 'EnrollmentTrendsbyGrade') & enr.measure.str.startswith('Grade')].copy(); enr['v'] = pd.to_numeric(enr.value, errors='coerce')
enr['district_code'] = enr.county_code.str.zfill(2) + enr.district_code4.str.zfill(4)
GL = {'GradePK': 'PK', 'GradeKG': 'K'}
def grades(g):
    gg = g[g.v > 0].measure.tolist()
    if not gg: return ''
    lab = [GL.get(x, x.replace('Grade', '').lstrip('0')) for x in gg]
    return f'{lab[0]}-{lab[-1]}'
gr = enr.groupby('district_code').apply(grades).to_dict()
# regional report
rb = xlrd.open_workbook(f'{RAW}/dlgs/budgets/2027%20Regional%20School%20Reports.xls'); rs = rb.sheet_by_index(0)
members = {}; county = None; cur = None
for r in range(7, rs.nrows):
    row = rs.row_values(r); a = str(row[0]).strip()
    if not a or a == '-': continue
    if a.endswith('COUNTY'): county = a.title().replace(' County', ''); continue
    code = str(row[1]).strip()
    if re.fullmatch(r'\d{4}', code) and cur:
        members.setdefault((county, cur), []).append((code, row[3]))
    elif not code and a != '-' and not a.upper().startswith(('TOTAL', 'DATA')):
        cur = a
reg_rows = [(c, d) for (c, d) in members]
dist['county'] = dist.CountyName
dist['name'] = dist.DistrictName
dist['member_munis'] = ''; dist['membership_basis'] = ''
# regional: fuzzy name within county (normalized stems)
rg_unmatched = []
for (c, dn), mem in members.items():
    cand = dist[dist.county.str.lower() == str(c).lower()]
    names = {stem(n): i for i, n in zip(cand.index, cand.name)}
    hit = difflib.get_close_matches(stem(dn), list(names), n=1, cutoff=0.6)
    if hit:
        i = names[hit[0]]; dist.at[i, 'member_munis'] = ';'.join(f'{m}({p:.3f})' for m, p in mem); dist.at[i, 'membership_basis'] = '2027 Regional School Reports (code(apportionment share by average valuation))'
    else: rg_unmatched.append((c, dn))
print('regional report districts', len(members), 'unmatched', rg_unmatched)
# single-municipality districts: stem equality within county
mm = muni.assign(county_l=muni.county.str.lower())
for i, r in dist[dist.member_munis == ''].iterrows():
    s = stem(r['name']); c = mm[(mm.county_l == str(r.county).lower()) & (mm.stem == s)]
    if len(c) > 1:   # same stem twice in a county (e.g. Berlin Borough / Berlin Township): use the type word in the district name
        nn = _n(r['name']); t = next((w for w, rx in (('borough', r'\b(borough|boro)\b'), ('township', r'\b(township|twp)\b'), ('city', r'\bcity\b'), ('town', r'\btown\b'), ('village', r'\bvillage\b')) if re.search(rx, nn)), None)
        if t: c = c[c.name.str.lower().str.contains(r'\b' + t + r'\b', regex=True)]
    if len(c) == 1 and 'charter' not in _n(r['name']): dist.at[i, 'member_munis'] = c.muni_code.iloc[0]; dist.at[i, 'membership_basis'] = 'district name matches municipality name (single-municipality district)'
sd = pd.DataFrame({'district_code': dist.district_code, 'name': dist['name'], 'grades': dist.district_code.map(gr).fillna(''), 'member_munis': dist.member_munis, 'county': dist.county,
                   'membership_basis': dist.membership_basis, 'source_file': 'njdoe_spr/2024-2025/Database_DistrictStateDetail.xlsx; dlgs/budgets/2027 Regional School Reports.xls',
                   'source_locator': 'HeaderContact (codes, names); EnrollmentTrendsbyGrade 2024-25 (grades with enrollment>0); Regional School Reports (membership)'})
sd.to_csv(f'{OUT}/school_districts.csv', index=False)
print('school_districts', len(sd), 'with members', (sd.member_munis != '').sum())
dkey = {}   # (county name lower, int dist) -> district_code
for r in dist.itertuples(): dkey[(str(r.county).lower(), int(r.DistrictCode))] = r.district_code
# ---------------- finance ----------------
fin = []
def fy_end(s): m = re.search(r'(\d{4})\D+(\d{2})', s); return (int(m.group(1)) // 100) * 100 + int(m.group(2)) if m else None
def num(v):
    try: return float(str(v).replace(',', '')) if v not in (None, '', 'N.A.') else np.nan
    except ValueError: return np.nan
def tges_rows(path, hdr_key, label_fn=None):
    wb = openpyxl.load_workbook(path, read_only=True, data_only=True); ws = wb.worksheets[0]; hdr = None
    for i, r in enumerate(ws.iter_rows(values_only=True), start=1):
        if hdr is None:
            if r and any(str(c).strip().replace('\n', ' ').startswith(hdr_key) for c in r if c): hdr = [re.sub(r'\s+', ' ', str(c)).strip() if c is not None else '' for c in r]
            continue
        yield i, hdr, r
for ed in (2024, 2025, 2026):
    f = f'{RAW}/njdoe_tges/{ed}/Total_Spending.xlsx'
    for i, hdr, r in tges_rows(f, 'County', None):
        d = dict(zip(hdr, r)); c = str(d.get('County', '')).lower(); code = str(d.get('District Code', ''))
        if not code.isdigit() or (c, int(code)) not in dkey: continue
        dc = dkey[(c, int(code))]
        for h in hdr:
            m = re.match(r'(\d{4}.\d{2}) (Costs Total Spending|Enrollment \(ADE \+ Sent\)|Cost Per Pupil Amount)', h)
            if m and num(d[h]) == num(d[h]):
                fin.append((dc, fy_end(m.group(1)), 'tges_' + {'Costs Total Spending': 'total_spending_usd', 'Enrollment (ADE + Sent)': 'enrollment_ade_plus_sent', 'Cost Per Pupil Amount': 'cost_per_pupil_usd'}[m.group(2)], num(d[h]), f'njdoe_tges/{ed}/Total_Spending.xlsx', f'row {i}|{h}'))
    f = glob.glob(f'{RAW}/njdoe_tges/{ed}/Vital_Statistics*.xlsx')[0]
    for i, hdr, r in tges_rows(f, 'Operating Type'):
        d = dict(zip(hdr, r)); c = str(d.get('County', '')).lower(); code = str(d.get('District Code', ''))
        if not code.isdigit() or (c, int(code)) not in dkey: continue
        dc = dkey[(c, int(code))]; fy = None
        for h in hdr[4:]:
            m = re.match(r'(\d{4}.\d{2}) ', h)
            if m: fy = fy_end(m.group(1))
            v = num(d.get(h))
            if h and v == v and fy: fin.append((dc, fy, 'tges_vital:' + re.sub(r'^\d{4}.\d{2} ', '', h), v, os.path.relpath(f, RAW), f'row {i}|{h}'))
# CSG1 budgetary cost per pupil (all editions)
for ed in range(2016, 2027):
    rows = []
    if ed <= 2023:
        z = zipfile.ZipFile(f'{RAW}/njdoe_tges/{ed}_TGES.zip'); nm = [n for n in z.namelist() if n.upper().endswith('/CSG1.CSV')][0]
        d = pd.read_csv(io.BytesIO(z.read(nm)), dtype=str, encoding='cp1252')
        if 'PP11' not in d.columns: print('CSG1', ed, 'unexpected columns', list(d.columns)[:8]); continue
        for i, r in d.iterrows():
            c = str(r.CONAME).lower()
            if not str(r.DIST).isdigit() or (c, int(r.DIST)) not in dkey: continue
            dc = dkey[(c, int(r.DIST))]
            for col, fy, kind in (('PP11', ed - 2, 'actual'), ('PP21', ed - 1, 'actual'), ('PP31', ed, 'budgeted')):
                v = num(r[col])
                if v == v: fin.append((dc, fy, f'tges_csg1_budgetary_cost_per_pupil_{kind}', v, f'njdoe_tges/{ed}_TGES.zip', f'CSG1.CSV|row {i+2}|{col}'))
    else:
        f = f'{RAW}/njdoe_tges/{ed}/CSG1.xlsx'
        for i, hdr, r in tges_rows(f, 'Operating Type'):
            d = dict(zip(hdr, r)); c = str(d.get('County', '')).lower(); code = str(d.get('District Code', ''))
            if not code.isdigit() or (c, int(code)) not in dkey: continue
            dc = dkey[(c, int(code))]
            for h in hdr:
                m = re.match(r'(\d{4}.\d{2}) (Actual|Budgeted) Per Pupil', h)
                if m and num(d[h]) == num(d[h]): fin.append((dc, fy_end(m.group(1)), f'tges_csg1_budgetary_cost_per_pupil_{m.group(2).lower()}', num(d[h]), f'njdoe_tges/{ed}/CSG1.xlsx', f'row {i}|{h}'))
# state aid district details
for z in sorted(glob.glob(f'{RAW}/njdoe_stateaid/*.zip')):
    zf = zipfile.ZipFile(z); names = [n for n in zf.namelist() if re.search(r'detail', n, re.I) and n.lower().endswith('.xlsx')]
    for n in names:
        wb = openpyxl.load_workbook(io.BytesIO(zf.read(n)), read_only=True, data_only=True); ws = wb.worksheets[0]; hdr = None
        for i, r in enumerate(ws.iter_rows(max_row=700, values_only=True), start=1):
            if hdr is None:
                if r and r[0] == 'County' and r[1] == 'Dist': hdr = [re.sub(r'\s+', ' ', str(c)).strip() if c is not None else '' for c in r]
                continue
            if not r or r[0] is None or not str(r[1]).isdigit(): continue
            c = str(r[0]).lower(); k = (c, int(r[1]))
            if k not in dkey: continue
            fyh = [h for h in hdr if re.match(r'FY\d\d K.12 Aid$', h)]
            if len(fyh) < 2: print('state aid file not in standard layout, skipped:', os.path.basename(z), n); break
            cur = fyh[-1]; fy = 2000 + int(cur[2:4])
            for h, v in zip(hdr[4:], r[4:]):
                if h and 'Difference' not in h and h != fyh[0] and num(v) == num(v): fin.append((dkey[k], fy, 'state_aid_k12:' + (h if h != cur else 'Total K-12 Aid'), num(v), f'njdoe_stateaid/{os.path.basename(z)}:{n}', f'row {i}|{h}'))
for fpath in glob.glob(f'{RAW}/njdoe_stateaid/FY27_GBM_District_Details.xlsx'):
    wb = openpyxl.load_workbook(fpath, read_only=True, data_only=True); ws = wb.worksheets[0]; hdr = None
    for i, r in enumerate(ws.iter_rows(max_row=700, values_only=True), start=1):
        if hdr is None:
            if r and r[0] == 'County' and r[1] == 'Dist': hdr = [re.sub(r'\s+', ' ', str(c)).strip() if c is not None else '' for c in r]
            continue
        if not r or r[0] is None or not str(r[1]).isdigit(): continue
        k = (str(r[0]).lower(), int(r[1]))
        if k not in dkey: continue
        fyh = [h for h in hdr if re.match(r'FY\d\d K.12 Aid$', h)]; cur = fyh[-1]; fy = 2000 + int(cur[2:4])
        for h, v in zip(hdr[4:], r[4:]):
            if h and 'Difference' not in h and h != fyh[0] and num(v) == num(v): fin.append((dkey[k], fy, 'state_aid_k12:' + (h if h != cur else 'Total K-12 Aid'), num(v), 'njdoe_stateaid/FY27_GBM_District_Details.xlsx', f'row {i}|{h}'))
sf = pd.DataFrame(fin, columns=['district_code', 'year', 'measure', 'value', 'source_file', 'source_locator']).drop_duplicates(['district_code', 'year', 'measure', 'source_file'])
sf.sort_values(['district_code', 'year', 'measure']).to_csv(f'{OUT}/school_finance.csv', index=False)
print('school_finance', len(sf), sf.groupby('year').size().to_dict())
print('state aid years', sorted(sf[sf.measure.str.startswith('state_aid')].year.unique()))
# ---------------- outcomes ----------------
parts = []
for f in sorted(glob.glob(f'{INT}/spr_*.csv')):
    d = pd.read_csv(f, dtype=str); parts.append(d)
so = pd.concat(parts, ignore_index=True)
so['district_code'] = so.county_code.astype(str).str.zfill(2) + so.district_code4.astype(str).str.zfill(4)
so['year'] = so.school_year.str[:4].astype(int) + 1
so['measure'] = so.sheet + '|' + so.measure
res = pd.DataFrame({'district_code': so.district_code, 'year': so.year, 'measure': so.measure, 'student_group': so.student_group.fillna(''), 'breakdown': so.breakdown.fillna(''), 'value': so.value, 'value_text': so.value_text,
                    'source_file': 'njdoe_spr/' + so.school_year.str[:4] + '-' + (so.school_year.str[:2] + so.school_year.str[-2:]) + '/Database_DistrictStateDetail.xlsx', 'source_locator': so.source_locator})
res = res[res.district_code.isin(set(sd.district_code))]
res['value_text'] = np.where(res.value.notna(), '', res.value_text)   # keep original text only for suppressed / non-numeric cells
labels = ['district_code', 'year', 'measure', 'student_group', 'breakdown']
unclear = res[res.duplicated(labels, keep=False)]
if len(unclear): sys.exit(f'{len(unclear)} school outcomes share all their labels with another, so do not say what they describe:\n{unclear.head(10).to_string()}')
for y, g in res.groupby('year'): g.to_csv(f'{OUT}/school_outcomes_{y}.csv', index=False)   # split by year: GitHub 100 MB file limit
print('school_outcomes', len(res), res.year.value_counts().sort_index().to_dict())
