"""Reads the lines of a town's adopted budget, on New Jersey's budget form, into JSON (budget_lines.py).

  python3 -I scripts/60_munibudget_lines.py <budget> <year> <result.json>

The budget is a PDF with text, the state's form as an Excel workbook (budget_workbook.py), the .txt file that
59_read_scanned_budget.py makes from a scan, or the .csv file of a budget copied by eye (copied_budget.py). A line's page
is its page of the PDF, or its sheet's place in the workbook.

The form prints amounts for several years side by side, so an amount is the budget year's only if it is under that year's
heading. A blank cell is never filled from a neighbouring column. Nothing is estimated, and a line without a printed
account code has none.
"""

import argparse
import itertools
import json
import re
import subprocess
import sys
from collections import defaultdict
from collections.abc import Collection, Iterator
from dataclasses import dataclass
from enum import Enum
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from budget_lines import BudgetLine, BudgetLines
from budget_workbook import workbook_text
from copied_budget import read_copied_budget

# An amount with cents, e.g. "1,234.56", "$ 1,234.56" or, if negative, "(1,234.56)". A long label can run into an amount
# of thousands, as in "Program Grant1,500,000.00" (Franklin in Somerset County). Fewer than three letters are not a word,
# but a scan's misread code, as in "44999a1,250,000.00".
AMOUNT = re.compile(r'(?:(?<![\w.,:/\-])|(?<=[a-z]{3})(?=\d{1,3},\d{3}))\(?\$?\s?\d{1,3}(?:,\d{3})*\.\d\d(?!\d)\)?')

# An account code, and the number after it for the kind of expense, e.g. "20-100 2".
ACCOUNT = re.compile(r'(?<![\d-])(?P<code>\d{2}-\d{3})(?!\d)(?:\s+(?P<suffix>[12])(?=\s))?')

# The kind of expense at the end of a label, where the line has no code.
LABEL_SUFFIX = re.compile(r'\s(?P<suffix>[12])$')

# A code as Cranford prints it: "20.100- 2" for "20-100 2". It is rewritten, at the same width, before the line is read.
DOTTED_CODE = re.compile(r'(?<![\d.,])(?P<group>\d{2})\.(?P<account>\d{3})-(?=\s)')

# A space that the PDF puts before a comma of an amount, as in "1 ,234.56".
SPACE_BEFORE_COMMA = re.compile(r'(?<=\d) ,')

# An amount typed as bare digits between a code and the next amount, as in "25-250    2000    2,000.00" (Westwood). It is
# rewritten with its cents, ending where it ended before.
BARE_AMOUNT = re.compile(r'(?<=\d{2}-\d{3})(?P<gap>\s{4,})(?P<whole>\d{4,6})(?=\s{2,}[\d,]+\.\d\d(?!\d))')

# The same on a line without a code, where the other columns are empty: "HISTORIC PRESERVATION GRANT    360    -    -"
# (Kinnelon). A single digit there is a kind of expense: 1 for salaries, 2 for other expenses.
BARE_AMOUNT_BEFORE_DASHES = re.compile(r'(?<=[A-Za-z]{3})(?P<gap>\s{4,})(?P<whole>\d{2,6})(?=\s{2,}-\s{2,}-)')

# A line that names only the kind of expense, under a department's heading.
EXPENSE_KIND = re.compile(r'(?:Salar(?:ies|y)\s*(?:&|and)\s*Wages|Other Expenses?)', re.IGNORECASE)

# What a scan's leftover marks read as at the end of a label: one or two small letters, a lone S, or punctuation.
LABEL_MARKS = re.compile(r'(?:\s+(?:[a-z]{1,2}|S|[^\w\s)&]+))+$')

# The number before a scan's first line, whose full stop is not always read, as in "1 Surplus Anticipated".
SURPLUS_NUMBER = re.compile(r'^\d\.?\s+(?=Surplus Anticipated)')

