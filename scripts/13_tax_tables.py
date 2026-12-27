"""Makes the table of tax levies, and the first rows of the tables of property values and average tax bills.

  python3 -I scripts/13_tax_tables.py

Run it in a folder made by rebuild.py. Each county board of taxation's Abstract of Ratables gives each town's taxable
property and the levy it pays for each purpose. The script reads it from two publishers:

- for 2016 to 2022, the Division of Local Government Services (DLGS), in one workbook for the state each year;
- from 2023, the Division of Taxation, in one workbook for each county and year.

It writes data/tidy/tax_levies.csv, and two files that 14_class_ratables_avgres.py adds to: ratables_base.csv and
avg_residential_dlgs.csv, in data/interim/.
"""

import math
import re
import sys
from collections.abc import Iterator
from pathlib import Path
from typing import NamedTuple

import pandas as pd
import xlrd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from town_names import COUNTIES, NamedPlace, find_town, read_code

RAW = Path('data/raw')
TABLES = Path('data/tidy')
INTERIM = Path('data/interim')

DLGS_YEARS = range(2016, 2023)
TAXATION_YEARS = range(2023, 2027)


class Column(NamedTuple):
    """Where a figure is in the two publishers' workbooks."""

    # How the column's heading starts in DLGS's, and words that a heading must not have.
    heading: str
    excluded: tuple[str, ...]

    # The column in Taxation's, from 0.
    number: int


# The parts of the levy.
LEVIES = {
    'county': Column('Net County Taxes Apportioned Less State Aid', (), 23),
    'county_library': Column('Net County Library', (), 24),
    'county_health': Column('Net County Health', (), 25),
    'county_open_space': Column('Net County Open Space', (), 26),
    'local_school': Column('District School', (), 27),
    'regional_school': Column('Reg. Consol', (), 28),
    'type1_school_municipal_budget': Column('Local School', (), 29),
    'municipal': Column('Municipal Budget', ('State Aid', 'BPP Aid'), 30),
    'municipal_open_space': Column('Municipal Open Space', (), 31),
    'library': Column('Municipal Library', (), 32),
}
VALUES = {
    'net_taxable': Column('Net Taxable Value  ', ('Land',), 8),
    'equalized_value': Column('Net Valuation For County', (), 15),
    'equalization_ratio': Column('County Equalization Ratio', (), 10),
    'land_value': Column('Land Value', (), 2),
    'improvement_value': Column('Improvement Value', (), 3),
}
TAX_RATE = Column('General Tax Rate', (), 9)
TOTAL_LEVY = Column('Total Levy on Which', (), 33)

# What the abstract itself calls the columns of VALUES, for a figure's locator.
VALUE_LOCATORS = {
    'net_taxable': 'col 6',
    'equalized_value': 'col 11',
    'equalization_ratio': 'col 8 (percent; x100 if source cell was a fraction <2)',
    'land_value': 'col 1a',
    'improvement_value': 'col 1b',
}

# The rows, from 0, of DLGS's headings, and of the first town in Taxation's workbooks.
ABSTRACT_HEADINGS = 2
SUMMARY_HEADINGS = 1
DISTRICT_HEADINGS = 1
TAXATION_FIRST_ROW = 5

# The columns of Taxation's list of special tax districts, which is beside the towns, with rows of its own.
DISTRICT_TOWN, DISTRICT_NAME, DISTRICT_VALUE, DISTRICT_LEVY, DISTRICT_RATE = range(88, 93)

# DLGS gives the ratio of assessed to market value as a percentage in some cells and a fraction in others. No town's
# ratio is as low as 2%.
LARGEST_FRACTION = 2

# How far the parts of a levy may be from its total, as a fraction of it.
LEVY_TOLERANCE = 0.002

# How much of a heading a locator quotes.
LEVY_HEADING_LENGTH = 40
AVERAGE_HEADING_LENGTH = 30

