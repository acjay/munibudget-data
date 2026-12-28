"""Reads how each covered town's property tax is divided among the governments that it pays for.

  python3 -I scripts/64_levy_split.py

Run it in a folder made by rebuild.py. It writes data/interim/munibudget/levy_<town code>.json, with the figures of each
year from the state's Abstract of Ratables (abstract_of_ratables.py), and the column that each is from. Fire districts
and other special districts are from the tax_levies table, which is made from the same files.
"""

import csv
import itertools
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from abstract_of_ratables import (
    COUNTY_HEALTH,
    COUNTY_LEVY,
    COUNTY_LIBRARY,
    COUNTY_OPEN_SPACE,
    EQUALIZED_VALUE,
    NET_TAXABLE_VALUE,
    STATE_AID_FOR_COUNTY_LEVY,
    STATE_AID_FOR_SCHOOLS,
    YEARS,
    abstract_path,
    find_town_rows,
    read_abstract,
)
from covered_towns import towns_by_county
from town_sections.checks import check

# The figures that are not levies, and the total of the levies.
OTHER_COLUMNS = {
    'net_taxable_value': NET_TAXABLE_VALUE,
    'general_tax_rate_per_100': 9,
    'county_equalization_ratio': 10,
    'equalized_value_net_valuation_for_county': EQUALIZED_VALUE,
}
TOTAL_COLUMN = {'total_levy': 33}

# The parts of the levy, which add up to the total, once the state aid that pays some of the first is taken off. The spreadsheet labels the third school levy "(C) Local School".
LEVY_COLUMNS = {
    'county_general': COUNTY_LEVY,
    'county_library': COUNTY_LIBRARY,
    'county_health_service': COUNTY_HEALTH,
    'county_open_space': COUNTY_OPEN_SPACE,
    'school_district': 27,
    'school_regional_consolidated_joint': 28,
    'school_local': 29,
    'municipal_purpose': 30,
    'municipal_open_space': 31,
    'municipal_library': 32,
}

# State aid that pays part of the county's levy, and of the schools'. Only in the files of the towns that have it. The
# Abstract prints the county's levy before the aid is taken off, and the schools' after.
COUNTY_AID = 'state_aid_for_county_general'
SCHOOL_AID = 'state_aid_for_schools'
AID_COLUMNS = {COUNTY_AID: STATE_AID_FOR_COUNTY_LEVY, SCHOOL_AID: STATE_AID_FOR_SCHOOLS}

COLUMNS = {**OTHER_COLUMNS, **LEVY_COLUMNS, **TOTAL_COLUMN}

# The headings are spread over this many rows at the top.
HEADING_ROWS = 5

DISTRICT_KINDS = ('fire_district', 'special_district')

# The published rate has three decimals, so it can be off by this much for each $100 of taxable value.
RATE_ROUNDING = 0.001

# Cumberland County rounds the rate of each part up to three decimals, so its towns' whole rates can be this much more.
ROUNDED_UP_COUNTY = 'Cumberland'
RATE_ROUNDED_UP = RATE_ROUNDING * len(LEVY_COLUMNS)

# How far the sum of the parts may be from the total.
SUM_TOLERANCE = 0.05


def number_or_none(value: object) -> float | None:
    return None if value in (None, '') else float(value)


def read_heading(rows: list[tuple], column: int) -> str:
    """A column's whole heading, with a slash between the rows that it is spread over."""
    cells = [row[column] for row in rows[:HEADING_ROWS] if column < len(row)]

    return ' / '.join(re.sub(r'\s+', ' ', str(cell)).strip() for cell in cells if cell not in (None, ''))


def read_district(row: dict[str, str], kind: str, name: str) -> dict:
    """One district's levy and tax rate, from its row of tax_levies.csv.

    Allamuchy has a district that charges every property the same fee. The Abstract prints the fee in the column for the
    rate, so it is given as `flat_fee` instead.
    """
    printed = number_or_none(row['rate'])
    has_flat_fee = 'FLAT FEE' in name.upper()

    return {
        'name': name,
        'kind': kind,
        'levy': number_or_none(row['levy']),
        'rate_per_100_of_district_ratables': None if has_flat_fee else printed,
        **({'flat_fee': printed} if has_flat_fee else {}),
        'district_ratables': number_or_none(row['special_district_ratables']),
        'source_file': row['source_file'],
        'source_locator': row['source_locator'],
    }


