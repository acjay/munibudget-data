#!/usr/bin/env python3
"""Build tidy tables ratables(base rows), tax_levies, avg_residential_bill from statewide Abstract-of-Ratables data.
 2016-2022: DLGS NNabstract.xls (sheet 'Abstracts' + 'Taxing Districts') and DLGS NNtaxes.xls ('Municipal Tax Summary').
 2023-2026: Taxation county xlsx (Abstract of Ratables, SR-1A). Columns located by header text (DLGS) or by position validated against component sums (Taxation).
Writes data/tidy/{tax_levies,avg_residential_bill}.csv and data/interim/ratables_base.csv ; failures to data/interim/tax_tables_warnings.txt"""
import pandas as pd, numpy as np, xlrd, glob, os, re, difflib, warnings, sys
warnings.filterwarnings('ignore')
RAW = 'data/raw'; OUT = 'data/tidy'; INT = 'data/interim'
muni = pd.read_csv(f'{OUT}/municipalities.csv', dtype=str)
by_tax = muni.set_index('tax_cd_code'); by_dlgs = muni.set_index('muni_code')
WARN = []
def warn(m): WARN.append(m); print('WARN', m)
def num(v):
    try:
        if v in ('', None): return np.nan
        return float(v)
    except (ValueError, TypeError): return np.nan
# ---------- name -> muni_code for special taxing district lists (county + name) ----------
def _norm(s):
    s = str(s).lower().strip().replace('.', '').replace('-', ' '); s = re.sub(r'\s+', ' ', s)
    s = re.sub(r'\bst\b', 'saint', s); s = re.sub(r'\bmt\b', 'mount', s); s = re.sub(r'\bpt\b', 'point', s)
    s = re.sub(r'\btwp\b', 'township', s); s = re.sub(r'\bboro\b', 'borough', s)
    return s
def _stem(s): return re.sub(r'\s+(city|borough|township|town|village)$', '', _norm(s))
STEM = {(r.county, _stem(r['name'])): r.muni_code for _, r in muni.iterrows()}
# Several counties have two towns that differ only in their kind, such as Freehold Borough and Freehold Township, so the whole name comes first.
WHOLE = {(r.county, _norm(r['name'])): r.muni_code for _, r in muni.iterrows()}
def name_to_code(county, nm):
    nm = re.sub(r'^\d{2,4}\s+', '', str(nm).strip()); nm = re.sub(r'^city of\s+', '', nm, flags=re.I); nm = re.sub(r'\s+-\s+.*$', '', nm)
    if nm.lower() in ('nan', '**', ''): return None
    if (county, _norm(nm)) in WHOLE: return WHOLE[(county, _norm(nm))]
    k = (county, _stem(nm))
    if k in STEM: return STEM[k]
    cand = [s for (c, s) in STEM if c == county]
    pre = [x for x in cand if x.startswith(_stem(nm)) or _stem(nm).startswith(x)]
    if len(pre) == 1: return STEM[(county, pre[0])]
    h = difflib.get_close_matches(_stem(nm), cand, n=1, cutoff=0.8)
    return STEM[(county, h[0])] if h else None
# =============== DLGS 2016-2022 ===============
def hdr_col(hdrs, start, exclude=()):
    hits = [i for i, h in enumerate(hdrs) if h.lower().startswith(start.lower()) and not any(e.lower() in h.lower() for e in exclude)]
    if len(hits) != 1: raise ValueError(f'header {start!r} matched {len(hits)} columns')
    return hits[0]
def fixratio(v):
    # DLGS abstracts store the county equalization ratio as a fraction in some cells (e.g. 0.4460) and as a percent in others (44.60) -- mixed within one column.
    # Normalise to percent: no real ratio is below 2%, so values in (0, 2) are fractions and are multiplied by 100. (Locator notes this.)
    return v * 100 if (v == v and 0 < v < 2) else v
levy_rows, base_rows, avg_rows = [], [], []
COMP = [  # (component, DLGS abstract header start, exclude)
 ('county', 'Net County Taxes Apportioned Less State Aid', ()), ('county_library', 'Net County Library', ()), ('county_health', 'Net County Health', ()),
 ('county_open_space', 'Net County Open Space', ()), ('local_school', 'District School', ()), ('regional_school', 'Reg. Consol', ()),
 ('type1_school_municipal_budget', 'Local School', ()), ('municipal', 'Municipal Budget', ('State Aid', 'BPP Aid')),
 ('municipal_open_space', 'Municipal Open Space', ()), ('library', 'Municipal Library', ())]
