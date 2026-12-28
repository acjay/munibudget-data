"""The `census_acs` section: tables from the Census's American Community Survey, over five years."""

from town_sections.checks import with_prefix
from town_sections.inputs import TownInputs

PERIOD = 'ACS 5-year 2020-2024'

POPULATION_TABLE = 'B01003'

# What a row of a table always has, and then what only some rows need, such as why an estimate is blank.
ROW_FIELDS = ('table', 'row', 'estimate', 'margin_of_error')
OPTIONAL_ROW_FIELDS = ('margin_of_error_code', 'estimate_code', 'is_capped', 'capped_note')

GROUPING = (
    '1-4 units in structure = homes; 5 or more units = apartments; mobile home, boat, RV, van = other (margin of '
    'error: square root of the sum of squared margins)'
)


def population_row(inputs: TownInputs) -> dict:
    """The town's population, with its margin of error. Its table has only this row."""
    [row] = inputs.census['tables'][POPULATION_TABLE]['rows']

    return row


def describe_census(census: dict) -> dict:
    """The section for a town or a county, from the file that 63_acs_towns.py writes for it."""

    def describe_row(row: dict) -> dict:
        return {
            **{field: row[field] for field in ROW_FIELDS},
            **{field: row[field] for field in OPTIONAL_ROW_FIELDS if field in row},
        }

    return {
        'year': PERIOD,
        'source': census['source_file_pattern'],
        'geo_id': census['geo_id'],
        'name': census['name'],
        'tables': {
            name: {
                'title': table['title'],
                'universe': table['universe'],
                'rows': [describe_row(row) for row in table['rows']],
            }
            for name, table in census['tables'].items()
        },
        'site_grouping': {
            'definition': GROUPING,
            'B25033_population_by_tenure': census['site_grouping_B25033_population'],
            'B25032_housing_units_by_tenure': census['site_grouping_B25032_housing_units'],
        },
    }


def list_checks(census: dict) -> list[dict]:
    return with_prefix(
        'ACS: ', [census[name] for name in ('check_population', 'check_tenure_totals', 'check_table_totals')]
    )


def census_section(inputs: TownInputs) -> dict:
    return describe_census(inputs.census)


def census_checks(inputs: TownInputs) -> list[dict]:
    return list_checks(inputs.census)
