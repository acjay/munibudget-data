"""Reads each covered town's part of its county's levies and property value.

  python3 -I scripts/69_county_share.py

Run it in a folder made by rebuild.py. It writes data/interim/munibudget/county_<town code>.json, with the town's figures
and the county's printed totals for each year, from the state's Abstract of Ratables (abstract_of_ratables.py). It
checks that the towns' figures add up to each total. The county's own budget is not in the Abstract.
"""

import itertools
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from abstract_of_ratables import (
    COUNTY_HEALTH,
    COUNTY_LEVY,
    COUNTY_LIBRARY,
    COUNTY_OPEN_SPACE,
    EQUALIZED_VALUE,
    NET_TAXABLE_VALUE,
    TOWN_CODE_COLUMN,
    TOWN_NAME_COLUMN,
    YEARS,
    abstract_path,
    find_town_rows,
    read_abstract,
)
from covered_towns import towns_by_county

COLUMNS = {
    'equalized_value': EQUALIZED_VALUE,
    'total_county_taxes_apportioned': 16,
    'net_county_taxes_apportioned_general': COUNTY_LEVY,
    'county_library': COUNTY_LIBRARY,
    'county_health_service': COUNTY_HEALTH,
    'county_open_space': COUNTY_OPEN_SPACE,
}

# The figures that the town's share is given of, by the name of the share.
SHARES = {
    'of_equalized_value': 'equalized_value',
    'of_total_county_taxes_apportioned': 'total_county_taxes_apportioned',
    'of_county_open_space_levy': 'county_open_space',
}

SHARE_NOTE = (
    'Computed as town value / printed county total from the Abstract. The apportionment ratio itself (the county '
    'equalized-valuation share the county uses) is not printed as a separate figure.'
)

# The county's taxable value is more than this, which tells its totals from a row of notes or subtotals.
LEAST_COUNTY_VALUE = 1_000_000

# How far the sum of the towns' figures may be from the printed total.
TOLERANCE = 1


def find_total_row(rows: list[tuple]) -> tuple[int, tuple]:
    """The row with the county's totals, and its number: the first with values but no town."""

    def is_total(row: tuple) -> bool:
        has_town = row[TOWN_CODE_COLUMN] or row[TOWN_NAME_COLUMN]
        values = row[NET_TAXABLE_VALUE], row[EQUALIZED_VALUE]
        has_values = all(isinstance(value, (int, float)) for value in values)

        return not has_town and has_values and row[NET_TAXABLE_VALUE] > LEAST_COUNTY_VALUE

    return next((number, row) for number, row in enumerate(rows, start=1) if is_total(row))


def describe_row(row: tuple, source: str, row_name: str) -> dict[str, dict]:
    """The figures of COLUMNS in a row, with where each is from."""
    return {
        name: {
            'value': float(row[column] or 0),
            'source_file': source,
            'source_locator': f'{row_name}, column index {column}',
        }
        for name, column in COLUMNS.items()
    }


def check_totals(rows: list[tuple], totals: dict[str, dict]) -> dict[str, dict]:
    """Whether the figures of the county's towns add up to each of its printed totals."""
    results = {}
    for name, column in COLUMNS.items():
        town_sum = round(sum(float(row[column] or 0) for row in rows), 2)
        printed = totals[name]['value']
        results[name] = {
            'sum_of_municipality_rows': town_sum,
            'printed_total': printed,
            'passed': abs(town_sum - printed) < TOLERANCE,
        }

    return results


def share_of(town: dict, county: dict) -> float | None:
    """The town's part of the county's figure. None if the county has none, such as no tax for open space."""
    return round(town['value'] / county['value'], 6) if county['value'] else None


def main() -> None:
    root = Path.cwd()
    counties = towns_by_county(root)
    shares = {town.code: {} for towns in counties.values() for town in towns}
    for (county, towns), year in itertools.product(counties.items(), YEARS):
        rows = read_abstract(root, county, year)
        if rows is None:
            continue

        source = abstract_path(county, year)
        total_number, total_row = find_total_row(rows)
        totals = describe_row(total_row, source, f'row {total_number} (printed county total row)')
        town_rows = find_town_rows(rows)
        checks = check_totals([row for _, row in town_rows.values()], totals)
        for town in towns:
            number, row = town_rows[town.tax_code]
            figures = describe_row(row, source, f'row {number}')
            shares[town.code][year] = {
                'year': year,
                'town_county_levies': figures,
                'county_totals_all_municipalities': totals,
                'town_share_of_county': {
                    share: share_of(figures[name], totals[name]) for share, name in SHARES.items()
                },
                'share_note': SHARE_NOTE,
                'checks': {'sum_of_municipality_rows_equals_printed_county_total': checks},
            }

        results = 'pass' if all(result['passed'] for result in checks.values()) else 'FAIL'
        print(f'{county} County {year}: {len(town_rows)} towns; checks {results}')

    for code, by_year in shares.items():
        (root / f'data/interim/munibudget/county_{code}.json').write_text(json.dumps(by_year, indent=1))


if __name__ == '__main__':
    main()
