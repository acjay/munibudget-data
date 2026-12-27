"""Tests of 13_tax_tables.py and 14_class_ratables_avgres.py, and of finding a town by the name a source gives it."""

import importlib
import math
import sys
from pathlib import Path

import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / 'scripts'))
from town_names import NamedPlace, find_town, read_code

tax_tables = importlib.import_module('13_tax_tables')
averages = importlib.import_module('14_class_ratables_avgres')

PLACES = [
    NamedPlace('1105', 'Mercer', 'Hopewell Borough'),
    NamedPlace('1106', 'Mercer', 'Hopewell Township'),
    NamedPlace('1406', 'Morris', 'Chester Borough'),
    NamedPlace('1407', 'Morris', 'Chester Township'),
    NamedPlace('1429', 'Morris', 'Parsippany-Troy Hills Township'),
    NamedPlace('0710', 'Essex', 'Livingston Township'),
]
TOWNS = tax_tables.Towns(codes={place.key for place in PLACES}, by_tax_code={}, places=PLACES)


@pytest.mark.parametrize(
    ('county', 'name', 'code'),
    [
        ('Mercer', 'Hopewell Boro.', '1105'),
        ('Mercer', 'Hopewell Twp', '1106'),
        ('Mercer', 'Hopewell', None),
        ('Morris', 'Parsippany', '1429'),
        ('Essex', 'Livingstn Twp', '0710'),
        ('Essex', 'Hopewell Boro', None),
    ],
)
def test_finds_a_town_by_name(county: str, name: str, code: str | None) -> None:
    assert find_town(name, county, PLACES) == code


@pytest.mark.parametrize(
    ('cell', 'code'), [(101.0, '0101'), ('1201', '1201'), (1201, '1201'), ('Total', None), (None, None), ('', None)]
)
def test_reads_a_code(cell: object, code: str | None) -> None:
    assert read_code(cell) == code


def test_finds_the_town_of_a_district() -> None:
    assert tax_tables.find_district_town('Morris', '1406 Chester', TOWNS) == '1407'
    assert tax_tables.find_district_town('Essex', 'Livingston Twp - Downtown', TOWNS) == '0710'
    with pytest.raises(ValueError, match='Hopewell'):
        tax_tables.find_district_town('Mercer', 'Hopewell', TOWNS)


def test_a_district_without_a_town_belongs_to_the_town_above() -> None:
    blank = [None] * 93
    rows = [list(blank) for _ in range(9)]
    listed = [('Livingston Twp', 'S01'), (None, 'S02'), ('**', 'No figures'), (None, 'S03')]
    for row, (town, name) in zip(rows[5:], listed, strict=True):
        row[88:93] = [town, name, 1000, 10, 1.0]

    districts = tax_tables.read_taxation_districts(pd.DataFrame(rows, dtype=object), 'Essex2023.xlsx', 'Essex')

    assert [(district.town, district.name) for district in districts] == [
        ('Livingston Twp', 'S01'),
        ('Livingston Twp', 'S02'),
        ('Livingston Twp', 'S03'),
    ]


def test_finds_the_one_column_with_a_heading() -> None:
    headings = ['Municipal Budget State Aid', 'Municipal Budget', 'Municipal Budget BPP Aid']
    assert tax_tables.find_column(headings, tax_tables.LEVIES['municipal']) == 1
    with pytest.raises(ValueError, match='2 columns'):
        tax_tables.find_column(['District School', 'District School'], tax_tables.LEVIES['local_school'])


def test_reads_numbers_and_ratios() -> None:
    assert math.isnan(tax_tables.parse_number('no data'))
    assert tax_tables.parse_number('0.487') == 0.487
    assert tax_tables.to_percent(0.95) == 95
    assert tax_tables.to_percent(95.2) == 95.2


@pytest.mark.parametrize(
    ('line', 'tax', 'price'),
    [
        ('0101 ABSECON CITY 2,911 $168,900 $5,432 120 $250,000', '5,432', '250,000'),
        ('0101 ABSECON CITY 2,911 $168,900 120 $250,000', None, '250,000'),
    ],
)
def test_reads_a_line_of_averages(line: str, tax: str | None, price: str) -> None:
    match = averages.AVERAGE_LINE.fullmatch(line)
    assert match
    assert (match['tax_code'], match['name'], match['homes']) == ('0101', 'ABSECON CITY', '2,911')
    assert (match['tax'], match['price']) == (tax, price)


def test_skips_a_line_without_a_town() -> None:
    assert averages.AVERAGE_LINE.fullmatch('Statewide average 2,911 $168,900 120 $250,000') is None


@pytest.mark.parametrize(
    'name', ['Fire District #1', 'F01', '01          Fire District', 'Special Fire District', '#1']
)
def test_knows_a_fire_district_by_its_name(name: str) -> None:
    assert tax_tables.is_fire_district(name)


@pytest.mark.parametrize('name', ['S01', 'Garbage District #1', 'Water District', 'LINDEN, CITY'])
def test_other_districts_are_not_fire_districts(name: str) -> None:
    assert not tax_tables.is_fire_district(name)