for yy in range(16, 23):
    year = 2000 + yy; f_ab = f'dlgs/property_tax/{yy}abstract.xls'; f_tx = f'dlgs/property_tax/{yy}taxes.xls'
    sh = xlrd.open_workbook(f'{RAW}/{f_ab}').sheet_by_name('Abstracts')
    hd = [str(v).strip() for v in sh.row_values(2)]
    c = {k: hdr_col(hd, v, ex) for k, v, ex in COMP}
    c_land = hdr_col(hd, 'Land Value'); c_imp = hdr_col(hd, 'Improvement Value'); c_nt = hdr_col(hd, 'Net Taxable Value  ', ('Land',))
    c_rate = hdr_col(hd, 'General Tax Rate'); c_ratio = hdr_col(hd, 'County Equalization Ratio'); c_eqv = hdr_col(hd, 'Net Valuation For County'); c_tot = hdr_col(hd, 'Total Levy on Which')
    for r in range(3, sh.nrows):
        row = sh.row_values(r); code = str(row[0]).strip()
        if not re.fullmatch(r'\d{4}', code): continue
        if code not in by_dlgs.index: warn(f'{year} abstract code {code} not in municipalities'); continue
        loc = f'{f_ab}|Abstracts|row {r+1}'
        nt = num(row[c_nt]); tot = num(row[c_tot])
        for k, v in (('net_taxable', nt), ('equalized_value', num(row[c_eqv])), ('equalization_ratio', fixratio(num(row[c_ratio]))), ('land_value', num(row[c_land])), ('improvement_value', num(row[c_imp]))):
            base_rows.append((code, year, k, v, f_ab, f'{loc}|{ {"net_taxable":"col 6","equalized_value":"col 11","equalization_ratio":"col 8 (percent; x100 if source cell was a fraction <2)","land_value":"col 1a","improvement_value":"col 1b"}[k] }'))
        ssum = 0
        for k, ci in c.items():
            lv = num(row[ci]); ssum += 0 if np.isnan(lv) else lv
            if np.isnan(lv) or lv == 0: continue
            levy_rows.append((code, year, k, lv / nt * 100 if nt else np.nan, lv, np.nan, f_ab, f'{loc}|{hd[ci][:40]}'))
        if tot and abs(ssum - tot) / tot > 0.002: warn(f'{year} {code} levy components {ssum:.0f} != total {tot:.0f}')
        levy_rows.append((code, year, 'total_general', num(row[c_rate]), tot, np.nan, f_ab, f'{loc}|published general tax rate + total levy (for checks; not a component)'))
    # special taxing districts
    td = xlrd.open_workbook(f'{RAW}/{f_ab}').sheet_by_name('Taxing Districts')
    for r in range(2, td.nrows):
        cty, mn, d, rat, bud, rt = td.row_values(r)[:6]
        if not cty: continue
        code = name_to_code(str(cty).strip(), mn)
        if not code: warn(f'{year} taxing district muni not matched: {cty}/{mn}'); continue
        loc = f'Taxing Districts|row {r+1}|rate=col Tax Rate, levy=Budget, ratables in notes'
        if (year, str(cty).strip()) == (2022, 'Warren'):
            # Warren's rows have the number of properties under Ratables, and the ratables under Budget. The budget is missing.
            rat, bud, loc = bud, None, f'Taxing Districts|row {r+1}|rate=col Tax Rate, ratables=Budget (misplaced in this county), levy not given'
        levy_rows.append((code, year, f'fire_district:{str(d).strip()}' if str(d).strip().upper().startswith('F') else f'special_district:{str(d).strip()}', num(rt), num(bud), num(rat), f_ab, loc))
    # Municipal Tax Summary: avg residential, published rates
    ts = xlrd.open_workbook(f'{RAW}/{f_tx}').sheet_by_name('Municipal Tax Summary'); th = [str(v).strip() for v in ts.row_values(1)]
    c_av = hdr_col(th, 'Average Residential Property Value'); c_at = hdr_col(th, 'Average Total Property Taxes')
    for r in range(2, ts.nrows):
        row = ts.row_values(r); code = str(row[0]).strip()
        if not re.fullmatch(r'\d{4}', code) or code not in by_dlgs.index: continue
        avg_rows.append((code, year, num(row[c_av]), num(row[c_at]), f_tx, f'Municipal Tax Summary|row {r+1}|{th[c_av][:30]} / {th[c_at][:30]}'))
# =============== Taxation 2023-2026 ===============
POS = dict(code=0, land=2, imp=3, net=8, rate=9, ratio=10, eqv=15, county=23, county_library=24, county_health=25, county_open_space=26, local_school=27,
           regional_school=28, type1_school_municipal_budget=29, municipal=30, municipal_open_space=31, library=32, total=33)