# Where a scan ran two words together, as in "TotalSection" or "ofHealth". A name such as "McGinnis" is left whole.
JOINED_WORDS = re.compile(r'(?<=[a-z])(?<!\bMc)(?=[A-Z])')


# An amount in a scan, in which any comma may have been read as a period. The last period is the decimal point.
SCANNED_AMOUNT = re.compile(r'(?<![\d.,])(?P<whole>\d{1,3}(?:[.,]\d{3})+)\.(?P<cents>\d\d)(?!\d)')

SHEET_NUMBER = re.compile(r'\bSheet\s+(?P<sheet>\d+[a-z]?)\b')
# The code of the total of a utility's appropriations.
UTILITY_TOTAL = '55-599'

UTILITY_TITLE = re.compile(r'DEDICATED\s+(?P<name>.+?)\s+UTILITY BUDGET')
REVENUE_SECTION = re.compile(r'Section (?P<letter>[A-G]):')

# The start of an appropriation section's heading, e.g. "(A) Operations". A scan can lose either parenthesis.
APPROPRIATION_SECTION = re.compile(r'\s*\([A-Z]\)')
SCANNED_APPROPRIATION_SECTION = re.compile(r'\s*(?:\(?[A-Z]\)|\([A-Z]\s)')

# Where the columns start after a heading in a scan, whose gaps between words vary too much to go by.
SCANNED_COLUMNS = re.compile(r'(?:for \d{4}|\d\d-\d{3}|XXXX).*')

# Words of the form's own titles and column heads, which are not the heading of a department.
FORM_WORDS = re.compile(
    r'FCOA|Appropriated|Appropriation|Expended|Emergency\s*$|Reserved|Paid or|CAPS|GENERAL APPROPRIATIONS'
    r'|GENERAL REVENUES|Sheet|CURRENT FUND|ANTICIPATED|Anticipated|Realized|XXXX|^\d+\.|Modified|Charged'
    r'|continued|Continued'
)

# A heading has at least this many letters, and is shorter than this many characters.
FEWEST_HEADING_LETTERS = 3
HEADING_LENGTH_LIMIT = 150
SHORTEST_SCANNED_HEADING = 4

# A page's title is in its first lines. The line with its sheet number has little else.
TITLE_LINES = 12
SHEET_LINE_LENGTH = 40

# How far an amount's right edge may be from its column's: this many characters to the left, or this part of the way to
# the next column.
CHARACTERS_LEFT_OF_COLUMN = 8
PART_OF_WAY_TO_NEXT_COLUMN = 0.85

# The longest that pdftotext may take, in seconds.
TIME_LIMIT = 170


class PageKind(Enum):
    """The kinds of page that have lines to read. The value is the field of BudgetLines that gets them."""

    REVENUES = 'revenues_raw'
    APPROPRIATIONS = 'appropriations_raw'
    UTILITY = 'utilities_raw'


@dataclass(frozen=True)
class Column:
    """The budget year's column: where its heading ends, and where an amount in it can end."""

    edge: int
    start: int
    end: float


@dataclass(frozen=True)
class ParsedLine:
    label: str
    code: str | None
    suffix: str | None

    # Whether the line has an amount for any year, and the budget year's amount.
    has_amounts: bool
    amount: float | None


@dataclass
class Headings:
    """The headings that the next line of a page is under."""

    section: str | None = None
    block: str | None = None
    parent: str | None = None
    parent_code: str | None = None


def parse_amount(text: str) -> float:
    amount = float(re.sub(r'[^\d.]', '', text))

    return -amount if text.startswith('(') else amount


def repair_line(line: str) -> str:
    """The line with codes and amounts written in the usual way."""
    line = DOTTED_CODE.sub(lambda match: f'{match["group"]}-{match["account"]} ', SPACE_BEFORE_COMMA.sub(',', line))

    for bare_amount in (BARE_AMOUNT, BARE_AMOUNT_BEFORE_DASHES):
        line = bare_amount.sub(lambda match: f'{int(match["whole"]):,}.00'.rjust(len(match[0])), line)

    return line


