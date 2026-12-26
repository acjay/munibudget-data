"""Makes the tables of property values, data/tidy/ratables.csv, and of average tax bills, avg_residential_bill.csv.

  python3 -I scripts/14_class_ratables_avgres.py

Run it in a folder made by rebuild.py, after scripts 12 and 13, whose results in data/interim/ it adds to:

- For property values, it adds the number and value of properties in each class, such as homes or farms. For 2016 to 2022
  they are from the Division of Local Government Services' workbooks, and from 2021 from the tax lists that script 12
  added up, so 2021 and 2022 have both.
- For average tax bills, it adds the Division of Taxation's reports, from 2022.
"""

import math
import re
from collections.abc import Iterator
from pathlib import Path
from typing import NamedTuple

import pandas as pd
import pdfplumber
import xlrd

RAW = Path('data/raw')
TABLES = Path('data/tidy')
INTERIM = Path('data/interim')

CLASS_WORKBOOK_YEARS = range(2016, 2023)
TAX_LIST_YEARS = range(2021, 2027)
AVERAGE_REPORT_YEARS = range(2022, 2027)

# The codes of the classes of property, by what DLGS's workbooks call them. The columns are "Vacant Land Parcels" and
# "Vacant Land Value", and so on.
CLASS_NAMES = {
    '1': 'Vacant Land',
    '2': 'Residential',
    '3A': 'Farm Homestead',
    '3B': 'Farm Land',
    '4A': 'Commercial',
    '4B': 'Industrial',
    '4C': 'Apartment',
}

# A town's line in the reports of averages. Some years have no average tax.
AVERAGE_LINE = re.compile(
    r"""
    (?P<tax_code>\d{4})\s+(?P<name>.+?)\s+
    (?P<homes>[\d,]+)\s+
    \$(?P<value>[\d,]+)\s+
    (?:\$(?P<tax>[\d,]+)\s+)?
    (?P<sales>[\d,]+)\s+
    \$(?P<price>[\d,.]+)
    """,
    re.VERBOSE,
)

# How much of a line a locator quotes.
QUOTED_LENGTH = 60


class ClassRow(NamedTuple):
    """A row of ratables.csv."""

    muni_code: str
    year: int
    property_class: str
    parcel_count: float
    assessed_value: float
    source_file: str
    source_locator: str


class AverageRow(NamedTuple):
    """A row of avg_residential_bill.csv."""

    muni_code: str
    year: int
    avg_assessed_value: float
    avg_tax_bill: float
    avg_res_line_items: float
    n_sales: float
    avg_sales_price: float
    source_file: str
    source_locator: str


def read_class_workbook(year: int, codes: set[str]) -> Iterator[ClassRow]:
    """The classes of every town in one of DLGS's workbooks."""
    source_file = f'dlgs/property_tax/{year % 100}lirateables.xls'
    sheet = xlrd.open_workbook(RAW / source_file).sheet_by_index(0)
    columns = {str(heading).strip(): number for number, heading in enumerate(sheet.row_values(1))}
    for number in range(2, sheet.nrows):
        cells = sheet.row_values(number)
        code = str(cells[0]).strip()
        if code not in codes:
            continue

        for property_class, name in CLASS_NAMES.items():
            headings = (f'{name} Parcels', f'{name} Value')
            count, value = (cells[columns[heading]] for heading in headings)
            yield ClassRow(
                muni_code=code,
                year=year,
                property_class=property_class,
                parcel_count=math.nan if count == '' else count,
                assessed_value=math.nan if value == '' else value,
                source_file=source_file,
                source_locator=f'{sheet.name}|row {number + 1}|{" / ".join(headings)}',
            )


def read_tax_list(year: int, codes_by_tax_code: dict[str, str]) -> Iterator[ClassRow]:
    """The classes of every town in a year's tax list, as 12_modiv_aggregate.py added them up."""
    path = INTERIM / f'modiv_class_{year}.csv'
    totals = pd.read_csv(path, dtype={'muni_tax_code': str, 'property_class': str})
    unknown = sorted(set(totals.muni_tax_code) - codes_by_tax_code.keys())
    if unknown:
        print(f'{year}: no town has the tax code {", ".join(unknown)}')

    for total in totals.itertuples():
        if total.muni_tax_code in codes_by_tax_code:
            yield ClassRow(
                muni_code=codes_by_tax_code[total.muni_tax_code],
                year=year,
                property_class=total.property_class,
                parcel_count=total.parcels,
                assessed_value=total.net_value,
                source_file=f'nj_taxation/modiv/modiv-{year}.zip',
                source_locator=f'sum of NET-VALUE (cols 439-447) over records with PROPERTY-CLASS='
                f'{total.property_class}; COUNTY-DISTRICT={total.muni_tax_code}; via {path}',
            )


def parse_number(text: str | None) -> float:
    return math.nan if text is None else float(text.replace(',', ''))


def read_average_report(year: int, codes_by_tax_code: dict[str, str]) -> Iterator[AverageRow]:
    """Every town in one of the Division of Taxation's reports. Raises KeyError for a code that is no town's."""
    source_file = f'nj_taxation/avg_residential/{year}AvgResStat.pdf'
    with pdfplumber.open(RAW / source_file) as document:
        for number, page in enumerate(document.pages, start=1):
            for line in map(str.strip, page.extract_text().split('\n')):
                match = AVERAGE_LINE.fullmatch(line)
                if match:
                    yield AverageRow(
                        muni_code=codes_by_tax_code[match['tax_code']],
                        year=year,
                        avg_assessed_value=parse_number(match['value']),
                        avg_tax_bill=parse_number(match['tax']),
                        avg_res_line_items=parse_number(match['homes']),
                        n_sales=parse_number(match['sales']),
                        avg_sales_price=parse_number(match['price']),
                        source_file=source_file,
                        source_locator=f'p.{number}|{line[:QUOTED_LENGTH]}',
                    )


def write_table(name: str, first_rows: str, rows: list[NamedTuple], sort_columns: list[str]) -> None:
    """Write a table from the rows that script 13 made, in data/interim/, and more rows."""
    table = pd.concat(
        [pd.read_csv(INTERIM / first_rows, dtype={'muni_code': str}), pd.DataFrame(rows)], ignore_index=True
    )
    table = table[list(rows[0]._fields)].sort_values(sort_columns)
    table.to_csv(TABLES / f'{name}.csv', index=False)
    print(f'{name}: {len(table):,} rows')


def main() -> None:
    towns = pd.read_csv(TABLES / 'municipalities.csv', dtype=str)
    codes_by_tax_code = dict(zip(towns.tax_cd_code, towns.muni_code, strict=True))

    classes: list[ClassRow] = []
    for year in CLASS_WORKBOOK_YEARS:
        classes += read_class_workbook(year, set(towns.muni_code))

    for year in TAX_LIST_YEARS:
        classes += read_tax_list(year, codes_by_tax_code)

    averages = [row for year in AVERAGE_REPORT_YEARS for row in read_average_report(year, codes_by_tax_code)]

    write_table('ratables', 'ratables_base.csv', classes, ['muni_code', 'year', 'property_class', 'source_file'])
    write_table('avg_residential_bill', 'avg_residential_dlgs.csv', averages, ['muni_code', 'year', 'source_file'])


if __name__ == '__main__':
    main()
