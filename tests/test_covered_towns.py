"""Tests of covered_towns.py, with the repository's list of municipalities."""

from pathlib import Path

from covered_towns import OTHER_TOWN_CODES, read_covered_towns, towns_by_county

ROOT = Path(__file__).parent.parent


def test_every_middlesex_town_and_the_chosen_ones_elsewhere() -> None:
    towns = read_covered_towns(ROOT)
    assert len(towns) == 25 + len(OTHER_TOWN_CODES)
    assert len(towns_by_county(ROOT)['Middlesex']) == 25


def test_towns_that_share_a_name_keep_their_kind() -> None:
    towns = read_covered_towns(ROOT)
    assert [towns[code].place for code in ('1404', '1405')] == ['Chatham Borough', 'Chatham Township']


def test_towns_of_the_same_kind_that_share_a_name_have_their_county_too() -> None:
    towns = read_covered_towns(ROOT)
    assert [towns[code].place for code in ('0336', '0818')] == [
        'Washington Township, Burlington County',
        'Washington Township, Gloucester County',
    ]


def test_a_city_can_be_part_of_the_name() -> None:
    towns = read_covered_towns(ROOT)
    assert [towns[code].place for code in ('0906', '0508', '0714')] == ['Jersey City', 'Ocean City', 'Newark']


def test_no_two_towns_have_the_same_name() -> None:
    places = [town.place for town in read_covered_towns(ROOT).values()]
    assert len(set(places)) == len(places)


def test_a_name_without_a_kind_is_whole() -> None:
    assert read_covered_towns(ROOT)['1114'].place == 'Princeton'
    assert read_covered_towns(ROOT)['0719'].place == 'South Orange'


def test_no_towns_file_says_which_group_it_was_added_in() -> None:
    for path in (ROOT / 'data/munibudget').glob('*.json'):
        text = path.read_text()
        assert '"tier"' not in text and 'Tier 1' not in text, path.name
