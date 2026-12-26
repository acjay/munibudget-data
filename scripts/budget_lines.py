"""The lines of an adopted budget as 60_munibudget_lines.py reads them, before 61_munibudget_build.py sorts them into
categories. One script writes them to a file and the other reads it.
"""

from pydantic import BaseModel, ConfigDict


class BudgetLine(BaseModel):
    """A line of the budget that has an amount for the budget's year."""

    model_config = ConfigDict(extra='forbid', frozen=True)

    # The page of the PDF, from 1, and the sheet number that the form prints.
    page: int
    sheet: str | None

    label: str

    # The account code, e.g. "25-240". Some lines print none.
    fcoa: str | None

    # What the form prints after the code: "1" for salaries and wages, "2" for other expenses.
    suffix: str | None

    amount: float

    # The heading above the line, usually a department, and the code on that heading if it has one.
    parent: str | None
    parent_fcoa: str | None

    # For a revenue, the letter of its section of the form, or "surplus". For an appropriation, its section's heading.
    section: str | None

    # "grants" under the heading for programs that grants pay for.
    block: str | None

    # Only on a revenue: whether it is on the page that sums up the revenues.
    summary_page: bool = False

    # Only on a line of a utility's budget: the utility's name.
    utility: str | None = None


class BudgetLines(BaseModel):
    """Every line read from a budget."""

    model_config = ConfigDict(extra='forbid', frozen=True)

    pdf: str
    year: int
    revenues_raw: list[BudgetLine]
    appropriations_raw: list[BudgetLine]
    utilities_raw: list[BudgetLine]
