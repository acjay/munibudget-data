"""Tests of matching towns by name (town_names.py), and of the scripts that list the towns (10) and add up the tax
list (12)."""

import importlib
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / 'scripts'))
from town_names import NamedPlace, match_towns, normalize_name, strip_kind

municipalities = importlib.import_module('10_build_municipalities')
tax_list = importlib.import_module('12_modiv_aggregate')


@pytest.mark.parametrize(
    ('name', 'normalized', 'without_kind'),
    [
        ('MT. HOLLY TWP', 'mount holly township', 'mount holly'),
        ('Hi-nella  Borough', 'hi nella borough', 'hi nella'),
        ('Ocean City City', 'ocean city', 'ocean'),
        ('West New York Town', 'west new york town', 'west new york'),
        ('Princeton', 'princeton', 'princeton'),
        # Only a whole word is an abbreviation or a kind.
        ('Stanhope Boro', 'stanhope borough', 'stanhope'),
        ('Allentown', 'allentown', 'allentown'),
    ],
)
def test_names_are_simplified(name: str, normalized: str, without_kind: str) -> None:
    assert normalize_name(name) == normalized
    assert strip_kind(name) == without_kind


def match(towns: list[tuple[str, str]], entries: list[tuple[str, str]]) -> dict[str, str]:
    """The entries' names by the towns' names, from pairs of a county and a name."""
    matches, _ = match_towns(
        [NamedPlace(name, county, name) for county, name in towns],
        [NamedPlace(name, county, name) for county, name in entries],
        least_similarity=0.75,
    )

    return matches


def test_a_whole_name_is_preferred_to_one_without_its_kind() -> None:
    towns = [('Morris', 'Chatham Borough'), ('Morris', 'Chatham Township')]
    entries = [('Morris', 'CHATHAM TWP'), ('Morris', 'CHATHAM BORO')]
    assert match(towns, entries) == {'Chatham Borough': 'CHATHAM BORO', 'Chatham Township': 'CHATHAM TWP'}


def test_a_wrong_kind_matches_if_only_one_town_has_the_name() -> None:
    assert match([('Atlantic', 'Longport City')], [('Atlantic', 'Longport Boro')]) == {'Longport City': 'Longport Boro'}


def test_a_wrong_kind_is_not_enough_if_two_towns_have_the_name() -> None:
    towns = [NamedPlace('town', 'Morris', 'Chatham City')]
    entries = [NamedPlace('borough', 'Morris', 'Chatham Boro'), NamedPlace('township', 'Morris', 'Chatham Twp')]

    # A similarity of 1 leaves nothing to guess.
    assert match_towns(towns, entries, least_similarity=1) == ({}, [])


def test_a_town_never_matches_one_in_another_county() -> None:
    assert match([('Essex', 'Fairfield Township')], [('Cumberland', 'Fairfield Township')]) == {}


def test_a_guess_is_not_an_entry_that_another_town_has() -> None:
    towns = [('Bergen', 'River Vale Township'), ('Bergen', 'River Vales Township')]
    assert match(towns, [('Bergen', 'River Vale Twp')]) == {'River Vale Township': 'River Vale Twp'}


def test_a_guess_is_reported() -> None:
    _, guesses = match_towns(
        [NamedPlace('0425', 'Camden', 'Mount Ephrain Borough')], [NamedPlace('x', 'Camden', 'MT EPHRAIM BORO')], 0.75
    )
    assert guesses == ["Camden: 'Mount Ephrain Borough' is taken to be 'MT EPHRAIM BORO'"]


def test_a_correction_that_is_no_longer_needed_stops_the_script() -> None:
    assert municipalities.correct_name(NamedPlace('0508', 'Cape May', 'Ocean City City')) == 'Ocean City'
    assert municipalities.correct_name(NamedPlace('1210', 'Middlesex', 'Metuchen Borough')) == 'Metuchen Borough'
    with pytest.raises(SystemExit, match='0508 is no longer listed'):
        municipalities.correct_name(NamedPlace('0508', 'Cape May', 'Ocean City'))


@pytest.mark.parametrize(
    ('matches', 'message'), [({'1': 'a'}, 'no match in the Census list for 2 B'), ({'1': 'a', '2': 'a'}, 'two towns')]
)
def test_every_town_needs_an_entry_of_its_own(matches: dict[str, str], message: str) -> None:
    towns = [NamedPlace('1', 'Essex', 'A'), NamedPlace('2', 'Essex', 'B')]
    with pytest.raises(SystemExit, match=message):
        municipalities.check_matches('Census', towns, matches)


def tax_line(property_class: str, land: int, improvement: int, dwellings: str = '  ') -> bytes:
    line = [' '] * 700
    line[0:4] = '1209'
    line[55:58] = property_class.ljust(3)
    line[350:352] = dwellings
    line[420:447] = f'{land:09}{improvement:09}{land + improvement:09}'

    return ''.join(line).encode() + b'\r\n'


def test_adds_up_the_tax_list() -> None:
    lines = [tax_line('2', 100, 200, '01'), tax_line('2', 10, 20), tax_line('4A', 5, 5)]
    assert tax_list.add_up(lines) == {('1209', '2'): [2, 110, 220, 330, 1, 1], ('1209', '4A'): [1, 5, 5, 10, 0, 0]}


def test_a_damaged_line_stops_the_script() -> None:
    with pytest.raises(ValueError, match='line 2 is only 4'):
        tax_list.add_up([tax_line('2', 1, 1), b'1209\r\n'])
