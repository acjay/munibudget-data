"""The table of school districts, `school_districts.csv`: each district's name, grades and member towns.

The names and grades come from the state's School Performance Reports. No source lists every district's members, so they
are found in two ways, and `membership_basis` says which:

- a regional district's, from the Division of Local Government Services' Regional School Reports, which divide its debt
  among its towns;
- another district's, from its name, if that is also the name of one town in its county.

A district whose members are not found has none in the table.
"""

import difflib
import re
from pathlib import Path
from typing import NamedTuple

import openpyxl
import pandas as pd
import xlrd

# Paths under data/raw/.
PERFORMANCE_REPORTS = 'njdoe_spr/2024-2025/Database_DistrictStateDetail.xlsx'
REGIONAL_REPORTS = 'dlgs/budgets/2027%20Regional%20School%20Reports.xls'

# The performance reports for the same year, as 18_spr_extract.py writes them.
OUTCOMES = 'data/interim/spr_2024-2025.csv'

REGIONAL_BASIS = '2027 Regional School Reports (code(apportionment share by average valuation))'
NAME_BASIS = 'district name matches municipality name (single-municipality district)'

# The regional reports' first row with data, and the columns of a town's code and its share of the district's debt.
FIRST_REGIONAL_ROW = 7
CODE_COLUMN = 1
SHARE_COLUMN = 3

# How alike two districts' names must be, from 0 to 1, to be taken as the same district.
LEAST_LIKENESS = 0.6

# Words in a district's name that do not tell which place it is in.
DISTRICT_WORDS = re.compile(
    r'\b(?:public schools?|school district|district|schools?|board of education|boe|city|borough|boro|township|twp|town'
    r'|village|elementary|consolidated|k 8|the)\b'
)
TOWN_KINDS = re.compile(r'\b(?:city|borough|township|town|village)\b')

# "Township of Ocean", with the kind before the name.
KIND_FIRST = re.compile(r'^(?P<kind>township|borough|city|town|village) of (?P<name>.*)$')

# How a district's name says which kind of town it is in, for two towns that share a name.
KINDS_IN_DISTRICT_NAMES = {
    'borough': re.compile(r'\b(?:borough|boro)\b'),
    'township': re.compile(r'\b(?:township|twp)\b'),
    'city': re.compile(r'\bcity\b'),
    'town': re.compile(r'\btown\b'),
    'village': re.compile(r'\bvillage\b'),
}


class Member(NamedTuple):
    """A town in a regional district, and its share of the district's debt, from 0 to 1."""

    code: str
    share: float


def tidy_spaces(text: str) -> str:
    return re.sub(r'\s+', ' ', text).strip()


def normalize(name: str) -> str:
    """A name in lower case, without periods and hyphens, and with "St." and "Mt." spelled out."""
    plain = tidy_spaces(name.lower().replace('.', '').replace('-', ' '))
    plain = re.sub(r'\bst\b', 'saint', plain)

    return re.sub(r'\bmt\b', 'mount', plain)


def place_in_district_name(name: str) -> str:
    """The part of a district's name that tells where it is, e.g. "ocean" for "Township of Ocean School District"."""
    in_order = KIND_FIRST.sub(lambda match: f'{match["name"]} {match["kind"]}', normalize(name))

    return tidy_spaces(DISTRICT_WORDS.sub(' ', in_order))


def place_in_town_name(name: str) -> str:
    """A town's name without its kind, e.g. "ocean" for "Ocean Township"."""
    return tidy_spaces(TOWN_KINDS.sub(' ', normalize(name)))


def read_names(root: Path) -> pd.DataFrame:
    """Each district's code, name and county, from the performance reports. The state's own totals are left out."""
    workbook = openpyxl.load_workbook(root / 'data/raw' / PERFORMANCE_REPORTS, read_only=True, data_only=True)
    rows = list(workbook['HeaderContact'].iter_rows(values_only=True))
    heading = next(number for number, row in enumerate(rows) if row and row[0] == 'CountyCode')

    reports = pd.DataFrame(rows[heading + 1 :], columns=[str(cell) for cell in rows[heading]])
    reports = reports.dropna(subset=['CountyCode'])
    reports = reports[reports.CountyCode.astype(str).str.fullmatch(r'\d+')]

    return pd.DataFrame(
        {
            'district_code': reports.CountyCode.astype(str).str.zfill(2)
            + reports.DistrictCode.astype(str).str.zfill(4),
            'name': reports.DistrictName,
            'county': reports.CountyName,
        }
    )


