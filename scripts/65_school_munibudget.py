"""Reads the budget of each covered town's school district into data/interim/munibudget/school_<town code>.json.

A town whose older students go to a regional district has two: the second is in school_<town code>_regional.json.

  python3 -I scripts/65_school_munibudget.py

Run it in a folder made by rebuild.py. It takes, for the 2025-26 school year:

- from the state's summary of the district's budget (the User Friendly Budget, a PDF): every line of revenue and
  spending, the enrollment, and the levy of each town that the district taxes;
- from the state's Taxpayers' Guide to Education Spending (spreadsheets): the cost per student.

Nothing is estimated. An amount is taken only from the column for 2025-26.
"""

import json
import re
import subprocess
import sys
from collections import Counter
from collections.abc import Iterator
from dataclasses import dataclass
from functools import cache
from pathlib import Path

import openpyxl

sys.path.insert(0, str(Path(__file__).resolve().parent))
from covered_towns import read_covered_towns
from school_district_towns import COUNTY_DIGITS, DISTRICTS_WITHOUT_SCHOOLS, read_district_rows, read_members

SCHOOL_YEAR = '2025-26'

# The release of the Taxpayers' Guide that has SCHOOL_YEAR's budgets.
GUIDE_RELEASE = '2026'

# The guide's tables, by the number in their file names, and what the site calls each.
GUIDE_TABLES = {
    'CSG1': 'budgetary_cost_per_pupil',
    'CSG2': 'total_classroom_instruction',
    'CSG6': 'total_support_services',
    'CSG8': 'total_administration',
    'CSG10': 'total_operations_and_maintenance_of_plant',
    'CSG13': 'extracurricular_costs',
    'CSG15': 'total_equipment_cost',
}

# In the guide's tables, the row with the headings, from 0, and the column with the district's code.
GUIDE_HEADING_ROW = 2
GUIDE_CODE_COLUMN = 2

# The levy of a town that the district taxes, and the line below it that names the town.
TOWN_LEVY = re.compile(r'\(D\) Total School Levy\s+(?P<levy>[\d,]+)\s*$')
# The name is alone on its line, or beside the levy's next figure, e.g. "Mt Laurel     (B) Estimated Net Taxable ...".
TOWN_NAME = re.compile(r'^\s+(?P<town>[A-Z][A-Za-z .\-]+?)\s*(?:\([A-Z]\) .*)?$')

# A whole amount, which can be negative, but not a part of an account code.
AMOUNT = re.compile(r'(?<![\w\-])-?(?:\d{1,3}(?:,\d{3})+|\d+)(?![\w\-])')

# An account code, e.g. "10-1210", or one that stands for several, e.g. "11-1XX-100-XXX" or "10-121x".
ACCOUNT = re.compile(r'\b\d{2}-(?:121x|[0-9X]{3,4}(?:-[0-9Xx]{3}){0,2})\b')

SCHOOL_YEAR_HEADING = re.compile(r'20\d\d-\d\d')
DATE_HEADING = re.compile(r'\d\d-\d\d-20\d\d')

# The rows of the enrollment table that are kept, and a number of students, e.g. "1,081.0".
ENROLLMENT_ROW = re.compile(
    r'\s*(?P<category>On Roll Regular Full-Time|On Roll Special Ed Full-Time|On Roll Subtotal'
    r'|In Private School Placements|Sent to Other Districts (?:Regular|Special Ed)|Received)\s+(?P<values>.*)$'
)
STUDENTS = re.compile(r'\d[\d,]*\.\d')

# The columns of the tables of amounts: the last actual year, the current year, and SCHOOL_YEAR.
FEWEST_COLUMNS = 3

# An amount this far past the end of the heading before it is not in that heading's column.
CHARACTERS_PAST_HEADING = 3

LOCAL_LEVY = '10-1210'
DEBT_SERVICE_LEVY = '40-1210'
TUITION = '10-1300'

# The last line of the general fund's revenues.
GENERAL_FUND_TOTAL = 'Total Operating Budget'

# Revenues of the general fund that are not new money: savings, transfers and adjustments.
BALANCE_CODES = ('10-303', '10-307', '10-309', '10-310', '10-312', '10-317', '10-320')
BALANCE_DESCRIPTIONS = (
    'Budgeted Fund Balance',
    'Withdrawal',
    'Adjustment for Prior',
    'Actual Revenues',
    'Transfers',
)

