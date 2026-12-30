"""Tests of town_sections/: the sections of the towns' files that parse text or choose between cases."""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / 'scripts'))
from covered_towns import CoveredTown
from town_documents import TownDocuments
from town_sections.budgets import utility_budget
from town_sections.condominiums import condominium_problem
from town_sections.inputs import TownInputs
from town_sections.levies import check_levy_against_budget
from town_sections.schools import (
    WHOLE_AMOUNT,
    abstract_levies,
    levies_by_school_year,
    levy_raised_by_town,
    notes_on_district,
    state_aid_for_district,
    state_aid_for_schools,
    town_levy_in_school_budget,
)
from town_sections.surplus import agrees_with_statement, amount_in_audit, budgeted_surplus


def make_inputs(**changes: object) -> TownInputs:
    """A town's inputs, empty but for those given."""
    town = CoveredTown('0719', '0719', 'South Orange Village', 'South Orange', 'Essex', '3401369274')
    empty = {name: {} for name in ('levies', 'county_shares', 'budgets', 'census', 'condominiums')}
    empty['school'] = {'levies_by_town': {}}

    return TownInputs(
        **{'root': Path(), 'town': town, 'documents': TownDocuments(), 'regional_school': None, **empty, **changes}
    )


@pytest.mark.parametrize(
    ('text', 'amounts'),
    [
        ('  44,680,310   45,573,917', ['44,680,310', '45,573,917']),
        ('0  1,200  950', ['0', '1,200', '950']),
        ('12,34', []),
        ('Local Tax Levy', []),
    ],
)
def test_whole_amount(text: str, amounts: list[str]) -> None:
    assert WHOLE_AMOUNT.findall(text) == amounts


def test_school_levies_add_debt_service() -> None:
    report = """
        Local Tax Levy-Base Budget    10-1210   100   1,200   1,300
        Total Local Tax Levy                    100   1,200   1,300
        Local Tax Levy-Debt Service   40-1210     0      20      30
    """
    assert levies_by_school_year(report) == {'2023-24': 100, '2024-25': 1220, '2025-26': 1330}


def test_school_levies_add_debt_from_before_a_merger() -> None:
    report = """
        Local Tax Levy-Base Budget      10-1210   100   1,200   1,300
        Local Tax Levy                  40-1210     0       0       0
        Local Tax Levy-Premerger Debt   40-1210     5      20      30
    """
    assert levies_by_school_year(report) == {'2023-24': 105, '2024-25': 1220, '2025-26': 1330}


def test_school_levies_without_debt_service() -> None:
    report = 'Local Tax Levy-Base Budget    10-1210   100   1,200   1,300'
    assert levies_by_school_year(report) == {'2023-24': 100, '2024-25': 1200, '2025-26': 1300}


def test_school_levies_of_a_new_district_leave_out_the_first_year() -> None:
    report = """
        Local Tax Levy-Base Budget    10-1210         1,200   1,300
        Local Tax Levy                40-1210            20      30
    """
    assert levies_by_school_year(report) == {'2024-25': 1220, '2025-26': 1330}


def test_finds_the_towns_levy_in_a_shared_district() -> None:
    levies = {'Maplewood Twp': 70.0, 'So Orange Vil Twp': 50.0}
    assert town_levy_in_school_budget(make_inputs(), {'levies_by_town': levies}) == 50.0

    with pytest.raises(ValueError, match='not enough values'):
        town_levy_in_school_budget(make_inputs(), {'levies_by_town': {'Maplewood Twp': 70.0, 'Newark City': 1.0}})


def test_a_town_with_two_districts_has_a_levy_for_each() -> None:
    parts = {'school_district': 30.0, 'school_local': 2.0, 'school_regional_consolidated_joint': 20.0}
    levies = {2025: {'figures': {name: {'value': value} for name, value in parts.items()}}}
    own = {'district': 'Medford Township'}
    regional = {'district': 'Lenape Regional'}

    with_two = make_inputs(levies=levies, regional_school=regional)
    assert abstract_levies(with_two, own) == {2025: 32.0}
    assert abstract_levies(with_two, regional) == {2025: 20.0}
    assert abstract_levies(make_inputs(levies=levies), own) == {2025: 52.0}


