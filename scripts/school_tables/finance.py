"""The table of school finances, `school_finance.csv`: one row for each district, year and measure.

A year is the one that a school year ends in: 2022 is 2021-22. The measures come from two state publications:

- the Taxpayers' Guide to Education Spending: total spending, enrollment, cost per student, and staffing;
- the state aid figures that each budget message comes with: each kind of aid to each district.
"""

import io
import math
import os
import re
import zipfile
from collections.abc import Iterator
from pathlib import Path
from typing import NamedTuple

import openpyxl
import pandas as pd
from openpyxl.worksheet._read_only import ReadOnlyWorksheet

# Paths under data/raw/.
GUIDES = 'njdoe_tges'
STATE_AID = 'njdoe_stateaid'
LATEST_STATE_AID = f'{STATE_AID}/FY27_GBM_District_Details.xlsx'

# The guide's yearly editions. From 2024 it is separate spreadsheets, and before that a zip of tables. Only the cost
# per student is read from the older ones.
SPREADSHEET_EDITIONS = range(2024, 2027)
ZIP_EDITIONS = range(2016, 2024)

# In a guide's older table of costs per student, the columns with an amount, how many years before the edition each
# is, and whether it is what was spent or what was budgeted.
OLD_COST_COLUMNS = (('PP11', 2, 'actual'), ('PP21', 1, 'actual'), ('PP31', 0, 'budgeted'))

# The headings of the guide's total spending table, and the measure that each is. A heading starts with its year.
SPENDING_MEASURES = {
    'Costs Total Spending': 'total_spending_usd',
    'Enrollment (ADE + Sent)': 'enrollment_ade_plus_sent',
    'Cost Per Pupil Amount': 'cost_per_pupil_usd',
}
SPENDING_HEADING = re.compile(
    r'(?P<year>\d{4}.\d{2}) (?P<measure>Costs Total Spending|Enrollment \(ADE \+ Sent\)|Cost Per Pupil Amount)'
)
COST_HEADING = re.compile(r'(?P<year>\d{4}.\d{2}) (?P<kind>Actual|Budgeted) Per Pupil')
HEADING_YEAR = re.compile(r'(?P<year>\d{4}.\d{2}) ')

# The column with a district's total aid for a year, e.g. "FY26 K-12 Aid".
TOTAL_AID_HEADING = re.compile(r'FY(?P<year>\d\d) K.12 Aid$')

# The columns before the first figure, in the table of staffing and in the state aid files.
LABEL_COLUMNS = 4

# The rows of a state aid sheet that can have data. Some sheets say that they have a million.
STATE_AID_ROWS = 700

# The codes of the districts in the table, by the county's name in lower case and the district's number.
DistrictCodes = dict[tuple[str, int], str]


class Figure(NamedTuple):
    """One row of the table."""

    district_code: str
    year: int
    measure: str
    value: float
    source_file: str
    source_locator: str


def last_year(school_year: str) -> int:
    """The year that a school year ends in, e.g. 2024 for "2023-24"."""
    match = re.search(r'(?P<century>\d\d)\d\d\D+(?P<end>\d\d)', school_year)
    if match is None:
        raise ValueError(f'not a school year: {school_year}')

    return int(match['century']) * 100 + int(match['end'])


def parse_number(cell: object) -> float | None:
    """A cell's number, or None if it has none, e.g. for "N.A."."""
    if cell is None:
        return None

    try:
        number = float(str(cell).replace(',', ''))
    except ValueError:
        return None

    return None if math.isnan(number) else number


def tidy_headings(row: tuple) -> list[str]:
    return [re.sub(r'\s+', ' ', str(cell)).strip() if cell is not None else '' for cell in row]


class GuideRow(NamedTuple):
    """One district's row in one of the guide's spreadsheets."""

    number: int
    district_code: str
    headings: list[str]
    cells: dict[str, object]


def read_guide(path: Path, first_heading: str, codes: DistrictCodes) -> Iterator[GuideRow]:
    """The rows of one of the guide's spreadsheets, below the row that has a heading starting with `first_heading`."""
    sheet = openpyxl.load_workbook(path, read_only=True, data_only=True).worksheets[0]
    headings: list[str] = []
    for number, row in enumerate(sheet.iter_rows(values_only=True), start=1):
        if not headings:
            if any(heading.startswith(first_heading) for heading in tidy_headings(row)):
                headings = tidy_headings(row)

            continue

        cells = dict(zip(headings, row, strict=False))
        district = str(cells.get('District Code', ''))
        key = (str(cells.get('County', '')).lower(), int(district) if district.isdigit() else 0)
        if key in codes:
            yield GuideRow(number, codes[key], headings, cells)


def read_total_spending(root: Path, edition: int, codes: DistrictCodes) -> Iterator[Figure]:
    source = f'{GUIDES}/{edition}/Total_Spending.xlsx'
    for row in read_guide(root / 'data/raw' / source, 'County', codes):
        for heading in row.headings:
            match = SPENDING_HEADING.match(heading)
            value = parse_number(row.cells[heading])
            if match and value is not None:
                measure = f'tges_{SPENDING_MEASURES[match["measure"]]}'
                locator = f'row {row.number}|{heading}'
                yield Figure(row.district_code, last_year(match['year']), measure, value, source, locator)