# The county whose list for 2022 has the number of properties in the column for the districts' property value, and that
# value in the column for the levy.
SHIFTED_DISTRICTS = (2022, 'Warren')

# Names in the lists of districts that could be either of two towns, by county. The state has called this one Chester
# Township and Chester Borough in different years (docs/gaps.md, G-59).
UNCLEAR_TOWNS = {('Morris', 'chester'): '1407'}

RATE_NOTES = {
    'district': 'published rate per $100 (special district)',
    'total': 'published general tax rate per $100; levy = published total levy (sum of components)',
    'part': 'computed: levy / net_taxable * 100',
}


class LevyRow(NamedTuple):
    """A row of tax_levies.csv."""

    muni_code: str
    year: int
    component: str
    rate: float
    levy: float
    special_district_ratables: float
    source_file: str
    source_locator: str
    rate_note: str


class ValueRow(NamedTuple):
    """A row of ratables_base.csv."""

    muni_code: str
    year: int
    property_class: str
    parcel_count: float
    assessed_value: float
    source_file: str
    source_locator: str


class AverageRow(NamedTuple):
    """A row of avg_residential_dlgs.csv."""

    muni_code: str
    year: int
    avg_assessed_value: float
    avg_tax_bill: float
    source_file: str
    source_locator: str


class Figure(NamedTuple):
    amount: float

    # Where it is in its row.
    locator: str


class TownTaxes(NamedTuple):
    """One town's row of an abstract."""

    muni_code: str
    year: int
    source_file: str

    # Where the row is.
    locator: str

    values: dict[str, Figure]
    levies: dict[str, Figure]
    rate: float
    total: Figure


class District(NamedTuple):
    """One row of a list of special tax districts, such as fire districts, which tax only part of a town."""

    county: str

    # The town's name as listed.
    town: str

    name: str
    value: float
    levy: float
    rate: float
    source_file: str
    locator: str


class Towns(NamedTuple):
    """The codes of every town, to find it by."""

    codes: set[str]
    by_tax_code: dict[str, str]
    places: list[NamedPlace]


def read_towns() -> Towns:
    towns = pd.read_csv(TABLES / 'municipalities.csv', dtype=str)

    return Towns(
        codes=set(towns.muni_code),
        by_tax_code=dict(zip(towns.tax_cd_code, towns.muni_code, strict=True)),
        places=[NamedPlace(*town) for town in zip(towns.muni_code, towns.county, towns.name, strict=True)],
    )


def parse_number(cell: object) -> float:
    """A cell's number, or NaN if it is empty or has words, such as "no data"."""
    try:
        return float(cell)
    except (TypeError, ValueError):
        return math.nan


def find_column(headings: list[str], column: Column) -> int:
    """The one column whose heading fits. Raises ValueError if there is not exactly one."""
    fitting = [
        number
        for number, heading in enumerate(headings)
        if heading.lower().startswith(column.heading.lower())
        and not any(words.lower() in heading.lower() for words in column.excluded)
    ]
    if len(fitting) != 1:
        raise ValueError(f'{len(fitting)} columns have the heading {column.heading!r}')

    return fitting[0]


def read_headings(sheet: xlrd.sheet.Sheet, row: int) -> list[str]:
    return [str(cell).strip() for cell in sheet.row_values(row)]


def to_percent(ratio: float) -> float:
    return ratio * 100 if 0 < ratio < LARGEST_FRACTION else ratio


