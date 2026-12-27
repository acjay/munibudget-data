"""Reads New Jersey's budget form as an Excel workbook, the file that a town fills in before it makes the PDF.

`workbook_text` lays the pages with budget lines out as `pdftotext -layout` lays out the PDF, so that
60_munibudget_lines.py can read either.
"""

import re
import warnings
from collections.abc import Iterator
from pathlib import Path

import openpyxl

# The pages of the form that have budget lines.
BUDGET_PAGE = re.compile(r'CURRENT FUND - (?:ANTICIPATED REVENUES|APPROPRIATIONS)|DEDICATED .+ UTILITY BUDGET')
APPROPRIATIONS_TITLE = 'APPROPRIATIONS'

# The heading of the column of account codes. The columns of amounts come after it.
CODE_HEADING = 'FCOA'

# The last line of a page, e.g. "Sheet  11", or "Sheet  17.1" on a page that a town added. What is below it is the workbook's own arithmetic, which is not printed.
PAGE_END = re.compile(r'Sheet \d+(?:\.\d+)?\w*')

# The columns past this one are working areas, which are not printed either.
LAST_PRINTED_COLUMN = 15

# The kinds of expense that the form puts in a column after the account code: 1 for salaries and 2 for other expenses.
EXPENSE_KINDS = (1, 2)

# The widths, in characters, of the text before the account code, of the code, and of each column after it.
LABEL_WIDTH = 160
CODE_WIDTH = 10
COLUMN_WIDTH = 24

# Every page's title is in its first rows.
TITLE_ROWS = 4

Cell = str | int | float | None


def tidy(text: str) -> str:
    """Text with single spaces, since the form's titles have two between words."""
    return re.sub(r'\s+', ' ', text).strip()


def format_cell(cell: Cell, is_heading: bool) -> str:
    """A cell as the form prints it: an amount with cents, and nothing for zero. A heading's years have no cents."""
    if isinstance(cell, str) or is_heading:
        return tidy(str(cell))

    amount = round(cell, 2)
    if amount == 0:
        return ''

    return f'({-amount:,.2f})' if amount < 0 else f'{amount:,.2f}'


def lay_out_row(row: tuple[Cell, ...], code_column: int, is_appropriation: bool) -> str:
    """One row of a page as a line of text, with each column's right edge in the same place on every row."""
    cells = {column: cell for column, cell in enumerate(row[:LAST_PRINTED_COLUMN]) if cell not in (None, '')}
    is_heading = CODE_HEADING in cells.values()
    label = ' '.join(tidy(str(cell)) for column, cell in cells.items() if column < code_column)
    line = label.ljust(LABEL_WIDTH) + tidy(str(cells.get(code_column, '')))
    if is_appropriation and cells.get(code_column + 1) in EXPENSE_KINDS:
        line += f' {cells.pop(code_column + 1)}'

    line = line.ljust(LABEL_WIDTH + CODE_WIDTH)
    for column, cell in cells.items():
        if column > code_column:
            edge = LABEL_WIDTH + CODE_WIDTH + (column - code_column) * COLUMN_WIDTH
            line = line.ljust(edge - COLUMN_WIDTH) + format_cell(cell, is_heading).rjust(COLUMN_WIDTH)

    return line.rstrip()


def lay_out_page(rows: list[tuple[Cell, ...]]) -> Iterator[str]:
    """The printed lines of one of the form's pages.."""
    title = ' '.join(tidy(str(cell)) for row in rows[:TITLE_ROWS] for cell in row if cell is not None)
    if not BUDGET_PAGE.search(title):
        return

    code_column = next(row.index(CODE_HEADING) for row in rows if CODE_HEADING in row)
    for row in rows:
        line = lay_out_row(row, code_column, APPROPRIATIONS_TITLE in title)
        yield line
        if PAGE_END.fullmatch(line.strip()):
            return


def workbook_text(path: Path) -> str:
    """The budget's text, with a form feed after each of the workbook's sheets, so that a page is a sheet's position.

    Raises an error of openpyxl or zipfile if the file is not a workbook.
    """
    with warnings.catch_warnings():
        # openpyxl warns that it does not keep the form's drop-down lists, which are not needed to read it.
        warnings.simplefilter('ignore')
        workbook = openpyxl.load_workbook(path, read_only=True, data_only=True)

        return '\f'.join('\n'.join(lay_out_page(list(sheet.iter_rows(values_only=True)))) for sheet in workbook)