def tidy_label(label: str) -> str:
    """A scanned label without the marks around it, and with joined words separated."""
    label = JOINED_WORDS.sub(' ', SURPLUS_NUMBER.sub('', label))

    return re.sub(r'^[-“”"\s]+', '', LABEL_MARKS.sub('', label)).rstrip(' .“”"')


def find_column(lines: list[str], year: int) -> Column | None:
    """The budget year's column, from the line that heads it and the prior year's."""

    def ends_of(heading: int, line: str) -> list[int]:
        return [match.end() for match in re.finditer(rf'(?<!\d){heading}(?!\d)', line)]

    for line in lines:
        # The page's title can name both years too.
        if 'CURRENT FUND' in line:
            continue

        year_ends = ends_of(year, line)
        if not year_ends:
            continue

        edge = year_ends[0]
        next_edge = next((end for end in ends_of(year - 1, line) if end > edge), None)
        if next_edge is not None:
            width = next_edge - edge

            return Column(edge, edge - CHARACTERS_LEFT_OF_COLUMN, edge + width * PART_OF_WAY_TO_NEXT_COLUMN)

    return None


def find_page_kind(lines: list[str], is_scan: bool) -> PageKind | None:
    titles = lines[:TITLE_LINES]
    revenues, appropriations = 'CURRENT FUND - ANTICIPATED REVENUES', 'CURRENT FUND - APPROPRIATIONS'
    if is_scan:
        # A scan's titles can have a space in a word, or a dash missing.
        titles = [re.sub(r'[^A-Z]', '', title) for title in titles]
        revenues, appropriations = (re.sub(r'[^A-Z]', '', title) for title in (revenues, appropriations))
    elif find_utility(lines):
        # A scan's utility pages are left out: their lines were not read well enough to add up to the printed totals.
        return PageKind.UTILITY

    if any(revenues in title for title in titles):
        return PageKind.REVENUES

    if any(appropriations in title for title in titles):
        return PageKind.APPROPRIATIONS

    return None


def find_utility(lines: list[str]) -> str | None:
    """The name of the utility whose budget is on the page."""
    match = UTILITY_TITLE.search('\n'.join(lines[:TITLE_LINES]))

    return match['name'].strip() if match else None


def find_sheet(lines: list[str]) -> str | None:
    """The sheet number that the page prints, by itself, at its end."""
    matches = [SHEET_NUMBER.search(line) for line in lines if len(line.strip()) < SHEET_LINE_LENGTH]

    return next((match['sheet'] for match in reversed(matches) if match), None)


def parse_line(line: str, column: Column, is_scan: bool) -> ParsedLine:
    amounts = list(AMOUNT.finditer(line))
    account = ACCOUNT.search(line)
    in_column = [match for match in amounts if column.start <= match.end() <= column.end]
    nearest = min(in_column, key=lambda match: abs(match.end() - column.edge), default=None)

    # The label is what comes before the code or, without one, the first amount.
    label_end = account.start() if account else amounts[0].start() if amounts else len(line)
    label = line[:label_end].strip()
    if is_scan and not amounts and not account:
        # Marks far to the right of a heading are not part of it.
        label = re.split(r'\s{4,}', label)[0]

    label = re.sub(r'\s{2,}', ' ', label)
    suffix = account['suffix'] if account else None
    label_suffix = LABEL_SUFFIX.search(label)
    if label_suffix and not account:
        suffix = label_suffix['suffix']
        label = label[: label_suffix.start()]

    label = label.strip().lstrip('/ ').strip()

    return ParsedLine(
        label=tidy_label(label) if is_scan else label,
        code=account['code'] if account else None,
        suffix=suffix,
        has_amounts=bool(amounts),
        amount=parse_amount(nearest[0]) if nearest else None,
    )


