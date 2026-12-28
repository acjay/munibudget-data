"""A county's debt at the end of a year, as its Annual Debt Statement counts it.

It is read from the statement itself, or from a county's audit, whose notes print a summary of the statement. Some
statements cannot be read by software, so their figures are copied by eye into an extraction (extractions.py).

`read_debt` is the way in. It raises ValueError if the figures do not agree with each other.
"""

import re
from decimal import Decimal
from pathlib import Path

from county_budget_form import money, read_pages
from county_documents import Audit, CopiedByEye, DebtDocument

from extractions import Kind, read_statements

# The state's form changed for 2025. Both versions print these on the first page, but put the date differently. A dash
# is a zero.
DEBT_CELL = r'\$\s*(?P<{}>\d[\d,]*\.\d\d|-)'
DEBT_TOTAL = re.compile(
    r'(?m)^\s*(?:2\s+)?Total\s+' + r'\s+'.join(DEBT_CELL.format(name) for name in ('gross', 'deduction', 'net'))
)
DEBT_PERCENT = re.compile(r'percentage of such equalized valuation basis is: %\s+(?P<percent>[\d.]+)%')
DEBT_DATE = re.compile(
    r'Budget Year Ending:?\s+(?P<month>[A-Z][a-z]+)\s+(?P<day>\d+)\s+(?:\(Month D-D\)\s+)?(?P<year>\d{4})'
)
PROPERTY_VALUE = re.compile(r'(?:\d{4}|RR) Property\s+\$\s*(?P<value>\d[\d,]*\.\d\d)')

# An audit's table with a column for each of the three figures. It matches the last row of
# `Gross Debt   Deductions   Net Debt … $ 87,551,369   $ 13,321,272   $ 74,230,097`. Some mark a figure with an asterisk.
AUDIT_ROW = re.compile(
    r'Gross Debt\s+Deductions\s+Net Debt.*?\$\s*(?P<gross>\d[\d,]+)\s*\*?\s*\$\s*(?P<deduction>\d[\d,]+)'
    r'\s*\$\s*(?P<net>\d[\d,]+)[^\S\n]*$',
    re.DOTALL | re.MULTILINE,
)
# An audit's table with a row for each figure and a column for each year, the latest first.
AUDIT_ROWS = re.compile(
    r'Authorized but Not Issued\s+(?P<gross>\d[\d,]+)\s.*?Total Deductions\s+(?P<deduction>\d[\d,]+)\s'
    r'.*?Net Debt\s+\$\s*(?P<net>\d[\d,]+)\s',
    re.DOTALL,
)
AUDIT_PERCENT = re.compile(r'statutory\s+net\s+debt\s+of\s+(?P<percent>\d?\.\d+)%')
# A county may owe up to 2% of the value of its property, so this gives that value.
AUDIT_LIMIT = re.compile(
    r'2%\s+(?:of\s+)?(?:average\s+)?equalized\s+valuation[^$]*\$\s*(?P<limit>\d[\d,]+)', re.IGNORECASE
)
LIMIT_SHARE = Decimal('0.02')

# Both print the share with three decimals.
SHARE_TOLERANCE = Decimal('0.0006')

FIGURES = ('gross', 'deduction', 'net')


def read_debt(raw: Path, document: DebtDocument, year: int) -> dict[str, object]:
    """The county's debt at the end of a year, with where it is from. `raw` is the folder of the documents."""
    match document:
        case CopiedByEye(name=name):
            return read_copied_statement(name, year)
        case Audit(path=path, page=page):
            # A summary can go on on the next page.
            pages = read_pages(raw / path)[page - 1 : page + 1]
            figures = parse_audit_summary('\n'.join(pages), year)
            return {'year': year, 'source': path, 'source_page': page, 'printed_in': 'audit', **figures}
        case str(path):
            figures = parse_debt_summary(read_pages(raw / path)[0], year)
            return {'year': year, 'source': path, 'source_page': 1, **figures}


def describe(
    as_of: str, amounts: tuple[Decimal, Decimal, Decimal], share: Decimal, basis: Decimal
) -> dict[str, object]:
    """The figures, once they are found to agree. `basis` is the property value that the net debt is a share of."""
    gross, deduction, net = amounts
    if gross - deduction != net or abs(net / basis * 100 - share) > SHARE_TOLERANCE:
        raise ValueError(f'{as_of}: the debt does not agree with itself')

    return {
        'as_of': as_of,
        'gross_debt': gross,
        'deductions': deduction,
        'net_debt': net,
        'net_debt_pct_of_basis': share,
    }


def parse_debt_summary(page: str, year: int) -> dict[str, object]:
    """The figures on the first page of an Annual Debt Statement."""
    total, percent, date = DEBT_TOTAL.search(page), DEBT_PERCENT.search(page), DEBT_DATE.search(page)
    values = [money(match['value']) for match in PROPERTY_VALUE.finditer(page)]
    if not (total and percent and date) or date['year'] != str(year) or len(values) != 3:
        raise ValueError(f'{year}: the debt statement does not have the expected form')

    amounts = tuple(Decimal(0) if total[name] == '-' else money(total[name]) for name in FIGURES)
    as_of = f'{date["month"]} {date["day"]}, {date["year"]}'

    return describe(as_of, amounts, Decimal(percent['percent']), sum(values) / 3)


def parse_audit_summary(text: str, year: int) -> dict[str, object]:
    """The figures in an audit's summary of the Annual Debt Statement."""
    total = AUDIT_ROW.search(text) or AUDIT_ROWS.search(text)
    percent, limit = AUDIT_PERCENT.search(text), AUDIT_LIMIT.search(text)
    if not (total and percent and limit):
        raise ValueError(f'{year}: the audit does not have the expected summary of the debt')

    amounts = tuple(money(total[name]) for name in FIGURES)

    return describe(f'December 31, {year}', amounts, Decimal(percent['percent']), money(limit['limit']) / LIMIT_SHARE)


def read_copied_statement(name: str, year: int) -> dict[str, object]:
    """The figures copied by eye from a statement, by the name of its extraction."""
    statement = read_statements(Kind.DEBT)[name]
    total = statement['rows']['total']
    amounts = tuple(Decimal(str(total[figure])) for figure in ('gross_debt', 'deduction', 'net_debt'))
    share, basis = (
        Decimal(str(statement[figure])) for figure in ('net_debt_pct_of_basis', 'equalized_valuation_basis')
    )
    if not statement['statement_date'].endswith(str(year)):
        raise ValueError(f'{year}: the extraction {name} is of another year')

    return {
        'year': year,
        'source': statement['source_file'],
        'source_page': statement['source_page'],
        'read_by': statement['read_by'],
        **describe(statement['statement_date'], amounts, share, basis),
    }
