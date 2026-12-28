"""Tests of reading a budget's lines (60_munibudget_lines.py) and sorting them (61_munibudget_build.py)."""

import importlib
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / 'scripts'))
from budget_categories import categorize_appropriation, categorize_revenue
from budget_lines import BudgetLine

reader = importlib.import_module('60_munibudget_lines')
builder = importlib.import_module('61_munibudget_build')


def make_line(**changes: object) -> BudgetLine:
    empty = dict.fromkeys(('sheet', 'fcoa', 'suffix', 'parent', 'parent_fcoa', 'section', 'block'))

    return BudgetLine(**{**empty, 'page': 1, 'label': 'A line', 'amount': 100.0, **changes})


@pytest.mark.parametrize(
    ('text', 'amounts'),
    [
        ('Fees  1,234.56   $ 7.00', [1234.56, 7.0]),
        ('Reduction (1,234.56)', [-1234.56]),
        ('08-101  12.5  1234  40A:4-45.33', []),
        ('Program Grant1,500,000.00', [1500000.0]),
        ('Account A1.25 and x2.50', []),
        ('44999a1,250,000.00 1,520,000.00', [1520000.0]),
    ],
)
def test_amounts(text: str, amounts: list[float]) -> None:
    assert [reader.parse_amount(match[0]) for match in reader.AMOUNT.finditer(text)] == amounts


@pytest.mark.parametrize(
    ('text', 'code', 'suffix'),
    [
        ('Salaries and Wages  25-240 1  5.00', '25-240', '1'),
        ('Judgments  37-480  5.00', '37-480', None),
        ('Phone 732-555-0100', None, None),
    ],
)
def test_account(text: str, code: str | None, suffix: str | None) -> None:
    match = reader.ACCOUNT.search(text)
    assert (match['code'], match['suffix']) == (code, suffix) if match else code is None


def test_repairs_cranfords_codes_and_split_amounts() -> None:
    assert reader.repair_line('Clerk 20.100- 2  1 ,234.56') == 'Clerk 20-100  2  1,234.56'


def test_puts_the_cents_on_an_amount_typed_as_bare_digits() -> None:
    line = 'Other Expenses   25-250               2000          2,000.00'
    assert reader.repair_line(line) == 'Other Expenses   25-250           2,000.00          2,000.00'

    # The number after a code is the kind of expense, and a year in a label is not an amount.
    for line in ['Clerk   20-100    2    1,234.00', 'Grant 2024    1,234.00    1,000.00']:
        assert reader.repair_line(line) == line


def test_puts_the_cents_on_a_bare_amount_before_empty_columns() -> None:
    line = 'PRESERVATION GRANT               360           -           -           -'
    assert reader.repair_line(line) == 'PRESERVATION GRANT            360.00           -           -           -'

    # A single digit is the kind of expense, and a number in a label is not an amount.
    for line in ['Salaries and Wages      1      -      -', 'NEW JERSEY DOT GRANT      2023 Fayson Road    -    -']:
        assert reader.repair_line(line) == line


def budget_page(*rows: tuple[str, str, str, str]) -> str:
    """A page of appropriations. Each row has a label, a code, and amounts for the budget year and the prior year."""
    title = 'CURRENT FUND - APPROPRIATIONS'
    heads = f'{"":50}{"for 2025":>20}{"for 2024":>20}'
    table = [f'{label:40}{code:10}{amount:>20}{prior:>20}' for label, code, amount, prior in rows]

    return '\n'.join([title, heads, *table, 'Sheet 12'])


def test_reads_only_the_budget_years_column() -> None:
    text = budget_page(
        ('(A) Operations - within "CAPS"', '', '', ''),
        ('Police Department', '', '', ''),
        ('Salaries and Wages', '25-240 1', '1,000.00', '900.00'),
        ('Other Expenses', '25-240 2', '', '50.00'),
    )
    [line] = reader.read_budget(text, 'budget.pdf', 2025, is_scan=False).appropriations_raw
    assert (line.amount, line.fcoa, line.suffix, line.sheet) == (1000.0, '25-240', '1', '12')
    assert line.parent == 'Police Department'
    assert line.section == '(A) Operations - within "CAPS"'


def test_leaves_out_a_page_that_was_scanned_twice() -> None:
    page = budget_page(('Police Department', '', '', ''), ('Other Expenses', '25-240 2', '75.00', '70.00'))
    text = '\f'.join([page, page])
    [line] = reader.read_budget(text, 'budget.pdf', 2025, is_scan=False, repeated_pages=[2]).appropriations_raw
    assert line.page == 1


