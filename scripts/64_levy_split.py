#!/usr/bin/env python3
"""Levy split (munibudget item 1) for each covered town from the NJ Division of Taxation Abstract of Ratables (county file, one row per municipality)
-> data/interim/munibudget/levy_<dlgs code>.json for tax years 2024, 2025, 2026.

Columns used (0-based index in the sheet; header text read from the file and stored with every figure):
 8 net taxable value, 9 general tax rate per $100, 10 county equalization ratio, 15 net valuation for county (equalized value),
 21 net county taxes apportioned (general county), 24 county library, 25 county health service, 26 county open space,
 27 district school, 28 regional/consolidated/joint school, 29 local school (row-4 label '(C) Local School'),
 30 municipal budget, 31 municipal open space, 32 municipal library, 33 total levy on which the tax rate is computed.
Fire districts and other special districts come from data/tidy/tax_levies.csv (script 13/14), which reads the district block of the same file.
"""
import os, json, csv, itertools, math, re, sys
import openpyxl

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from covered_towns import towns_by_county

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
COUNTIES = towns_by_county(ROOT)
YEARS = [2024, 2025, 2026]
COLS = {'net_taxable_value': 8, 'general_tax_rate_per_100': 9, 'county_equalization_ratio': 10, 'equalized_value_net_valuation_for_county': 15,
        'county_general': 21, 'county_library': 24, 'county_health_service': 25, 'county_open_space': 26,
        'school_district': 27, 'school_regional_consolidated_joint': 28, 'school_local': 29,
        'municipal_purpose': 30, 'municipal_open_space': 31, 'municipal_library': 32, 'total_levy': 33}
tidy = {}
for r in csv.DictReader(open(os.path.join(ROOT, 'data', 'tidy', 'tax_levies.csv'), newline='')):
    tidy.setdefault((r['muni_code'], int(r['year'])), []).append(r)

wbs = {}
out = {}
for county, y in itertools.product(COUNTIES, YEARS):
    rel = f'nj_taxation/abstract_of_ratables/{county}{y}.xlsx'
    f = os.path.join(ROOT, 'data', 'raw', rel)
    if not os.path.exists(f):
        print(f'{rel} is not collected')        # Essex County's for 2026 was not published (docs/gaps.md, G-7)
        continue
    wb = openpyxl.load_workbook(f, read_only=True, data_only=True)
    rows = list(wb[wb.sheetnames[0]].iter_rows(values_only=True))
    hdr = {}
    for ci in set(COLS.values()):
        parts = []
        for ri in range(0, 5):
            c = rows[ri][ci] if ci < len(rows[ri]) else None
            if c not in (None, ''):
                parts.append(re.sub(r'\s+', ' ', str(c)).strip())
        hdr[ci] = ' / '.join(parts)
    for town in COUNTIES[county]:
        mc, tc, nm = town.code, town.tax_code, town.place
        row = None; rn = None
        for i, r in enumerate(rows):
            if r and str(r[0]).strip() == tc:
                row = r; rn = i + 1; break
        if row is None:
            continue
        figs = {}
        for k, ci in COLS.items():
            v = row[ci] if ci < len(row) else None
            figs[k] = {'value': float(v) if v not in (None, '') else None, 'source_file': rel, 'source_locator': f'row {rn}, column index {ci}', 'column_header': hdr[ci]}
        # special / fire districts from the tidy table (same file)
        dist = []
        for r in tidy.get((mc, y), []):
            if r['component'].startswith(('fire_district:', 'special_district:')):
                dist.append({'name': r['component'].split(':', 1)[1].strip(), 'kind': r['component'].split(':', 1)[0], 'levy': float(r['levy']) if r['levy'] else None,
                             'rate_per_100_of_district_ratables': float(r['rate']) if r['rate'] else None,
                             'district_ratables': float(r['special_district_ratables']) if r['special_district_ratables'] else None,
                             'source_file': r['source_file'], 'source_locator': r['source_locator']})
        total = figs['total_levy']['value']
        comp = sum((figs[k]['value'] or 0) for k in ('county_general', 'county_library', 'county_health_service', 'county_open_space', 'school_district', 'school_regional_consolidated_joint', 'school_local', 'municipal_purpose', 'municipal_open_space', 'municipal_library'))
        net = figs['net_taxable_value']['value']; rate = figs['general_tax_rate_per_100']['value']
        implied = net * rate / 100
        tol = net * 0.001 / 100 + 1        # the published rate has 3 decimals: allow one thousandth of a dollar per $100 (rounding in either direction)
        checks = [
            {'name': 'components sum to published total levy', 'result': 'passed' if abs(comp - total) < 0.05 else 'failed', 'detail': f'components {comp:.2f} vs total {total:.2f}'},
            {'name': 'total levy equals general rate x net taxable value within rounding (published rate has 3 decimals; tolerance one thousandth per $100)', 'result': 'passed' if abs(implied - total) <= tol else 'failed',
             'detail': f'{net:.0f} x {rate} / 100 = {implied:.2f} vs {total:.2f}; difference {implied - total:.2f}; allowed +/- {tol:.2f}'}]
        out.setdefault(mc, {})[y] = {'year': y, 'town': nm, 'figures': figs, 'special_and_fire_districts': dist, 'checks': checks}
for mc, d in out.items():
    json.dump(d, open(os.path.join(ROOT, 'data', 'interim', 'munibudget', f'levy_{mc}.json'), 'w'), indent=1)
    for y, v in d.items():
        f = v['figures']
        print(mc, y, 'school', f['school_district']['value'], 'county', f['county_general']['value'], 'co.OS', f['county_open_space']['value'], 'muni', f['municipal_purpose']['value'], 'lib', f['municipal_library']['value'],
              'total', f['total_levy']['value'], '| districts', [(x['name'], x['levy']) for x in v['special_and_fire_districts']][:3], '|', [c['result'] for c in v['checks']])
