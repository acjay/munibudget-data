"""Writes a file for each of the 21 counties, data/counties/<county>.json, which the site's county pages are built from.

  python3 -I scripts/77_county_files.py

Run it in a folder made by rebuild.py, after 63_acs_towns.py (the Census tables), 12_modiv_aggregate.py (the value of
each class of property) and 73_county_budget.py. Every county has the sections that come from statewide sources. Its
own budget and debt are added where a script has read them into data/interim/counties/budget_<county>.json, and a note
for readers says so where they are missing.

The files are kept apart from the towns' in data/munibudget/, because a county's budget has other sections, and because
the site reads every file there as a town.
"""

import csv
import json
import sys
from collections import Counter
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
    abstract_path,
    find_total_row,
    find_town_rows,
    read_abstract,
)
from counties import County, read_counties
from town_sections.census import PERIOD, POPULATION_TABLE, describe_census, list_checks
from town_sections.checks import CENT, check, format_amount
from town_sections.data_notes import DataNote, Importance, Kind, Topic
from town_summary import TAXED_CLASSES

# The year that the site compares counties by. It is the one that the towns' budgets are shown for.
YEAR = 2025

# The taxes that a county levies, by the column of the Abstract of Ratables that has each.
LEVIES = {
    'general': COUNTY_LEVY,
    'library': COUNTY_LIBRARY,
    'health': COUNTY_HEALTH,
    'openSpace': COUNTY_OPEN_SPACE,
}

ABOUT = (
    "A county's figures: its taxes and property from the state's Abstract of Ratables, its people from the Census, and "
    'its own budget and debt where they have been read. Every budget line is copied from the budget, and categories are '
    'added here from the account codes. The separate library, health and open space taxes, and trust funds, are not '
    "part of the budget's totals."
)

# The entry of docs/gaps.md about the counties' budgets and debt.
GAP = 'G-80'

GAZETTEER = 'census_gazetteer/2024_gaz_cousubs_34.txt'
SQUARE_METERS_PER_SQUARE_MILE = 2_589_988.110336

# How far the tax list's total may be from the Abstract's, as a part of it. The list is as of another day of the year.
TAX_LIST_TOLERANCE = 0.01


class Abstract:
    """A county's rows of the Abstract of Ratables for YEAR."""

    def __init__(self, root: Path, county: County) -> None:
        rows = read_abstract(root, county.name, YEAR)
        _, self.total_row = find_total_row(rows)
        town_rows = find_town_rows(rows)

        # By the town's code here. Raises KeyError if the file leaves out a town.
        self.town_rows = {town.code: town_rows[town.tax_code][1] for town in county.municipalities}
        self.source = abstract_path(county.name, YEAR)

    def total(self, column: int) -> float:
        """The county's total, as printed."""
        return float(self.total_row[column] or 0)

    def amounts(self, column: int) -> dict[str, float]:
        """The figure of every town that has one, by its code."""
        return {code: float(row[column]) for code, row in self.town_rows.items() if row[column]}

    def check_total(self, name: str, column: int) -> dict:
        added = sum(self.amounts(column).values())

        return check(
            f"{name}: the municipalities' figures add up to the printed total",
            abs(added - self.total(column)) < CENT * len(self.town_rows),
            f'{format_amount(added)} over {len(self.amounts(column))} municipalities; '
            f'printed {format_amount(self.total(column))}',
        )


def list_amounts(name: str, amounts: dict[str, float]) -> list[dict]:
    return [{'muni_code': code, name: amount} for code, amount in amounts.items()]


def describe_levies(abstract: Abstract) -> dict:
    """The county's taxes. A tax that it does not levy is left out, and so are the towns that do not pay one."""
    levies = {'year': YEAR, 'unit': 'USD', 'source': abstract.source}
    for name, column in LEVIES.items():
        if not abstract.total(column):
            continue

        levies[name] = {'total': abstract.total(column)}
        if name == 'general':
            aid = abstract.amounts(STATE_AID_FOR_COUNTY_LEVY)

            # The levy is given before the aid is taken off, as the budget has it.
            levies[name]['state_aid'] = abstract.total(STATE_AID_FOR_COUNTY_LEVY)
            levies[name]['state_aid_by_municipality'] = list_amounts('amount', aid)

        levies[name]['by_municipality'] = list_amounts('amount', abstract.amounts(column))

    return levies


def read_class_values(root: Path) -> dict[str, Counter]:
    """The value of each class of property in the tax list, by the Division of Taxation's code for the town."""
    values: dict[str, Counter] = {}
    with open(root / f'data/interim/modiv_class_{YEAR}.csv', newline='') as file:
        for row in csv.DictReader(file):
            values.setdefault(row['muni_tax_code'], Counter())[row['property_class']] += int(row['net_value'])

    return values


def value_by_class(county: County, class_values: dict[str, Counter]) -> dict[str, int]:
    """The county's taxable value in each of the site's groups of property classes."""
    return {
        name: sum(
            class_values[town.tax_code][property_class] for town in county.municipalities for property_class in classes
        )
        for name, classes in TAXED_CLASSES.items()
    }


