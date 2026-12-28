"""Counties' own budgets and debt, written to data/interim/counties/budget_<county>.json.

  python3 -I scripts/73_county_budgets.py

It reads the budgets and debt that county_documents.py lists, and 77_county_files.py puts them in the counties' files.
county_budget_form.py reads the budgets and county_debt.py the debt. The script stops if a budget does not add up to its
printed totals, or if a county's debt does not agree with itself.
"""

import json
import os
import sys
from concurrent.futures import ProcessPoolExecutor
from decimal import Decimal
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from abstract_of_ratables import COUNTY_LEVY, find_total_row, read_abstract
from counties import County, read_counties
from county_budget_form import ALL_REVENUE, PROPERTY_TAX, by_category, read_budget
from county_debt import read_debt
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

    contents = {}
    if CHOSEN_YEAR in years:
        contents = years.pop(CHOSEN_YEAR)
        contents['other_years'] = {str(year): budget for year, budget in years.items()}

    if documents.debt:
        statements = {year: read_debt(RAW, document, year) for year, document in documents.debt.items()}
        # The debt at the end of the year before the chosen one, or earlier, if that is the latest there is.
        latest = CHOSEN_YEAR if CHOSEN_YEAR in statements else max(statements)
        contents['debt'] = statements.pop(latest)
        contents['debt_other_years'] = {str(year): statement for year, statement in statements.items()}

    return {**contents, 'checks': checks}


def summarize(contents: dict) -> str:
    """The county's revenue and net debt, for the log."""
    budget, debt = contents.get('budget_revenues'), contents.get('debt')
    revenue = f'budget {budget["printed_totals"][ALL_REVENUE]:,.2f}' if budget else 'no budget'
    net_debt = f'net debt {debt["net_debt"]:,.2f} in {debt["year"]}' if debt else 'no debt'

    return f'{revenue}, {net_debt}'


def main() -> None:
    os.makedirs(OUTPUT, exist_ok=True)
    counties = [county for county in read_counties(ROOT) if county.name in COUNTY_DOCUMENTS]
    with ProcessPoolExecutor(4) as pool:
        results = pool.map(describe_county, counties, [COUNTY_DOCUMENTS[county.name] for county in counties])
        for county, contents in zip(counties, results, strict=True):
            text = json.dumps(contents, indent=1, ensure_ascii=False, default=float)
            (OUTPUT / f'budget_{county.slug}.json').write_text(text)
            failed = [check for check in contents['checks'] if check['result'] != 'passed']
            print(f'{county.full_name}: {summarize(contents)}, {len(contents["checks"])} checks, {len(failed)} failed')
            for check in failed:
                print(f'  {check["name"]}: {check["detail"]}')


if __name__ == '__main__':
    main()