def read_districts(root: Path) -> dict[tuple[str, int], list[dict]]:
    """The fire districts and other special districts of each town and year."""
    districts = defaultdict(list)
    with open(root / 'data/tidy/tax_levies.csv', newline='') as file:
        for row in csv.DictReader(file):
            # The component of a district is its kind and its name, e.g. "fire_district: Fire District 1".
            kind, _, name = row['component'].partition(':')
            if kind not in DISTRICT_KINDS:
                continue

            districts[row['muni_code'], int(row['year'])].append(read_district(row, kind, name.strip()))

    return districts


def find_aid_columns(row: tuple) -> dict[str, int]:
    """The columns of the state aid that a town has.

    Leaves out aid for schools that is more than the town's whole levy, which is a misprint: it only makes up for a tax
    on business equipment that ended. The Abstract gives Rochelle Park $102,627,882 for 2025, between $102,337 for 2024
    and $102,456 for 2026 (docs/gaps.md, G-70).
    """
    columns = {name: column for name, column in AID_COLUMNS.items() if row[column]}
    if SCHOOL_AID in columns and row[STATE_AID_FOR_SCHOOLS] > row[TOTAL_COLUMN['total_levy']]:
        del columns[SCHOOL_AID]

    return columns


def check_levy(figures: dict[str, dict], county: str) -> list[dict]:
    """Checks that the levy's parts add up to its total, and that the total is what the tax rate raises."""
    is_rounded_up = county == ROUNDED_UP_COUNTY
    total = figures['total_levy']['value']
    part_sum = sum(figures[name]['value'] or 0 for name in LEVY_COLUMNS)
    if COUNTY_AID in figures:
        part_sum -= figures[COUNTY_AID]['value']

    taxable, rate = figures['net_taxable_value']['value'], figures['general_tax_rate_per_100']['value']
    raised = taxable * rate / 100
    tolerance = taxable * (RATE_ROUNDED_UP if is_rounded_up else RATE_ROUNDING) / 100 + 1
    rounding = (
        f'published rate adds up parts that are each rounded up to 3 decimals; tolerance {len(LEVY_COLUMNS)} '
        'thousandths per $100'
        if is_rounded_up
        else 'published rate has 3 decimals; tolerance one thousandth per $100'
    )

    return [
        check(
            'components sum to published total levy',
            abs(part_sum - total) < SUM_TOLERANCE,
            f'components {part_sum:.2f} vs total {total:.2f}',
        ),
        check(
            f'total levy equals general rate x net taxable value within rounding ({rounding})',
            abs(raised - total) <= tolerance,
            f'{taxable:.0f} x {rate} / 100 = {raised:.2f} vs {total:.2f}; difference {raised - total:.2f}; allowed +/- '
            f'{tolerance:.2f}',
        ),
    ]


def main() -> None:
    root = Path.cwd()
    districts = read_districts(root)
    levies = defaultdict(dict)
    for (county, towns), year in itertools.product(towns_by_county(root).items(), YEARS):
        rows = read_abstract(root, county, year)
        if rows is None:
            continue

        town_rows = find_town_rows(rows)
        for town in towns:
            number, row = town_rows[town.tax_code]
            columns = {**COLUMNS, **find_aid_columns(row)}
            figures = {
                name: {
                    'value': number_or_none(row[column]),
                    'source_file': abstract_path(county, year),
                    'source_locator': f'row {number}, column index {column}',
                    'column_header': read_heading(rows, column),
                }
                for name, column in columns.items()
            }
            levies[town.code][year] = {
                'year': year,
                'town': town.place,
                'figures': figures,
                'special_and_fire_districts': districts.get((town.code, year), []),
                'checks': check_levy(figures, county),
            }

    for code, by_year in levies.items():
        path = root / f'data/interim/munibudget/levy_{code}.json'
        path.write_text(json.dumps(by_year, indent=1))
        for year, levy in by_year.items():
            results = ', '.join(result['result'] for result in levy['checks'])
            print(f'{code} {year}: levy {levy["figures"]["total_levy"]["value"]:,.2f}; checks {results}')


if __name__ == '__main__':
    main()