# The longest that pdftotext may take, in seconds.
TIME_LIMIT = 120


@dataclass(frozen=True)
class District:
    """A school district, and the folder in data/raw/njdoe_ufb/ that has its budget."""

    folder: str

    # The state's code for the district, e.g. "121210", which starts with its county's two digits.
    code: str

    name: str

    # The grades it teaches, e.g. "PK-8", or nothing if it runs no schools.
    grades: str


def grade_number(grade: str) -> int:
    """A grade as a number, with preschool and kindergarten as 0."""
    return int(grade) if grade.isdigit() else 0


def has_only_older_grades(grades: str) -> bool:
    """Whether a district, such as a regional high school's, teaches no young children."""
    first, _ = grades.split('-')

    return grade_number(first) > 0


def last_grade(grades: str) -> int:
    _, last = grades.split('-')

    return grade_number(last)


def find_folder(root: Path, code: str) -> str | None:
    """The folder with a district's budget, if it was collected."""
    folder = next((root / 'data/raw/njdoe_ufb').glob(f'{code}_*'), None)

    return folder.name if folder else None


def read_districts(root: Path) -> dict[str, list[District]]:
    """The school districts that serve each covered town, by the town's code, the one for the younger grades first.

    Most towns have one. Some have their own for the younger grades and share a regional one for the older. Left out: a
    town that no district lists as a member, and a district whose budget is not collected.
    """
    rows = read_district_rows(root)

    towns = read_covered_towns(root)
    found: dict[str, list[District]] = {}
    for town in DISTRICTS_WITHOUT_SCHOOLS.keys() & towns.keys():
        code, name = DISTRICTS_WITHOUT_SCHOOLS[town]
        if folder := find_folder(root, code[COUNTY_DIGITS:]):
            found[town] = [District(folder, code, name, grades='')]

    for row in sorted(rows, key=lambda row: last_grade(row['grades'])):
        code = row['district_code']
        folder = find_folder(root, code[COUNTY_DIGITS:])
        if folder is None:
            continue

        for town in read_members(row) & towns.keys():
            districts = found.setdefault(town, [])
            district = District(folder, code, row['name'], row['grades'])

            # A town whose district runs no schools can pay this one to teach its students, without being part of it.
            # Loch Arbour does so with Ocean Township's, which the table still lists it in.
            if town in DISTRICTS_WITHOUT_SCHOOLS and not has_only_older_grades(district.grades):
                continue

            # Two districts can only be for different grades, or it would not be clear which one serves whom.
            if districts and not teaches_older_grades(district, districts[-1]):
                raise ValueError(f'{town} is in two districts: {districts[-1].name} and {district.name}')

            districts.append(district)

    return found


def teaches_older_grades(district: District, other: District) -> bool:
    """Whether a district goes on after another one's last grade.

    It can start before that: a regional high school district may also teach young children with special needs.
    """
    return not other.grades or last_grade(district.grades) > last_grade(other.grades)


def parse_number(text: str) -> float:
    return float(text.replace(',', ''))


def read_levies_by_town(text: str) -> dict[str, float]:
    """The school levy of each town that a district taxes, as its budget prints them under "Estimated Tax Rates".

    Each town's name is on a line of its own, below its levy and above its rates.
    """
    levies, levy = {}, None
    for line in text.splitlines():
        if amount := TOWN_LEVY.search(line):
            levy = parse_number(amount['levy'])
        elif levy is not None and (name := TOWN_NAME.match(line)):
            levies[name['town'].strip()] = levy
            levy = None

    return levies


def find_heading_ends(lines: list[str], heading: re.Pattern) -> list[int]:
    """Where each column's heading ends, on the first line with headings for several years."""
    for line in lines:
        ends = [match.end() for match in heading.finditer(line)]
        if len(ends) >= FEWEST_COLUMNS:
            return ends

    return []


