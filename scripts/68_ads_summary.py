"""Reads a town's debt from its Annual Debt Statements (ADS), a state form.

  python3 -I scripts/68_ads_summary.py <result.json> <name>=<statement> ...

Each statement is a PDF's path in data/raw/. The result has, for each by its name, the summary on the form's first page:
gross debt, what the law lets the town deduct, and net debt, for each kind of debt; and the property value that the
limit on debt is worked out from. Every figure is as printed, and a blank cell is null. If a PDF has no summary that
could be read, its `found` is false.

The state changed the form for 2025, so there are two ways to read it.
"""

import argparse
import json
import re
import subprocess
from pathlib import Path

AMOUNT_COLUMNS = ('gross_debt', 'deduction', 'net_debt')

# The heading of the summary's columns, which both forms have, and what only the 2025 form's page has. In some PDFs the
# lines between the columns are read as the letter I.
SUMMARY_HEADING = re.compile(r'Gross Debt\s+(?:I\s+)?Deduction\s+(?:I\s+)?Net Debt')
FORM_2025 = re.compile(r'Muni Code:')

# The summary is on one of the first pages.
SUMMARY_PAGES = 3

NET_DEBT_PERCENT = re.compile(r'Net Debt expressed as a percentage[^\n]*?(?P<percent>[\d.]+)%')

# A row of the 2025 form: a number, a label, and three amounts, where "-" is zero. Aberdeen's copy has each amount in
# parentheses.
ROW_2025 = re.compile(
    r"""
    ^\s*(?:\d+\s+)?
    (?P<label>\S.*?\S)?\s*
    \(?\$\s*(?P<gross_debt>-|[\d,]+\.\d\d)\s*\)?\s*
    \(?\$\s*(?P<deduction>-|[\d,]+\.\d\d)\s*\)?\s*
    \(?\$\s*(?P<net_debt>-|[\d,]+\.\d\d)\s*\)?\s*$
    """,
    re.VERBOSE,
)

VALUATION_2025 = re.compile(r'(?P<year>\d{4}) Property\s+\(?\$\s*(?P<value>[\d,]+\.\d\d)')
YEAR_END_2025 = re.compile(r'Budget Year Ending:\s+(?P<month>\w+)\s+(?P<day>\d+)\s+(?P<year>\d{4})')

# The rows of the older form. A row's label and amounts can be spread over several lines.
OLDER_ROWS = {
    'school_local': re.compile(r'Total Bonds and Notes for Local\s+School\s+Purposes'),
    'school_regional': re.compile(r'Total Bonds and Notes for Regional\s+School Purposes'),
    'utilities': re.compile(r'Total Bonds and Notes for all Utilities'),
    'municipal_county_general_obligations': re.compile(r'Municipal/County General Obligations'),
    'total': re.compile(r'^\s*Total\s+(?=\$)', re.MULTILINE),
}

# A cell of the older form. A blank one has only its dollar sign.
OLDER_CELL = re.compile(r'\$\s*(?P<amount>[\d,]+\.\d\d)|\$(?=\s|$)')

OLDER_SUMMARY_END = re.compile(r'Equalized valuation basis')
OLDER_VALUATION = re.compile(r'Equalized Valuation Basis - Average of[^\n]*?\$(?P<value>[\d,]+\.\d\d)')
OLDER_FILING_DATE = re.compile(r'(?:FILED|Filed)\s+(?P<date>[\d/]+)')

# The town and year at the top of the older form, e.g. "Metuchen Borough - 2024".
OLDER_TITLES = (
    re.compile(r'Annual Debt Statement\s+\*?Official\*?\s+(?P<title>[^\n]*?)\s+Date Prepared'),
    re.compile(r'\*Official\*\s+(?P<title>[^\n]+?)\s{2,}Date Prepared:\s+\S+'),
)

# Sums of cents are not exact.
TOLERANCE = 0.01


def parse_amount(text: str) -> float:
    return 0.0 if text == '-' else float(text.replace(',', ''))


def name_row_2025(label: str) -> str:
    """The name of a row of the 2025 form in the result. The rows that are not of the form's own kinds are utilities."""
    if label == 'Total':
        return 'total'

    if 'Local School' in label:
        return 'school_local'

    if 'Regional School' in label:
        return 'school_regional'

    if label.startswith('Municipal/County'):
        return 'municipal_county_general_obligations'

    return f'utility: {label}'


def unused_name(name: str, rows: dict[str, dict]) -> str:
    """The name, with a number if another row has it already. Manchester has two water utilities with the same label."""
    if name not in rows:
        return name

    number = 2
    while f'{name} ({number})' in rows:
        number += 1

    return f'{name} ({number})'