def find_heading(label: str, is_scan: bool) -> str | None:
    """The heading that a line without a code or an amount gives to the lines below it, if it is one."""
    heading = re.sub(r'[\s\-]+$', '', label)
    if is_scan and (len(heading) < SHORTEST_SCANNED_HEADING or EXPENSE_KIND.fullmatch(heading)):
        return None

    letters = sum(character.isalpha() for character in heading)
    if letters < FEWEST_HEADING_LETTERS or len(heading) >= HEADING_LENGTH_LIMIT:
        return None

    if FORM_WORDS.search(heading) or re.match(r'\(?[A-Z]\)', heading):
        return None

    return heading


def find_appropriation_section(line: str, is_scan: bool) -> str | None:
    """The heading of a section of the appropriations, if the line is one."""
    if is_scan:
        is_section = SCANNED_APPROPRIATION_SECTION.match(line)

        return re.sub(r'\s+', ' ', SCANNED_COLUMNS.sub('', line)).strip() if is_section else None

    return re.sub(r'\s{2,}.*', '', line.strip()) if APPROPRIATION_SECTION.match(line) else None


def update_section(headings: Headings, line: str, kind: PageKind, is_summary: bool, is_scan: bool) -> None:
    """Note the section of the form that starts at a line, if one does."""
    if kind is PageKind.REVENUES:
        section = REVENUE_SECTION.search(line)
        if section:
            headings.section = section['letter']

        if 'Surplus Anticipated' in line and not is_summary and headings.section is None:
            headings.section = 'surplus'

    if kind is PageKind.APPROPRIATIONS:
        headings.section = find_appropriation_section(line, is_scan) or headings.section
        if 'Public and Private Programs Offset by Revenues' in line:
            headings.block = 'grants'


def join_utility_total(lines: list[str]) -> list[str]:
    """A utility page's lines, with the code of its total appropriations and the amounts on one line.

    The form's heading for that total is so long that some budgets print the amounts on the line below the code. Read
    apart, the amounts would be one more line of spending.
    """
    for index, line in enumerate(lines):
        if UTILITY_TOTAL in line and not AMOUNT.search(line):
            following = next((later for later in range(index + 1, len(lines)) if AMOUNT.search(lines[later])), None)
            if following is None or ACCOUNT.search(lines[following]):
                return lines

            # The amounts stay where they are, because the budget's columns are told apart by it.
            amounts_start = AMOUNT.search(lines[following]).start()
            total = f'{UTILITY_TOTAL}  '.rjust(amounts_start) + lines[following][amounts_start:]

            return [*lines[:index], total, *lines[following + 1 :]]

    return lines


def read_page(lines: list[str], page: int, kind: PageKind, column: Column, is_scan: bool) -> Iterator[BudgetLine]:
    """The lines of a page that have an amount for the budget year."""
    sheet = find_sheet(lines)
    is_summary = any('Summary of Revenues' in line for line in lines)
    extra = {}
    if kind is PageKind.REVENUES:
        extra = {'summary_page': is_summary}
    elif kind is PageKind.UTILITY:
        extra = {'utility': find_utility(lines)}
        lines = join_utility_total(lines)

    headings = Headings()
    for original in lines:
        if not original.strip() or 'Docusign' in original:
            continue

        line = repair_line(original)
        update_section(headings, line, kind, is_summary, is_scan)
        parsed = parse_line(line, column, is_scan)
        if not parsed.has_amounts and not parsed.code:
            heading = find_heading(parsed.label, is_scan)
            if heading:
                headings.parent, headings.parent_code = heading, None

            continue

        # Some budgets print a department's code on its heading, and none on the salaries and expenses below it.
        # A line with a code but no "1" or "2" (salaries or other expenses) and no amount is such a heading.
        is_department = parsed.code and not parsed.has_amounts and not parsed.suffix and parsed.label
        is_expense_kind = is_scan and EXPENSE_KIND.fullmatch(parsed.label)
        if kind is PageKind.APPROPRIATIONS and is_department and not is_expense_kind:
            headings.parent, headings.parent_code = parsed.label, parsed.code
            continue

        amount = parsed.amount
        if amount is None and parsed.code == UTILITY_TOTAL and parsed.has_amounts:
            # Trenton's 2026 budget prints this line further left than its columns. An amount to the right of the column
            # is an earlier year's, for a utility that the town no longer has.
            first = AMOUNT.search(line)
            amount = parse_amount(first[0]) if first.end() < column.start else None

        if amount is None:
            continue

        yield BudgetLine(
            page=page,
            sheet=sheet,
            label=parsed.label,
            fcoa=parsed.code,
            suffix=parsed.suffix,
            amount=amount,
            parent=headings.parent,
            parent_fcoa=headings.parent_code,
            section=headings.section,
            block=headings.block,
            **extra,
        )


