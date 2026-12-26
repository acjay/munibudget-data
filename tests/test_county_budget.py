"""Tests for scripts/73_county_budget.py."""

import importlib
import sys
from decimal import Decimal
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent.parent / 'scripts'))
county_budget = importlib.import_module('73_county_budget')

HEADING = '                                   FCOA        2025         2024        Cash in 2024'
COLUMNS = county_budget.year_column(HEADING, 2025)


@pytest.mark.parametrize(
    ('text', 'label', 'code', 'kind', 'amount'),
    [
        ('  County Clerk                      08-105   24,800.00    22,400.00    24,800.00', 'County Clerk', '08-105', None, '24800.00'),
        # Blank for the budget's year, and filled in for the year before.
        ('  Municipal Alliance Plans          10-506                322,020.00   322,020.00', 'Municipal Alliance Plans', '10-506', None, None),
        ('  Salaries and Wages              20-100 1  422,500.00   364,000.00', 'Salaries and Wages', '20-100', '1', '422500.00'),
        # A few grants have no code.
        ('  Safety First                                20,000.00        -', 'Safety First', None, None, '20000.00'),
        ('  County Administrator                                        -             -', 'County Administrator', None, None, None),
    ],
)  # fmt: skip
def test_amounts_are_read_from_the_budget_years_column(
    text: str, label: str, code: str | None, kind: str | None, amount: str | None
) -> None:
    [line] = county_budget.read_lines(text, 1, COLUMNS)
    assert line == (1, label, code, kind, Decimal(amount) if amount else None)


def test_a_page_without_the_budget_year_has_no_columns() -> None:
    assert county_budget.year_column(HEADING, 2026) is None


@pytest.mark.parametrize(
    ('heading', 'label', 'full'),
    [
        ('County Counsel', 'Other Expenses', 'County Counsel - Other Expenses'),
        ('Labor Relations', 'SalaSalaries and Wages', 'Labor Relations - Salaries and Wages'),
        ('3. Interest on Bonds:', '(d) Other Bonds', '3. Interest on Bonds - (d) Other Bonds'),
        ('3. Interest on Bonds:', '1 (e) MCIA Bond Principal', '1 (e) MCIA Bond Principal'),
        ('County Counsel', 'Surety Bond Premiums', 'Surety Bond Premiums'),
    ],
)
def test_a_line_is_named_with_the_heading_it_needs(heading: str, label: str, full: str) -> None:
    assert county_budget.full_label(heading, label) == full


def test_lines_that_do_not_add_up_stop_the_script() -> None:
    with pytest.raises(ValueError, match='add up to 5, but the budget prints 6'):
        county_budget.check_total(2025, 'all revenue', [{'amount': Decimal(5)}], Decimal(6))


OLD_FORM = """
Budget Year Ending      December 31      (Month D-D)      2024      (Year)
Total                   $300.00          $100.00          $200.00
valuation of Class II RR Property        $10,000.00
valuation of Class II RR Property        $20,000.00
valuation of Class II RR Property        $30,000.00
Net Debt expressed as a percentage of such equalized valuation basis is: %      1.000%
"""
NEW_FORM = """
Budget Year Ending:     December         31               2024      (year)
2 Total                 $ 300.00         $ 100.00         $ 200.00
2022 Property           $ 10,000.00
2023 Property           $ 20,000.00
2024 Property           $ 30,000.00
5 Net Debt expressed as a percentage of such equalized valuation basis is: %      1.000%
"""


@pytest.mark.parametrize('page', [OLD_FORM, NEW_FORM])
def test_both_forms_of_the_debt_statement_are_read(page: str) -> None:
    debt = county_budget.parse_debt_summary(page, 2024)
    assert debt['as_of'] == 'December 31, 2024'
    assert (debt['gross_debt'], debt['deductions'], debt['net_debt']) == (300, 100, 200)


@pytest.mark.parametrize('wrong', [('$200.00', '$201.00'), ('1.000%', '1.100%'), ('2024      (', '2023      (')])
def test_a_debt_statement_that_disagrees_with_itself_is_refused(wrong: tuple[str, str]) -> None:
    with pytest.raises(ValueError, match='2024'):
        county_budget.parse_debt_summary(OLD_FORM.replace(*wrong), 2024)
