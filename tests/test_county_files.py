"""Tests of 77_county_files.py and of counties.py."""

import importlib
import json
import re
import sys
from collections import Counter
from pathlib import Path
from types import SimpleNamespace

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'scripts'))
county_files = importlib.import_module('77_county_files')
from counties import County, Municipality, read_counties

COUNTY = County('Cape May', '34009', [Municipality('0501', '0501'), Municipality('0502', '0502')])


def make_abstract(totals: dict[int, float], amounts: dict[int, dict[str, float]]) -> SimpleNamespace:
    """An Abstract with these totals and towns' figures, by column."""
    return SimpleNamespace(
        source='abstract.xlsx',
        total=lambda column: totals.get(column, 0.0),
        amounts=lambda column: amounts.get(column, {}),
    )


def test_a_county_is_named_and_coded() -> None:
    assert (COUNTY.full_name, COUNTY.slug, COUNTY.code) == ('Cape May County', 'cape-may', '0500')


def test_every_municipality_is_in_a_county() -> None:
    counties = read_counties(ROOT)
    assert len(counties) == 21
    assert sum(len(county.municipalities) for county in counties) == 564


def test_a_tax_that_is_not_levied_is_left_out() -> None:
    abstract = make_abstract(
        {county_files.COUNTY_LEVY: 30.0, county_files.COUNTY_LIBRARY: 5.0, county_files.STATE_AID_FOR_COUNTY_LEVY: 4.0},
        {
            county_files.COUNTY_LEVY: {'0501': 10.0, '0502': 20.0},
            county_files.COUNTY_LIBRARY: {'0502': 5.0},
            county_files.STATE_AID_FOR_COUNTY_LEVY: {'0501': 4.0},
        },
    )
    levies = county_files.describe_levies(abstract)
    assert {'health', 'openSpace'}.isdisjoint(levies)
    assert levies['general']['total'] == 30
    assert levies['general']['state_aid'] == 4

    # Only the town that pays the library tax is listed under it.
    assert levies['library']['by_municipality'] == [{'muni_code': '0502', 'amount': 5.0}]


def test_property_classes_are_added_over_the_towns() -> None:
    class_values = {'0501': Counter({'2': 10, '4A': 3}), '0502': Counter({'2': 5, '4B': 2, '15A': 100})}
    values = county_files.value_by_class(COUNTY, class_values)
    assert values['residential_class_2'] == 15
    assert values['commercial_industrial_4A_4B'] == 5

    # Property that pays no tax is not counted.
    assert sum(values.values()) == 20


@pytest.mark.parametrize(
    ('budget', 'aid', 'topics'),
    [
        ({}, 0, ['budget', 'debt']),
        ({'budget_revenues': {}, 'debt': {'year': 2025}}, 0, []),
        ({'budget_revenues': {}, 'debt': {'year': 2025}}, 5.0, ['property_tax']),
        ({'budget_revenues': {}, 'debt': {'year': 2023, 'as_of': 'December 31, 2023'}}, 0, ['debt']),
    ],
)
def test_notes_say_what_is_missing(budget: dict, aid: float, topics: list[str]) -> None:
    towns_with_aid = [{'muni_code': '0501', 'amount': aid}] if aid else []
    levies = {'general': {'state_aid': aid, 'state_aid_by_municipality': towns_with_aid}}
    assert [note.topic for note in county_files.write_notes(COUNTY, levies, budget)] == topics


@pytest.mark.parametrize('path', sorted((ROOT / 'data/counties').glob('*.json')), ids=lambda path: path.stem)
def test_a_countys_file_agrees_with_itself(path: Path) -> None:
    contents = json.loads(path.read_text())
    assert all(result['result'] == 'passed' for result in contents['checks'])
    codes = {row['muni_code'] for row in contents['property_base']['by_municipality']}
    assert len(codes) == contents['county']['municipalities']
    assert {row['muni_code'] for row in contents['levies']['general']['by_municipality']} == codes


@pytest.mark.parametrize('path', sorted((ROOT / 'data/counties').glob('*.json')), ids=lambda path: path.stem)
def test_the_services_and_notes_of_a_county_agree_with_its_budget(path: Path) -> None:
    contents = json.loads(path.read_text())
    if 'budget_appropriations' not in contents:
        assert path.stem not in county_files.read_hand_written_notes()
        return

    lines = contents['budget_appropriations']['lines']
    services = contents['budget_appropriations']['services']
    for service in services:
        assert service['amount'] == pytest.approx(sum(lines[position]['amount'] for position in service['lines']))

    # No line pays for two services.
    positions = [position for service in services for position in service['lines']]
    assert len(positions) == len(set(positions))


def test_the_amounts_in_hand_written_notes_are_in_the_budgets() -> None:
    # What the federal government pays Hudson County, over two lines.
    amounts = {14_941_640 + 2_636_760}
    for path in (ROOT / 'data/counties').glob('*.json'):
        contents = json.loads(path.read_text())
        for section in ('budget_revenues', 'budget_appropriations'):
            amounts |= {round(line['amount']) for line in contents.get(section, {}).get('lines', [])}

    for county, notes in county_files.read_hand_written_notes().items():
        for note in notes:
            for amount in re.findall(r'\$(?P<amount>[\d,]+)(?<!,)', note.text):
                assert int(amount.replace(',', '')) in amounts, (county, amount)
