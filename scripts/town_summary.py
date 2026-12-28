"""The summary sections of a town's file, worked out from the statewide tables: who the town is, its property
base, the taxes on a typical home, and its debt.

70_munibudget_assemble.py puts them in every town's file.
"""

import csv
import subprocess
from functools import cache
from pathlib import Path
from typing import NamedTuple

import pandas
from covered_towns import CoveredTown

# The year of the property base and of the average tax bill.
SUMMARY_YEAR = 2024

# An earlier year of the property base, to show how it has changed. The county files that 64_abstract_levy.py reads start
# in 2023, so it comes from the Division of Local Government Services' statewide copy of the same abstract.
EARLIER_YEAR = 2022

EARLIER_ABSTRACT = 'dlgs/property_tax/22abstract.xls'

TAX_RATES = f'nj_taxation/general_tax_rates/{SUMMARY_YEAR}taxrates.pdf'

# The property classes that pay tax, by their names in the file. Class 5 (railroads) and 15 (exempt) do not count.
TAXED_CLASSES = {
    'residential_class_2': ('2',),
    'commercial_industrial_4A_4B': ('4A', '4B'),
    'apartments_4C': ('4C',),
    'vacant_class_1': ('1',),
    'farm_3A_3B': ('3A', '3B'),
}

# How the tax rate report shortens the kinds of municipality.
KIND_ABBREVIATIONS = {'Borough': 'BORO', 'Township': 'TWP', 'City': 'CITY', 'Town': 'TOWN', 'Village': 'VILLAGE'}

# Towns that the report names in another way, by code. It calls Glen Ridge and Essex Fells, which are boroughs,
# townships.
TAX_RATE_NAMES = {
    '0102': 'ATLANTIC CITY CITY',
    '0106': 'CORBIN CITY CITY',
    '0116': 'MARGATE CITY CITY',
    '0212': 'E RUTHERFORD BORO',
    '0217': 'FAIRLAWN BORO',
    '0225': 'HASBROUCK HGHTS BORO',
    '0269': 'WOOD RIDGE BORO',
    '0228': 'HOHOKUS BORO',
    '0252': 'RIVEREDGE BORO',
    '0253': 'RIVERVALE TWP',
    '0263': 'UPPER SADDLE RIV BORO',
    '0324': 'MT LAUREL TWP',
    '0326': 'NO HANOVER TWP',
    '0409': 'CHERRY HILL TWNSHP',
    '0419': 'HI NELLA BORO',
    '0508': 'OCEAN CITY CITY',
    '0509': 'SEA ISLE CITY CITY',
    '0610': 'MILLVILLE CITY **',
    '0706': 'ESSEX FELLS TWP',
    '0708': 'GLEN RIDGE TWP',
    '0715': 'NORTH CALDWELL TWP',
    '0717': 'ORANGE CITY TWP',
    '0719': 'SOUTH ORANGE VILLAGE TWP',
    '0816': 'SO HARRISON TWP',
    '0906': 'JERSEY CITY CITY',
    '0910': 'UNION CITY CITY',
    '1114': 'PRINCETON',
    '1305': 'AVON BY THE SEA BORO',
    '1309': 'COLTS NECK TOWNSHIP',
    '1429': 'PARSIPPANY TR HLS TWP',
    '1525': 'PT PLEASANT BEACH BORO',
    '1701': 'ALLOWAY TOWNSHIP',
    '1819': 'SO BOUND BROOK BORO',
}


# A mutual housing corporation owns all of Audubon Park's homes, and they are taxed together as apartments. The state's list of
# average bills has zeros for the town.
TOWNS_WITHOUT_TAXED_HOMES = ('0402',)
NO_TAXED_HOMES = 'No home in the town is taxed on its own, so there is no average bill, assessment or price.'

BILL_FIGURES = ('avg_tax_bill', 'avg_assessed_value', 'avg_sales_price')


def rows_of(root: Path, table: str, code: str, year: int) -> list[dict[str, str]]:
    """A town's rows of one of the tables in data/tidy/, for a year."""
    with open(root / f'data/tidy/{table}.csv', newline='') as file:
        return [row for row in csv.DictReader(file) if row['muni_code'] == code and row['year'] == str(year)]


