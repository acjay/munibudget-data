"""Tests of school_tables/: how it reads names, headings and amounts, and matches districts with towns."""

import sys
from pathlib import Path

import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / 'scripts'))
from school_tables import districts, finance


@pytest.mark.parametrize(
    ('name', 'place'),
    [
        ('Township of Ocean School District', 'ocean'),
        ('Red Bank Borough Public School District', 'red bank'),
        ('Mt. Laurel Twp', 'mount laurel'),
        ('Clinton-Glen Gardner School District', 'clinton glen gardner'),
    ],
)
def test_finds_the_place_in_a_district_name(name: str, place: str) -> None:
    assert districts.place_in_district_name(name) == place


@pytest.mark.parametrize(
    ('name', 'place'), [('Ocean Township', 'ocean'), ('Ocean City', 'ocean'), ('Princeton', 'princeton')]
)
def test_finds_the_place_in_a_town_name(name: str, place: str) -> None:
    assert districts.place_in_town_name(name) == place


def test_a_shared_name_goes_to_the_town_of_the_same_kind() -> None:
    towns = pd.DataFrame(
        {
            'muni_code': ['0405', '0406'],
            'name': ['Berlin Borough', 'Berlin Township'],
            'county': ['Camden', 'Camden'],
        }
    )
    table = pd.DataFrame(
        {
            'name': ['Berlin Township School District', 'Berlin Charter School District'],
            'county': ['Camden', 'Camden'],
            'member_munis': ['', ''],
            'membership_basis': ['', ''],
        }
    )
    districts.add_members_by_name(table, towns)
    assert list(table.member_munis) == ['0406', '']


def test_regional_districts_have_codes_of_their_own() -> None:
    codes = list(districts.REGIONAL_CODES.values())
    assert len(set(codes)) == len(codes)


def test_a_regional_districts_towns_go_to_it_and_not_to_a_similar_name(monkeypatch: pytest.MonkeyPatch) -> None:
    members = [districts.Member('1340', 0.4), districts.Member('1345', 0.6)]
    monkeypatch.setattr(districts, 'read_regional_members', lambda root: {('Monmouth', 'Red Bank RHS'): members})
    table = pd.DataFrame(
        {'district_code': ['254360', '254365'], 'member_munis': ['', ''], 'membership_basis': ['', '']}
    )
    districts.add_regional_members(table, Path())
    assert list(table.member_munis) == ['', '1340(0.400);1345(0.600)']


def test_describes_the_grades_with_students() -> None:
    enrollment = pd.DataFrame({'measure': ['GradePK', 'GradeKG', 'Grade01', 'Grade02'], 'students': [0, 20, 25, None]})
    assert districts.describe_grades(enrollment) == 'K-1'


@pytest.mark.parametrize(('text', 'year'), [('2023-24', 2024), ('2021–22', 2022), ('1998-99', 1999)])
def test_reads_the_last_year_of_a_school_year(text: str, year: int) -> None:
    assert finance.last_year(text) == year


@pytest.mark.parametrize(('cell', 'number'), [('1,234.5', 1234.5), (7, 7.0), ('N.A.', None), (None, None), ('', None)])
def test_reads_a_number(cell: object, number: float | None) -> None:
    assert finance.parse_number(cell) == number


def test_reads_spending_headings() -> None:
    match = finance.SPENDING_HEADING.match('2023-24 Enrollment (ADE + Sent)')
    assert (match['year'], finance.SPENDING_MEASURES[match['measure']]) == ('2023-24', 'enrollment_ade_plus_sent')
    assert finance.SPENDING_HEADING.match('2023-24 Rank') is None


def test_reads_cost_headings() -> None:
    match = finance.COST_HEADING.match('2025-26 Budgeted Per Pupil Amount')
    assert (match['year'], match['kind']) == ('2025-26', 'Budgeted')
    assert finance.COST_HEADING.match('2025-26 % of Budgetary Cost') is None


def test_reads_total_aid_headings() -> None:
    assert finance.TOTAL_AID_HEADING.match('FY26 K-12 Aid')['year'] == '26'
    assert finance.TOTAL_AID_HEADING.match('FY26 K-12 Aid Difference') is None
