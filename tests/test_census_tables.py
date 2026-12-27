"""Tests of the Census tables in the towns' files, which 63_acs_towns.py reads."""

import json
from pathlib import Path

import pytest

ROOT = Path(__file__).parent.parent
TABLES = {
    path.name.split('-latest-')[0]: json.loads(path.read_text())['census_acs']['tables']
    for path in ROOT.glob('data/munibudget/*.json')
}


def estimates(town: str, table: str) -> dict[str, float]:
    return {row['row']: row['estimate'] for row in TABLES[town][table]['rows']}


@pytest.mark.parametrize('town', TABLES)
def test_no_code_is_stored_as_a_number(town: str) -> None:
    numbers = [row[field] for table in TABLES[town].values() for row in table['rows'] for field in row]
    assert all(number >= 0 for number in numbers if isinstance(number, (int, float)))


@pytest.mark.parametrize('town', TABLES)
def test_only_a_capped_median_has_the_highest_number(town: str) -> None:
    for table in ('B19013', 'B19113'):
        [row] = TABLES[town][table]['rows']
        assert row.get('is_capped', False) == (row['estimate'] == 250_001)

        # The Census gives no median either for the towns with the fewest homes.
        assert (row['margin_of_error'] is None) == (row.get('is_capped', False) or row['estimate'] is None)


@pytest.mark.parametrize('town', TABLES)
def test_the_parts_of_a_nested_table_add_up(town: str) -> None:
    origin = estimates(town, 'B03002')
    assert origin['Not Hispanic or Latino'] + origin['Hispanic or Latino'] == origin['Total']

    # The parts of the parts too, by their full labels.
    parts = [label for label in origin if label.startswith('Hispanic or Latino: ') and label.count(':') == 1]
    assert sum(origin[label] for label in parts) == origin['Hispanic or Latino']


def test_figures_that_are_not_whole_numbers_keep_their_decimals() -> None:
    assert estimates('Metuchen', 'B01002')['Median age: Total'] == 39.1
    assert estimates('Metuchen', 'B25010')['Average household size: Total'] == 2.78


def test_a_median_above_the_highest_published_is_marked() -> None:
    assert TABLES['Millburn']['B19013']['rows'][0]['is_capped']
