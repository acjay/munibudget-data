"""Middlesex County's own adopted budgets and debt, written to data/counties/middlesex.json.

  python3 -I scripts/73_county_budget.py

It reads the county's budgets, in the state's form, and its Annual Debt Statements from data/raw/saved/13/. A person
saved them, because the county's site refuses scripts. The file is kept apart from the towns' files in
data/munibudget/, because a county budget has other sections and is paid for by all 25 towns.

Every line that has an amount for the budget's own year is kept, with the page it is on. Amounts are placed in the
printed columns by their position, because many lines are blank for the budget's year and filled in for the year
before. The script stops, and writes nothing, if a section's lines do not add up to its printed total.
"""

import json
import os
import re
import subprocess
import sys
from collections import defaultdict
from decimal import Decimal
from pathlib import Path
from typing import NamedTuple

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / 'data/raw'
OUTPUT = ROOT / 'data/counties/middlesex.json'

COUNTY = {'name': 'Middlesex County', 'dlgs_code': '1200', 'municipalities': 25}

# The year the app shows, which matches the towns' files.
CHOSEN_YEAR = 2025
BUDGETS = {year: f'saved/13/{year} Adopted Budget.pdf' for year in (2024, 2025, 2026)}
DEBT_STATEMENTS = {
    2024: 'saved/13/2024 Annual Debt Statement.pdf',
    2025: 'saved/13/2025 Annual Debt Statement.pdf',
}

# A budget line: its label, its account code (with 1 for salaries or 2 for other expenses), then its amounts.
CODE = re.compile(r'(?<!\S)(?P<code>\d\d-\d{3})(?:\s+(?P<kind>[12]))?(?!\S)')
AMOUNT = re.compile(r'(?<!\S)\$?\s*(?P<amount>\d[\d,]*\.\d\d)(?!\S)')
EMPTY_CELLS = re.compile(r'(?:\s+(?:-|X{5,}|\$))+\s*$')

EXPENSE_KINDS = {'1': 'salaries_and_wages', '2': 'other_expenses'}

# What the first two digits of an appropriation's code mean, in the state's chart of accounts.
FUNCTIONS = {
    '20': 'generalGovernment',
    '21': 'generalGovernment',
    '22': 'generalGovernment',
    '23': 'insurance',
    '25': 'publicSafety',
    '26': 'publicWorks',
    '27': 'healthAndHumanServices',
    '28': 'parksAndRecreation',
    '29': 'education',
    '30': 'other',
    '31': 'utilities',
    '34': 'other',
    '36': 'pensions',
    '40': 'grantFundedPrograms',
    '41': 'grantFundedPrograms',
    # Services shared with other governments. The county's only one is its bus service, MC RIDE.
    '42': 'other',
    '44': 'capital',
    '45': 'debtService',
}

# The printed total of each section, and the revenue category of the lines before it.
REVENUE_SECTIONS = {
    '08-001': 'localRevenues',
    '09-001': 'stateAid',
    '08-002': 'stateAid',
    '10-001': 'grants',
    '08-004': 'otherRevenue',
}
APPROPRIATION_TOTALS = {'34-199', '40-999', '44-999', '45-999', '46-999'}

# Lines that repeat amounts already counted: totals, and the split of a total into salaries and other expenses.
REPEATED = re.compile(r'^(?:sub)?total|^salaries & wages$|^other expenses$', re.IGNORECASE)
SPLIT_CODES = {'34-201', '34-305'}


class PrintedLine(NamedTuple):
    """One line of a budget page that has an account code or an amount."""

    page: int
    label: str
    code: str | None
    kind: str | None
    # The amount in the column of the budget's own year.
    amount: Decimal | None


def money(text: str) -> Decimal:
    return Decimal(text.replace(',', ''))


def read_pages(path: str) -> list[str]:
    """The text of each page of a PDF under data/raw/, laid out as printed."""
    result = subprocess.run(['pdftotext', '-layout', RAW / path, '-'], capture_output=True, text=True, check=True)

    return result.stdout.split('\f')


def year_column(page: str, year: int) -> tuple[float, float] | None:
    """The middles of the budget year's column and of the one before it, from a page's heading.

    Revenue pages head them "2025" and "2024", and appropriation pages "for 2025" and "for 2024".
    """
    heading = re.compile(rf'(?<!\d)(?P<current>(?:for )?{year})\s{{3,}}(?P<previous>(?:for )?{year - 1})(?!\d)')
    for line in page.split('\n'):
        if match := heading.search(line):
            return sum(match.span('current')) / 2, sum(match.span('previous')) / 2

    return None