def tax_rates(root: Path, town: CoveredTown) -> tuple[float, float]:
    """A town's general and effective tax rates, as the Division of Taxation's yearly report prints them.

    The report gives one line to each town, under its county's heading, e.g. "METUCHEN BORO 6.955 2.462". Raises
    ValueError unless exactly one line is the town's. (Gloucester County has a Monroe Township too.)
    """
    if town.code in TAX_RATE_NAMES:
        line_start = TAX_RATE_NAMES[town.code].split()
    else:
        place, kind = town.full_name.rsplit(' ', 1)
        line_start = f'{place.upper()} {KIND_ABBREVIATIONS[kind]}'.split()

    report = subprocess.run(
        ['pdftotext', '-layout', str(root / 'data/raw' / TAX_RATES), '-'], capture_output=True, text=True, check=True
    ).stdout

    found = []
    county = None
    for line in report.splitlines():
        words = line.split()
        if words and words[-1] == 'County':
            county = ' '.join(words[:-1])
        elif county == town.county and words[:-2] == line_start:
            found.append((float(words[-2]), float(words[-1])))

    if len(found) != 1:
        raise ValueError(f'{town.full_name}: {len(found)} lines in {TAX_RATES}')

    return found[0]


def average_bill(root: Path, town: CoveredTown) -> dict[str, int | None]:
    """The average tax bill, assessed value and sale price of the town's homes. Blank in a town without taxed homes."""
    if town.code in TOWNS_WITHOUT_TAXED_HOMES:
        return dict.fromkeys(BILL_FIGURES)

    [bill] = rows_of(root, 'avg_residential_bill', town.code, SUMMARY_YEAR)

    return {figure: round(float(bill[figure])) for figure in BILL_FIGURES}


class PropertyBase(NamedTuple):
    """A town's equalized value and equalization ratio (percent) in one year."""

    equalized_value: float
    equalization_ratio: float


@cache
def earlier_property_bases(root: Path) -> dict[str, PropertyBase]:
    """Every town's property base in EARLIER_YEAR, by code. The file names its columns on its third row."""
    table = pandas.read_excel(
        root / 'data/raw' / EARLIER_ABSTRACT, sheet_name='Abstracts', header=2, dtype={'Mcode': str}
    )
    [value_column] = [
        name for name in table.columns if str(name).startswith('Net Valuation For County Tax Apportionment')
    ]
    [ratio_column] = [name for name in table.columns if str(name).strip() == 'County Equalization Ratio']

    return {
        code: PropertyBase(float(value), float(ratio))
        for code, value, ratio in zip(
            table['Mcode'],
            table[value_column],
            table[ratio_column],
            strict=True,
        )
        if isinstance(code, str) and code.isdigit()
    }