def read_dlgs_abstract(year: int, towns: Towns) -> Iterator[TownTaxes]:
    """Every town's row of the state's abstract for a year up to 2022."""
    source_file = f'dlgs/property_tax/{year % 100}abstract.xls'
    sheet = xlrd.open_workbook(RAW / source_file).sheet_by_name('Abstracts')
    headings = read_headings(sheet, ABSTRACT_HEADINGS)
    levy_columns = {name: find_column(headings, column) for name, column in LEVIES.items()}
    value_columns = {name: find_column(headings, column) for name, column in VALUES.items()}
    rate_column, total_column = find_column(headings, TAX_RATE), find_column(headings, TOTAL_LEVY)

    for number in range(ABSTRACT_HEADINGS + 1, sheet.nrows):
        cells = sheet.row_values(number)
        code = str(cells[0]).strip()
        if not re.fullmatch(r'\d{4}', code):
            continue

        if code not in towns.codes:
            print(f'{year}: no town has the code {code}')
            continue

        values = {
            name: Figure(parse_number(cells[column]), VALUE_LOCATORS[name]) for name, column in value_columns.items()
        }
        ratio = values['equalization_ratio']
        values['equalization_ratio'] = ratio._replace(amount=to_percent(ratio.amount))

        yield TownTaxes(
            muni_code=code,
            year=year,
            source_file=source_file,
            locator=f'{source_file}|Abstracts|row {number + 1}',
            values=values,
            levies={
                name: Figure(parse_number(cells[column]), headings[column][:LEVY_HEADING_LENGTH])
                for name, column in levy_columns.items()
            },
            rate=parse_number(cells[rate_column]),
            total=Figure(
                parse_number(cells[total_column]),
                'published general tax rate + total levy (for checks; not a component)',
            ),
        )


def read_dlgs_districts(year: int) -> Iterator[District]:
    """The state's list of special tax districts for a year up to 2022."""
    source_file = f'dlgs/property_tax/{year % 100}abstract.xls'
    sheet = xlrd.open_workbook(RAW / source_file).sheet_by_name('Taxing Districts')
    for number in range(DISTRICT_HEADINGS + 1, sheet.nrows):
        county, town, name, value, levy, rate = sheet.row_values(number)[:6]
        county = str(county).strip()
        if not county:
            continue

        locator = f'Taxing Districts|row {number + 1}|rate=col Tax Rate, levy=Budget, ratables in notes'
        if (year, county) == SHIFTED_DISTRICTS:
            value, levy = levy, None
            locator = (
                f'Taxing Districts|row {number + 1}|rate=col Tax Rate, ratables=Budget (misplaced in this county), levy '
                'not given'
            )

        yield District(
            county=county,
            town=str(town).strip(),
            name=str(name).strip(),
            value=parse_number(value),
            levy=parse_number(levy),
            rate=parse_number(rate),
            source_file=source_file,
            locator=locator,
        )


def read_dlgs_averages(year: int, towns: Towns) -> Iterator[AverageRow]:
    """Every town's average home value and tax bill, from the state's tax summary for a year up to 2022."""
    source_file = f'dlgs/property_tax/{year % 100}taxes.xls'
    sheet = xlrd.open_workbook(RAW / source_file).sheet_by_name('Municipal Tax Summary')
    headings = read_headings(sheet, SUMMARY_HEADINGS)
    value_column, tax_column = (
        next(number for number, heading in enumerate(headings) if heading.startswith(start))
        for start in ('Average Residential Property Value', 'Average Total Property Taxes')
    )
    quoted = ' / '.join(headings[column][:AVERAGE_HEADING_LENGTH] for column in (value_column, tax_column))

    for number in range(SUMMARY_HEADINGS + 1, sheet.nrows):
        cells = sheet.row_values(number)
        code = str(cells[0]).strip()
        if code in towns.codes:
            yield AverageRow(
                muni_code=code,
                year=year,
                avg_assessed_value=parse_number(cells[value_column]),
                avg_tax_bill=parse_number(cells[tax_column]),
                source_file=source_file,
                source_locator=f'Municipal Tax Summary|row {number + 1}|{quoted}',
            )