def join_split_sheets(pages: list[list[str]], is_scan: bool) -> list[list[str]]:
    """The pages' lines, with the end of a sheet that was printed on two pages moved to the first of them.

    Trenton's 2024 budget is printed so. The first page has the sheet's title but not its number, which every sheet ends
    with, and the page after it has the number but no title. The lines that move are recorded under the first page.
    """
    joined = [list(lines) for lines in pages]
    for first, second in itertools.pairwise(joined):
        is_cut_off = find_page_kind(first, is_scan) and not find_sheet(first)
        if is_cut_off and find_sheet(second) and not find_page_kind(second, is_scan):
            first += second
            second.clear()

    return joined


def read_budget(text: str, name: str, year: int, is_scan: bool, repeated_pages: Collection[int] = ()) -> BudgetLines:
    """Every line of a budget, from its text with a form feed between pages.

    `name` is the file it is from. `repeated_pages` are the pages, counting from 1, to leave out because the file has
    them twice.
    """
    found = defaultdict(list)
    pages = [page.split('\n') for page in text.split('\f')]
    for number, lines in enumerate(join_split_sheets(pages, is_scan), start=1):
        if number in repeated_pages:
            continue

        kind = find_page_kind(lines, is_scan)
        column = find_column(lines, year)
        if kind and column:
            found[kind] += read_page(lines, number, kind, column, is_scan)

    return BudgetLines(pdf=name, year=year, **{kind.value: found[kind] for kind in PageKind})


def restore_commas(text: str) -> str:
    """A scan's text, with the commas that were read as periods put back: 263.680.00 becomes 263,680.00."""
    return SCANNED_AMOUNT.sub(lambda amount: f'{amount["whole"].replace(".", ",")}.{amount["cents"]}', text)


def read_text(path: str) -> str:
    """A budget's text, laid out as on its pages. Raises CalledProcessError if pdftotext cannot read it."""
    if path.endswith('.txt'):
        return restore_commas(Path(path).read_text())

    if path.endswith(('.xlsm', '.xlsx')):
        return workbook_text(Path(path))

    return subprocess.run(
        ['pdftotext', '-layout', path, '-'], capture_output=True, text=True, check=True, timeout=TIME_LIMIT
    ).stdout


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('budget')
    parser.add_argument('year', type=int)
    parser.add_argument('result', type=Path)
    parser.add_argument('--repeated-page', type=int, action='append', default=[], help='a page to leave out')
    options = parser.parse_args()

    if options.budget.endswith(('.csv', '.json')):
        budget = read_copied_budget(Path(options.budget), options.year)
    else:
        is_scan = options.budget.endswith('.txt')
        budget = read_budget(read_text(options.budget), options.budget, options.year, is_scan, options.repeated_page)

    options.result.write_text(json.dumps(budget.model_dump(exclude_unset=True), indent=1))
    print(
        f'{len(budget.revenues_raw)} revenues, {len(budget.appropriations_raw)} appropriations, '
        f'{len(budget.utilities_raw)} utility lines'
    )


if __name__ == '__main__':
    main()
