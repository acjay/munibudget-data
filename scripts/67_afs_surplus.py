"""Reads what a town had left in its general budget from its Annual Financial Statement (AFS), a state form.

  python3 -I scripts/67_afs_surplus.py <name> <statement> <year>

Run it in a folder made by rebuild.py. The statement is a PDF's path in data/raw/. It writes
data/interim/munibudget/surplus_<name>.json, from the form's sheet "SURPLUS - CURRENT FUND", which gives the balance on
January 1, what was added and used in the year, and the balance on December 31. If the PDF has no such sheet, `found` is
false.

A few towns' years run from July to June. The fields' names are the same for them, and `fiscal_year_note` says so.
"""

import argparse
import json
import re
import subprocess
from pathlib import Path

RESULTS = Path('data/interim/munibudget')

# An amount with cents, in parentheses or after a minus sign if it is negative.
AMOUNT = r'(?P<amount>\(?-?[\d,]+\.\d\d\)?)'

# The rest of a line after its amount. The form prints x's in the column, debit or credit, that a line does not use.
LINE_END = r'\s*(?:x{9})?\s*$'

SHEET_TITLE = re.compile(r'SURPLUS\s*-\s*CURRENT FUND')

# The labels of the lines that are read, by the name of each in the result.
LINES = {
    'opening_balance_jan1': r'Balance\s*-\s*(?:January|July) 1\b',
    'excess_from_operations': r'Excess Resulting from (?:Fiscal Year )?\d{4} Operations',
    'appropriated_in_budget_cash': r'Amount Appropriated in the (?:Fiscal Year )?\d{4} Budget\s*-\s*Cash',
    'closing_balance_dec31': r'Balance\s*-\s*(?:December 31|June 30)',
}

FISCAL_YEAR_START = re.compile(r'Balance\s*-\s*July 1, (?P<year>\d{4})', re.IGNORECASE)

# Lines 2 and 6 of the sheet are blank, for a town to write in. What it writes there reduces the balance.
OTHER_LINE = re.compile(r'^\s*(?P<line>[26])\.\s+(?P<label>\S[^\n]*?)\s{2,}' + AMOUNT + LINE_END, re.MULTILINE)

# The lines whose text is kept, to compare with the figures.
KEPT_LINE = re.compile(r'Balance\s*-\s*(?:January|December|July|June)|Excess Resulting|Appropriated in', re.IGNORECASE)
KEPT_LENGTH = 150

# Sums of cents are not exact.
TOLERANCE = 0.01


def parse_amount(text: str) -> float:
    amount = float(text.strip('()-').replace(',', ''))

    return -amount if text.startswith(('(', '-')) else amount


def find_amount(sheet: str, label: str) -> float | None:
    """The amount on the line with a label: the one that ends the line or, if other text does, the first."""
    at_end = re.search(label + r'[^\n]*?' + AMOUNT + LINE_END, sheet, re.IGNORECASE | re.MULTILINE)
    match = at_end or re.search(label + '.*?' + AMOUNT, sheet, re.IGNORECASE)

    return parse_amount(match['amount']) if match else None


def is_surplus_sheet(page: str) -> bool:
    has_opening = re.search(LINES['opening_balance_jan1'], page, re.IGNORECASE)

    return SHEET_TITLE.search(page) is not None and has_opening is not None


def reconcile(amounts: dict[str, float | None], other_total: float) -> dict:
    """Whether the opening balance and the year's changes give the closing balance.

    Raises ValueError if a line could not be read.
    """
    missing = [name for name, amount in amounts.items() if amount is None]
    if missing:
        raise ValueError(f'the surplus sheet has no amount for {", ".join(missing)}')

    closing = amounts['closing_balance_dec31']
    calculated = (
        amounts['opening_balance_jan1'] + amounts['excess_from_operations'] - amounts['appropriated_in_budget_cash']
    )

    return {
        'opening+excess-appropriated': round(calculated, 2),
        'closing_printed': closing,
        'difference': round(calculated - closing, 2),
        'other_rows_total': round(other_total, 2),
        'passes_after_other_rows': abs(calculated - other_total - closing) < TOLERANCE,
    }


def read_statement(text: str) -> dict:
    """The surplus sheet's figures, from the text of a statement with a form feed between pages."""
    sheets = ((number, page) for number, page in enumerate(text.split('\f'), start=1) if is_surplus_sheet(page))
    number, sheet = next(sheets, (None, None))
    if sheet is None:
        return {'found': False}

    amounts = {name: find_amount(sheet, label) for name, label in LINES.items()}
    other_lines = [
        {'row': int(match['line']), 'label': match['label'].strip(), 'amount': parse_amount(match['amount'])}
        for match in OTHER_LINE.finditer(sheet)
        if 'xxxxxxxxx' not in match['label']
    ]

    fiscal_year = FISCAL_YEAR_START.search(sheet)
    notes = {}
    if fiscal_year:
        start = int(fiscal_year['year'])
        notes['fiscal_year_note'] = (
            f"The town's year runs from July to June, so the opening balance is of July 1, {start}, and the closing "
            f'balance of June 30, {start + 1}'
        )

    return {
        'found': True,
        'source_page': number,
        **notes,
        **amounts,
        'other_rows': other_lines,
        'line_text': [line.strip()[:KEPT_LENGTH] for line in sheet.splitlines() if KEPT_LINE.search(line)],
        'reconciliation': reconcile(amounts, sum(line['amount'] for line in other_lines)),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('name')
    parser.add_argument('statement')
    parser.add_argument('year', type=int)
    options = parser.parse_args()

    text = subprocess.run(
        ['pdftotext', '-layout', Path('data/raw') / options.statement, '-'], capture_output=True, text=True, check=True
    ).stdout
    result = {'name': options.name, 'year': options.year, 'source_file': options.statement, **read_statement(text)}
    (RESULTS / f'surplus_{options.name}.json').write_text(json.dumps(result, indent=1))

    if result['found']:
        outcome = 'adds up' if result['reconciliation']['passes_after_other_rows'] else 'DOES NOT add up'
        print(f'{options.name}: surplus at the end of the year {result["closing_balance_dec31"]:,.2f}; {outcome}')
    else:
        print(f'{options.name}: no surplus sheet found')


if __name__ == '__main__':
    main()
