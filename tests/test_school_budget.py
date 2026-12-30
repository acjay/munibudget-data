"""Tests of 65_school_munibudget.py, which reads a school district's budget."""

import importlib
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / 'scripts'))
schools = importlib.import_module('65_school_munibudget')


@pytest.mark.parametrize(
    ('text', 'amounts'),
    [
        ('State Aid  10-3121  1,234,567  -20  0', ['1,234,567', '-20', '0']),
        ('2025-26  11-1XX-100-XXX', []),
    ],
)
def test_amount(text: str, amounts: list[str]) -> None:
    assert schools.AMOUNT.findall(text) == amounts


@pytest.mark.parametrize(
    ('text', 'account'),
    [
        ('Levy  10-1210  5', '10-1210'),
        ('Total Tax Levy  10-121x  5', '10-121x'),
        ('Instruction  11-1XX-100-XXX  5', '11-1XX-100-XXX'),
        ('Community Services  11-800-330  5', '11-800-330'),
        ('Total  5', None),
    ],
)
def test_account(text: str, account: str | None) -> None:
    match = schools.ACCOUNT.search(text)
    assert (match[0] if match else None) == account


def test_levies_of_the_towns_in_a_district() -> None:
    text = '(D) Total School Levy   84,245,343\n     Maplewood Twp\n(E) Rate  1.2\n     Newark City\n'
    assert schools.read_levies_by_town(text) == {'Maplewood Twp': 84245343.0}


def amounts_table(*rows: tuple[str, str, str, str, str]) -> list[str]:
    heads = f'{"":50}{"2023-24":>14}{"2024-25":>14}{"2025-26":>14}'

    return [heads, *(f'{name:36}{code:14}{old:>14}{now:>14}{new:>14}' for name, code, old, now, new in rows)]


def test_reads_only_the_budgets_column() -> None:
    lines = amounts_table(
        ('Tuition', '10-1300', '1,000', '2,000', '3,000'),
        ('Ended Program', '10-1990', '1,000', '2,000', ''),
        ('Revenues  State Aid', '10-3121', '', '', '40'),
    )
    assert list(schools.read_amounts(lines, 2)) == [
        {'description': 'Tuition', 'account': '10-1300', 'amount_2025_26': 3000.0, 'page': 2},
        {'description': 'State Aid', 'account': '10-3121', 'amount_2025_26': 40.0, 'page': 2},
    ]


def test_enrollment_counts_every_student_sent_to_another_district() -> None:
    """A district without schools prints its regular and special education students on separate rows."""
    lines = [
        '                                    10-13-2023 10-15-2024 10-15-2025',
        '  Sent to Other Districts Regular         57.0       49.0       56.0',
        '  Sent to Other Districts Special Ed       9.5        9.0        5.0',
    ]
    rows = {row['category']: row['values'] for row in schools.read_enrollment(lines, 1)}
    assert rows == {
        'Sent to Other Districts Regular': [57.0, 49.0, 56.0],
        'Sent to Other Districts Special Ed': [9.5, 9.0, 5.0],
    }


def test_enrollment_leaves_a_blank_cell_blank() -> None:
    lines = [
        f'{"":40}{"10-15-2023":>14}{"10-15-2024":>14}{"10-15-2025":>14}',
        f'{"On Roll Subtotal":40}{"6,681.0":>14}{"6,750.0":>14}{"6,727.0":>14}',
        f'{"Received":40}{"5.0":>14}{"":>14}{"7.0":>14}',
    ]
    values = [row['values'] for row in schools.read_enrollment(lines, 1)]
    assert values == [[6681.0, 6750.0, 6727.0], [5.0, None, 7.0]]

    with pytest.raises(ValueError, match='page 1'):
        list(schools.read_enrollment(lines[1:], 1))


def revenue(description: str, account: str | None) -> dict:
    return {'description': description, 'account': account, 'amount_2025_26': 1.0, 'page': 1}


