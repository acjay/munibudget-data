"""Tests for the towns' files in data/munibudget/, and for the summaries worked out from the statewide tables."""

import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(ROOT / 'scripts'))
from covered_towns import read_covered_towns
from town_summary import debt_from_statement

TOWNS = {path.name.split('-latest-')[0]: json.loads(path.read_text()) for path in ROOT.glob('data/munibudget/*.json')}


# How much less than its printed total a budget's lines add up to, by town, section and year, where the budget itself
# leaves lines out. Montclair's revenue pages leave out five grants that its spending pages list (docs/gaps.md, G-53).
LINES_NOT_PRINTED = {('Montclair', 'budget_revenues', 2025): 779474.31}


def test_every_covered_town_has_a_file() -> None:
    codes = {town['town']['dlgs_code'] for town in TOWNS.values()}
    assert codes == set(read_covered_towns(ROOT))


@pytest.mark.parametrize('name', TOWNS)
def test_a_budget_adds_up_to_its_printed_total(name: str) -> None:
    appropriations = TOWNS[name]['budget_appropriations']
    if not appropriations.get('lines'):
        return

    total = sum(line['amount'] for line in appropriations['lines'])
    assert total == pytest.approx(sum(appropriations['by_category'].values()), abs=1)


@pytest.mark.parametrize('name', TOWNS)
def test_every_budget_balances(name: str) -> None:
    for section, printed_total in [('budget_revenues', '13-299'), ('budget_appropriations', '34-499')]:
        budgets = [TOWNS[name][section], *TOWNS[name][section]['other_years'].values()]
        for budget in budgets:
            if budget.get('lines'):
                not_printed = LINES_NOT_PRINTED.get((name, section, budget['year']), 0)
                total = sum(line['amount'] for line in budget['lines']) + not_printed
                assert total == pytest.approx(budget['printed_totals'][printed_total], abs=1)


def test_towns_that_share_a_district_have_a_share_of_its_levy() -> None:
    shares = {name: town['school_district'].get('town_share') for name, town in TOWNS.items()}
    assert {name for name, share in shares.items() if share} == {
        *('Helmetta', 'Plainsboro', 'Spotswood', 'West-Windsor', 'Bridgewater', 'Scotch-Plains'),
        # Haddonfield's district also serves Tavistock, a golf club that is a borough of its own.
        *('Chatham-Borough', 'Chatham-Township', 'Maplewood', 'South-Orange', 'Haddonfield', 'Tavistock'),
        *(
            'Andover-Borough',
            'Audubon-Park',
            'Bernardsville',
            'Chester-Township',
            'Fieldsboro',
            'Millstone',
            'Rocky-Hill',
        ),
        *('Penns-Grove', 'Sea-Bright', 'Shiloh', 'Stockton', 'Teterboro', 'Toms-River', 'Walpack', 'Wrightstown'),
        *('Barnegat-Light', 'Harvey-Cedars', 'Long-Beach', 'Ship-Bottom', 'Surf-City'),
        *('Mantoloking', 'Point-Pleasant-Beach', 'Hasbrouck-Heights', 'New-Hanover', 'Pemberton-Borough', 'Westwood'),
        *('Englishtown', 'Lambertville', 'Manalapan', 'Matawan', 'Pennington', 'West-Caldwell'),
        *('Aberdeen', 'Beachwood', 'Chester-Borough', 'Morris', 'Shrewsbury-Township', 'South-Toms-River'),
        *(
            'Branchville',
            'Fanwood',
            'Frankford',
            'Pilesgrove',
            'Pittsgrove',
            'Raritan-Borough',
            'Sussex',
            'Wantage',
            'Woodstown',
        ),
        *('Dover', 'Flemington', 'Hardwick', 'Highlands', 'Independence', 'West-Amwell', 'Woolwich'),
        *('Bordentown-City', 'Buena-Vista'),
        *('Andover-Township', 'Elmer', 'Morristown', 'Oceanport'),
        *(
            'Allentown',
            'Atlantic-Highlands',
            'Bordentown-Township',
            'Clinton',
            'Glen-Gardner',
            'Hightstown',
            'Hopewell',
            'Pemberton-Township',
            'Raritan-Township',
            'Swedesboro',
        ),
    }

    # Helmetta and Spotswood are the whole of theirs.
    assert shares['Helmetta']['value'] + shares['Spotswood']['value'] == pytest.approx(1)

    # So are these groups.
    for group in [
        ('Plainsboro', 'West-Windsor'),
        ('Chatham-Borough', 'Chatham-Township'),
        ('Chester-Borough', 'Chester-Township'),
        ('Maplewood', 'South-Orange'),
        ('Haddonfield', 'Tavistock'),
        ('Mantoloking', 'Point-Pleasant-Beach'),
        ('Hasbrouck-Heights', 'Teterboro'),
        ('New-Hanover', 'Wrightstown'),
        ('Barnegat-Light', 'Harvey-Cedars', 'Long-Beach', 'Ship-Bottom', 'Surf-City'),
    ]:
        assert sum(shares[name]['value'] for name in group) == pytest.approx(1, abs=1e-5)


