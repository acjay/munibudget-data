#!/usr/bin/env python3
"""ACS 2020-2024 5-year (table-based summary file, release 2024) tables B25033, B25032, B26001 and B01003 for the Tier 1 towns -> data/interim/munibudget/acs_<dlgs>.json
Every estimate carries its margin of error. Row labels come from ACS2024_Table_Shells.xlsx. Special MOE codes (-555555555 etc.) are kept as null with the code.
Site grouping: 1-4 units = 'homes' (class 2 housing), 5 or more = 'apartments' (class 4C housing); mobile homes and boats/RVs are shown apart.
Derived sums use the standard ACS MOE formula for sums, sqrt(sum of squared MOEs); the check on the population total uses the same formula.
usage: 63_acs_towns.py   (run from repo root or anywhere)"""
import os, json, math, csv, sys
import openpyxl

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from covered_towns import read_covered_towns

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
D = os.path.join(ROOT, 'data', 'raw', 'census_acs', '2024')
TOWNS = {code: town.full_name for code, town in read_covered_towns(ROOT).items()}
geo = {}
for r in csv.DictReader(open(os.path.join(ROOT, 'data', 'tidy', 'municipalities.csv'), newline=''), delimiter=','):
    if r['muni_code'] in TOWNS:
        geo[r['muni_code']] = '0600000US' + r['census_geoid']
# row labels
wb = openpyxl.load_workbook(os.path.join(D, 'ACS2024_Table_Shells.xlsx'), read_only=True)
ws = wb[wb.sheetnames[0]]
labels = {}
titles = {}
for r in ws.iter_rows(values_only=True):
    if r and r[0] in ('B25033', 'B25032', 'B26001', 'B01003'):
        if r[1] is None:
            if r[3] and not str(r[3]).startswith('Universe'):
                titles[r[0]] = r[3]
            elif r[3]:
                titles[r[0] + '_universe'] = r[3]
        else:
            labels[(r[0], int(r[1]))] = r[3]


def rows_for(table, g):
    fn = os.path.join(D, f'acsdt5y2024-{table.lower()}.dat')
    with open(fn) as f:
        hdr = f.readline().rstrip('\n').split('|')
        for ln in f:
            if ln.startswith(g + '|'):
                v = ln.rstrip('\n').split('|')
                return hdr, v
    return None, None


def special(m):
    try:
        x = int(float(m))
    except Exception:
        return None, 'blank'
    if x <= -555555555 + 100 and x < 0:
        return None, str(x)
    return x, None


