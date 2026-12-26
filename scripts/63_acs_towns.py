#!/usr/bin/env python3
"""ACS 2020-2024 5-year (table-based summary file, release 2024) for each covered town -> data/interim/munibudget/acs_<dlgs>.json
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
# The tables, in the order that the town files list them.
TABLES = (
    'B25033',  # people by the kind of building they live in
    'B25032',  # homes by the kind of building
    'B26001',  # people in group quarters
    'B01003',  # population
    'B01001',  # sex by age
    'B01002',  # median age
    'B03002',  # Hispanic or Latino origin by race
    'B11001',  # kinds of household
    'B11005',  # households with children
    'B11007',  # households with people 65 and over
    'B25010',  # average household size
    'B25003',  # homes owned and rented
    'B25002',  # occupied and vacant homes
    'B19013',  # median household income
    'B19113',  # median family income
    'B19301',  # per capita income
    'B17001',  # people in poverty, by age
    'B17010',  # families in poverty
)

# The others hold whole numbers.
TABLES_WITH_DECIMALS = ('B01002', 'B25010')

# The Census does not publish a median income above $250,000, and prints this number instead, "250,000+".
MEDIAN_INCOME_TABLES = ('B19013', 'B19113')
CAPPED_MEDIAN_INCOME = 250_001
geo = {}
for r in csv.DictReader(open(os.path.join(ROOT, 'data', 'tidy', 'municipalities.csv'), newline=''), delimiter=','):
    if r['muni_code'] in TOWNS:
        geo[r['muni_code']] = '0600000US' + r['census_geoid']


def read_labels(path):
    """Each table's title, its universe (what it counts), and the full label of each of its rows, by the row's number.

    The file indents a row under the one it is part of, so a full label names those too: "Not Hispanic or Latino:
    White alone". "Total" is only named on the row that holds it. A heading with no figure of its own, such as "Median
    age --", has a fraction for a number.
    """
    titles, universes, labels = {}, {}, {}
    sheet = openpyxl.load_workbook(path, read_only=True).worksheets[0]
    for table_cell, line_cell, _, label_cell, *_ in sheet.iter_rows():
        table, line, label = table_cell.value, line_cell.value, label_cell.value
        if table not in TABLES or not label:
            continue

        if line is None:
            if label.startswith('Universe'):
                universes[table] = label
            else:
                titles[table] = label

            parents = []
            continue

        depth = int(label_cell.alignment.indent or 0)
        name = label.removesuffix(':').removesuffix(' --')
        parents = [*parents[:depth], name]
        if float(line).is_integer():
            above = [parent for parent in parents[:-1] if parent != 'Total']
            labels[table, int(line)] = ': '.join([*above, name])

    return titles, universes, labels


def rows_of_towns(table):
    """The table's column names, and the row of each covered town by its Census code. The file has every place in the
    country, so it is read once."""
    wanted = set(geo.values())
    with open(os.path.join(D, f'acsdt5y2024-{table.lower()}.dat')) as file:
        header = file.readline().rstrip('\n').split('|')
        rows = (line.rstrip('\n').split('|') for line in file if line.split('|', 1)[0] in wanted)

        return header, {row[0]: row for row in rows}


titles, universes, labels = read_labels(os.path.join(D, 'ACS2024_Table_Shells.xlsx'))
figures = {table: rows_of_towns(table) for table in TABLES}


def number_or_code(text, has_decimals=False):
    """A number from the file, or the code that the Census writes instead of one it could not work out.

    None of these tables can hold a negative number: they are codes, such as -666666666 for too few answers and
    -333333333 for the margin of a capped median. https://www.census.gov/data/developers/data-sets/acs-1year/notes-on-acs-estimate-and-annotation-values.html
    """
    try:
        number = float(text)
    except ValueError:
        return None, 'blank'

    if number < 0:
        return None, str(int(number))

    return number if has_decimals else int(number), None


out_all = {}
for mc, g in geo.items():
    res = {'muni_code': mc, 'name': TOWNS[mc], 'geo_id': g, 'acs_period': '2020-2024', 'source_file_pattern': 'census_acs/2024/acsdt5y2024-<table>.dat (ACS 2024 5-year table-based summary file; row labels from ACS2024_Table_Shells.xlsx)',
           'tables': {}}
    for t in TABLES:
        hdr, rows_by_town = figures[t]
        v = rows_by_town[g]
        rows = []
        n = (len(hdr) - 1) // 2
        for i in range(1, n + 1):
            e = v[1 + (i - 1) * 2]; m = v[2 + (i - 1) * 2]
            est, estimate_code = number_or_code(e, t in TABLES_WITH_DECIMALS)
            moe, code = number_or_code(m, t in TABLES_WITH_DECIMALS)
            rec = {'table': t, 'column': f'{t}_E{i:03d}', 'row': labels[t, i], 'estimate': est, 'margin_of_error': moe}
            if code:
                rec['margin_of_error_code'] = code
            if estimate_code:
                rec['estimate_code'] = estimate_code
            if t in MEDIAN_INCOME_TABLES and est == CAPPED_MEDIAN_INCOME:
                rec['is_capped'] = True
                rec['capped_note'] = 'The Census does not publish a median above $250,000. It prints 250,001 instead, with no margin of error.'
            rows.append(rec)
        res['tables'][t] = {'title': titles[t], 'universe': universes[t], 'rows': rows}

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
    totals = {t: res['tables'][t]['rows'][0]['estimate'] for t in ('B01001', 'B03002', 'B01003', 'B11001', 'B11005', 'B11007', 'B25003')}
    occupied = get('B25002', 'B25002_E002')['estimate']
    same = len({totals[t] for t in ('B01001', 'B03002', 'B01003')}) == 1 and {totals[t] for t in ('B11001', 'B11005', 'B11007', 'B25003')} == {occupied}
    res['check_table_totals'] = {'name': 'the tables of people (B01001, B03002, B01003) have one total, and so do those of households (B11001, B11005, B11007, B25003, occupied homes in B25002)',
                                 'result': 'passed' if same else 'failed', 'detail': ', '.join(f'{t} {total}' for t, total in totals.items()) + f', B25002 occupied {occupied}'}
    out_all[mc] = res
    json.dump(res, open(os.path.join(ROOT, 'data', 'interim', 'munibudget', f'acs_{mc}.json'), 'w'), indent=1)
    print(mc, TOWNS[mc], 'pop', pop['estimate'], res['check_population']['result'], res['check_population']['detail'], '| homes pop', grp['all_tenures']['homes_1_to_4_units'], 'apts pop', grp['all_tenures']['apartments_5_or_more_units'])