@pytest.mark.parametrize(
    ('read', 'printed'),
    [
        ('263.680.00', '263,680.00'),
        ('2,928.200.00', '2,928,200.00'),
        ('2.541,642.00', '2,541,642.00'),
        ('5,800.54', '5,800.54'),
        ('99.538', '99.538'),
        ('7.00', '7.00'),
    ],
)
def test_puts_back_commas_that_a_scan_shows_as_periods(read: str, printed: str) -> None:
    assert reader.restore_commas(f'Salaries  {read}  -') == f'Salaries  {printed}  -'


def test_a_code_on_a_heading_is_kept_for_the_lines_below() -> None:
    text = budget_page(('Municipal Clerk', '20-120', '', ''), ('Other Expenses', '', '75.00', '70.00'))
    [line] = reader.read_budget(text, 'budget.pdf', 2025, is_scan=False).appropriations_raw
    assert (line.parent, line.parent_fcoa, line.fcoa) == ('Municipal Clerk', '20-120', None)


@pytest.mark.parametrize(
    ('changes', 'category'),
    [
        ({'fcoa': '25-240', 'label': 'Other Expenses', 'parent': 'Police'}, 'police'),
        ({'fcoa': '25-240', 'label': 'Other Expenses', 'parent': 'Municipal Court'}, 'generalGovernment'),
        ({'fcoa': '25-241', 'label': 'Patrol Section'}, 'police'),
        ({'label': 'Patrol Section'}, 'other'),
        ({'label': 'Fireworks', 'fcoa': '30-420'}, 'other'),
        ({'label': 'Fire Hydrants'}, 'fireAndEms'),
        ({'label': 'Other Expenses', 'parent': 'Clerk', 'parent_fcoa': '20-120'}, 'generalGovernment'),
        ({'label': 'Police Grant', 'block': 'grants'}, 'grantFundedPrograms'),
        ({'label': 'Clean Communities', 'section': '(A) Operations - Excluded from "CAPS"'}, 'grantFundedPrograms'),
        ({'label': 'America Rescue Plan Act', 'fcoa': '40-778'}, 'grantFundedPrograms'),
        (
            {'label': 'Grant Writer', 'fcoa': '42-100', 'section': '(A) Operations - Excluded from "CAPS"'},
            'other',
        ),
        ({'label': 'Police Cars', 'section': '(C) Capital Improvements'}, 'capital'),
        ({'label': 'Borough of Metuchen Contract', 'section': 'Excluded from "CAPS"'}, 'other'),
        ({'label': 'Something Else'}, 'other'),
        # A line's own name comes before the heading above it.
        ({'fcoa': '31-456', 'label': 'Joint Sewer', 'parent': 'Free Public Library'}, 'publicWorks'),
        ({'fcoa': '25-265', 'label': 'Fire - Salaries', 'parent': 'Department of Police and Fire'}, 'fireAndEms'),
        ({'label': 'General Liability', 'parent': 'Free Public Library'}, 'insurance'),
        ({'fcoa': '29-394', 'label': 'General Liability', 'parent': 'Free Public Library'}, 'library'),
        ({'fcoa': '42-106', 'label': 'School Resource Officers', 'parent': 'Police'}, 'police'),
        ({'label': 'CAP Waiver - Communications', 'parent': 'Free Public Library'}, 'other'),
        ({'fcoa': '25-240', 'label': 'American Rescue Plan', 'parent': 'Police'}, 'police'),
        ({'fcoa': '29-410', 'label': 'School Purposes, Items (I) and (J)'}, 'other'),
        ({'fcoa': '41-877', 'label': 'Local School', 'parent': 'BPP Adjustment for School Purposes'}, 'other'),
        ({'fcoa': '41-877', 'label': 'County Parks Grant'}, 'grantFundedPrograms'),
    ],
)
def test_appropriation_categories(changes: dict, category: str) -> None:
    assert categorize_appropriation(make_line(**changes)).category == category


@pytest.mark.parametrize('salaries', ['Salaries and Wages', 'Salaries & Wages', 'Salary and Wages', 'Salary & Wages'])
def test_salaries_take_the_name_of_their_department(salaries: str) -> None:
    appropriation = builder.describe_appropriation(make_line(fcoa=None, label=salaries, parent='Police'))
    assert (appropriation['category'], appropriation['label_in_source']) == ('police', f'Police - {salaries}')


