"""The state's Abstract of Ratables: a spreadsheet for each county and year, with the property tax of every town.

Published by the New Jersey Division of Taxation. Each town has a row, and a row below them has the county's totals.
Columns are by number, from 0, because their headings are spread over several rows.
"""

from pathlib import Path

import openpyxl

# The years that are read, where the state has published them.
YEARS = (2024, 2025, 2026)

TOWN_CODE_COLUMN = 0
TOWN_NAME_COLUMN = 1
NET_TAXABLE_VALUE = 8
EQUALIZED_VALUE = 15
COUNTY_LEVY = 21

# State aid to the town that pays part of its county levy, so its taxpayers do not. Few towns have any.
STATE_AID_FOR_COUNTY_LEVY = 22

COUNTY_LIBRARY = 24
COUNTY_HEALTH = 25
COUNTY_OPEN_SPACE = 26

# State aid that makes up for a tax on business equipment that towns lost. The levy for schools in the Abstract is what
# is left after it. Mostly cities have any.
STATE_AID_FOR_SCHOOLS = 65

# The county's taxable value is more than this, which tells its totals from a row of notes or subtotals.
LEAST_COUNTY_VALUE = 1_000_000


def abstract_path(county: str, year: int) -> str:
    """The file's path in data/raw/. Cape May County's name has no space there."""
    return f'nj_taxation/abstract_of_ratables/{county.replace(" ", "")}{year}.xlsx'


def read_abstract(root: Path, county: str, year: int) -> list[tuple] | None:
    """Every row of a county's file. None if it was not collected, as Essex County's for 2026 (docs/gaps.md, G-7)."""
    path = root / 'data/raw' / abstract_path(county, year)
    if not path.exists():
        print(f'{abstract_path(county, year)} is not collected')

        return None

    workbook = openpyxl.load_workbook(path, read_only=True, data_only=True)

    return list(workbook[workbook.sheetnames[0]].iter_rows(values_only=True))


def find_town_rows(rows: list[tuple]) -> dict[str, tuple[int, tuple]]:
    """Each town's row and its number in the spreadsheet, by the Division of Taxation's code for the town."""
    return {
        str(row[TOWN_CODE_COLUMN]).strip(): (number, row)
        for number, row in enumerate(rows, start=1)
        if row and str(row[TOWN_CODE_COLUMN]).strip().isdigit()
    }


def find_total_row(rows: list[tuple]) -> tuple[int, tuple]:
    """The row with the county's totals, and its number: the first with values but no town."""

    def is_total(row: tuple) -> bool:
        has_town = row[TOWN_CODE_COLUMN] or row[TOWN_NAME_COLUMN]
        values = row[NET_TAXABLE_VALUE], row[EQUALIZED_VALUE]
        has_values = all(isinstance(value, (int, float)) for value in values)

        return not has_town and has_values and row[NET_TAXABLE_VALUE] > LEAST_COUNTY_VALUE

    return next((number, row) for number, row in enumerate(rows, start=1) if is_total(row))
