#!/usr/bin/env python3
"""Item 5 (county share): the town's county levies and its county's totals from the printed total row of the Abstract of Ratables,
plus the town's share of the county apportionment base. Output: data/interim/munibudget/county_<dlgs code>.json (years 2024-2026).
County budget totals (the county's own adopted budget) are NOT in the Abstract and were not collected: listed as missing by the assembler."""
import itertools, os, sys, json, openpyxl

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from covered_towns import towns_by_county

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
COUNTIES = towns_by_county(ROOT)
C = {'equalized_value': 15, 'total_county_taxes_apportioned': 16, 'net_county_taxes_apportioned_general': 21, 'county_library': 24, 'county_health_service': 25, 'county_open_space': 26}
res = {town.code: {} for towns in COUNTIES.values() for town in towns}
for county_name, y in itertools.product(COUNTIES, (2024, 2025, 2026)):
    rel = f'nj_taxation/abstract_of_ratables/{county_name}{y}.xlsx'
    if not os.path.exists(os.path.join(ROOT, 'data', 'raw', rel)):
        print(f'{rel} is not collected')        # Essex County's for 2026 was not published (docs/gaps.md, G-7)
        continue
    wb = openpyxl.load_workbook(os.path.join(ROOT, 'data', 'raw', rel), read_only=True, data_only=True)
    rows = list(wb[wb.sheetnames[0]].iter_rows(values_only=True))
    town_rows = {str(r[0]): (i + 1, r) for i, r in enumerate(rows) if r[0] and str(r[0]).isdigit()}
    tot = next((i + 1, r) for i, r in enumerate(rows) if not r[0] and not r[1] and isinstance(r[8], (int, float)) and r[8] > 1e6 and isinstance(r[15], (int, float)))
    tr, trow = tot
    county = {k: {'value': float(trow[c] or 0), 'source_file': rel, 'source_locator': f'row {tr} (printed county total row), column index {c}'} for k, c in C.items()}
    sums = {k: round(sum(float(r[c] or 0) for _, r in town_rows.values()), 2) for k, c in C.items()}
    chk = {k: {'sum_of_municipality_rows': sums[k], 'printed_total': county[k]['value'], 'passed': abs(sums[k] - county[k]['value']) < 1.0} for k in C}
    for covered in COUNTIES[county_name]:
        mc, tc = covered.code, covered.tax_code
        ri, r = town_rows[tc]
        town = {k: {'value': float(r[c] or 0), 'source_file': rel, 'source_locator': f'row {ri}, column index {c}'} for k, c in C.items()}
        sh = lambda k: round(town[k]['value'] / county[k]['value'], 6) if county[k]['value'] else None
        res[mc][str(y)] = {'year': y, 'town_county_levies': town, 'county_totals_all_municipalities': county,
                           'town_share_of_county': {'of_equalized_value': sh('equalized_value'), 'of_total_county_taxes_apportioned': sh('total_county_taxes_apportioned'),
                                                    'of_county_open_space_levy': sh('county_open_space')},
                           'share_note': 'Computed as town value / printed county total from the Abstract. The apportionment ratio itself (the county equalized-valuation share the county uses) is not printed as a separate figure.',
                           'checks': {'sum_of_municipality_rows_equals_printed_county_total': chk}}
for mc in res:
    json.dump(res[mc], open(os.path.join(ROOT, 'data', 'interim', 'munibudget', f'county_{mc}.json'), 'w'), indent=1)
    print(mc, {y: (v['town_share_of_county']['of_equalized_value'], v['town_share_of_county']['of_total_county_taxes_apportioned'], all(c['passed'] for c in v['checks']['sum_of_municipality_rows_equals_printed_county_total'].values())) for y, v in res[mc].items()})
