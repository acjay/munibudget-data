"""Puts together the file of each covered town, data/munibudget/<Town>-latest-finances-munibudget.json.

  python3 -I scripts/70_munibudget_assemble.py [town code ...]

Run it in a folder made by rebuild.py, which has what the other scripts made (63 to 69, and 75). It makes the files of
the towns named, or of every covered town if none is.

Every file is made the same way: a summary from the statewide tables (town_summary.py), then the sections in
town_sections/, each from the town's own documents where they could be read. Nothing is estimated: a figure that is not
in a source is listed in `missing_from_this_draft`, with what was tried.
"""

import argparse
import datetime
import json
import os
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from covered_towns import read_covered_towns
from population_history import read_population_history
from town_sections.budgets import TOTAL_REVENUES, budget_checks, budget_sections
from town_sections.census import PERIOD, POPULATION_TABLE, census_checks, census_section, population_row
from town_sections.condominiums import condominium_checks, condominium_section
from town_sections.data_notes import data_notes
from town_sections.debt import debt_checks, debt_detail_section, debt_section, debt_statements
from town_sections.inputs import SITE_YEAR, TownInputs, read_inputs
from town_sections.levies import county_checks, county_share, levy_checks, levy_split
from town_sections.missing import missing_items
from town_sections.pilots import pilots_section
from town_sections.schools import school_checks, school_sections
from town_sections.surplus import surplus_checks, surplus_section, surplus_statements
from town_summary import summary_from_tables

# What each town's file says about itself.
ABOUT = (
    "The town's figures from the statewide tables, and from its own documents where they could be read. Years differ "
    'by measure; each section carries its own. Nothing is estimated. data_notes says, for readers, what is missing or unusual, and '
    'missing_from_this_draft lists what is not here and what was tried.'
)


def site_opening(inputs: TownInputs) -> dict:
    """The `site_opening` section: the figures that a town's page starts with."""
    population = population_row(inputs)
    budget = inputs.budgets.get(SITE_YEAR)

    return {
        'year': SITE_YEAR,
        'town': inputs.town.full_name,
        'county': inputs.town.county,
        'population': {
            'value': population['estimate'],
            'margin_of_error': population['margin_of_error'],
            'table': POPULATION_TABLE,
            'row': population['row'],
            'year': PERIOD,
            'source': inputs.census['source_file_pattern'].split(' (')[0],
        },
        'budget_total_revenues': {
            'value': budget['printed_totals']['revenues'][TOTAL_REVENUES],
            'year': SITE_YEAR,
            'fcoa': TOTAL_REVENUES,
            'source': budget['source_pdf'],
        }
        if budget
        else None,
    }


def assemble(inputs: TownInputs) -> dict:
    """A town's whole file."""
    statements = debt_statements(inputs)
    surplus = surplus_statements(inputs)
    levies = {str(year): levy for year, levy in inputs.levies.items()}

    contents = {
        '_about': ABOUT,
        'prepared': datetime.datetime.now().astimezone().date().isoformat(),
        **summary_from_tables(inputs.root, inputs.town, levies, population_row(inputs)['estimate']),
        'site_opening': site_opening(inputs),
        'levy_split': levy_split(inputs),
        **budget_sections(inputs),
        **school_sections(inputs),
        'county_share': county_share(inputs),
        'census_acs': census_section(inputs),
        'population_history': read_population_history(inputs.root / 'data/raw', inputs.town),
        'debt_detail': debt_detail_section(inputs, statements),
        'debt': debt_section(statements),
        'surplus_detail': surplus_section(surplus),
        'pilots_by_agreement': pilots_section(inputs),
        'condominiums': condominium_section(inputs),
        'checks': [
            *levy_checks(inputs),
            *budget_checks(inputs),
            *school_checks(inputs),
            *county_checks(inputs),
            *census_checks(inputs),
            *condominium_checks(inputs),
            *debt_checks(inputs, statements),
            *surplus_checks(inputs, surplus),
        ],
        'missing_from_this_draft': missing_items(inputs, surplus),
    }

    return contents | {'data_notes': data_notes(inputs.town.code, contents)}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('codes', nargs='*', metavar='town code')
    codes = parser.parse_args().codes

    root = Path.cwd()
    towns = read_covered_towns(root)
    unknown = set(codes) - towns.keys()
    if unknown:
        parser.error(f'not covered: {", ".join(sorted(unknown))}')

    folder = root / 'data/munibudget'
    folder.mkdir(parents=True, exist_ok=True)
    for code in codes or towns:
        contents = assemble(read_inputs(root, towns[code]))
        # "Washington Township, Gloucester County" becomes "Washington-Township-Gloucester-County".
        name = towns[code].place.replace(',', '').replace(' ', '-')
        path = folder / f'{name}-latest-finances-munibudget.json'
        path.write_text(json.dumps(contents, indent=1, ensure_ascii=False))

        results = Counter(result['result'] for result in contents['checks'])
        print(
            f'{towns[code].place}: {results.total()} checks, {results["failed"]} failed, {results["not run"]} not run; '
            f'{len(contents["missing_from_this_draft"])} items missing'
        )


if __name__ == '__main__':
    main()