def read_lines(page: str, number: int, columns: tuple[float, float]) -> list[PrintedLine]:
    """The lines of one budget page. `columns` is what `year_column` returns for it."""
    boundary = sum(columns) / 2
    lines = []
    for text in page.split('\n'):
        code = CODE.search(text)
        amounts = list(AMOUNT.finditer(text))
        if not code and not amounts:
            # A heading, such as a department's name.
            label = EMPTY_CELLS.sub('', text).strip()
            if label:
                lines.append(PrintedLine(number, label, None, None, None))

            continue

        label_end = code.start() if code else amounts[0].start()
        in_column = [match for match in amounts if sum(match.span('amount')) / 2 < boundary]
        if len(in_column) > 1:
            raise ValueError(f'Page {number}: two amounts in one column: {text.strip()}')

        lines.append(
            PrintedLine(
                number,
                re.sub(r'\s+', ' ', text[:label_end]).strip(),
                code['code'] if code else None,
                code['kind'] if code else None,
                money(in_column[0]['amount']) if in_column else None,
            )
        )

    return lines


def section_lines(pages: list[str], title: str, year: int) -> list[PrintedLine]:
    """Every line of the pages with this title, in order."""
    lines = []
    for number, page in enumerate(pages, start=1):
        if title not in page:
            continue

        columns = year_column(page, year)
        if columns:
            lines += read_lines(page, number, columns)

    return lines


def check_total(year: int, name: str, lines: list[dict], printed: Decimal | None) -> dict[str, str]:
    """A passed check that lines add up to a printed total. Raises ValueError if they do not."""
    total = sum((line['amount'] for line in lines), Decimal(0))
    if total != printed:
        raise ValueError(f'{year} {name}: the lines add up to {total}, but the budget prints {printed}')

    return {
        'name': f'{year}: {name} lines add up to the printed total',
        'result': 'passed',
        'detail': f'{total:,} over {len(lines)} lines',
    }


def read_revenues(pages: list[str], year: int) -> tuple[list[dict], dict[str, Decimal], list[dict]]:
    """A budget's revenue lines, its printed totals by code, and the checks they passed."""
    revenues: list[dict] = []
    waiting: list[dict] = []
    printed: dict[str, Decimal] = {}
    checks = []
    for line in section_lines(pages, 'ANTICIPATED REVENUES', year):
        amount = line.amount or Decimal(0)
        if line.code in REVENUE_SECTIONS and line.code not in printed:
            category = REVENUE_SECTIONS[line.code]
            printed[line.code] = amount
            checks.append(check_total(year, f'revenue section {line.code}', waiting, amount))
            revenues += [{'category': category, **item} for item in waiting]
            waiting = []
            continue

        if line.code in REVENUE_SECTIONS or REPEATED.match(line.label) or line.code in ('13-099', '13-199', '13-299'):
            if line.code and line.code not in printed:
                printed[line.code] = amount

            continue

        if not amount:
            continue

        item = {'label_in_source': line.label, 'fcoa': line.code, 'amount': amount, 'source_page': line.page}
        if line.code in ('08-101', '08-102', '15-499', '07-190'):
            # These are printed again in the summary at the end.
            if line.code not in printed:
                printed[line.code] = amount
                category = {'07-190': 'propertyTax', '15-499': 'delinquentTaxes'}.get(line.code, 'surplus')
                revenues.append({'category': category, **item})

            continue

        waiting.append(item)

    # The levy's own line starts with "Total", because it is a total of the towns' shares.
    if '07-190' in printed and not any(item['fcoa'] == '07-190' for item in revenues):
        page = next(number for number, page in enumerate(pages, start=1) if '07-190' in page)
        revenues.append(
            {
                'category': 'propertyTax',
                'label_in_source': 'Total Amount to be Raised by Taxes for Support of County Budget',
                'fcoa': '07-190',
                'amount': printed['07-190'],
                'source_page': page,
            }
        )

    if waiting:
        raise ValueError(f'{year}: revenue lines after the last section: {waiting[:3]}')

    checks.append(check_total(year, 'all revenue', revenues, printed.get('13-299')))

    return revenues, printed, checks


# Lines that mean nothing without the heading above them: a department's two lines, the parts of a debt payment, and
# the parts of a heading that ends with a colon.
PLAIN_LABEL = re.compile(r'(?P<kind>salaries and wages|other expenses)$', re.IGNORECASE)
DEBT_PART = re.compile(r'^\([a-d]\) ')
NAMED_PARTS = {'Board of Social Services:'}


def full_label(heading: str, label: str) -> str:
    """A line's label, after the heading above it if it needs that to be understood."""
    if match := PLAIN_LABEL.search(label):
        # One line of the 2025 budget is misprinted "SalaSalaries and Wages".
        return f'{heading.rstrip(":")} - {match["kind"]}'

    if DEBT_PART.match(label) or heading in NAMED_PARTS:
        return f'{heading.rstrip(":")} - {label}'

    return label