out_all = {}
for mc, g in geo.items():
    res = {'muni_code': mc, 'name': TOWNS[mc], 'geo_id': g, 'acs_period': '2020-2024', 'source_file_pattern': 'census_acs/2024/acsdt5y2024-<table>.dat (ACS 2024 5-year table-based summary file; row labels from ACS2024_Table_Shells.xlsx)',
           'tables': {}}
    for t in ('B25033', 'B25032', 'B26001', 'B01003'):
        hdr, v = rows_for(t, g)
        if not hdr:
            res['tables'][t] = None
            continue
        rows = []
        n = (len(hdr) - 1) // 2
        cur_par = None
        for i in range(1, n + 1):
            e = v[1 + (i - 1) * 2]; m = v[2 + (i - 1) * 2]
            lab = labels.get((t, i), '')
            est = int(float(e)) if e not in ('', None) else None
            moe, code = special(m)
            full = lab
            if t in ('B25033', 'B25032'):
                if i == 1:
                    full, cur_par = 'Total', None
                elif lab.endswith(':'):
                    cur_par = lab.rstrip(':'); full = cur_par
                else:
                    full = f'{cur_par}: {lab}'
            rec = {'table': t, 'column': f'{t}_E{i:03d}', 'row': full, 'estimate': est, 'margin_of_error': moe}
            if code:
                rec['margin_of_error_code'] = code
            rows.append(rec)
        res['tables'][t] = {'title': titles.get(t), 'universe': titles.get(t + '_universe'), 'rows': rows}

    def get(t, col):
        for r in res['tables'][t]['rows']:
            if r['column'] == col:
                return r
    # site grouping from B25033
    b = {r['column']: r for r in res['tables']['B25033']['rows']}

    def ssum(cols, tbl='B25033'):
        d = {r['column']: r for r in res['tables'][tbl]['rows']}
        est = sum(d[c]['estimate'] for c in cols)
        moe = math.sqrt(sum((d[c]['margin_of_error'] or 0) ** 2 for c in cols))
        return {'estimate': est, 'margin_of_error': round(moe, 1)}
    grp = {}
    for tenure, base in (('owner', 2), ('renter', 8)):
        grp[tenure] = {
            'homes_1_to_4_units': ssum([f'B25033_E{base + 1:03d}', f'B25033_E{base + 2:03d}']),
            'apartments_5_or_more_units': ssum([f'B25033_E{base + 3:03d}']),
            'mobile_home_boat_rv_other': ssum([f'B25033_E{base + 4:03d}', f'B25033_E{base + 5:03d}'])}
    grp['all_tenures'] = {
        'homes_1_to_4_units': ssum(['B25033_E003', 'B25033_E004', 'B25033_E009', 'B25033_E010']),
        'apartments_5_or_more_units': ssum(['B25033_E005', 'B25033_E011']),
        'mobile_home_boat_rv_other': ssum(['B25033_E006', 'B25033_E007', 'B25033_E012', 'B25033_E013'])}
    # B25032 housing units grouping
    g32 = {}
    for tenure, base in (('owner', 2), ('renter', 13)):
        g32[tenure] = {
            'homes_1_to_4_units': ssum([f'B25032_E{base + k:03d}' for k in (1, 2, 3, 4)], 'B25032'),
            'apartments_5_or_more_units': ssum([f'B25032_E{base + k:03d}' for k in (5, 6, 7, 8)], 'B25032'),
            'mobile_home_boat_rv_other': ssum([f'B25032_E{base + k:03d}' for k in (9, 10)], 'B25032')}
    g32['all_tenures'] = {k: {'estimate': g32['owner'][k]['estimate'] + g32['renter'][k]['estimate'],
                              'margin_of_error': round(math.sqrt(g32['owner'][k]['margin_of_error'] ** 2 + g32['renter'][k]['margin_of_error'] ** 2), 1)} for k in g32['owner']}
    res['site_grouping_B25033_population'] = grp
    res['site_grouping_B25032_housing_units'] = g32
    # check: B25033 total + group quarters = total population
    t33 = get('B25033', 'B25033_E001'); gq = get('B26001', 'B26001_E001'); pop = get('B01003', 'B01003_E001')
    comb = math.sqrt((t33['margin_of_error'] or 0) ** 2 + (gq['margin_of_error'] or 0) ** 2 + (pop['margin_of_error'] or 0) ** 2)
    diff = t33['estimate'] + gq['estimate'] - pop['estimate']
    res['check_population'] = {'name': 'B25033 total + B26001 group quarters = B01003 total population (within combined margin of error)',
                               'result': 'passed' if abs(diff) <= comb else 'failed',
                               'detail': f"{t33['estimate']} + {gq['estimate']} - {pop['estimate']} = {diff}; combined MOE {comb:.1f}"}
    tot_b32 = get('B25032', 'B25032_E001')
    res['check_tenure_totals'] = {'name': 'B25033 owner + renter population equals its total; B25032 owner + renter units equals its total',
                                  'result': 'passed' if (get('B25033', 'B25033_E002')['estimate'] + get('B25033', 'B25033_E008')['estimate'] == t33['estimate']
                                                         and get('B25032', 'B25032_E002')['estimate'] + get('B25032', 'B25032_E013')['estimate'] == tot_b32['estimate']) else 'failed'}
    out_all[mc] = res
    json.dump(res, open(os.path.join(ROOT, 'data', 'interim', 'munibudget', f'acs_{mc}.json'), 'w'), indent=1)
    print(mc, TOWNS[mc], 'pop', pop['estimate'], res['check_population']['result'], res['check_population']['detail'], '| homes pop', grp['all_tenures']['homes_1_to_4_units'], 'apts pop', grp['all_tenures']['apartments_5_or_more_units'])
