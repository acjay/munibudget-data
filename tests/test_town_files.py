"""Tests for the towns' files in data/munibudget/, and for the summaries worked out from the statewide tables."""

import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(ROOT / 'scripts'))
from town_summary import debt_from_statement

TOWNS = {path.name.split('-latest-')[0]: json.loads(path.read_text()) for path in ROOT.glob('data/munibudget/*.json')}


def test_every_middlesex_county_town_has_a_file() -> None:
    codes = {town['town']['dlgs_code'] for town in TOWNS.values()}
    assert codes == {f'12{number:02}' for number in range(1, 26)}


@pytest.mark.parametrize('name', TOWNS)
def test_a_budget_adds_up_to_its_printed_total(name: str) -> None:
    appropriations = TOWNS[name]['budget_appropriations']
    if not appropriations.get('lines'):
        return

    total = sum(line['amount'] for line in appropriations['lines'])
    assert total == pytest.approx(sum(appropriations['by_category'].values()), abs=1)


def test_towns_that_share_a_district_have_a_share_of_its_levy() -> None:
    shares = {name: town['school_district'].get('town_share') for name, town in TOWNS.items()}
    assert {name for name, share in shares.items() if share} == {'Helmetta', 'Plainsboro', 'Spotswood'}

    # Helmetta and Spotswood are the whole of theirs.
    assert shares['Helmetta']['value'] + shares['Spotswood']['value'] == pytest.approx(1)


@pytest.mark.parametrize('name', TOWNS)
def test_the_printed_debt_percent_is_the_debt_over_its_basis(name: str) -> None:
    debt = TOWNS[name].get('debt')
    if not debt:
        return

    # The form prints three decimals; some audits round to two.
    tolerance = 0.005 if 'audit' in debt['source'] else 0.001
    percent = 100 * debt['net_debt']['value'] / debt['equalized_valuation_basis_3yr_avg']['value']
    assert percent == pytest.approx(debt['net_debt_pct_of_basis']['value'], abs=tolerance)


def test_a_statement_with_three_years_of_values_uses_their_average() -> None:
    statement = {
        'rows': {'total': {'net_debt': 2.0, 'gross_debt': 3.0}},
        'net_debt_pct_of_basis': 1.0,
        'equalized_valuations_3yr': {'2023': 100.0, '2024': 200.0, '2025': 300.0},
    }
    assert debt_from_statement(2025, statement)['equalized_valuation_basis_3yr_avg']['value'] == 200
