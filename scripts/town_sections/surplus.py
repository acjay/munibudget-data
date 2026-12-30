"""The `surplus_detail` section: what the town had left in its general budget at the end of the year.

Each statement gives the balance at the start, what was added and used in the year, and the balance at the end.
"""

import json
import re
import subprocess
from pathlib import Path

from extractions import Kind
from town_documents import document_name

from town_sections.budgets import SURPLUS_USED, SURPLUS_USED_WITH_CONSENT, sum_of_account
from town_sections.checks import CENT, check, format_amount
from town_sections.inputs import SITE_YEAR, TownInputs, read_copied, read_interim

# How far an amount rounded to whole dollars can be from the exact one.
DOLLAR = 1

WOODBRIDGE = '1225'
WOODBRIDGE_AUDIT = 'town_woodbridge/ADID370__Audit_Report_Fiscal_Year_2025.pdf'

# The page of the audit that has the general budget's (current fund's) balance is the one with all of these.
WOODBRIDGE_PAGE_WORDS = ('FUND BALANCE, JULY 1', 'CURRENT FUND', 'Utilized as Anticipated Revenue')

# The amounts for this year and the year before, which end a line of the audit. The first is this year's.
AUDIT_AMOUNTS = r'[^\n]*?\s(?P<amount>[\d,]{5,})\s+\$?\s*[\d,]{5,}'


def amount_in_audit(page: str, label: str) -> int:
    """This year's amount on the line of the audit with a label. Raises ValueError if there is none."""
    match = re.search(re.escape(label) + AUDIT_AMOUNTS, page)
    if match is None:
        raise ValueError(f'no amounts after "{label}"')

    return int(match['amount'].replace(',', ''))


def read_woodbridge_surplus(raw: Path) -> dict:
    """Woodbridge's surplus, from its audit: it has no Annual Financial Statement. `raw` holds the original files."""
    text = subprocess.run(
        ['pdftotext', '-layout', raw / WOODBRIDGE_AUDIT, '-'], capture_output=True, text=True, check=True
    ).stdout
    number, page = next(
        (number, page)
        for number, page in enumerate(text.split('\f'), start=1)
        if all(words in page for words in WOODBRIDGE_PAGE_WORDS)
    )
    opening = amount_in_audit(page, 'FUND BALANCE, JULY 1')
    excess = amount_in_audit(page, 'Statutory Excess to Fund Balance')
    used = amount_in_audit(page, 'Utilized as Anticipated Revenue')
    closing = amount_in_audit(page, 'FUND BALANCE, JUNE 30')

    return {
        'found': True,
        'name': 'woodbridge_2025',
        'source_file': WOODBRIDGE_AUDIT,
        'source_page': number,
        'fiscal_year_note': 'Woodbridge Township reports on a fiscal year ending June 30 (audit headed "for the fiscal '
        'years ended June 30, 2025 and 2024"), not the calendar year',
        'opening_balance_jan1': opening,
        'statutory_excess_to_fund_balance': excess,
        'appropriated_in_budget_cash': used,
        'closing_balance_dec31': closing,
        'reconciliation': {
            'opening+excess-utilized': opening + excess - used,
            'closing_printed': closing,
            'passes_after_other_rows': opening + excess - used == closing,
        },
    }


def describe_copied_statement(name: str, copied: dict) -> dict:
    """A statement whose figures were copied by eye, in the form that 67_afs_surplus.py gives the others."""
    closing = copied['closing_balance_dec31']
    calculated = round(
        copied['opening_balance_jan1'] + copied['excess_from_operations'] - copied['appropriated_in_budget_cash'], 2
    )

    return {
        'found': True,
        'name': name,
        **copied,
        'reconciliation': {
            'opening+excess-appropriated': calculated,
            'closing_printed': closing,
            'passes_after_other_rows': calculated == closing,
        },
    }


def surplus_statements(inputs: TownInputs) -> dict[int, dict]:
    """The town's statements by year. One that a script could not find in its document has `found` false."""

    def read_statement(year: int) -> dict:
        if inputs.town.code == WOODBRIDGE:
            return read_woodbridge_surplus(inputs.root / 'data/raw')

        name = document_name(inputs.town.place, year)
        copied = read_copied(Kind.SURPLUS).get(name)

        return describe_copied_statement(name, copied) if copied else read_interim(inputs.root, f'surplus_{name}')

    return {year: read_statement(year) for year in inputs.documents.surplus}


def surplus_section(statements: dict[int, dict]) -> dict:
    """The `surplus_detail` section. Its year is the latest statement's, which can be before SITE_YEAR."""
    return {
        'year': max(statements, default=SITE_YEAR),
        'source': 'Annual Financial Statement (current fund surplus sheet) or audit',
        'statements': list(statements.values()),
    }


def agrees_with_statement(budgeted: float, used: float) -> bool:
    """Whether a budget's surplus is the amount that a statement says was used.

    Some audits print whole dollars only, so an amount without cents may differ by less than a dollar.
    """
    return abs(budgeted - used) < (CENT if used % 1 else DOLLAR)


def budgeted_surplus(budget: dict, used: float) -> float:
    """The surplus in a budget that a statement's cash line should match.

    The statement has its own line for surplus used with the state's consent. Some towns count it in the cash line
    instead, so if only the two together equal `used`, this is the total of both.
    """
    without_consent = sum_of_account(budget, SURPLUS_USED)
    total = without_consent + sum_of_account(budget, SURPLUS_USED_WITH_CONSENT)

    return total if agrees_with_statement(total, used) else without_consent


def surplus_checks(inputs: TownInputs, statements: dict[int, dict]) -> list[dict]:
    """Checks that each statement adds up, and that it used as much surplus as that year's budget says."""
    checks = []
    for year, statement in statements.items():
        if not statement['found']:
            continue

        reconciliation = statement['reconciliation']
        other_rows = '(+/- other rows) ' if statement.get('other_rows') else ''
        checks.append(
            check(
                f'surplus {statement["name"]}: opening + excess - appropriated {other_rows}= closing',
                reconciliation['passes_after_other_rows'],
                json.dumps(reconciliation),
            )
        )
        if year not in inputs.budgets:
            continue

        used = statement['appropriated_in_budget_cash']
        budgeted = budgeted_surplus(inputs.budgets[year], used)
        checks.append(
            check(
                f'surplus {statement["name"]}: amount appropriated in the AFS equals the budget surplus anticipated '
                f'({SURPLUS_USED})',
                agrees_with_statement(budgeted, used),
                f'AFS {format_amount(used)} vs budget {format_amount(budgeted)}',
            )
        )

    return checks
