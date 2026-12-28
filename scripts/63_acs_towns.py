"""Reads the figures of each covered town, and of every county, from the Census's American Community Survey.

The survey covers the five years 2020 to 2024.

  python3 -I scripts/63_acs_towns.py

Run it in a folder made by rebuild.py. It writes data/interim/munibudget/acs_<town code>.json for each town and
data/interim/counties/acs_<county>.json for each county, with every row of the tables below. Each estimate has its margin of error. Where the Census writes a code instead of a number, the number is
blank and the code is kept.

The site groups homes by the size of their building: 1 to 4 units are "homes" (property class 2), and 5 or more are
"apartments" (class 4C). Mobile homes, boats and the like are apart.
"""

import json
import math
import sys
from collections.abc import Iterable
from pathlib import Path
from typing import NamedTuple

import openpyxl

sys.path.insert(0, str(Path(__file__).resolve().parent))
from counties import read_counties
from covered_towns import CoveredTown, read_covered_towns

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

# The tables whose totals are the same people, and the same households.
TABLES_OF_PEOPLE = ('B01001', 'B03002', 'B01003')
TABLES_OF_HOUSEHOLDS = ('B11001', 'B11005', 'B11007', 'B25003')

# The Census does not publish a median income above $250,000, and prints this number instead, "250,000+".
MEDIAN_INCOME_TABLES = ('B19013', 'B19113')
CAPPED_MEDIAN_INCOME = 250_001
CAPPED_NOTE = 'The Census does not publish a median above $250,000. It prints 250,001 instead, with no margin of error.'

SOURCE = (
    'census_acs/2024/acsdt5y2024-<table>.dat (ACS 2024 5-year table-based summary file; row labels from '
    'ACS2024_Table_Shells.xlsx)'
)

# Kept in place of the Census's own code where its file leaves the town out.
NOT_PUBLISHED = 'not published'

# What a town's code starts with in the survey's files: the code for a county subdivision.
GEOGRAPHY_PREFIX = '0600000US'

# What a county's code starts with.
COUNTY_PREFIX = '0500000US'

# The rows of tables B25033 and B25032 that are in each of the site's groups, for homes that are owned and rented.
PEOPLE_GROUPS = {
    'owner': {
        'homes_1_to_4_units': (3, 4),
        'apartments_5_or_more_units': (5,),
        'mobile_home_boat_rv_other': (6, 7),
    },
    'renter': {
        'homes_1_to_4_units': (9, 10),
        'apartments_5_or_more_units': (11,),
        'mobile_home_boat_rv_other': (12, 13),
    },
    'all_tenures': {
        'homes_1_to_4_units': (3, 4, 9, 10),
        'apartments_5_or_more_units': (5, 11),
        'mobile_home_boat_rv_other': (6, 7, 12, 13),
    },
}
HOME_GROUPS = {
    'owner': {
        'homes_1_to_4_units': (3, 4, 5, 6),
        'apartments_5_or_more_units': (7, 8, 9, 10),
        'mobile_home_boat_rv_other': (11, 12),
    },
    'renter': {
        'homes_1_to_4_units': (14, 15, 16, 17),
        'apartments_5_or_more_units': (18, 19, 20, 21),
        'mobile_home_boat_rv_other': (22, 23),
    },
}


def read_labels(path: Path) -> tuple[dict[str, str], dict[str, str], dict[tuple[str, int], str]]:
    """Each table's title, its universe (what it counts), and the full label of each of its rows, by the row's number.

    The file indents a row under the one it is part of, so a full label names those too: "Not Hispanic or Latino:
    White alone". "Total" is only named on the row that holds it. A heading with no figure of its own, such as "Median
    age --", has a fraction for a number.
    """
    titles, universes, labels = {}, {}, {}
    parents: list[str] = []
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


def read_figures(folder: Path, table: str, places: set[str]) -> dict[str, list[str]]:
    """The figures of the places wanted, by their Census code: an estimate and a margin of error for each row.

    The file has every place in the country, so it is read once for all the towns.
    """
    with open(folder / f'acsdt5y2024-{table.lower()}.dat') as file:
        rows = (line.rstrip('\n').split('|') for line in file if line.split('|', 1)[0] in places)

        return {place: figures for place, *figures in rows}


