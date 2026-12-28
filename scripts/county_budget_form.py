"""Reads a county's budget from the state's form, a PDF file whose text can be read.

`read_budget` returns every revenue and appropriation line that has an amount for the budget's own year, with its page,
and the checks that they passed. It raises ValueError if a section's lines do not add up to its printed total, so a
line that was misread or missed does not go unnoticed.

All counties use one form, but fill it in differently. Some lines wrap, which leaves an amount beside no account code.
Codes can touch the label before them, and legal citations in labels look like amounts.
"""

import re
import subprocess
from collections import defaultdict
from collections.abc import Iterator
from decimal import Decimal
from pathlib import Path
from typing import NamedTuple

# A line's account code, with 1 for salaries or 2 for other expenses after it. A year at the end of the label can touch
# the code. Hudson County prints its own longer code too, e.g. "25-281-01", which is not one of these.
CODE = re.compile(r'(?<![\d-])(?:20\d\d)?(?P<code>\d\d-\d{3})(?:\s*(?P<kind>[12]))?(?=\s|$)')
CODE_EXAMPLES = {
    'County Clerk    20-120 1   547,700.00': ('20-120', '1'),
    'Assistance to Recipients27-345 2     5.00': ('27-345', '2'),
    'Development Grant FY 202541-798 2   5.00': ('41-798', '2'),
    'Surplus Anticipated   08-101  5,000,000.00': ('08-101', None),
    '(A) Salaries & Wages  25-281-01': None,
    'Judgments (N.J.S.A. 40A:4-45.3cc)': None,
}

# An amount. A year at the end of a wrapped label can touch it. A citation such as "40:23-8.11" is not one.
AMOUNT = re.compile(r'(?<![\d,.])(?<!\d-)(?:20\d\d)?(?P<amount>\d{1,3}(?:,\d{3})*\.\d\d)(?![\d)])')
AMOUNT_EXAMPLES = {
    'Sheriff   1,038,022.00': '1,038,022.00',
    'Grant FY 2025210,118.00': '210,118.00',
    'US Route-10,000,000.00': '10,000,000.00',
    'Aid to Disability Services (R.S. 40:23-8.11)': None,
    '55.13)   46-871': None,
    'Total   -': None,
}

# The marker of a line without a code, whose expense type is printed all the same.
LOOSE_KIND = re.compile(r'(?:^|\s)(?P<kind>[12])\s*$')

# Columns that are left empty on the form.
EMPTY_CELLS = re.compile(r'(?:\s+(?:-|X{5,}|\$))+\s*$')

EXPENSE_KINDS = {'1': 'salaries_and_wages', '2': 'other_expenses'}

# What the first two digits of an operating appropriation's code mean, in the state's chart of accounts.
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
    # Landfills and other solid waste.
    '32': 'publicWorks',
    '34': 'other',
    '35': 'other',
    '36': 'pensions',
    '37': 'other',
    '40': 'grantFundedPrograms',
    '41': 'grantFundedPrograms',
    # Services shared with other governments.
    '42': 'other',
    # Courts, as in the towns' budgets.
    '43': 'publicSafety',
    '44': 'capital',
    '45': 'debtService',
    # Deferred charges: amounts of earlier years that this budget pays for.
    '46': 'other',
}

# Lines that some counties put under another function than most do, so that a service is in the same category everywhere:
# what the county pays for its patients in the state's mental hospitals, and its detention center for young people.
CATEGORY_BY_LABEL = (
    (
        re.compile(r'patients in state inst|greystone hospital|nj division of mental health', re.IGNORECASE),
        'healthAndHumanServices',
    ),
    (re.compile(r'^juvenile detention center', re.IGNORECASE), 'publicSafety'),
)

# The printed total of each section, and the revenue category of the lines before it.
REVENUE_SECTIONS = {
    '08-001': 'localRevenues',
    '09-001': 'stateAid',
    '08-002': 'stateAid',
    '10-001': 'grants',
    '08-004': 'otherRevenue',
}

OPERATIONS, GRANTS, CAPITAL, DEBT, STATUTORY = '34-199', '40-999', '44-999', '45-999', '46-999'

# The printed total of each section of appropriations, and the category of its lines. None goes by each line's code.
APPROPRIATION_SECTIONS = {
    OPERATIONS: None,
    GRANTS: 'grantFundedPrograms',
    CAPITAL: 'capital',
    DEBT: 'debtService',
    STATUTORY: None,
}
CONTINGENT, JUDGMENTS = '34-305', '37-480'
ALL_REVENUE, ALL_APPROPRIATIONS, PROPERTY_TAX = '13-299', '34-499', '07-190'