def make_school(**changes: object) -> dict:
    """A district's budget, with the fields that its notes need."""
    tuition = {'account': '11-000-100-XXX', 'amount_2025_26': 900.0}

    return {
        'district': 'Seaside Park',
        'grades': 'PK-12',
        'source_file': 'budget.pdf (state)',
        'levies_by_town': {'Seaside Park': 1000.0},
        'appropriation_lines': [tuition],
        **changes,
    }


def make_school_levies(**changes: float) -> dict:
    values = {'school_district': 90.0, 'school_regional_consolidated_joint': 0.0, 'school_local': 0.0, **changes}

    return {2025: {'figures': {name: {'value': value} for name, value in values.items()}}}


def test_a_district_without_schools_says_where_its_students_go() -> None:
    school = make_school(grades=None)
    alone = make_inputs(levies=make_school_levies(), school=school)
    note = notes_on_district(alone, school)['no_schools_note']
    assert 'runs no schools' in note and '900.00' in note

    with_regional = make_inputs(
        levies=make_school_levies(), school=school, regional_school={'district': 'Central Regional'}
    )
    assert 'Central Regional' in notes_on_district(with_regional, school)['no_schools_note']


def test_a_shared_districts_levy_is_not_in_the_towns_budget() -> None:
    # The Abstract has the Long Beach Island district's levy where it has the schools' part of other towns' budgets.
    levies = make_school_levies(school_local=7.0)
    shared = make_school(levies_by_town={'Surf City Borough': 7.0, 'Ship Bottom Borough': 5.0})
    assert levy_raised_by_town(make_inputs(levies=levies, school=shared)) == 0
    assert levy_raised_by_town(make_inputs(levies=levies, school=make_school())) == 7.0


def test_state_aid_can_pay_part_of_the_school_levy() -> None:
    assert state_aid_for_schools(make_inputs(levies=make_school_levies())) == 0
    assert state_aid_for_schools(make_inputs(levies=make_school_levies(state_aid_for_schools=10.0))) == 10.0


@pytest.mark.parametrize(('regional_levy', 'parts'), [(54.0, (6.0, 4.0)), (60.0, (10.0, 0))])
def test_state_aid_is_split_between_two_districts(regional_levy: float, parts: tuple[float, float]) -> None:
    levies = make_school_levies(school_regional_consolidated_joint=50.0, state_aid_for_schools=10.0)
    own = make_school(district='Haledon', levies_by_town={'Haledon Boro': 96.0})
    regional = make_school(district='Manchester Regional', levies_by_town={'Haledon Boro': regional_levy})
    inputs = make_inputs(levies=levies, school=own, regional_school=regional)

    assert (state_aid_for_district(inputs, own), state_aid_for_district(inputs, regional)) == parts


@pytest.mark.parametrize(('used', 'budgeted'), [(5.0, 5.0), (12.0, 12.0), (9.0, 5.0)])
def test_budgeted_surplus_can_include_what_needed_consent(used: float, budgeted: float) -> None:
    budget = {'revenue_lines': [{'fcoa': '08-101', 'amount': 5.0}, {'fcoa': '08-102', 'amount': 7.0}]}
    assert budgeted_surplus(budget, used) == budgeted


@pytest.mark.parametrize(
    ('budgeted', 'used', 'agrees'),
    [
        (6_594_864.34, 6_594_864.0, True),
        (6_594_864.34, 6_594_864.34, True),
        (6_594_864.34, 6_594_864.75, False),
        (6_594_866.0, 6_594_864.0, False),
    ],
)
def test_a_statement_in_whole_dollars_agrees_with_a_budget_in_cents(budgeted: float, used: float, agrees: bool) -> None:
    assert agrees_with_statement(budgeted, used) == agrees


def test_amount_in_audit_is_this_years() -> None:
    page = (
        'FUND BALANCE, JULY 1     $  21,500,000   $ 19,250,000\nUtilized as Anticipated Revenue   9,000,000  8,000,000'
    )
    assert amount_in_audit(page, 'FUND BALANCE, JULY 1') == 21_500_000
    assert amount_in_audit(page, 'Utilized as Anticipated Revenue') == 9_000_000

    with pytest.raises(ValueError, match='JUNE 30'):
        amount_in_audit(page, 'FUND BALANCE, JUNE 30')


