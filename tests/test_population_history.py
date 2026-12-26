"""Tests of the towns' population since 1900, and of the copy of the scanned census tables behind it."""

import csv
import json
from itertools import pairwise
from pathlib import Path

import pytest

ROOT = Path(__file__).parent.parent
HISTORIES = {
    path.name.split('-latest-')[0]: json.loads(path.read_text())['population_history']
    for path in ROOT.glob('data/munibudget/*.json')
}
CENSUS_YEARS = list(range(1900, 2021, 10))

with (ROOT / 'data/manual/census_1900_1930.csv').open(newline='') as scanned_file:
    SCANNED = list(csv.DictReader(scanned_file))


@pytest.mark.parametrize('county', sorted({row['county'] for row in SCANNED}))
@pytest.mark.parametrize('year', ['1900', '1910', '1920', '1930'])
def test_a_countys_places_add_up_to_its_printed_total(county: str, year: str) -> None:
    counts = {row['place']: int(row[year] or 0) for row in SCANNED if row['county'] == county}
    total = counts.pop('County total')
    assert sum(counts.values()) == total


@pytest.mark.parametrize('town', HISTORIES)
def test_a_history_has_every_census_since_its_first(town: str) -> None:
    *counts, estimate = HISTORIES[town]
    years = [count['year'] for count in counts]
    assert years == CENSUS_YEARS[-len(years) :]
    assert {count['kind'] for count in counts} == {'census'}
    assert estimate['kind'] == 'estimate' and estimate['year'] > years[-1]


@pytest.mark.parametrize('town', HISTORIES)
def test_a_large_fall_is_explained(town: str) -> None:
    # A count that falls by over a fifth usually means that another town was read, or that the town was split.
    for earlier, later in pairwise(HISTORIES[town]):
        if later['population'] < 0.8 * earlier['population']:
            assert 'note' in later, f'{town} {later["year"]}'


def test_princeton_starts_after_its_merger() -> None:
    assert HISTORIES['Princeton'][0]['year'] == 2020