# Lines that are printed again in the revenue summary, and what they are.
SUMMARY_LINES = {'08-101': 'surplus', '08-102': 'surplus', '15-499': 'delinquentTaxes', PROPERTY_TAX: 'propertyTax'}
SUMMARY_TOTALS = ('13-099', '13-199', ALL_REVENUE)

# Lines that repeat amounts already counted: totals, and the split of a total into salaries and other expenses.
REPEATED = re.compile(r'^(?:\([A-F]\) )?(?:sub)?total|^detail:|^salaries & wages$|^other expenses$', re.IGNORECASE)
SPLIT_CODES = {'34-201', CONTINGENT}
DEFERRED_TOTAL = re.compile(r'^total deferred charges$', re.IGNORECASE)

# Lines that mean nothing without the heading above them: a department's two lines, the parts of a debt payment, and
# the parts of a heading that ends with a colon.
PLAIN_LABEL = re.compile(
    r'^(?:\([A-Z]\) )?(?:.*?)(?P<kind>salar(?:y|ies) (?:and|an|&) wages?|other expenses?):?$', re.IGNORECASE
)
DEBT_PART = re.compile(r'^\([a-d]\) ')
NAMED_PART = re.compile(
    r'^(?:principal|interest|administration|services|local|state|federal|private|county|salaries'
    r'|(?:administration - )?county share|january - june|july - december)$',
    re.IGNORECASE,
)
LETTERED_PART = re.compile(r'^\([A-Z]\) ')
NAMED_PARTS = {'Board of Social Services:'}

# A county's own longer code, printed after the label. Hudson County does this.
OWN_CODE = re.compile(r'\s*\d\d-\d{3}-\d\d$')

# A label that only says that the line is the county's part of the grant on the line before it.
MATCHING_FUNDS = 'Match'

# The end of a label that began on a line above.
CONTINUED = re.compile(r'^(?:$|\(|[a-z])')

# The judgments against the county look like a part of the heading above them, but stand on their own.
JUDGMENTS_LABEL = re.compile(r'^(?:\(F\) )?judgments\b', re.IGNORECASE)

# The headings of the columns, on every page of appropriations.
COLUMN_HEADING = re.compile(
    r'^(?:Appropriation All Transfers|FCOA\b|8\. GENERAL APPROPRIATIONS|\([A-E]\) .*(?:Operations|Improvements|Service|Expenditures)'
    r'|CURRENT FUND|Emergency As Modified)'
)

# What a line of the operating section without any code is for, by its label. The rest are "other".
UTILITIES = re.compile(r'utility expenses|^lighting', re.IGNORECASE)


class PrintedLine(NamedTuple):
    """One line of a budget page that has an account code, an amount or a heading."""

    page: int
    label: str
    code: str | None
    kind: str | None

    # The amount in the column of the budget's own year.
    amount: Decimal | None

    # Whether any column has an amount.
    has_amounts: bool = False


class Budget(NamedTuple):
    revenues: list[dict]
    revenue_totals: dict[str, Decimal]
    appropriations: list[dict]
    appropriation_totals: dict[str, Decimal]
    checks: list[dict]


def money(text: str) -> Decimal:
    return Decimal(text.replace(',', ''))


def read_pages(path: Path) -> list[str]:
    """The text of each page of a PDF file, laid out as printed."""
    result = subprocess.run(['pdftotext', '-layout', path, '-'], capture_output=True, text=True, check=True)

    return result.stdout.split('\f')


def year_column(page: str, year: int) -> tuple[float, float] | None:
    """The middles of the headings of the budget year's column and of the one before it.

    Revenue pages head them "2025" and "2024", and appropriation pages "for 2025" and "for 2024".
    """
    heading = re.compile(rf'(?<!\d)(?P<current>(?:for )?{year})\s{{3,}}(?P<previous>(?:for )?{year - 1})(?!\d)')
    for line in page.split('\n'):
        if match := heading.search(line):
            return sum(match.span('current')) / 2, sum(match.span('previous')) / 2

    return None


def clean(text: str) -> str:
    return re.sub(r'\s+', ' ', EMPTY_CELLS.sub('', text)).strip()