def read_taxation_abstract(sheet: pd.DataFrame, source_file: str, year: int, towns: Towns) -> Iterator[TownTaxes]:
    """Every town's row of a county's abstract for a year from 2023. Raises ValueError if the columns have moved."""
    for column in (VALUES['net_taxable'], TAX_RATE):
        heading = ' '.join(str(cell) for cell in sheet.iloc[1:TAXATION_FIRST_ROW, column.number])
        if column.heading.strip() not in heading:
            raise ValueError(f'{source_file}: column {column.number} is not {column.heading.strip()!r}')

    for number in range(TAXATION_FIRST_ROW, len(sheet)):
        cells = sheet.iloc[number]
        muni_code = towns.by_tax_code.get(read_code(cells[0]))
        if muni_code is None:
            continue

        def read_figures(columns: dict[str, Column], cells: pd.Series = cells) -> dict[str, Figure]:
            return {
                name: Figure(parse_number(cells[column.number]), f'col index {column.number}')
                for name, column in columns.items()
            }

        yield TownTaxes(
            muni_code=muni_code,
            year=year,
            source_file=source_file,
            locator=f'{source_file}|row {number + 1}',
            values=read_figures(VALUES),
            levies=read_figures(LEVIES),
            rate=parse_number(cells[TAX_RATE.number]),
            total=Figure(
                parse_number(cells[TOTAL_LEVY.number]),
                f'col index {TAX_RATE.number} (published general rate), {TOTAL_LEVY.number} (total levy); not a component',
            ),
        )


def read_taxation_districts(sheet: pd.DataFrame, source_file: str, county: str) -> Iterator[District]:
    """The list of special tax districts in a county's abstract for a year from 2023, if it has one."""
    if sheet.shape[1] <= DISTRICT_RATE:
        return

    town = ''
    for number in range(TAXATION_FIRST_ROW, len(sheet)):
        cells = sheet.iloc[number]
        name = cells[DISTRICT_NAME]
        if not isinstance(name, str) or not name.strip():
            continue

        # Some lists name a town only on the first of its rows.
        if isinstance(cells[DISTRICT_TOWN], str):
            listed_town = cells[DISTRICT_TOWN].strip()

            # Asterisks stand for a district without figures.
            if not listed_town.strip('*'):
                continue

            town = listed_town

        yield District(
            county=county,
            town=town,
            name=name.strip(),
            value=parse_number(cells[DISTRICT_VALUE]),
            levy=parse_number(cells[DISTRICT_LEVY]),
            rate=parse_number(cells[DISTRICT_RATE]),
            source_file=source_file,
            locator=(
                f'{source_file}|row {number + 1}|cols {DISTRICT_TOWN}-{DISTRICT_RATE} (rate=col {DISTRICT_RATE}, '
                f'levy=Budget col {DISTRICT_LEVY})'
            ),
        )


def make_value_rows(taxes: TownTaxes) -> list[ValueRow]:
    return [
        ValueRow(
            muni_code=taxes.muni_code,
            year=taxes.year,
            property_class=name,
            parcel_count=math.nan,
            assessed_value=figure.amount,
            source_file=taxes.source_file,
            source_locator=f'{taxes.locator}|{figure.locator}',
        )
        for name, figure in taxes.values.items()
    ]


def make_levy_rows(taxes: TownTaxes) -> list[LevyRow]:
    """A row for each part of the town's levy, with the tax rate that raises it, and one for the total."""
    net_taxable = taxes.values['net_taxable'].amount
    parts = {name: figure for name, figure in taxes.levies.items() if figure.amount and not math.isnan(figure.amount)}
    part_sum = sum(figure.amount for figure in parts.values())
    total = taxes.total.amount
    if total and abs(part_sum - total) / total > LEVY_TOLERANCE:
        print(f'{taxes.year}: the parts of the levy of {taxes.muni_code} add up to {part_sum:,.0f}, not {total:,.0f}')

    def make_row(component: str, rate: float, figure: Figure, note: str) -> LevyRow:
        return LevyRow(
            muni_code=taxes.muni_code,
            year=taxes.year,
            component=component,
            rate=rate,
            levy=figure.amount,
            special_district_ratables=math.nan,
            source_file=taxes.source_file,
            source_locator=f'{taxes.locator}|{figure.locator}',
            rate_note=RATE_NOTES[note],
        )

    return [
        *(
            make_row(name, figure.amount / net_taxable * 100 if net_taxable else math.nan, figure, 'part')
            for name, figure in parts.items()
        ),
        make_row('total_general', taxes.rate, taxes.total, 'total'),
    ]