def read_amounts(lines: list[str], page: int) -> Iterator[dict]:
    """The lines of a table of revenues or spending that have an amount for SCHOOL_YEAR."""
    ends = find_heading_ends(lines, SCHOOL_YEAR_HEADING)
    if not ends:
        return

    _, previous_end, column_end = ends[:FEWEST_COLUMNS]
    for line in lines:
        amounts = list(AMOUNT.finditer(line))
        in_column = [match for match in amounts if match.end() >= previous_end + CHARACTERS_PAST_HEADING]
        if not in_column:
            continue

        account = ACCOUNT.search(line)
        before = line[: account.start() if account else amounts[0].start()]

        # Text further left, after a gap, is the heading of a group of lines.
        description = re.split(r'\s{2,}', before.strip())[-1]
        if description.startswith('Generated'):
            continue

        nearest = min(in_column, key=lambda match: abs(match.end() - column_end))
        yield {
            'description': description,
            'account': account[0] if account else None,
            'amount_2025_26': parse_number(nearest[0]),
            'page': page,
        }


def read_enrollment(lines: list[str], page: int) -> Iterator[dict]:
    """The rows of the enrollment table, with a value or a blank for each of its dates."""
    ends = find_heading_ends(lines, DATE_HEADING)
    for line in lines:
        row = ENROLLMENT_ROW.match(line)
        if not row:
            continue

        if not ends:
            raise ValueError(f'page {page}: the enrollment table has no dates')

        values = [parse_number(value) for value in STUDENTS.findall(row['values'])]
        if len(values) < len(ends):
            # A cell is blank, so each value goes in the column whose heading it is nearest to.
            by_column = {
                min(range(len(ends)), key=lambda column: abs(ends[column] - match.end())): parse_number(match[0])
                for match in STUDENTS.finditer(line)
            }
            values = [by_column.get(column) for column in range(len(ends))]

        yield {'category': row['category'], 'values': values, 'page': page}


def categorize_revenue(line: dict, fund: str) -> str | None:
    """What the site groups a revenue with. None for a total, whose parts are counted instead."""
    account, description = line['account'] or '', line['description']

    # "Total Tuition" is a line of its own: the budget does not print its parts.
    if description.startswith('Total') and description != 'Total Tuition':
        return None

    if fund == 'special':
        return 'special_revenue_fund'

    if fund == 'debt':
        return 'debt_service_fund_local_tax_levy' if account == DEBT_SERVICE_LEVY else 'debt_service_fund'

    if account == LOCAL_LEVY:
        return 'local_tax_levy'

    if account == TUITION:
        return 'tuition'

    if account in BALANCE_CODES or description.startswith(BALANCE_DESCRIPTIONS):
        return 'fund_balance_and_other_sources'

    groups = {'10-1': 'other_local', '10-3': 'state_aid', '10-4': 'federal'}

    return groups.get(account[:4], 'other')


def add_funds(lines: list[dict]) -> list[dict]:
    """The revenues with the fund that each is in, and its group on the site.

    The budget lists the general fund first, and then the special revenue and debt service funds. Lines without a code
    are in the same fund as the line above.
    """
    fund = 'general'
    revenues = []
    for line in lines:
        account = line['account'] or ''
        if account.startswith('20-'):
            fund = 'special'
        elif account.startswith('40-'):
            fund = 'debt'

        revenues.append({**line, 'fund': fund, 'site_group': categorize_revenue(line, fund)})
        if line['description'] == GENERAL_FUND_TOTAL:
            fund = 'special'

    return revenues


@cache
def read_guide_table(root: Path, table: str) -> list[tuple]:
    """Every row of one of the guide's tables."""
    path = root / 'data/raw/njdoe_tges' / GUIDE_RELEASE / f'{table}.xlsx'
    workbook = openpyxl.load_workbook(path, read_only=True, data_only=True)

    return list(workbook[workbook.sheetnames[0]].iter_rows(values_only=True))


# What the guide has for a year that a district did not report, such as the years before a new district began.
NOT_REPORTED = 'N.R.'


def describe_costs(rows: list[tuple], table: str, code: str) -> dict | None:
    """A district's row in one of the guide's tables: its cost per student, and part of all costs, in each year
    that it reported."""

    def is_district(row: tuple) -> bool:
        return bool(row) and str(row[GUIDE_CODE_COLUMN]).strip().zfill(4) == code

    number, row = next(((number, row) for number, row in enumerate(rows, start=1) if is_district(row)), (None, None))
    if row is None:
        return None

    headings = [re.sub(r'\s+', ' ', str(cell or '')).strip() for cell in rows[GUIDE_HEADING_ROW]]
    amounts, shares = {}, {}
    for heading, value in zip(headings, row, strict=False):
        # Each heading starts with its school year, e.g. "2023-24 Actual Per Pupil Amount".
        year = heading.split(' ')[0]
        if 'Per Pupil Amount' in heading and value != NOT_REPORTED:
            amounts[year] = {'label': heading, 'value': value}

        if '% of Budgetary Cost' in heading and value not in (None, 'N.A.', NOT_REPORTED):
            shares[year] = value

    return {
        'tges_group': row[0],
        'file': f'njdoe_tges/{GUIDE_RELEASE}/{table}.xlsx',
        'row': number,
        'per_pupil': amounts,
        **({'share_of_budgetary_cost': shares} if shares else {}),
    }


