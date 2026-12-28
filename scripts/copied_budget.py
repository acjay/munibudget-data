"""Budgets whose lines were copied by eye, because the scan could not be read by software.

Each is an extraction (extractions.py), which has the place of each amount on the page, or, for older ones, a table in
data/manual/copied_budgets/, named for the town and year. It has every line of the current fund's
revenues and appropriations that has an amount for the budget's year, in the order printed, and every printed total, so
that 61_munibudget_build.py makes the same checks of it as of a budget that software read.

The columns are those of BudgetLine (budget_lines.py), under plainer names, and `table`, which says which of the form's
tables the line is in. Labels are spelled as printed, but one printed over two lines, or cut off, is written out.
"""

import csv
from enum import StrEnum
from pathlib import Path

from budget_lines import BudgetLine, BudgetLines
from extractions import Extraction
from pydantic import BaseModel, ConfigDict

COPIED_BUDGETS = Path(__file__).resolve().parent.parent / 'data' / 'manual' / 'copied_budgets'


class Table(StrEnum):
    """The tables of the budget form that are copied."""

    REVENUES = 'revenues'

    # The page that sums up the revenues, which alone has the property tax.
    REVENUE_SUMMARY = 'revenue summary'

    APPROPRIATIONS = 'appropriations'


class CopiedLine(BaseModel):
    """One row of a copied budget. A cell that is empty in the file is None here."""

    model_config = ConfigDict(extra='forbid', frozen=True)

    table: Table
    page: int
    sheet: str
    section: str | None
    block: str | None
    heading: str | None
    label: str

    # None if the budget prints no account code beside the line.
    code: str | None

    expense_kind: str | None
    amount: float

    def as_budget_line(self) -> BudgetLine:
        is_revenue = self.table is not Table.APPROPRIATIONS

        return BudgetLine(
            page=self.page,
            sheet=self.sheet,
            label=self.label,
            fcoa=self.code,
            suffix=self.expense_kind,
            amount=self.amount,
            parent=self.heading,
            parent_fcoa=None,
            section=self.section,
            block=self.block,
            **({'summary_page': self.table is Table.REVENUE_SUMMARY} if is_revenue else {}),
        )


def read_copied_budget(path: Path, year: int) -> BudgetLines:
    """The lines of a copied budget. Raises pydantic's ValidationError if a row is not as described above."""
    if path.suffix == '.json':
        rows = Extraction.model_validate_json(path.read_text()).values['lines']
    else:
        with open(path, newline='') as file:
            rows = [{column: cell or None for column, cell in row.items()} for row in csv.DictReader(file)]

    lines = [CopiedLine.model_validate(row) for row in rows]

    return BudgetLines(
        pdf=str(path),
        year=year,
        revenues_raw=[line.as_budget_line() for line in lines if line.table is not Table.APPROPRIATIONS],
        appropriations_raw=[line.as_budget_line() for line in lines if line.table is Table.APPROPRIATIONS],
        utilities_raw=[],
    )