def read_lines(page: str, number: int, columns: tuple[float, float]) -> Iterator[PrintedLine]:
    """The lines of one budget page. `columns` is what `year_column` returns for it."""
    # Amounts are aligned on the right, so where one ends tells its column, however short it is.
    _, previous_column = columns
    for text in page.split('\n'):
        codes = list(CODE.finditer(text))
        code = codes[-1] if codes else None
        amounts = [match for match in AMOUNT.finditer(text) if not code or match.start() >= code.end('code')]
        if not code and not amounts:
            yield PrintedLine(number, clean(text), None, None, None)
            continue

        in_column = [match for match in amounts if match.end() < previous_column]
        if len(in_column) > 1:
            raise ValueError(f'Page {number}: two amounts in one column: {text.strip()}')

        label = OWN_CODE.sub('', clean(text[: code.start() if code else amounts[0].start()]))
        kind = code['kind'] if code else None
        if not code and (loose := LOOSE_KIND.search(label)):
            kind, label = loose['kind'], label[: loose.start()].strip()

        amount = money(in_column[0]['amount']) if in_column else None
        yield PrintedLine(number, label, code['code'] if code else None, kind, amount, bool(amounts))


def section_lines(pages: list[str], title: str, year: int) -> Iterator[PrintedLine]:
    """Every line of the pages with this title, in order."""
    for number, page in enumerate(pages, start=1):
        columns = year_column(page, year) if title in page else None
        if columns:
            yield from read_lines(page, number, columns)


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

        if line.code in REVENUE_SECTIONS or REPEATED.match(line.label) or line.code in SUMMARY_TOTALS:
            if line.code and line.code not in printed:
                printed[line.code] = amount

            continue

        if not amount:
            continue

        item = {'label_in_source': line.label, 'fcoa': line.code, 'amount': amount, 'source_page': line.page}
        if line.code in SUMMARY_LINES:
            if line.code not in printed:
                printed[line.code] = amount
                revenues.append({'category': SUMMARY_LINES[line.code], **item})

            continue

        waiting.append(item)

    # The levy's own line starts with "Total", because it is a total of the towns' shares.
    if PROPERTY_TAX in printed and not any(item['fcoa'] == PROPERTY_TAX for item in revenues):
        page = next(number for number, page in enumerate(pages, start=1) if PROPERTY_TAX in page)
        revenues.append(
            {
                'category': 'propertyTax',
                'label_in_source': 'Total Amount to be Raised by Taxes for Support of County Budget',
                'fcoa': PROPERTY_TAX,
                'amount': printed[PROPERTY_TAX],
                'source_page': page,
            }
        )

    if waiting:
        raise ValueError(f'{year}: revenue lines after the last section: {waiting[:3]}')

    checks.append(check_total(year, 'all revenue', revenues, printed.get(ALL_REVENUE)))

    return revenues, printed, checks


def full_label(heading: str, label: str) -> str:
    """A line's label, after the heading above it if it needs that to be understood."""
    if JUDGMENTS_LABEL.match(label):
        return label

    if match := PLAIN_LABEL.search(label):
        # One line of Middlesex County's 2025 budget is misprinted "SalaSalaries and Wages".
        return f'{heading.rstrip(":")} - {match["kind"]}'

    if part := LETTERED_PART.match(label):
        return f'{heading.rstrip(":")} - {label[part.end() :]}'

    if DEBT_PART.match(label) or NAMED_PART.match(label) or heading in NAMED_PARTS:
        return f'{heading.rstrip(":")} - {label}'

    return label or heading


class Wrapped:
    """The start of a label that wraps: the lines since the last amount or empty line, which have no amounts."""

    def __init__(self) -> None:
        self.labels: list[str] = []
        self.code: str | None = None

    def add(self, line: PrintedLine) -> None:
        """Takes in a line without an amount for the budget's year."""
        # A heading, and a line of another year, are complete.
        if line.label.endswith(':') or line.has_amounts or not (line.label or line.code):
            self.__init__()

            return

        # The expense type can be printed on its own line, before the rest of the label.
        self.labels.append(re.sub(r'^2 (?:- )?', '', line.label))
        self.code = line.code or self.code

    def complete(self, line: PrintedLine) -> PrintedLine:
        """The line with the whole of its label, and its code if that is on a line above. Starts over."""
        labels, code = self.labels, self.code
        self.__init__()
        is_plain = PLAIN_LABEL.search(line.label) or REPEATED.match(line.label) or NAMED_PART.match(line.label)
        if is_plain or (line.code and not CONTINUED.match(line.label)):
            return line

        label = re.sub(r'^2 (?:- )?', '', line.label)

        return line._replace(label=' '.join([*labels, label]).strip(), code=line.code or code)