def read_staffing(root: Path, edition: int, codes: DistrictCodes) -> Iterator[Figure]:
    """Students per teacher, salaries and the like. Only the first heading of each year says which year it is."""
    [path] = (root / 'data/raw' / GUIDES / str(edition)).glob('Vital_Statistics*.xlsx')
    source = os.path.relpath(path, root / 'data/raw')
    for row in read_guide(path, 'Operating Type', codes):
        year = None
        for heading in row.headings[LABEL_COLUMNS:]:
            if match := HEADING_YEAR.match(heading):
                year = last_year(match['year'])

            value = parse_number(row.cells.get(heading))
            if heading and year and value is not None:
                measure = f'tges_vital:{HEADING_YEAR.sub("", heading, count=1)}'
                yield Figure(row.district_code, year, measure, value, source, f'row {row.number}|{heading}')


def read_costs(root: Path, edition: int, codes: DistrictCodes) -> Iterator[Figure]:
    """Each district's cost per student, from an edition that is spreadsheets."""
    source = f'{GUIDES}/{edition}/CSG1.xlsx'
    for row in read_guide(root / 'data/raw' / source, 'Operating Type', codes):
        for heading in row.headings:
            match = COST_HEADING.match(heading)
            value = parse_number(row.cells[heading])
            if match and value is not None:
                measure = f'tges_csg1_budgetary_cost_per_pupil_{match["kind"].lower()}'
                locator = f'row {row.number}|{heading}'
                yield Figure(row.district_code, last_year(match['year']), measure, value, source, locator)


def read_old_costs(root: Path, edition: int, codes: DistrictCodes) -> Iterator[Figure]:
    """Each district's cost per student, from an edition that is a zip."""
    source = f'{GUIDES}/{edition}_TGES.zip'
    with zipfile.ZipFile(root / 'data/raw' / source) as archive:
        name = next(name for name in archive.namelist() if name.upper().endswith('/CSG1.CSV'))
        table = pd.read_csv(io.BytesIO(archive.read(name)), dtype=str, encoding='cp1252')

    # The first row of the file is its headings.
    for number, row in enumerate(table.to_dict('records'), start=2):
        district = str(row['DIST'])
        key = (str(row['CONAME']).lower(), int(district) if district.isdigit() else 0)
        if key not in codes:
            continue

        for column, years_before, kind in OLD_COST_COLUMNS:
            value = parse_number(row[column])
            if value is not None:
                measure = f'tges_csg1_budgetary_cost_per_pupil_{kind}'
                locator = f'CSG1.CSV|row {number}|{column}'
                yield Figure(codes[key], edition - years_before, measure, value, source, locator)


def read_state_aid(sheet: ReadOnlyWorksheet, source: str, codes: DistrictCodes) -> Iterator[Figure]:
    """Each kind of aid for the latest year in a sheet, which also has the total for the year before."""
    headings: list[str] = []
    for number, row in enumerate(sheet.iter_rows(max_row=STATE_AID_ROWS, values_only=True), start=1):
        if not headings:
            if row and row[:2] == ('County', 'Dist'):
                headings = tidy_headings(row)

            continue

        if not row or row[0] is None or not str(row[1]).isdigit():
            continue

        key = (str(row[0]).lower(), int(row[1]))
        if key not in codes:
            continue

        totals = [heading for heading in headings if TOTAL_AID_HEADING.match(heading)]
        if len(totals) < 2:
            print('state aid file not in standard layout, skipped:', source)
            return

        last_total, total = totals[0], totals[-1]
        year = 2000 + int(TOTAL_AID_HEADING.match(total)['year'])
        for heading, cell in zip(headings[LABEL_COLUMNS:], row[LABEL_COLUMNS:], strict=False):
            value = parse_number(cell)
            if not heading or 'Difference' in heading or heading == last_total or value is None:
                continue

            measure = f'state_aid_k12:{"Total K-12 Aid" if heading == total else heading}'
            yield Figure(codes[key], year, measure, value, source, f'row {number}|{heading}')


def read_all_state_aid(root: Path, codes: DistrictCodes) -> Iterator[Figure]:
    for path in sorted((root / 'data/raw' / STATE_AID).glob('*.zip')):
        with zipfile.ZipFile(path) as archive:
            for name in archive.namelist():
                if 'detail' not in name.lower() or not name.lower().endswith('.xlsx'):
                    continue

                workbook = openpyxl.load_workbook(io.BytesIO(archive.read(name)), read_only=True, data_only=True)
                yield from read_state_aid(workbook.worksheets[0], f'{STATE_AID}/{path.name}:{name}', codes)

    workbook = openpyxl.load_workbook(root / 'data/raw' / LATEST_STATE_AID, read_only=True, data_only=True)
    yield from read_state_aid(workbook.worksheets[0], LATEST_STATE_AID, codes)


def make_finances(root: Path, districts: pd.DataFrame) -> pd.DataFrame:
    """The table of finances. `districts` is the table of districts, and others are left out."""
    codes = {
        (county.lower(), int(code[2:])): code
        for county, code in zip(districts.county, districts.district_code, strict=True)
    }

    figures: list[Figure] = []
    for edition in SPREADSHEET_EDITIONS:
        figures += read_total_spending(root, edition, codes)
        figures += read_staffing(root, edition, codes)

    for edition in ZIP_EDITIONS:
        figures += read_old_costs(root, edition, codes)

    for edition in SPREADSHEET_EDITIONS:
        figures += read_costs(root, edition, codes)

    figures += read_all_state_aid(root, codes)
    finances = pd.DataFrame(figures).drop_duplicates(['district_code', 'year', 'measure', 'source_file'])

    return finances.sort_values(['district_code', 'year', 'measure'])