def test_revenues_are_grouped_by_fund() -> None:
    lines = [
        revenue('Local Tax Levy-Base Budget', '10-1210'),
        revenue('Total Tax Levy', '10-121x'),
        revenue('Total Tuition', '10-1300'),
        revenue('Withdrawal from Capital Reserve', '10-309'),
        revenue('Equalization Aid', '10-3176'),
        revenue('Total Operating Budget', None),
        revenue('Preschool Aid', None),
        revenue('Local Tax Levy-Debt Service', '40-1210'),
    ]
    assert [(line['fund'], line['site_group']) for line in schools.add_funds(lines)] == [
        ('general', 'local_tax_levy'),
        ('general', None),
        ('general', 'tuition'),
        ('general', 'fund_balance_and_other_sources'),
        ('general', 'state_aid'),
        ('general', None),
        ('special', 'special_revenue_fund'),
        ('debt', 'debt_service_fund_local_tax_levy'),
    ]


def test_levy_counts_debt_from_before_a_merger() -> None:
    """Haddonfield's budget prints its debt levy on a second line, below a zero."""
    lines = amounts_table(
        ('Local Tax Levy-Base Budget', '10-1210', '1', '1', '42,236,925'),
        ('Total Operating Budget', '', '1', '1', '42,236,925'),
        ('Local Tax Levy', '40-1210', '1', '1', '0'),
        ('Local Tax Levy-Premerger Debt', '40-1210', '1', '1', '3,786,419'),
    )
    budget = schools.read_budget('\n'.join(['Advertised Revenues', *lines]))
    assert budget['local_levy_debt_service'] == 3_786_419
    assert budget['local_levy_in_ufb'] == 46_023_344


def test_costs_per_student() -> None:
    rows = [
        ('Title', None, None, None, None),
        (None, None, None, None, None),
        ('Group', 'County', 'Code', '2023-24 Actual Per\nPupil Amount', '2023-24 % of Budgetary Cost'),
        ('G', 'Essex', 4900, 18952, 'N.A.'),
    ]
    assert schools.describe_costs(rows, 'CSG1', '9999') is None

    costs = schools.describe_costs([*rows, ('G', 'Essex', '0010', 1, 2)], 'CSG1', '4900')
    assert (costs['row'], costs['tges_group']) == (4, 'G')
    assert costs['per_pupil'] == {'2023-24': {'label': '2023-24 Actual Per Pupil Amount', 'value': 18952}}
    assert 'share_of_budgetary_cost' not in costs


def test_costs_leave_out_years_that_a_district_did_not_report() -> None:
    headings = ('Group', 'County', 'Code', '2023-24 Actual Per Pupil Amount', '2024-25 Actual Per Pupil Amount')
    rows = [(), (), headings, ('K', 'Monmouth', '2160', 'N.R.', 27495)]
    assert list(schools.describe_costs(rows, 'CSG1', '2160')['per_pupil']) == ['2024-25']


@pytest.mark.parametrize(
    ('line', 'town'),
    [
        ('     Maplewood Twp', 'Maplewood Twp'),
        ('     Mantua', 'Mantua'),
        ('     Mt Laurel      (B) Estimated Net Taxable Valuation   9,000', 'Mt Laurel'),
        ('     Pt. Pleasant Beach Bor', 'Pt. Pleasant Beach Bor'),
        ('     Peapack-Gladstone Borough', 'Peapack-Gladstone Borough'),
        ('     1,234,567', None),
    ],
)
def test_town_name(line: str, town: str | None) -> None:
    match = schools.TOWN_NAME.match(line)
    assert (match['town'] if match else None) == town


@pytest.mark.parametrize(
    ('grades', 'has_only_older'), [('PK-8', False), ('KG-6', False), ('7-12', True), ('9-12', True)]
)
def test_has_only_older_grades(grades: str, has_only_older: bool) -> None:
    assert schools.has_only_older_grades(grades) is has_only_older


@pytest.mark.parametrize(
    ('older', 'younger', 'is_next'),
    [
        ('9-12', 'PK-8', True),
        ('7-12', 'PK-6', True),
        # Northern Valley Regional's high schools also teach young children with special needs.
        ('PK-12', 'PK-8', True),
        ('PK-8', 'PK-8', False),
        # After a district that runs no schools.
        ('7-12', '', True),
    ],
)
def test_a_second_district_must_go_on_after_the_first(older: str, younger: str, is_next: bool) -> None:
    older_district = schools.District('', '', 'Regional', older)
    younger_district = schools.District('', '', 'Local', younger)
    assert schools.teaches_older_grades(older_district, younger_district) is is_next
