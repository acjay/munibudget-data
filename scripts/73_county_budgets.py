"""Counties' own budgets and debt, written to data/interim/counties/budget_<county>.json.

  python3 -I scripts/73_county_budgets.py

It reads the budgets, in the state's form, and the Annual Debt Statements that county_documents.py lists, and
77_county_files.py puts them in the counties' files. county_budget_form.py reads the form. The script stops if a budget
does not add up to its printed totals.
"""

import json
import os
import re
import sys
from concurrent.futures import ProcessPoolExecutor
from decimal import Decimal
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from abstract_of_ratables import COUNTY_LEVY, find_total_row, read_abstract
from counties import County, read_counties
from county_budget_form import ALL_REVENUE, PROPERTY_TAX, by_category, money, read_budget, read_pages
from county_documents import COUNTY_DOCUMENTS, CountyDocuments
from county_services import list_services

ROOT = Path.cwd()
RAW = ROOT / 'data/raw'
OUTPUT = ROOT / 'data/interim/counties'

# The year the app shows, which matches the towns' files.
CHOSEN_YEAR = 2025

# How far, in dollars, the budget's property tax may be from the levy that the state shares out among the towns. Essex
# County's levy is a few dollars more there, because the towns' shares are rounded.
LEVY_TOLERANCE = 5


def check_levy(county: County, year: int, budget_levy: Decimal) -> list[dict[str, str]]:
    """Whether the budget's property tax is the final levy, from the Abstract of Ratables. Empty if there is none."""
    rows = read_abstract(ROOT, county.name, year)
    if rows is None:
        return []

    levy = Decimal(str(find_total_row(rows)[1][COUNTY_LEVY]))

    return [
        {
            'name': f"{year}: the budget's property tax equals the levy the state shares out among the towns",
            'result': 'passed' if abs(levy - budget_levy) < LEVY_TOLERANCE else 'failed',
            'detail': f'budget {budget_levy:,.2f}; Abstract of Ratables {levy:,.2f}',
        }
    ]


def describe_budget(county: County, year: int, path: str) -> tuple[dict, list[dict]]:
    """A budget's two sections, and its checks."""
    budget = read_budget(RAW / path, year)
    sections = {
        'budget_revenues': {
            'year': year,
            'source': path,
            'lines': budget.revenues,
            'by_category': by_category(budget.revenues),
            'printed_totals': budget.revenue_totals,
        },
        'budget_appropriations': {
            'year': year,
            'source': path,
            'lines': budget.appropriations,
            'by_category': by_category(budget.appropriations),
            'services': list_services(budget.appropriations),
            'printed_totals': budget.appropriation_totals,
        },
    }

    return sections, [*budget.checks, *check_levy(county, year, budget.revenue_totals[PROPERTY_TAX])]


# The state's form changed for 2025. Both versions print these on the first page, but put the date differently.
DEBT_CELL = r'\$\s*(?P<{}>\d[\d,]*\.\d\d)'
DEBT_TOTAL = re.compile(
    r'(?m)^\s*(?:2\s+)?Total\s+' + r'\s+'.join(DEBT_CELL.format(name) for name in ('gross', 'deduction', 'net'))
)
DEBT_PERCENT = re.compile(r'percentage of such equalized valuation basis is: %\s+(?P<percent>[\d.]+)%')
DEBT_DATE = re.compile(
    r'Budget Year Ending:?\s+(?P<month>[A-Z][a-z]+)\s+(?P<day>\d+)\s+(?:\(Month D-D\)\s+)?(?P<year>\d{4})'
)
PROPERTY_VALUE = re.compile(r'(?:\d{4}|RR) Property\s+\$\s*(?P<value>\d[\d,]*\.\d\d)')


def parse_debt_summary(page: str, year: int) -> dict[str, object]:
    """The figures on the first page of an Annual Debt Statement. Raises ValueError if they do not agree."""
    total, percent, date = DEBT_TOTAL.search(page), DEBT_PERCENT.search(page), DEBT_DATE.search(page)
    values = [money(match['value']) for match in PROPERTY_VALUE.finditer(page)]
    if not (total and percent and date) or date['year'] != str(year) or len(values) != 3:
        raise ValueError(f'{year}: the debt statement does not have the expected form')

    gross, deduction, net = (money(total[name]) for name in ('gross', 'deduction', 'net'))
    share = Decimal(percent['percent'])
    # The form prints the share with three decimals.
    if gross - deduction != net or abs(net / (sum(values) / 3) * 100 - share) > Decimal('0.0006'):
        raise ValueError(f'{year}: the debt statement does not agree with itself')

    return {
        'as_of': f'{date["month"]} {date["day"]}, {date["year"]}',
        'gross_debt': gross,
        'deductions': deduction,
        'net_debt': net,
        'net_debt_pct_of_basis': share,
    }


def read_debt(path: str, year: int) -> dict[str, object]:
    """An Annual Debt Statement's summary, with where it is from."""
    return {'year': year, 'source': path, 'source_page': 1, **parse_debt_summary(read_pages(RAW / path)[0], year)}


def describe_county(county: County, documents: CountyDocuments) -> dict:
    """What a county's documents say, for its file."""
    checks: list[dict] = []
    years = {}
    for year, path in documents.budgets.items():
        try:
            years[year], year_checks = describe_budget(county, year, path)
        except ValueError as error:
            raise ValueError(f'{county.full_name}: {error}') from error

        checks += year_checks

    contents = {
        **years[CHOSEN_YEAR],
        'other_years': {str(year): years[year] for year in years if year != CHOSEN_YEAR},
    }
    statements = {year: read_debt(path, year) for year, path in documents.debt_statements.items()}
    if CHOSEN_YEAR in statements:
        contents['debt'] = statements.pop(CHOSEN_YEAR)
        contents['debt_other_years'] = {str(year): statement for year, statement in statements.items()}

    return {**contents, 'checks': checks}


def main() -> None:
    os.makedirs(OUTPUT, exist_ok=True)
    counties = [county for county in read_counties(ROOT) if county.name in COUNTY_DOCUMENTS]
    with ProcessPoolExecutor(4) as pool:
        results = pool.map(describe_county, counties, [COUNTY_DOCUMENTS[county.name] for county in counties])
        for county, contents in zip(counties, results, strict=True):
            text = json.dumps(contents, indent=1, ensure_ascii=False, default=float)
            (OUTPUT / f'budget_{county.slug}.json').write_text(text)
            total = contents['budget_revenues']['printed_totals'][ALL_REVENUE]
            failed = [check for check in contents['checks'] if check['result'] != 'passed']
            print(f'{county.full_name}: {total:,.2f}, {len(contents["checks"])} checks, {len(failed)} failed')
            for check in failed:
                print(f'  {check["name"]}: {check["detail"]}')


if __name__ == '__main__':
    main()