def number_or_code(text: str, has_decimals: bool = False) -> tuple[float | None, str | None]:
    """A number from the file, or the code that the Census writes instead of one it could not work out.

    None of these tables can hold a negative number: they are codes, such as -666666666 for too few answers and
    -333333333 for the margin of a capped median.
    https://www.census.gov/data/developers/data-sets/acs-1year/notes-on-acs-estimate-and-annotation-values.html
    """
    try:
        number = float(text)
    except ValueError:
        return None, 'blank'

    if number < 0:
        return None, str(int(number))

    return number if has_decimals else int(number), None


def describe_row(table: str, number: int, label: str, estimate_text: str, margin_text: str) -> dict:
    has_decimals = table in TABLES_WITH_DECIMALS
    estimate, estimate_code = number_or_code(estimate_text, has_decimals)
    margin, margin_code = number_or_code(margin_text, has_decimals)
    row = {
        'table': table,
        'column': f'{table}_E{number:03d}',
        'row': label,
        'estimate': estimate,
        'margin_of_error': margin,
    }
    if margin_code:
        row['margin_of_error_code'] = margin_code

    if estimate_code:
        row['estimate_code'] = estimate_code

    if table in MEDIAN_INCOME_TABLES and estimate == CAPPED_MEDIAN_INCOME:
        row['is_capped'] = True
        row['capped_note'] = CAPPED_NOTE

    return row


def describe_unpublished_row(table: str, number: int, label: str) -> dict:
    """A row that the file does not have, such as the income per person of a town with four people."""
    return {
        'table': table,
        'column': f'{table}_E{number:03d}',
        'row': label,
        'estimate': None,
        'margin_of_error': None,
        'margin_of_error_code': NOT_PUBLISHED,
        'estimate_code': NOT_PUBLISHED,
    }


def describe_table(table: str, row_labels: list[str], figures: list[str] | None) -> list[dict]:
    """Every row of a table for one town. `figures` is None if the file does not have the town."""
    if figures is None:
        return [describe_unpublished_row(table, number, label) for number, label in enumerate(row_labels, start=1)]

    pairs = zip(figures[::2], figures[1::2], strict=True)

    return [
        describe_row(table, number, label, estimate, margin)
        for number, (label, (estimate, margin)) in enumerate(zip(row_labels, pairs, strict=True), start=1)
    ]


def combined_margin(rows: Iterable[dict]) -> float:
    """The margin of error of a sum, by the Census's formula: the square root of the sum of the squares."""
    return math.sqrt(sum((row['margin_of_error'] or 0) ** 2 for row in rows))


def sum_rows(rows: list[dict]) -> dict:
    return {
        'estimate': sum(row['estimate'] for row in rows),
        'margin_of_error': round(combined_margin(rows), 1),
    }


def group_rows(rows: list[dict], groups: dict[str, dict[str, tuple[int, ...]]]) -> dict[str, dict]:
    """The sums of the site's groups, such as the homes that are owned and have 1 to 4 units."""
    return {
        tenure: {name: sum_rows([rows[number - 1] for number in numbers]) for name, numbers in group.items()}
        for tenure, group in groups.items()
    }


def group_homes(rows: list[dict]) -> dict[str, dict]:
    """The sums of the site's groups of homes, for those that are owned, rented, and both.

    The last adds up the other two. Their margins are rounded by then, so its own can be 0.1 off.
    """
    grouped = group_rows(rows, HOME_GROUPS)
    owner, renter = grouped['owner'], grouped['renter']

    return {**grouped, 'all_tenures': {name: sum_rows([owner[name], renter[name]]) for name in owner}}


def result_of(has_passed: bool) -> str:
    return 'passed' if has_passed else 'failed'