@pytest.mark.parametrize(
    ('units', 'lots', 'units_in_large_lots', 'problem'),
    [
        (679, 26, 668, None),
        (1, 1, 0, 'probably does not mark them'),
        (100, 80, 12, 'gives most of them a lot of their own'),
        (100, 100, 0, 'gives each a lot of its own'),
    ],
)
def test_condominium_problem(units: int, lots: int, units_in_large_lots: int, problem: str | None) -> None:
    result = condominium_problem(
        {
            'condo_class2_parcels': units,
            'master_lots_with_condos': lots,
            'units_in_master_lots_with_5plus_condo_units': units_in_large_lots,
        }
    )
    assert result is None if problem is None else problem in result


def levy_result(open_space: float, budgeted: float, for_schools: float = 0) -> dict:
    """The check of a levy of 100 for the town and 10 for its library, against what its budget raises by taxes."""
    figures = {'municipal_purpose': 100.0, 'municipal_library': 10.0, 'municipal_open_space': open_space}
    budget = {
        'printed_totals': {'revenues': {'07-199': budgeted}},
        'revenue_lines': [{'fcoa': '07-191', 'amount': for_schools}],
    }
    levy = {'figures': {name: {'value': value} for name, value in figures.items()}}

    return check_levy_against_budget(make_inputs(levies={2025: levy}, budgets={2025: budget}), 2025)


def test_levy_matches_a_budget_with_or_without_open_space() -> None:
    without, included = levy_result(open_space=5, budgeted=110), levy_result(open_space=5, budgeted=115)
    assert (without['result'], included['result']) == ('passed', 'passed')
    assert 'open space' not in without['detail']
    assert '+ open space 5.00 = 115.00 vs 07-199 115.00' in included['detail']
    assert levy_result(open_space=5, budgeted=112)['result'] == 'failed'


def test_levy_leaves_out_school_tax_in_the_towns_budget() -> None:
    result = levy_result(open_space=0, budgeted=150, for_schools=40)
    assert result['result'] == 'passed'
    assert result['detail'].endswith('without the 40.00 for school purposes (07-191)')


def test_a_town_without_a_municipal_tax_prints_no_total_of_it() -> None:
    levy = {'figures': {f'municipal_{part}': {'value': 0.0} for part in ('purpose', 'library', 'open_space')}}
    budget = {'printed_totals': {'revenues': {}}, 'revenue_lines': []}
    untaxed = check_levy_against_budget(make_inputs(levies={2025: levy}, budgets={2025: budget}), 2025)
    assert untaxed['result'] == 'passed'

    levy['figures']['municipal_purpose']['value'] = 100.0
    unread = check_levy_against_budget(make_inputs(levies={2025: levy}, budgets={2025: budget}), 2025)
    assert unread['result'] == 'failed'


def test_levy_without_a_budget_is_not_checked() -> None:
    assert check_levy_against_budget(make_inputs(), 2025)['result'] == 'not run'


def utility_row(account: str, amount: float, label: str = 'a line') -> dict:
    return {'fcoa': account, 'amount': amount, 'label': label, 'page': 7, 'sheet': '31', 'utility': 'water'}


def test_utility_revenues_end_at_the_first_appropriation_without_a_printed_total() -> None:
    rows = [utility_row('55-502', 93_500), utility_row('55-599', 93_500)]
    budget = utility_budget('landfill', rows, 2024, 'budget.pdf')

    assert budget['revenue_lines'] == []
    assert [line['fcoa'] for line in budget['appropriation_lines']] == ['55-502']
    assert budget['total_revenues']['value'] is None
    assert budget['total_appropriations']['value'] == 93_500


def test_utility_budget_splits_revenues_from_appropriations() -> None:
    rows = [
        utility_row('08-501', 10),
        utility_row('08-503', 90, label=''),
        utility_row('08-599', 100),
        utility_row('55-501', 100),
        utility_row('55-599', 100),
    ]
    budget = utility_budget('water', rows, 2025, 'budget.pdf')
    assert [line['fcoa'] for line in budget['revenue_lines']] == ['08-501', '08-503']
    assert [line['fcoa'] for line in budget['appropriation_lines']] == ['55-501']
    assert 'note' in budget['revenue_lines'][1]
    assert budget['funding_source']['other_revenue'] == 90
    assert {result['result'] for result in budget['checks']} == {'passed'}


def test_utility_budget_without_totals_fails_its_checks() -> None:
    budget = utility_budget('water', [utility_row('08-501', 10)], 2025, 'budget.pdf')
    assert budget['total_revenues'] == {'value': None, 'fcoa': '08-599', 'source_page': None}
    assert budget['appropriation_lines'] == []
    assert {result['result'] for result in budget['checks']} == {'failed'}
