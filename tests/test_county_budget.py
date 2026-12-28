"""Tests of 73_county_budgets.py, county_budget_form.py and county_services.py."""

import importlib
import sys
from decimal import Decimal
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent.parent / 'scripts'))
county_budget = importlib.import_module('73_county_budgets')
import county_budget_form as form
from county_documents import COUNTY_DOCUMENTS
from county_services import find_service, list_services

HEADING = '                                   FCOA        2025         2024        Cash in 2024'
COLUMNS = form.year_column(HEADING, 2025)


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
    [line] = form.read_lines(text, 1, COLUMNS)
    assert line[:5] == (1, label, code, kind, Decimal(amount) if amount else None)


def test_a_page_without_the_budget_year_has_no_columns() -> None:
    assert form.year_column(HEADING, 2026) is None


@pytest.mark.parametrize(
    ('heading', 'label', 'full'),
    [
        ('County Counsel', 'Other Expenses', 'County Counsel - Other Expenses'),
        ('Labor Relations', 'SalaSalaries and Wages', 'Labor Relations - Salaries and Wages'),
        ('3. Interest on Bonds:', '(d) Other Bonds', '3. Interest on Bonds - (d) Other Bonds'),
        ('3. Interest on Bonds:', '1 (e) MCIA Bond Principal', '1 (e) MCIA Bond Principal'),
        ('County Counsel', 'Surety Bond Premiums', 'Surety Bond Premiums'),
        ('Contribution to:', 'Judgments (N.J.S.A. 40A:4-45.3cc)', 'Judgments (N.J.S.A. 40A:4-45.3cc)'),
    ],
)
def test_a_line_is_named_with_the_heading_it_needs(heading: str, label: str, full: str) -> None:
    assert form.full_label(heading, label) == full


def test_lines_that_do_not_add_up_stop_the_script() -> None:
    with pytest.raises(ValueError, match='add up to 5, but the budget prints 6'):
        form.check_total(2025, 'all revenue', [{'amount': Decimal(5)}], Decimal(6))


@pytest.mark.parametrize(('text', 'found'), form.CODE_EXAMPLES.items())
def test_account_codes(text: str, found: tuple[str, str | None] | None) -> None:
    match = form.CODE.search(text)
    assert (match and (match['code'], match['kind'])) == found


@pytest.mark.parametrize(('text', 'found'), form.AMOUNT_EXAMPLES.items())
def test_amounts(text: str, found: str | None) -> None:
    match = form.AMOUNT.search(text)
    assert (match and match['amount']) == found


def test_a_short_amount_stays_in_its_column() -> None:
    [line] = form.read_lines('  Voter Education Program     10-664          90.00   309,000.00', 1, COLUMNS)
    assert line.amount == 90


APPROPRIATIONS = """CURRENT FUND - APPROPRIATIONS
                                          FCOA      for 2025         for 2024
County Prosecutor
     Salaries and Wages                  25-275 1     100.00           90.00
     Other Expenses                      25-275 2      20.00           90.00
Utility Expenses
     Other Expenses                             2       5.00            5.00
Total Operations                         34-199       125.00          185.00
     Contingent                          34-305 2       1.00            1.00

     State Opioid Response, a Program With a Long
     name                                41-707 2      30.00
     Match                               41-899 2       3.00
Total Public and Private Programs        40-999        33.00
Total Capital Improvements               44-999            -
Total Debt Service                       45-999            -
     Prior Year Bill                     46-860        10.00
TOTAL DEFERRED CHARGES                                 10.00
     Public Employees\' Retirement       36-471 2       7.00
Total Statutory Expenditures             46-999         7.00
(F) Judgments                            37-480         4.00
Total General Appropriations             34-499       180.00
"""


def test_the_lines_of_a_budget() -> None:
    lines, printed, checks = form.read_appropriations([APPROPRIATIONS], 2025)
    assert [(line['label_in_source'], line['category'], int(line['amount'])) for line in lines] == [
        ('County Prosecutor - Salaries and Wages', 'publicSafety', 100),
        ('County Prosecutor - Other Expenses', 'publicSafety', 20),
        ('Utility Expenses - Other Expenses', 'utilities', 5),
        ('Contingent', 'other', 1),
        ('State Opioid Response, a Program With a Long name', 'grantFundedPrograms', 30),
        ('State Opioid Response, a Program With a Long name - Match', 'grantFundedPrograms', 3),
        ('Prior Year Bill', 'other', 10),
        ("Public Employees' Retirement", 'pensions', 7),
        ('(F) Judgments', 'other', 4),
    ]
    assert printed['34-499'] == 180
    assert len(checks) == 6


def test_a_misread_amount_is_noticed() -> None:
    with pytest.raises(ValueError, match='34-199: the lines add up to 115'):
        form.read_appropriations([APPROPRIATIONS.replace('100.00 ', ' 90.00 ', 1)], 2025)


@pytest.mark.parametrize(
    ('code', 'label', 'category'),
    [
        ('20-155', 'Mental Patients in State Institutions - Other Expenses', 'healthAndHumanServices'),
        ('27-340', 'Juvenile Detention Center - Salaries and Wages', 'publicSafety'),
        ('25-280', 'County Jail - Salaries and Wages', 'publicSafety'),
        ('99-100', 'Something new', 'other'),
    ],
)
def test_a_service_is_in_the_same_category_in_every_county(code: str, label: str, category: str) -> None:
    assert form.categorize(code, label, 'other') == category


@pytest.mark.parametrize(
    ('code', 'label', 'service'),
    [
        ('25-270', 'County Jail (Sheriff) - Salaries and Wages', 'jail'),
        ('25-275', 'Department of Corrections - Other Expenses', 'jail'),
        ('25-280', "Prosecutor's Office - Other Expenses", 'prosecutor'),
        ('25-280', 'Juvenile Detention and Domestic Relations Court - Other Expenses', None),
        ('41-505', 'Body Armor Replacement - Sheriff', None),
        ('29-395', 'County College - January - June', 'countyCollege'),
        ('29-395', 'Two-Year Colleges (N.J.S. 18A:64A-23) - Other Expenses', None),
        ('27-350', 'Maintenance of Patients(Mental Health/Hospitals)-State - Other Expenses', None),
        ('27-350', 'Division of Hospital Center - Salaries and Wages', 'hospital'),
        ('26-310', 'Court House - Other Expenses', None),
        ('20-160', "County Surrogate's Court - Other Expenses", None),
        ('29-392', 'Support of Non-Profit Child Care Center - Other Expenses', None),
        (None, 'Sheriff', None),
    ],
)
def test_which_service_a_line_pays_for(code: str | None, label: str, service: str | None) -> None:
    assert find_service({'fcoa': code, 'label_in_source': label}) == service


def test_a_service_adds_up_its_lines() -> None:
    labels = ('Sheriff - Salaries and Wages', 'Prosecutor - Other Expenses', 'Sheriff - Other Expenses')
    lines = [
        {'fcoa': '25-270', 'label_in_source': label, 'amount': amount}
        for label, amount in zip(labels, (5, 7, 1), strict=True)
    ]
    assert list_services(lines) == [
        {'service': 'sheriff', 'amount': 6, 'lines': [0, 2]},
        {'service': 'prosecutor', 'amount': 7, 'lines': [1]},
    ]


def test_every_county_here_has_the_year_that_counties_are_compared_by() -> None:
    assert list(COUNTY_DOCUMENTS) == sorted(COUNTY_DOCUMENTS)
    assert all(county_budget.CHOSEN_YEAR in documents.budgets for documents in COUNTY_DOCUMENTS.values())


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
