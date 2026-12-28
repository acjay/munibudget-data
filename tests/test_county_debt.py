"""Tests of county_debt.py."""

import sys
from decimal import Decimal
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent.parent / 'scripts'))
import county_debt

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
    debt = county_debt.parse_debt_summary(page, 2024)
    assert debt['as_of'] == 'December 31, 2024'
    assert (debt['gross_debt'], debt['deductions'], debt['net_debt']) == (300, 100, 200)


@pytest.mark.parametrize('wrong', [('$200.00', '$201.00'), ('1.000%', '1.100%'), ('2024      (', '2023      (')])
def test_a_debt_statement_that_disagrees_with_itself_is_refused(wrong: tuple[str, str]) -> None:
    with pytest.raises(ValueError, match='2024'):
        county_debt.parse_debt_summary(OLD_FORM.replace(*wrong), 2024)


def test_a_dash_on_the_form_is_a_zero() -> None:
    page = NEW_FORM.replace('$ 100.00 ', '$ -      ').replace('$ 200.00', '$ 300.00').replace('1.000%', '1.500%')
    debt = county_debt.parse_debt_summary(page, 2024)
    assert (debt['gross_debt'], debt['deductions'], debt['net_debt']) == (300, 0, 300)


# The forms that audits print the summary in: the three figures side by side, with or without another table above, and
# one figure to a row with a column for each year.
SIDE_BY_SIDE = """
              Net Debt              $      190,000    $     180,000      $     170,000
the annual debt statement and indicated a statutory net debt of 1.000%.
                               Gross Debt         Deductions          Net Debt
Debt Guaranteed by the County  $      50,000      $      50,000
General Debt                         250,000             50,000    $      200,000
                               $     300,000      $     100,000    $      200,000
2% of Equalized Valuation Basis (County)          $     400,000
"""
STARRED = """
the Annual Debt Statement and indicates a statutory net debt of
1.000%.
                               Gross Debt         Deductions          Net Debt
General and College Debt       $ 300,000 *        $ 100,000           $ 200,000
2% Average Equalized Valuation of Real Property                       $ 400,000
"""
ROW_FOR_EACH_FIGURE = """
Total Issued                      250,000        240,000
Total Issued and
 Authorized but Not Issued        300,000        290,000
Total Deductions                  100,000         95,000
Net Debt                      $   200,000    $   195,000
Annual Debt Statement, indicates a statutory net debt of 1.000% and .980% at December 31,
2% of equalized valuation basis (county)     $   400,000    $   398,000
"""


@pytest.mark.parametrize('text', [SIDE_BY_SIDE, STARRED, ROW_FOR_EACH_FIGURE])
def test_an_audits_summary_is_read(text: str) -> None:
    debt = county_debt.parse_audit_summary(text, 2025)
    assert (debt['gross_debt'], debt['deductions'], debt['net_debt']) == (300_000, 100_000, 200_000)
    assert (debt['as_of'], debt['net_debt_pct_of_basis']) == ('December 31, 2025', Decimal('1.000'))


def test_an_audit_that_disagrees_with_itself_is_refused() -> None:
    with pytest.raises(ValueError, match='2025'):
        county_debt.parse_audit_summary(STARRED.replace('300,000', '310,000'), 2025)