def test_a_regional_district_is_shared_and_teaches_the_older_grades() -> None:
    regional = {name: town for name, town in TOWNS.items() if 'regional_school_district' in town}
    assert {'Evesham', 'Medford', 'Mount-Laurel', 'Voorhees', 'Harrison', 'Rumson', 'Seaside-Park'} <= regional.keys()
    for name, town in regional.items():
        share = town['regional_school_district']['town_share']['value']
        # Kittatinny Regional charged Walpack, which has a handful of people, nothing.
        assert share == 0 if name == 'Walpack' else 0 < share < 1
        assert {'older_students_note', 'no_schools_note'} & town['school_district'].keys()


def test_a_district_without_schools_has_no_grades_or_costs_per_student() -> None:
    without_schools = {name for name, town in TOWNS.items() if town['school_district']['grades'] is None}
    assert without_schools == {
        *(
            'Allenhurst',
            'Cape-May-Point',
            'Corbin-City',
            'Hi-Nella',
            'Lake-Como',
            'Interlaken',
            'Loch-Arbour',
            'Longport',
            'Newfield',
            'Rockleigh',
        ),
        *('Chesilhurst', 'Sea-Isle-City', 'Seaside-Park', 'Washington-Township-Burlington-County', 'West-Wildwood'),
    }
    for name in without_schools:
        district = TOWNS[name]['school_district']
        assert 'no_schools_note' in district and 'cost_per_pupil_tges' not in district


@pytest.mark.parametrize('name', TOWNS)
def test_the_printed_debt_percent_is_the_debt_over_its_basis(name: str) -> None:
    debt = TOWNS[name].get('debt')
    if not debt or debt['equalized_valuation_basis_3yr_avg']['value'] is None:
        return

    # The form prints three decimals; some audits round to two.
    tolerance = 0.005 if 'audit' in debt['source'] else 0.001
    percent = 100 * debt['net_debt']['value'] / debt['equalized_valuation_basis_3yr_avg']['value']
    assert percent == pytest.approx(debt['net_debt_pct_of_basis']['value'], abs=tolerance)


def test_a_statement_without_a_property_value_leaves_it_blank() -> None:
    statement = {'rows': {'total': {'net_debt': 2.0, 'gross_debt': 3.0}}, 'net_debt_pct_of_basis': 1.0}
    assert debt_from_statement(2025, statement)['equalized_valuation_basis_3yr_avg']['value'] is None


def test_a_percentage_that_was_not_printed_says_where_it_is_from() -> None:
    statement = {'rows': {'total': {'net_debt': 2.0, 'gross_debt': 3.0}}, 'net_debt_pct_of_basis': 1.0}
    assert debt_from_statement(2025, statement)['net_debt_pct_of_basis']['note'] == 'the percent printed on the form'

    noted = debt_from_statement(2025, {**statement, 'percent_note': 'calculated from the legal limit'})
    assert noted['net_debt_pct_of_basis']['note'] == 'calculated from the legal limit'


def test_a_statement_with_three_years_of_values_uses_their_average() -> None:
    statement = {
        'rows': {'total': {'net_debt': 2.0, 'gross_debt': 3.0}},
        'net_debt_pct_of_basis': 1.0,
        'equalized_valuations_3yr': {'2023': 100.0, '2024': 200.0, '2025': 300.0},
    }
    assert debt_from_statement(2025, statement)['equalized_valuation_basis_3yr_avg']['value'] == 200


@pytest.mark.parametrize('name', TOWNS)
def test_the_surplus_is_dated_by_its_latest_statement(name: str) -> None:
    surplus = TOWNS[name]['surplus_detail'] or {}

    # Woodbridge's statement has no year of its own.
    years = [statement['year'] for statement in surplus.get('statements', []) if 'year' in statement]

    assert not years or surplus['year'] == max(years)


def test_a_flat_fee_is_not_given_as_a_rate() -> None:
    [district] = [
        district
        for district in TOWNS['Allamuchy']['levy_split']['special_and_fire_districts']
        if 'Flat Fee' in district['name']
    ]
    assert district['flat_fee'] == 223.69
    assert district['rate_per_100_of_district_ratables'] is None