def make_checks(tables: dict[str, list[dict]]) -> dict[str, dict]:
    """Checks that the tables agree with each other. `tables` has the rows of each."""

    def estimate(table: str, number: int = 1) -> int:
        """A row's estimate. The first row of a table is its total."""
        return tables[table][number - 1]['estimate']

    in_homes, in_group_quarters, population = (estimate(table) for table in ('B25033', 'B26001', 'B01003'))
    difference = in_homes + in_group_quarters - population
    margin = combined_margin(tables[table][0] for table in ('B25033', 'B26001', 'B01003'))

    # The rows for homes that are owned, and that are rented.
    is_people_total_equal = estimate('B25033', 2) + estimate('B25033', 8) == in_homes
    is_homes_total_equal = estimate('B25032', 2) + estimate('B25032', 13) == estimate('B25032')

    totals = {table: estimate(table) for table in (*TABLES_OF_PEOPLE, *TABLES_OF_HOUSEHOLDS)}
    occupied = estimate('B25002', 2)
    is_people_same = {totals[table] for table in TABLES_OF_PEOPLE} == {population}
    is_households_same = {totals[table] for table in TABLES_OF_HOUSEHOLDS} == {occupied}

    return {
        'check_population': {
            'name': 'B25033 total + B26001 group quarters = B01003 total population (within combined margin of error)',
            'result': result_of(abs(difference) <= margin),
            'detail': f'{in_homes} + {in_group_quarters} - {population} = {difference}; combined MOE {margin:.1f}',
        },
        'check_tenure_totals': {
            'name': 'B25033 owner + renter population equals its total; B25032 owner + renter units equals its total',
            'result': result_of(is_people_total_equal and is_homes_total_equal),
        },
        'check_table_totals': {
            'name': 'the tables of people (B01001, B03002, B01003) have one total, and so do those of households '
            '(B11001, B11005, B11007, B25003, occupied homes in B25002)',
            'result': result_of(is_people_same and is_households_same),
            'detail': ', '.join(f'{table} {total}' for table, total in totals.items())
            + f', B25002 occupied {occupied}',
        },
    }


def geography_code(town: CoveredTown) -> str:
    return GEOGRAPHY_PREFIX + town.census_geoid


class Place(NamedTuple):
    """A town or a county, and the file that its figures are written to."""

    # What the file starts with, before the figures.
    description: dict[str, str]

    geography: str
    output: Path


def list_places(root: Path) -> list[Place]:
    towns = [
        Place(
            {'muni_code': code, 'name': town.full_name},
            geography_code(town),
            root / f'data/interim/munibudget/acs_{code}.json',
        )
        for code, town in read_covered_towns(root).items()
    ]
    counties = [
        Place(
            {'name': county.full_name},
            COUNTY_PREFIX + county.census_code,
            root / f'data/interim/counties/acs_{county.slug}.json',
        )
        for county in read_counties(root)
    ]

    return towns + counties


def main() -> None:
    root = Path.cwd()
    folder = root / 'data/raw/census_acs/2024'
    places = list_places(root)
    titles, universes, labels = read_labels(folder / 'ACS2024_Table_Shells.xlsx')
    geographies = {place.geography for place in places}
    figures = {table: read_figures(folder, table, geographies) for table in TABLES}
    row_labels = {
        table: [label for (labelled_table, _), label in sorted(labels.items()) if labelled_table == table]
        for table in TABLES
    }

    (root / 'data/interim/counties').mkdir(parents=True, exist_ok=True)
    for place in places:
        rows = {
            table: describe_table(table, row_labels[table], figures[table].get(place.geography)) for table in TABLES
        }
        checks = make_checks(rows)
        result = {
            **place.description,
            'geo_id': place.geography,
            'acs_period': '2020-2024',
            'source_file_pattern': SOURCE,
            'tables': {
                table: {'title': titles[table], 'universe': universes[table], 'rows': rows[table]} for table in TABLES
            },
            'site_grouping_B25033_population': group_rows(rows['B25033'], PEOPLE_GROUPS),
            'site_grouping_B25032_housing_units': group_homes(rows['B25032']),
            **checks,
        }
        place.output.write_text(json.dumps(result, indent=1))
        print(f'{place.description["name"]}: {", ".join(check["result"] for check in checks.values())}')


if __name__ == '__main__':
    main()