def read_costs_per_student(root: Path, code: str) -> dict[str, dict]:
    """A district's costs per student, by the site's name for each. Those that the guide does not give are left out."""
    costs = {name: describe_costs(read_guide_table(root, table), table, code) for table, name in GUIDE_TABLES.items()}

    return {name: cost for name, cost in costs.items() if cost}


def find_amount(revenues: list[dict], field: str, value: str) -> float | None:
    """The amount of the first revenue whose field has a value."""
    return next((line['amount_2025_26'] for line in revenues if line[field] == value), None)


def read_budget(text: str) -> dict:
    """What the site needs from the text of a district's budget."""
    revenues, spending, enrollment = [], [], []
    for number, page in enumerate(text.split('\f'), start=1):
        lines = page.split('\n')
        if 'Advertised Revenues' in page:
            revenues += read_amounts(lines, number)
        elif 'Advertised Appropriations' in page:
            spending += read_amounts(lines, number)
        elif 'Advertised Enrollments' in page:
            enrollment += read_enrollment(lines, number)

    revenues = add_funds(revenues)
    general_fund = Counter()
    for line in revenues:
        if line['fund'] == 'general' and line['site_group']:
            general_fund[line['site_group']] += line['amount_2025_26']

    # A district that merged with another can have a second line, "Local Tax Levy-Premerger Debt", with the same account.
    debt_service_levy = sum(line['amount_2025_26'] or 0 for line in revenues if line['account'] == DEBT_SERVICE_LEVY)

    return {
        'revenue_lines': revenues,
        'appropriation_lines': spending,
        'advertised_enrollment_rows': enrollment,
        'local_levy_in_ufb': general_fund['local_tax_levy'] + debt_service_levy,
        'local_levy_general_fund': general_fund.get('local_tax_levy'),
        'local_levy_debt_service': debt_service_levy,
        'general_fund_summary': {group: round(amount, 2) for group, amount in general_fund.items()},
        'general_fund_total_printed': find_amount(revenues, 'description', GENERAL_FUND_TOTAL),
        'general_fund_lines_sum': round(sum(general_fund.values()), 2),
    }


def read_district(root: Path, town: str, district: District) -> dict:
    """What the site needs about one of a town's districts."""
    source = f'njdoe_ufb/{district.folder}/UFB_{SCHOOL_YEAR}.pdf'
    text = subprocess.run(
        ['pdftotext', '-layout', root / 'data/raw' / source, '-'],
        capture_output=True,
        text=True,
        check=True,
        timeout=TIME_LIMIT,
    ).stdout

    return {
        'levies_by_town': read_levies_by_town(text),
        'muni_code': town,
        'district': district.name,
        'district_code': district.code,
        'grades': district.grades or None,
        'school_year': SCHOOL_YEAR,
        'source_file': f'{source} (NJDOE school User Friendly Budget Summary, text layer, generated October 2025)',
        **read_budget(text),
        'tges_2025_26': read_costs_per_student(root, district.code[COUNTY_DIGITS:]),
    }


def main() -> None:
    root = Path.cwd()
    results = root / 'data/interim/munibudget'
    results.mkdir(parents=True, exist_ok=True)
    for town, districts in read_districts(root).items():
        for district, suffix in zip(districts, ('', '_regional'), strict=False):
            budget = read_district(root, town, district)
            (results / f'school_{town}{suffix}.json').write_text(json.dumps(budget, indent=1))
            print(
                f'{town} {district.name}: {len(budget["revenue_lines"])} revenues, '
                f'{len(budget["appropriation_lines"])} spending lines, levy {budget["local_levy_in_ufb"]:,.0f}'
            )


if __name__ == '__main__':
    main()
