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


# Falls of over a fifth that are real: small towns, shore towns whose homes became second homes, and Wrightstown, whose
# count depends on the military base beside it, as New Hanover's and North Hanover's do. The figures were compared with the documents again.
REAL_FALLS = {
    'Allenhurst': (2010,),
    'Andover-Borough': (1920, 1990),
    'Avalon': (2010,),
    'Barnegat-Light': (2010,),
    'Bay-Head': (2010,),
    'Brigantine': (1910, 1920, 2010),
    'Brooklawn': (1980,),
    'Byram': (1920,),
    'Cape-May': (2020,),
    'Cape-May-Point': (1920, 1970),
    'Deal': (1990, 2010),
    'Florham-Park': (1910,),
    'Fredon': (1920,),
    'Glen-Gardner': (1930,),
    'Island-Heights': (1920,),
    'Lavallette': (2010,),
    'Loch-Arbour': (2000, 2010),
    'Manalapan': (1920,),  # Not compared again: its county's places add up to the printed total.
    'Mantoloking': (1990, 2010),
    'Margate-City': (2010,),
    'Millstone': (1910,),
    'Montville': (1920,),
    'Mount-Arlington': (1920,),
    'Neptune-City': (1910,),
    'New-Hanover': (1930, 1980, 1990, 2010),
    'North-Hanover': (2000,),
    'Ocean': (1920,),
    'Ocean-City': (2010,),
    'Oceanport': (1960, 1980),
    'Pittsgrove': (1920,),
    'Raritan-Township': (1910,),
    'Rockaway-Township': (1940,),
    'Rockleigh': (1970, 1980, 2020),
    'Rocky-Hill': (1920, 1940, 1980),
    'Sea-Bright': (1920, 2010),
    'Sea-Girt': (1990,),
    'Sea-Isle-City': (2010,),
    'Seaside-Park': (2010,),
    'Shiloh': (1990,),
    'Sparta': (1910,),
    'Stone-Harbor': (2010,),
    'Tavistock': (1940, 1960, 1980, 2000, 2010, 2025),
    'Teterboro': (1950, 1960),
    'Walpack': (1910, 1930, 1980, 1990, 2000, 2010, 2020),
    'Washington-Township-Burlington-County': (2000,),
    'West-Amwell': (2020,),
    'Woodbine': (1920,),
    'Woodland': (2000,),
    'Wrightstown': (1930, 1970, 2000),
}


@pytest.mark.parametrize('town', HISTORIES)
def test_a_large_fall_is_explained(town: str) -> None:
    # A count that falls by over a fifth usually means that another town was read, or that the town was split.
    for earlier, later in pairwise(HISTORIES[town]):
        if later['population'] < 0.8 * earlier['population'] and later['year'] not in REAL_FALLS.get(town, ()):
            assert 'note' in later, f'{town} {later["year"]}'


def test_princeton_starts_after_its_merger() -> None:
    assert HISTORIES['Princeton'][0]['year'] == 2020


def test_vineland_before_its_merger_is_the_sum_of_both_places() -> None:
    [history] = [history for town, history in HISTORIES.items() if town == 'Vineland']
    counts = {row['place']: int(row['1930']) for row in SCANNED if row['county'] == 'Cumberland' and row['1930']}

    [count] = [entry for entry in history if entry['year'] == 1930]

    assert count['population'] == counts['Landis township'] + counts['Vineland borough']


def test_union_city_before_its_merger_is_the_sum_of_both_places() -> None:
    [history] = [history for town, history in HISTORIES.items() if town == 'Union-City']
    counts = {row['place']: int(row['1920']) for row in SCANNED if row['county'] == 'Hudson' and row['1920']}

    [count] = [entry for entry in history if entry['year'] == 1920]

    # The scans call the Town of Union by the name of the city that it became part of.
    assert count['population'] == counts['Union City'] + counts['West Hoboken town']