def describe_property(abstract: Abstract, values: dict[str, int], population: int) -> dict:
    taxed = sum(values.values())
    equalized_value = abstract.total(EQUALIZED_VALUE)

    return {
        'year': YEAR,
        'net_taxable_value': {
            'value': abstract.total(NET_TAXABLE_VALUE),
            'year': YEAR,
            'unit': 'USD',
            'source': abstract.source,
        },
        'equalized_value': {'value': equalized_value, 'year': YEAR, 'unit': 'USD', 'source': abstract.source},
        'equalized_value_per_resident': [{'year': YEAR, 'value': round(equalized_value / population)}],
        'equalized_value_per_resident_note': f'equalized value of the year / population, {PERIOD}',
        'taxable_value_by_class': {
            'year': YEAR,
            'unit': 'USD',
            'source': f'nj_taxation/modiv/modiv-{YEAR}.zip',
            'values': values,
        },
        'share_of_taxable_value_pct': {
            'year': YEAR,
            'source': f'nj_taxation/modiv/modiv-{YEAR}.zip',
            **{name: round(100 * value / taxed, 1) for name, value in values.items()},
        },
        'by_municipality': list_amounts('equalized_value', abstract.amounts(EQUALIZED_VALUE)),
    }


def read_land_areas(root: Path) -> dict[str, float]:
    """Each county's square miles of land, by its Census code: the sum of its municipalities', which cover all of it."""
    square_meters: Counter = Counter()
    with open(root / 'data/raw' / GAZETTEER, newline='') as file:
        for row in csv.DictReader(file, delimiter='\t'):
            square_meters[row['GEOID'][:5]] += int(row['ALAND'])

    return {code: round(area / SQUARE_METERS_PER_SQUARE_MILE, 3) for code, area in square_meters.items()}


def describe_population(census: dict) -> dict:
    [row] = census['tables'][POPULATION_TABLE]['rows']
    population = {
        'value': row['estimate'],
        'margin_of_error': row['margin_of_error'],
        'year': PERIOD,
        'table': POPULATION_TABLE,
        'source': census['source_file_pattern'],
    }
    if 'margin_of_error_code' in row:
        population['margin_of_error_code'] = row['margin_of_error_code']
        population['margin_of_error_note'] = (
            "The Census Bureau sets the survey's county totals to equal its own yearly estimates, so they have no "
            'margin of error.'
        )

    return population


def write_notes(county: County, levies: dict, budget: dict) -> list[DataNote]:
    """What a reader should know about the state of the county's figures."""
    notes = []
    if 'budget_revenues' not in budget:
        text = f"{county.full_name}'s own budget has not been read yet, so what it spends and its other revenue are not here."
        notes.append(DataNote(topic=Topic.BUDGET, kind=Kind.MISSING, importance=Importance.MAJOR, text=text, gap=GAP))

    if 'debt' not in budget:
        text = f"{county.full_name}'s debt statement has not been read yet, so its debt is not here."
        notes.append(DataNote(topic=Topic.DEBT, kind=Kind.MISSING, importance=Importance.MAJOR, text=text, gap=GAP))

    if aid := levies['general']['state_aid']:
        paid_for = len(levies['general']['state_aid_by_municipality'])
        places = 'one municipality' if paid_for == 1 else f'{paid_for} municipalities'
        text = f"State aid pays ${aid:,.0f} of the county's {YEAR} tax for {places}, so taxpayers there do not pay that part."
        notes.append(
            DataNote(topic=Topic.PROPERTY_TAX, kind=Kind.CONTEXT, importance=Importance.MINOR, years=(YEAR,), text=text)
        )

    return notes


def describe_county(root: Path, county: County, land_area: float, class_values: dict[str, Counter]) -> dict:
    """The whole file of one county."""
    abstract = Abstract(root, county)
    interim = root / 'data/interim/counties'
    census = json.loads((interim / f'acs_{county.slug}.json').read_text())
    budget_path = interim / f'budget_{county.slug}.json'
    budget = json.loads(budget_path.read_text()) if budget_path.exists() else {}
    budget_checks = budget.pop('checks', [])

    population = describe_population(census)
    levies = describe_levies(abstract)
    values = value_by_class(county, class_values)
    taxable, listed = abstract.total(NET_TAXABLE_VALUE), sum(values.values())
    checks = [
        *(
            abstract.check_total(f'{name} county tax {YEAR}', column)
            for name, column in LEVIES.items()
            if name in levies
        ),
        abstract.check_total(f'equalized value {YEAR}', EQUALIZED_VALUE),
        check(
            f'the {YEAR} tax list has the same taxable value as the Abstract of Ratables, within 1%',
            abs(listed - taxable) <= taxable * TAX_LIST_TOLERANCE,
            f'tax list {format_amount(listed)}; Abstract {format_amount(taxable)}',
        ),
        *list_checks(census),
        *budget_checks,
    ]
    return {
        '_about': ABOUT,
        'county': {
            'name': county.full_name,
            'dlgs_code': county.code,
            'municipalities': len(county.municipalities),
        },
        'population': population,
        'land_area': {
            'value': land_area,
            'unit': 'square miles',
            'year': 2024,
            'source': GAZETTEER,
            'note': "Land only, without water: the sum of the county's municipalities, which cover all of it.",
        },
        'levies': levies,
        'property_base': describe_property(abstract, values, population['value']),
        **budget,
        'census_acs': describe_census(census),
        'checks': checks,
        'data_notes': [note.model_dump(mode='json', exclude_none=True) for note in write_notes(county, levies, budget)],
    }


def main() -> None:
    root = Path.cwd()
    land_areas, class_values = read_land_areas(root), read_class_values(root)
    folder = root / 'data/counties'
    folder.mkdir(parents=True, exist_ok=True)
    for county in read_counties(root):
        contents = describe_county(root, county, land_areas[county.census_code], class_values)
        (folder / f'{county.slug}.json').write_text(json.dumps(contents, indent=1, ensure_ascii=False))
        failed = [result for result in contents['checks'] if result['result'] != 'passed']
        print(f'{county.full_name}: {len(contents["checks"])} checks, {len(failed)} failed')
        for result in failed:
            print(f'  {result["name"]}: {result.get("detail", "")}')


if __name__ == '__main__':
    main()
