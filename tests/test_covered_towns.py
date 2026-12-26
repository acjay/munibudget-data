"""Tests of covered_towns.py, with the repository's list of municipalities."""

from pathlib import Path

from covered_towns import TIER_1_CODES, TIER_3_CODES, read_covered_towns, towns_by_county

ROOT = Path(__file__).parent.parent


def test_every_middlesex_town_and_the_chosen_ones_elsewhere() -> None:
    towns = read_covered_towns(ROOT)
    assert len(towns) == 25 + len(TIER_3_CODES)
    assert tuple(towns)[: len(TIER_1_CODES)] == TIER_1_CODES
    assert len(towns_by_county(ROOT)['Middlesex']) == 25


def test_towns_that_share_a_name_keep_their_kind() -> None:
    towns = read_covered_towns(ROOT)
    assert [towns[code].place for code in ('1404', '1405')] == ['Chatham Borough', 'Chatham Township']


def test_a_name_without_a_kind_is_whole() -> None:
    assert read_covered_towns(ROOT)['1114'].place == 'Princeton'
    assert read_covered_towns(ROOT)['0719'].place == 'South Orange'