@pytest.mark.parametrize(
    ('code', 'section', 'label', 'category'),
    [
        ('08-101', 'surplus', 'Surplus Anticipated', 'surplus'),
        ('07-192', None, 'Minimum Library Tax', 'propertyTax'),
        (None, 'G', 'P.I.L.O.T. - Senior Housing', 'pilots'),
        (None, 'A', 'Payment in Lieu of Taxes', 'pilots'),
        (None, 'A', 'Licenses', 'localRevenues'),
        (None, 'F', 'Payment in Lieu of Taxes', 'grants'),
        (None, None, 'Licenses', 'otherRevenue'),
    ],
)
def test_revenue_categories(code: str | None, section: str | None, label: str, category: str) -> None:
    assert categorize_revenue(code, section, label).category == category


def test_totals_and_repeated_lines_are_not_appropriations() -> None:
    reserve = {'fcoa': '50-899', 'label': '(M) Reserve for Uncollected Taxes'}
    appropriations, totals = builder.sort_appropriations(
        [
            make_line(label='Total Operations', fcoa='34-199', amount=900.0),
            make_line(**reserve),
            make_line(**reserve, page=2),
            make_line(label='Judgments', fcoa='37-480', amount=5.0),
            make_line(label='(F) Judgments (Sheet 28)', fcoa='37-480', amount=5.0, page=2),
            make_line(label='9. Total General Appropriations', amount=1000.0),
        ]
    )
    assert [line['label_in_source'] for line in appropriations] == ['Reserve for Uncollected Taxes', 'Judgments']
    assert totals == {'34-199': 900.0, '34-499': 1000.0}


def test_keeps_a_line_that_a_page_lists_twice() -> None:
    # Trenton's 2024 budget gives two equal amounts to the same program, and its total counts both.
    matching = make_line(label='Neighborhood Preservation Program', fcoa='41-899', amount=25000.0)
    appropriations, _ = builder.sort_appropriations([matching, matching])

    assert len(appropriations) == 2


def test_joins_a_sheet_printed_on_two_pages() -> None:
    title = 'CURRENT FUND - APPROPRIATIONS'
    whole = [title, 'Legal', 'Sheet 13']
    pages = [whole, [title, 'Fire'], ['Police', 'Sheet 14'], ['Reserved']]

    assert reader.join_split_sheets(pages, is_scan=False) == [
        whole,
        [title, 'Fire', 'Police', 'Sheet 14'],
        [],
        ['Reserved'],
    ]


def test_names_cranburys_other_expenses() -> None:
    appropriations, _ = builder.sort_appropriations(
        [make_line(label='POLICE S&W', fcoa='25-240'), make_line(label='OE', fcoa='25-240', amount=7.0)]
    )
    assert appropriations[1]['label_in_source'] == 'POLICE OE'


@pytest.mark.parametrize(
    ('changes', 'expected'),
    [
        ({'section': '(A) Operations - within "CAPS"'}, True),
        ({'section': '(A) Operations - Excluded from "CAPS"'}, False),
        ({'section': '(A) Operations - within "CAPS"', 'fcoa': '29-405'}, False),
        ({'fcoa': '37-480', 'label': 'Judgments (N.J.S.A. 40A:4-45.3cc)'}, False),
        ({'fcoa': '37-480', 'label': 'Judgments'}, True),
        ({'fcoa': '37-480', 'label': 'Legal - Settlement', 'section': '(A) Operations - Excluded from "CAPS"'}, False),
        ({'fcoa': '46-855', 'label': 'Ord #09-14', 'section': '(E) Deferred Charges - Excluded from "CAPS"'}, False),
        ({}, None),
    ],
)
def test_inside_cap(changes: dict, expected: bool | None) -> None:
    assert builder.is_inside_cap(make_line(**changes)) is expected


@pytest.mark.parametrize(
    ('label', 'is_own'),
    [
        ('Municipal Alliance - Local Share', True),
        ('Safe and Secure Communities - Borough Share', True),
        ("Municipality's Share", True),
        ('Municipal Alliance Grant - State Share - Other Expenses', False),
        ('County Share - Miller Ave Bridge', False),
        ('Grant Share', False),
        ('Highlands Housing Element & Fair Share Plan', False),
    ],
)
def test_own_share_is_the_part_that_the_town_pays(label: str, is_own: bool) -> None:
    assert (builder.OWN_SHARE.search(label) is not None) == is_own


@pytest.mark.parametrize(
    ('difference', 'matching', 'own', 'start'),
    [
        # A share that a grant covers too is left out if the matching funds are the whole difference.
        (20.0, 20.0, 25.0, 'difference 20.00 is the local matching-funds line(s)'),
        (25.0, 20.0, 25.0, "difference 25.00 is the town's own share"),
        (30.0, 20.0, 25.0, 'difference 30.00; lines labelled as matching funds total 25.00; the rest is not explained'),
    ],
)
def test_grants_difference_is_explained_by_the_towns_own_money(
    difference: float, matching: float, own: float, start: str
) -> None:
    assert builder.explain_grants_difference(difference, matching, own).startswith(start)