def find_district_town(county: str, listed_name: str, towns: Towns) -> str:
    """The code of a district's town. Raises ValueError if it is not clear which town the list means.

    The list may put a number before the town's name, "City of", or a part of the town after a dash.
    """
    name = re.sub(r'^\d{2,4}\s+', '', listed_name)
    name = re.sub(r'^city of\s+', '', name, flags=re.IGNORECASE)
    name = re.sub(r'\s+-\s+.*$', '', name)
    code = UNCLEAR_TOWNS.get((county, name.lower())) or find_town(name, county, towns.places)
    if code is None:
        raise ValueError(f'no town in {county} is clearly {listed_name!r}')

    return code


# A district that is listed by its number alone, e.g. "#1".
BARE_NUMBER = re.compile(r'#\d+')


def is_fire_district(name: str) -> bool:
    """Whether a district pays for fire protection, from its name.

    Most names start with "Fire" or a code such as "F01". Some lists put a number first, e.g. "01 Fire District".
    Cumberland County's lists for 2022 to 2025 have only a number, e.g. "#1", for the districts of Downe and Maurice
    River that the lists before and after call "Fire #1".
    """
    return name.upper().startswith('F') or 'FIRE' in name.upper() or BARE_NUMBER.fullmatch(name) is not None


def make_district_row(district: District, year: int, towns: Towns) -> LevyRow:
    kind = 'fire_district' if is_fire_district(district.name) else 'special_district'

    return LevyRow(
        muni_code=find_district_town(district.county, district.town, towns),
        year=year,
        component=f'{kind}:{district.name}',
        rate=district.rate,
        levy=district.levy,
        special_district_ratables=district.value,
        source_file=district.source_file,
        source_locator=district.locator,
        rate_note=RATE_NOTES['district'],
    )


def main() -> None:
    towns = read_towns()
    taxes: list[TownTaxes] = []
    districts: list[tuple[int, District]] = []
    averages: list[AverageRow] = []
    for year in DLGS_YEARS:
        taxes += read_dlgs_abstract(year, towns)
        districts += [(year, district) for district in read_dlgs_districts(year)]
        averages += read_dlgs_averages(year, towns)

    counties = {county.replace(' ', ''): county for county in COUNTIES}
    for year in TAXATION_YEARS:
        for path in sorted((RAW / 'nj_taxation/abstract_of_ratables').glob(f'*{year}.xlsx')):
            sheet = pd.read_excel(path, header=None, dtype=object)
            source_file = str(path.relative_to(RAW))
            county = counties[path.stem.removesuffix(str(year))]
            taxes += read_taxation_abstract(sheet, source_file, year, towns)
            districts += [(year, district) for district in read_taxation_districts(sheet, source_file, county)]

    levies = [row for town in taxes for row in make_levy_rows(town)]
    levies += [make_district_row(district, year, towns) for year, district in districts]
    values = [row for town in taxes for row in make_value_rows(town)]

    # The sort keeps the order of rows that are the same in all three.
    levies.sort(key=lambda row: (row.muni_code, row.year, row.component))
    pd.DataFrame(levies).to_csv(TABLES / 'tax_levies.csv', index=False)
    pd.DataFrame(values).to_csv(INTERIM / 'ratables_base.csv', index=False)
    pd.DataFrame(averages).to_csv(INTERIM / 'avg_residential_dlgs.csv', index=False)
    print(f'{len(levies):,} levies, {len(values):,} property values and {len(averages):,} average tax bills')


if __name__ == '__main__':
    main()
