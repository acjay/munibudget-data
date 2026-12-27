"""Tests of the scripts that read surplus statements (67_afs_surplus.py) and debt statements (68_ads_summary.py)."""

import importlib
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / 'scripts'))
surplus = importlib.import_module('67_afs_surplus')
debt = importlib.import_module('68_ads_summary')

SURPLUS_SHEET = """
                 SURPLUS - CURRENT FUND
                                                        Debit            Credit
1.    Balance - January 1, 2025                       xxxxxxxxx         1,000.00
2.    Refund of a prior year's tax                       50.00          xxxxxxxxx
3.    Excess Resulting from 2025 Operations           xxxxxxxxx           300.00
4.    Amount Appropriated in the 2025 Budget - Cash     200.00          xxxxxxxxx
7.    Balance - December 31, 2025                     1,050.00          xxxxxxxxx
"""


def test_reads_the_surplus_sheet() -> None:
    statement = surplus.read_statement(f'Cover\f{SURPLUS_SHEET}')
    assert statement['source_page'] == 2
    assert [statement[name] for name in surplus.LINES] == [1000.0, 300.0, 200.0, 1050.0]
    assert statement['other_rows'] == [{'row': 2, 'label': "Refund of a prior year's tax", 'amount': 50.0}]
    assert statement['reconciliation']['difference'] == 50.0
    assert statement['reconciliation']['passes_after_other_rows']
    assert 'fiscal_year_note' not in statement


def test_reads_the_surplus_sheet_of_a_fiscal_year() -> None:
    changes = {
        'January 1, 2025': 'July 1, 2024',
        'December 31, 2025': 'June 30, 2025',
        'from 2025': 'from Fiscal Year 2025',
        'the 2025': 'the Fiscal Year 2025',
    }
    sheet = SURPLUS_SHEET
    for calendar_year, fiscal_year in changes.items():
        sheet = sheet.replace(calendar_year, fiscal_year)

    statement = surplus.read_statement(sheet)
    assert [statement[name] for name in surplus.LINES] == [1000.0, 300.0, 200.0, 1050.0]
    assert statement['fiscal_year_note'].endswith('of July 1, 2024, and the closing balance of June 30, 2025')


def test_a_document_without_the_sheet_is_not_found() -> None:
    assert surplus.read_statement('Cover\fSURPLUS - CURRENT FUND, see the next page') == {'found': False}


def test_a_line_without_an_amount_is_named() -> None:
    sheet = SURPLUS_SHEET.replace('300.00', '')
    with pytest.raises(ValueError, match='excess_from_operations'):
        surplus.read_statement(sheet)


@pytest.mark.parametrize(('text', 'amount'), [('1,234.50', 1234.5), ('(20.00)', -20.0), ('-20.00', -20.0)])
def test_surplus_amounts(text: str, amount: float) -> None:
    assert surplus.parse_amount(text) == amount


FORM_2025 = """
Muni Code: 1210          Budget Year Ending:  December 31 2025
                                 Gross Debt        Deduction         Net Debt
1  Total Bonds and Notes for Local School Purposes  $ 100.00   $ 100.00   $ -
2  Water                         $ 40.00           $ 40.00           $ -
3                                $ -               $ -               $ -
   Municipal/County General Obligations   $ 60.00   $ 10.00   $ 50.00
   Total                         $ 200.00          $ 150.00          $ 50.00
Net Debt expressed as a percentage of Equalized Valuation   1.250%
2023 Property   $ 3,000.00
2024 Property   $ 5,000.00
"""


def test_reads_the_2025_debt_form() -> None:
    statement = debt.read_statement(FORM_2025)
    assert list(statement['rows']) == [
        'school_local',
        'utility: Water',
        'municipal_county_general_obligations',
        'total',
    ]
    assert statement['rows']['total'] == {'gross_debt': 200.0, 'deduction': 150.0, 'net_debt': 50.0}
    assert statement['net_debt_pct_of_basis'] == 1.25
    assert statement['equalized_valuations_3yr'] == {'2023': 3000.0, '2024': 5000.0}
    assert statement['statement_date'] == 'December 31, 2025'
    assert all(statement['checks'].values())


OLDER_FORM = """
Annual Debt Statement  *Official*  Metuchen Borough - 2024  Date Prepared: 1/24/2025
FILED 1/24/2025
                                 Gross Debt        Deduction         Net Debt
Total Bonds and Notes for Local
School Purposes                  $ 100.00          $ 100.00          $ 0.00
Total Bonds and Notes for Regional
School Purposes                  $                 $                 $ 0.00
Municipal/County General Obligations  $ 60.00      $ 0.00            $ 60.00
Total                            $ 160.00          $ 100.00          $ 60.00
Equalized valuation basis
Equalized Valuation Basis - Average of 2022, 2023 and 2024   $6,000.00
Net Debt expressed as a percentage of the basis  1.000%
"""


def test_reads_the_older_debt_form() -> None:
    statement = debt.read_statement(f'Cover\f{OLDER_FORM}')
    assert (statement['found'], statement['source_page']) == (True, 2)
    assert statement['rows']['school_regional'] == {'gross_debt': None, 'deduction': None, 'net_debt': 0.0}
    assert statement['rows']['total']['net_debt'] == 60.0
    assert (statement['header'], statement['filed']) == ('Metuchen Borough - 2024', '1/24/2025')
    assert statement['equalized_valuation_basis'] == 6000.0
    assert all(statement['checks'].values())


def test_debt_that_does_not_add_up_fails_its_checks() -> None:
    checks = debt.read_statement(FORM_2025.replace('$ 40.00 ', '$ 45.00 '))['checks']
    assert checks == {'gross_minus_deduction_equals_net': True, 'categories_sum_to_total_gross': False}


def test_a_scan_has_no_summary() -> None:
    assert debt.read_statement('\f\f') == {'found': False}