def test_grants_check_explains_matching_funds() -> None:
    budget = builder.build_budget(
        reader.BudgetLines(
            pdf='budget.pdf',
            year=2025,
            revenues_raw=[make_line(section='F', label='State Grant')],
            appropriations_raw=[
                make_line(block='grants', label='State Grant'),
                make_line(block='grants', label='Matching Funds', fcoa='41-899', amount=20.0),
            ],
            utilities_raw=[],
        ),
        'budget.pdf',
    )
    [result] = [result for result in budget['checks'] if result['name'] == 'grantFundedPrograms equals grants']
    assert result['result'] == 'failed'
    assert result['detail'].startswith('difference 20.00 is the local matching-funds line(s)')


def test_a_line_can_have_the_code_of_a_sections_total() -> None:
    lines = [
        make_line(label='CAPITAL FUND BALANCE', fcoa='08-002', section='G', amount=5.0),
        make_line(label='Total Section C: Dedicated Uniform Construction Code Fees', fcoa='08-002', amount=7.0),
    ]
    revenues, totals = builder.sort_revenues(lines)
    assert [revenue['label_in_source'] for revenue in revenues] == ['CAPITAL FUND BALANCE']
    assert totals == {'08-002': 7.0}


def test_a_cash_deficit_of_the_year_before_is_inside_the_cap() -> None:
    [deficit], _ = builder.sort_appropriations([make_line(label='(G) Cash Deficit of Preceding Year', fcoa='46-855')])
    assert deficit['inside_cap'] is True


def test_a_cash_deficit_with_consent_is_outside_the_cap_and_counted_once() -> None:
    lines = [
        make_line(label='Cash Deficit of Preceding Year', fcoa='46-885'),
        make_line(label='(G) Cash Deficit - With Prior Consent of Local Finance Board', fcoa='46-885'),
    ]
    [deficit], _ = builder.sort_appropriations(lines)
    assert deficit['inside_cap'] is False


@pytest.mark.parametrize(
    ('section', 'is_grant'),
    [('(A) Operations - within "CAPS"', False), ('(A) Operations - Excluded from "CAPS"', True)],
)
def test_a_grants_code_inside_the_cap_is_not_a_grant(section: str, is_grant: bool) -> None:
    line = make_line(fcoa='40-700', label='Other expenses', parent='LEDC Contribution', section=section)
    assert (categorize_appropriation(line).category == 'grantFundedPrograms') is is_grant


def test_aid_that_is_named_as_a_total_is_a_line() -> None:
    aid = make_line(label='Total Municipal Relief Fund Aid (2022)', fcoa='09-204', section='B', amount=5.0)
    total = make_line(label='Total Section B: State Aid', fcoa='09-001', section='B', amount=5.0)
    revenues, totals = builder.sort_revenues([aid, total])
    assert [revenue['category'] for revenue in revenues] == ['stateAid']
    assert totals == {'09-001': 5.0}


@pytest.mark.parametrize(
    'total',
    [
        ['   TOTAL WATER UTILITY APPROPRIATIONS  55-599  1,000.00  900.00'],
        ['          55-599', '', '   TOTAL WATER UTILITY APPROPRIATIONS  1,000.00  900.00'],
        ['   TOTAL WATER UTILITY', '          55-599 APPROPRIATIONS', '                 1,000.00  900.00'],
    ],
)
def test_the_total_of_a_utility_may_be_printed_below_its_code(total: list[str]) -> None:
    [line] = [line for line in reader.join_utility_total(['Salaries  55-501  400.00', *total]) if '1,000.00' in line]
    assert reader.ACCOUNT.search(line)['code'] == '55-599'
    assert line.index('1,000.00') == total[-1].index('1,000.00')


def test_a_utility_without_a_total_keeps_its_lines() -> None:
    lines = ['  55-599  -  -', 'Salaries  55-501  400.00']
    assert reader.join_utility_total(lines) == lines


@pytest.mark.parametrize(
    ('line', 'amounts'),
    [
        ('TOTAL  55-599  1,000.00                        900.00', [1000.0]),
        ('TOTAL  55-599                                  900.00', []),
    ],
)
def test_a_utility_total_left_of_its_column(line: str, amounts: list[float]) -> None:
    column = reader.Column(start=30, end=42, edge=40)
    found = reader.read_page([line], 1, reader.PageKind.UTILITY, column, is_scan=False)
    assert [row.amount for row in found] == amounts