def categorize(code: str | None, label: str, uncoded: str) -> str:
    """The category of an operating line. `uncoded` is that of a line without a code, unless its label tells."""
    for pattern, category in CATEGORY_BY_LABEL:
        if pattern.search(label):
            return category

    if code:
        return FUNCTIONS.get(code[:2], 'other')

    return 'utilities' if UTILITIES.search(label) else uncoded


def describe_appropriation(line: PrintedLine, heading: str, category: str) -> dict:
    item = {
        'category': category,
        'label_in_source': full_label(heading, line.label),
        'fcoa': line.code,
        'amount': line.amount,
        'source_page': line.page,
    }
    if line.kind:
        item['expense_type'] = EXPENSE_KINDS[line.kind]

    return item


def is_repeated(line: PrintedLine) -> bool:
    """Whether a line only repeats amounts that other lines have."""
    # A department's own lines have the same labels as the split of a total, but have a code or an expense type.
    if line.code is None and line.kind:
        return False

    return line.code == ALL_APPROPRIATIONS or bool(
        REPEATED.match(line.label) and (line.code is None or line.code in SPLIT_CODES)
    )


def read_appropriations(pages: list[str], year: int) -> tuple[list[dict], dict[str, Decimal], list[dict]]:
    """A budget's appropriation lines, its printed totals by code, and the checks they passed."""
    appropriations: list[dict] = []
    waiting: list[dict] = []
    printed: dict[str, Decimal] = {}
    checks = []
    heading, wrapped = '', Wrapped()
    deferred_total: Decimal | None = None
    for line in section_lines(pages, 'CURRENT FUND - APPROPRIATIONS', year):
        if COLUMN_HEADING.match(line.label):
            continue

        is_heading = not line.has_amounts and (line.code is None or line.kind is None)
        if is_heading and line.label and not is_repeated(line):
            heading = line.label

        if line.amount is None and line.code not in APPROPRIATION_SECTIONS and not is_repeated(line):
            wrapped.add(line)
            continue

        line = wrapped.complete(line)
        amount = line.amount or Decimal(0)
        if line.code in APPROPRIATION_SECTIONS and line.code not in printed:
            printed[line.code] = amount
            category = APPROPRIATION_SECTIONS[line.code]
            if category:
                waiting = [{**item, 'category': category} for item in waiting]

            # The total of the last section leaves out its deferred charges, which have a total of their own.
            total = amount + (deferred_total or 0) if line.code == STATUTORY else amount
            checks.append(check_total(year, f'appropriation section {line.code}', waiting, total))
            appropriations += waiting
            waiting = []
            continue

        if DEFERRED_TOTAL.match(line.label):
            deferred_total = amount

        if is_repeated(line):
            if line.code and line.code not in printed:
                printed[line.code] = amount

            continue

        # Below the last section are the judgments, and a summary that prints them and each section's total again.
        if STATUTORY in printed and (line.code != JUDGMENTS or JUDGMENTS in printed):
            continue

        if not amount:
            continue

        if line.label == MATCHING_FUNDS and waiting:
            line = line._replace(label=f'{waiting[-1]["label_in_source"]} - {MATCHING_FUNDS}')

        # After the total of the deferred charges come the contributions to pension funds.
        uncoded = 'other' if deferred_total is None else 'pensions'
        item = describe_appropriation(line, heading, categorize(line.code, full_label(heading, line.label), uncoded))
        if line.code == CONTINGENT or STATUTORY in printed:
            # These lines stand on their own, outside the sections.
            printed[line.code] = amount
            appropriations.append(item)
            continue

        waiting.append(item)

    if waiting:
        raise ValueError(f'{year}: appropriation lines after the last section: {waiting[:3]}')

    checks.append(check_total(year, 'all appropriation', appropriations, printed.get(ALL_APPROPRIATIONS)))

    return appropriations, printed, checks


def read_budget(path: Path, year: int) -> Budget:
    """A budget's lines, its printed totals and the checks they passed. Raises ValueError if anything does not add up."""
    pages = read_pages(path)
    revenues, revenue_totals, revenue_checks = read_revenues(pages, year)
    appropriations, appropriation_totals, appropriation_checks = read_appropriations(pages, year)
    if revenue_totals[ALL_REVENUE] != appropriation_totals[ALL_APPROPRIATIONS]:
        raise ValueError(f'{year}: the budget does not balance')

    return Budget(
        revenues, revenue_totals, appropriations, appropriation_totals, [*revenue_checks, *appropriation_checks]
    )


def by_category(lines: list[dict]) -> dict[str, Decimal]:
    totals: dict[str, Decimal] = defaultdict(Decimal)
    for line in lines:
        totals[line['category']] += line['amount']

    return dict(totals)