for year in range(2023, 2027):
    for f in sorted(glob.glob(f'{RAW}/nj_taxation/abstract_of_ratables/*{year}.xlsx')):
        rel = os.path.relpath(f, RAW); d = pd.read_excel(f, header=None, dtype=object)
        # sanity: the header text in row 1 must still say Net Taxable Value at col 8 and General Tax Rate at col 9
        h1 = ' '.join(str(d.iat[j, i]) for j in range(1, 5) for i in (8, 9)).replace('\n', ' ')
        if 'Net Taxable' not in h1 or 'General Tax Rate' not in h1: warn(f'{rel}: header check failed: {h1[:80]}')
        district_town = None
        for r in range(5, len(d)):
            try: code = '%04d' % int(float(d.iat[r, 0]))
            except (ValueError, TypeError): code = None
            nm = d.iat[r, 1]
            if code and code in by_tax.index:
                mc = by_tax.at[code, 'muni_code']; nt = num(d.iat[r, POS['net']]); tot = num(d.iat[r, POS['total']]); loc = f'{rel}|row {r+1}'
                for k, v, col in (('net_taxable', nt, 8), ('equalized_value', num(d.iat[r, POS['eqv']]), 15), ('equalization_ratio', num(d.iat[r, POS['ratio']]), 10), ('land_value', num(d.iat[r, 2]), 2), ('improvement_value', num(d.iat[r, 3]), 3)):
                    base_rows.append((mc, year, k, v, rel, f'{loc}|col index {col}'))
                ssum = 0
                for k in [x[0] for x in COMP]:
                    lv = num(d.iat[r, POS[k]]); ssum += 0 if np.isnan(lv) else lv
                    if np.isnan(lv) or lv == 0: continue
                    levy_rows.append((mc, year, k, lv / nt * 100 if nt else np.nan, lv, np.nan, rel, f'{loc}|col index {POS[k]}'))
                if tot and abs(ssum - tot) / tot > 0.002: warn(f'{year} {mc} levy components {ssum:.0f} != total {tot:.0f} ({rel})')
                levy_rows.append((mc, year, 'total_general', num(d.iat[r, POS['rate']]), tot, np.nan, rel, f'{loc}|col index 9 (published general rate), 33 (total levy); not a component'))
            # special districts columns 88-92 (independent list)
            sd = d.iat[r, 89] if d.shape[1] > 92 else None
            if isinstance(sd, str) and sd.strip():
                # Essex's list for 2023 names a town only on the first of its rows.
                if isinstance(d.iat[r, 88], str) and d.iat[r, 88].strip('* '): district_town = d.iat[r, 88].strip()
                m88 = str(d.iat[r, 88]).strip()
                if m88 == 'nan' and district_town: m88 = district_town
                mm = re.match(r'(\d{2})\s+(.*)', m88)
                cty_file = os.path.basename(f)[:-9]
                ctyname = {'CapeMay': 'Cape May'}.get(cty_file, cty_file)
                mc = None
                nm2 = mm.group(2) if mm else m88
                mc = name_to_code(ctyname, nm2)
                if not mc: warn(f'{year} special district muni not matched: {ctyname}/{m88}'); continue
                is_f = sd.strip().upper().startswith('F')
                levy_rows.append((mc, year, f'fire_district:{sd.strip()}' if is_f else f'special_district:{sd.strip()}', num(d.iat[r, 92]), num(d.iat[r, 91]), num(d.iat[r, 90]), rel, f'{rel}|row {r+1}|cols 88-92 (rate=col 92, levy=Budget col 91)'))
levies = pd.DataFrame(levy_rows, columns=['muni_code', 'year', 'component', 'rate', 'levy', 'special_district_ratables', 'source_file', 'source_locator'])
levies['rate_note'] = np.where(levies.component.str.contains(':'), 'published rate per $100 (special district)', np.where(levies.component == 'total_general', 'published general tax rate per $100; levy = published total levy (sum of components)', 'computed: levy / net_taxable * 100'))
levies.sort_values(['muni_code', 'year', 'component']).to_csv(f'{OUT}/tax_levies.csv', index=False)
base = pd.DataFrame(base_rows, columns=['muni_code', 'year', 'property_class', 'assessed_value', 'source_file', 'source_locator'])
base.insert(3, 'parcel_count', np.nan); base.to_csv(f'{INT}/ratables_base.csv', index=False)
avg = pd.DataFrame(avg_rows, columns=['muni_code', 'year', 'avg_assessed_value', 'avg_tax_bill', 'source_file', 'source_locator'])
avg.to_csv(f'{INT}/avg_residential_dlgs.csv', index=False)
open(f'{INT}/tax_tables_warnings.txt', 'w').write('\n'.join(WARN))
print(len(levies), 'levy rows;', len(base), 'base rows;', len(avg), 'avg rows;', len(WARN), 'warnings')