def read_appropriations(pages: list[str], year: int) -> tuple[list[dict], dict[str, Decimal], list[dict]]:
    """A budget's appropriation lines, its printed totals by code, and the checks they passed."""
    appropriations: list[dict] = []
    waiting: list[dict] = []
    printed: dict[str, Decimal] = {}
    checks = []
    heading = ''
    for line in section_lines(pages, 'CURRENT FUND - APPROPRIATIONS', year):
        if line.code is None and line.amount is None:
            heading = line.label
            continue

        amount = line.amount or Decimal(0)
        if line.code in APPROPRIATION_TOTALS and line.code not in printed:
            printed[line.code] = amount
            checks.append(check_total(year, f'appropriation section {line.code}', waiting, amount))
            appropriations += waiting
            waiting = []
            continue

        is_repeated = REPEATED.match(line.label) and (line.code is None or line.code in SPLIT_CODES)
        if is_repeated or line.code == '34-499' or (line.code is None and not line.label):
            if line.code and line.code not in printed:
                printed[line.code] = amount

            continue

        # Below the last section, the summary prints each section's total again.
        if not amount or '46-999' in printed:
            continue

        if line.code is None:
            raise ValueError(f'{year} page {line.page}: an amount without a code: {line.label}')

        item = {
            'category': FUNCTIONS[line.code[:2]],
            'label_in_source': full_label(heading, line.label),
            'fcoa': line.code,
            'amount': amount,
            'source_page': line.page,
        }
        if line.kind:
            item['expense_type'] = EXPENSE_KINDS[line.kind]

        if line.code == '34-305':
            # The contingent line stands between two sections' totals.
            appropriations.append(item)
            continue

        waiting.append(item)

    if waiting:
        raise ValueError(f'{year}: appropriation lines after the last section: {waiting[:3]}')

    checks.append(check_total(year, 'all appropriation', appropriations, printed.get('34-499')))

    return appropriations, printed, checks


def by_category(lines: list[dict]) -> dict[str, Decimal]:
    totals: dict[str, Decimal] = defaultdict(Decimal)
    for line in lines:
        totals[line['category']] += line['amount']

    return dict(totals)


def read_levy(year: int) -> Decimal:
    """The county levy that the state's Abstract of Ratables shares out among the towns, from 69_county_share.py."""
    # Every town's file repeats the county's totals, so any one will do.
    path = next((ROOT / 'data/interim/munibudget').glob('county_12*.json'))
    totals = json.loads(path.read_text(), parse_float=Decimal)[str(year)]['county_totals_all_municipalities']

    return Decimal(totals['net_county_taxes_apportioned_general']['value'])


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
    return {'year': year, 'source': path, 'source_page': 1, **parse_debt_summary(read_pages(path)[0], year)}


def main() -> None:
    checks: list[dict] = []
    years = {}
    for year, path in BUDGETS.items():
        pages = read_pages(path)
        revenues, revenue_totals, revenue_checks = read_revenues(pages, year)
        appropriations, appropriation_totals, appropriation_checks = read_appropriations(pages, year)
        if revenue_totals['13-299'] != appropriation_totals['34-499']:
            raise ValueError(f'{year}: the budget does not balance')

        levy = read_levy(year)
        budget_levy = revenue_totals['07-190']
        checks += [*revenue_checks, *appropriation_checks]
        checks.append(
            {
                'name': f"{year}: the budget's property tax equals the levy the state shares out among the towns",
                'result': 'passed' if abs(levy - budget_levy) < 1 else 'failed',
                'detail': f'budget {budget_levy:,.2f}; Abstract of Ratables {levy:,.2f}',
            }
        )
        years[year] = {
            'budget_revenues': {
                'year': year,
                'source': path,
                'lines': revenues,
                'by_category': by_category(revenues),
                'printed_totals': revenue_totals,
            },
            'budget_appropriations': {
                'year': year,
                'source': path,
                'lines': appropriations,
                'by_category': by_category(appropriations),
                'printed_totals': appropriation_totals,
            },
        }

    county = {
        '_about': (
            "The county's own budget, which its 25 municipalities' county tax pays most of. Every line is copied from "
            'the adopted budget; categories are added here from the account codes. The separate county open space tax '
            'and trust funds are not part of these totals.'
        ),
        'county': COUNTY,
        **years[CHOSEN_YEAR],
        'other_years': {str(year): years[year] for year in years if year != CHOSEN_YEAR},
        'debt': read_debt(DEBT_STATEMENTS[CHOSEN_YEAR], CHOSEN_YEAR),
        'debt_other_years': {
            str(year): read_debt(path, year) for year, path in DEBT_STATEMENTS.items() if year != CHOSEN_YEAR
        },
        'checks': checks,
    }
    os.makedirs(OUTPUT.parent, exist_ok=True)
    OUTPUT.write_text(json.dumps(county, indent=1, ensure_ascii=False, default=float))
    for check in checks:
        print(check['result'], '|', check['name'], '|', check['detail'])


if __name__ == '__main__':
    sys.exit(main())