def summary_from_tables(root: Path, town: CoveredTown, levy: dict, population: int) -> dict:
    """The `town`, `property_base` and `taxes_for_a_typical_home` sections of a town's file.

    `levy` is the town's levy by year (64_abstract_levy.py), and `population` is the Census's latest estimate, by
    which every year's equalized value is divided.
    """
    values = {
        row['property_class']: float(row['assessed_value'] or 0)
        for row in rows_of(root, 'ratables', town.code, SUMMARY_YEAR)
    }
    taxed = sum(values.get(property_class, 0) for classes in TAXED_CLASSES.values() for property_class in classes)
    figures = {year: levy[str(year)]['figures'] for year in (SUMMARY_YEAR, SUMMARY_YEAR + 1)}
    bill = average_bill(root, town)
    general_rate, effective_rate = tax_rates(root, town)

    bases = {EARLIER_YEAR: earlier_property_bases(root)[town.code]} | {
        year: PropertyBase(
            figures[year]['equalized_value_net_valuation_for_county']['value'],
            figures[year]['county_equalization_ratio']['value'],
        )
        for year in figures
    }

    return {
        'town': {
            'name': town.full_name,
            'county': town.county,
            'dlgs_code': town.code,
            'taxation_code': town.tax_code,
            'population': {'value': population, 'year': 'ACS 5-year 2020-2024', 'source': 'Census ACS B01003'},
        },
        'property_base': {
            'equalized_value': {
                'value': round(bases[SUMMARY_YEAR].equalized_value),
                'year': SUMMARY_YEAR,
                'unit': 'USD',
                'source': 'Taxation Abstract, Net Valuation for County',
            },
            'equalized_value_per_resident': [
                {'year': year, 'value': round(base.equalized_value / population)} for year, base in bases.items()
            ],
            'equalized_value_per_resident_note': 'equalized value of the year / population, ACS 5-year 2020-2024',
            'equalization_ratio_pct': [
                {'year': year, 'value': round(base.equalization_ratio, 2)} for year, base in bases.items()
            ],
            'share_of_taxable_value_pct': {
                'year': SUMMARY_YEAR,
                'source': f'MOD-IV {SUMMARY_YEAR} tax list',
                **{
                    name: round(100 * sum(values.get(property_class, 0) for property_class in classes) / taxed, 1)
                    for name, classes in TAXED_CLASSES.items()
                },
            },
        },
        'taxes_for_a_typical_home': {
            'year': SUMMARY_YEAR,
            **({'note': NO_TAXED_HOMES} if town.code in TOWNS_WITHOUT_TAXED_HOMES else {}),
            'average_residential_tax_bill': {
                'value': bill['avg_tax_bill'],
                'unit': 'USD',
                'source': f'Taxation AvgTax{SUMMARY_YEAR}.pdf',
            },
            'average_assessment': {
                'value': bill['avg_assessed_value'],
                'unit': 'USD',
                'source': f'Taxation average residential report {SUMMARY_YEAR}',
            },
            'average_sales_price': {
                'value': bill['avg_sales_price'],
                'unit': 'USD',
                'source': f'Taxation average residential report {SUMMARY_YEAR}',
            },
            'general_tax_rate_nominal_per_100': {
                'value': general_rate,
                'source': f'Taxation general tax rates {SUMMARY_YEAR}',
            },
            'effective_rate_pct_of_true_value': {
                'value': effective_rate,
                'source': f'Taxation rate report {SUMMARY_YEAR}',
            },
        },
    }


# Where a statement's figures were printed, if not on the state's form: the source to name, and where the percent is.
DEBT_PRINTED_IN = {
    None: ('Annual Debt Statement', 'on the form'),
    'audit': ('Annual Debt Statement, as summarized in the audit', 'in the audit'),
}


def debt_percent(statement: dict, percent_place: str) -> dict:
    """Net debt as a percentage of property value, with a note on where it is from. The form leaves the percentage
    blank for a town without any debt, which is the only blank that is filled in here, with zero."""
    if 'net_debt_pct_of_basis' not in statement and statement['rows']['total']['net_debt'] == 0:
        return {'value': 0.0, 'note': 'the town has no net debt, so its statement leaves the percent blank'}

    # A statement says so where its percentage is not the one that was printed.
    note = statement.get('percent_note', f'the percent printed {percent_place}')

    return {'value': statement['net_debt_pct_of_basis'], 'note': note}


def debt_from_statement(year: int, statement: dict) -> dict:
    """The `debt` section, from an Annual Debt Statement that 68_ads_summary.py read, or a summary printed
    elsewhere (data/manual/debt_statements.json)."""
    source, percent_place = DEBT_PRINTED_IN[statement.get('printed_in')]
    valuations = statement.get('equalized_valuations_3yr')
    basis = statement.get('equalized_valuation_basis')
    if basis is None and valuations:
        basis = sum(valuations.values()) / len(valuations)

    total = statement['rows']['total']

    return {
        'year': year,
        'source': source,
        'net_debt': {'value': total['net_debt'], 'unit': 'USD'},
        # Passaic's audit gives only the legal limit on debt, not the property value that it is a part of.
        'equalized_valuation_basis_3yr_avg': {'value': basis and round(basis, 2), 'unit': 'USD'},
        'net_debt_pct_of_basis': debt_percent(statement, percent_place),
        'gross_debt': {'value': total['gross_debt'], 'unit': 'USD'},
    }