def check_rows(rows: dict[str, dict]) -> dict:
    """The checks of a summary, for a statement's `checks` field. Without a total, there is nothing to check."""
    total = rows.get('total')
    if total is None:
        return {}

    gross, deduction, net = (total[column] for column in AMOUNT_COLUMNS)
    is_complete = None not in (gross, deduction, net)
    part_sum = sum(row['gross_debt'] or 0 for name, row in rows.items() if name != 'total')

    return {
        'checks': {
            'gross_minus_deduction_equals_net': is_complete and abs(gross - deduction - net) < TOLERANCE,
            'categories_sum_to_total_gross': gross is not None and abs(part_sum - gross) < TOLERANCE,
        }
    }


def read_percent(page: str) -> dict:
    """Net debt as a percentage of property value, as printed. Empty if the page has none."""
    match = NET_DEBT_PERCENT.search(page)

    return {'net_debt_pct_of_basis': float(match['percent'])} if match else {}


def read_2025_form(page: str) -> dict | None:
    """The summary on a page of the 2025 form, or None if no row could be read."""
    rows = {}
    for match in filter(None, map(ROW_2025.match, page.splitlines())):
        label = (match['label'] or '').strip()
        amounts = {column: parse_amount(match[column]) for column in AMOUNT_COLUMNS}

        # The form has spare rows for more utilities.
        if label or any(amounts.values()):
            rows[unused_name(name_row_2025(label), rows)] = amounts

    if not rows:
        return None

    summary = {'rows': rows, 'layout': '2025', **read_percent(page)}
    valuations = {match['year']: parse_amount(match['value']) for match in VALUATION_2025.finditer(page)}
    if valuations:
        summary['equalized_valuations_3yr'] = valuations

    if year_end := YEAR_END_2025.search(page):
        summary['statement_date'] = f'{year_end["month"]} {year_end["day"]}, {year_end["year"]}'

    return {**summary, **check_rows(rows)}


def read_older_rows(summary: str) -> dict[str, dict]:
    """The rows of the older form's summary. Each has the first three cells between its label and the next one."""
    found = {name: label.search(summary) for name, label in OLDER_ROWS.items()}
    labels = sorted(((match, name) for name, match in found.items() if match), key=lambda label: label[0].start())
    ends = [*(match.start() for match, _ in labels[1:]), len(summary)]

    rows = {}
    for (match, name), end in zip(labels, ends, strict=True):
        cells = [cell['amount'] for cell in OLDER_CELL.finditer(summary[match.end() : end])]
        if len(cells) >= len(AMOUNT_COLUMNS):
            rows[name] = {
                column: parse_amount(cell) if cell else None
                for column, cell in zip(AMOUNT_COLUMNS, cells, strict=False)
            }

    return rows


def read_older_form(page: str) -> dict:
    """The summary on a page of the form used before 2025."""
    summary = page[SUMMARY_HEADING.search(page).end() :]
    if end := OLDER_SUMMARY_END.search(summary):
        summary = summary[: end.start()]

    rows = read_older_rows(summary)
    result = {'rows': rows}
    if valuation := OLDER_VALUATION.search(page):
        result['equalized_valuation_basis'] = parse_amount(valuation['value'])

    result |= read_percent(page)
    if filing := OLDER_FILING_DATE.search(page):
        result['filed'] = filing['date']

    title = next(filter(None, (pattern.search(page) for pattern in OLDER_TITLES)), None)
    if title:
        result['header'] = title['title'].strip()

    return {**result, **check_rows(rows)}


def read_statement(text: str) -> dict:
    """A statement's summary, from its text with a form feed between pages."""
    pages = [
        (number, page)
        for number, page in enumerate(text.split('\f')[:SUMMARY_PAGES], start=1)
        if SUMMARY_HEADING.search(page)
    ]
    for number, page in pages:
        if FORM_2025.search(page) and (summary := read_2025_form(page)):
            return {'found': True, 'source_page': number, **summary}

    for number, page in pages:
        summary = read_older_form(page)

        return {'found': bool(summary['rows']), 'source_page': number, **summary}

    return {'found': False}


def parse_statement_argument(text: str) -> tuple[str, str]:
    """The name and the path in an argument such as "metuchen_2024=town_metuchen/2024/ads.pdf"."""
    name, separator, path = text.partition('=')
    if not separator:
        raise argparse.ArgumentTypeError(f'{text} is not <name>=<statement>')

    return name, path


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('result', type=Path)
    parser.add_argument('statements', nargs='+', type=parse_statement_argument, metavar='name=statement')
    options = parser.parse_args()

    results = {}
    for name, path in options.statements:
        text = subprocess.run(
            ['pdftotext', '-layout', Path('data/raw') / path, '-'], capture_output=True, text=True, check=True
        ).stdout
        results[name] = {'source_file': path, **read_statement(text)}

        total = results[name].get('rows', {}).get('total')
        print(f'{name}: net debt {total["net_debt"]:,.2f}' if total else f'{name}: no total found')

    options.result.write_text(json.dumps(results, indent=1))


if __name__ == '__main__':
    main()