def describe_grades(enrollment: pd.DataFrame) -> str:
    """The first and last grades with students, e.g. "PK-8", from a district's rows in grade order."""
    names = {'GradePK': 'PK', 'GradeKG': 'K'}
    grades = [
        names.get(measure, measure.removeprefix('Grade').lstrip('0'))
        for measure in enrollment[enrollment.students > 0].measure
    ]

    return f'{grades[0]}-{grades[-1]}' if grades else ''


def read_grades(root: Path) -> dict[str, str]:
    """The grades that each district teaches, by its code."""
    outcomes = pd.read_csv(root / OUTCOMES, dtype=str)
    enrollment = outcomes[(outcomes.sheet == 'EnrollmentTrendsbyGrade') & outcomes.measure.str.startswith('Grade')]
    enrollment = enrollment.assign(
        students=pd.to_numeric(enrollment.value, errors='coerce'),
        district_code=enrollment.county_code.str.zfill(2) + enrollment.district_code4.str.zfill(4),
    )

    return {code: describe_grades(rows) for code, rows in enrollment.groupby('district_code')}


def read_regional_members(root: Path) -> dict[tuple[str, str], list[Member]]:
    """Each regional district's towns, by the county and name that the regional reports give it."""
    sheet = xlrd.open_workbook(root / 'data/raw' / REGIONAL_REPORTS).sheet_by_index(0)
    members: dict[tuple[str, str], list[Member]] = {}
    county = district = None
    for number in range(FIRST_REGIONAL_ROW, sheet.nrows):
        row = sheet.row_values(number)
        label = str(row[0]).strip()
        if not label or label == '-':
            continue

        code = str(row[CODE_COLUMN]).strip()
        if label.endswith('COUNTY'):
            county = label.title().replace(' County', '')
        elif re.fullmatch(r'\d{4}', code) and district:
            members.setdefault((county, district), []).append(Member(code, row[SHARE_COLUMN]))
        elif not code and not label.upper().startswith(('TOTAL', 'DATA')):
            district = label

    return members


def add_regional_members(districts: pd.DataFrame, root: Path) -> None:
    """Fill in the members of the regional districts, which the two sources name differently."""
    unmatched = []
    regional = read_regional_members(root)
    for (county, name), members in regional.items():
        in_county = districts[districts.county.str.lower() == county.lower()]
        rows = {place_in_district_name(candidate): row for row, candidate in in_county.name.items()}
        closest = difflib.get_close_matches(place_in_district_name(name), list(rows), n=1, cutoff=LEAST_LIKENESS)
        if not closest:
            unmatched.append((county, name))
            continue

        row = rows[closest[0]]
        districts.at[row, 'member_munis'] = ';'.join(f'{member.code}({member.share:.3f})' for member in members)
        districts.at[row, 'membership_basis'] = REGIONAL_BASIS

    print('regional report districts', len(regional), 'unmatched', unmatched)


def add_members_by_name(districts: pd.DataFrame, towns: pd.DataFrame) -> None:
    """Fill in the town of each district that has none yet and is named for one."""
    places = towns.name.map(place_in_town_name)
    for row, district in districts[districts.member_munis == ''].iterrows():
        normalized = normalize(district['name'])
        matches = towns[
            (towns.county.str.lower() == district.county.lower()) & (places == place_in_district_name(district['name']))
        ]

        # Two towns in a county can share a name, such as Berlin Borough and Berlin Township.
        kind = next((kind for kind, pattern in KINDS_IN_DISTRICT_NAMES.items() if pattern.search(normalized)), None)
        if len(matches) > 1 and kind:
            matches = matches[matches.name.str.lower().str.contains(rf'\b{kind}\b', regex=True)]

        if len(matches) == 1 and 'charter' not in normalized:
            districts.at[row, 'member_munis'] = matches.muni_code.iloc[0]
            districts.at[row, 'membership_basis'] = NAME_BASIS


def make_districts(root: Path, towns: pd.DataFrame) -> pd.DataFrame:
    """The table of districts. `towns` is municipalities.csv."""
    districts = read_names(root).assign(member_munis='', membership_basis='')
    add_regional_members(districts, root)
    add_members_by_name(districts, towns)

    return pd.DataFrame(
        {
            'district_code': districts.district_code,
            'name': districts.name,
            'grades': districts.district_code.map(read_grades(root)).fillna(''),
            'member_munis': districts.member_munis,
            'county': districts.county,
            'membership_basis': districts.membership_basis,
            'source_file': f'{PERFORMANCE_REPORTS}; {REGIONAL_REPORTS.replace("%20", " ")}',
            'source_locator': 'HeaderContact (codes, names); EnrollmentTrendsbyGrade 2024-25 (grades with '
            'enrollment>0); Regional School Reports (membership)',
        }
    )
