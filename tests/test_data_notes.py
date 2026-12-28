"""Tests for the notes in each town's file that tell a reader about the state of its data."""

import json
import re
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(ROOT / 'scripts'))
from covered_towns import read_covered_towns
from town_sections.data_notes import (
    GRANTS_CHECK,
    UNEXPLAINED_GRANTS,
    DataNote,
    budget_notes,
    debt_notes,
    grant_notes,
    join_words,
    read_written_entries,
    read_written_notes,
    surplus_notes,
)

TOWNS = {path.name.split('-latest-')[0]: json.loads(path.read_text()) for path in ROOT.glob('data/munibudget/*.json')}


def budgets(stages: dict[int, str]) -> dict:
    """The part of a town's file that says which budgets it has."""
    revenues = {
        'lines': None,
        'other_years': {str(year): {'stage': stage} for year, stage in stages.items() if year != 2025},
    }
    if 2025 in stages:
        revenues |= {'lines': [{}], 'stage': stages[2025]}

    return {'budget_revenues': revenues}


def grants_check(year: int, detail: str) -> dict:
    return {'name': f'budget {year}: grantFundedPrograms equals grants', 'result': 'failed', 'detail': detail}


def unexplained(difference: str, matching: str) -> str:
    return (
        f'difference {difference}; lines labelled as matching funds total {matching}; the rest is not explained by '
        'the form; revenue grants 1.00'
    )


def test_joining_words() -> None:
    assert join_words(['2024']) == '2024'
    assert join_words(['2024', '2026']) == '2024 and 2026'
    assert join_words(['2024', '2025', '2026']) == '2024, 2025 and 2026'


def test_the_grant_patterns() -> None:
    name = GRANTS_CHECK.fullmatch('budget 2025: grantFundedPrograms equals grants')
    assert name and name['year'] == '2025'
    assert not GRANTS_CHECK.fullmatch('budget 2025: revenue lines sum to total revenues (13-299)')

    detail = UNEXPLAINED_GRANTS.match(unexplained('-1924.00', '0.00'))
    assert detail and detail.groupdict() == {'difference': '-1924.00', 'matching': '0.00'}
    assert not UNEXPLAINED_GRANTS.match('difference 7912.00 is the local matching-funds line(s) (labelled match)')


def test_a_town_with_every_budget_needs_no_note() -> None:
    assert budget_notes('1210', budgets({2024: 'adopted', 2025: 'adopted', 2026: 'adopted'})) == []


def test_a_missing_budget_says_why_and_what_is_here_instead() -> None:
    [note] = budget_notes('1817', budgets({2026: 'adopted'}))
    assert (note.kind, note.importance, note.years) == ('missing', 'major', (2025,))
    assert "the borough's website has its budget for 2026" in note.text
    assert note.text.endswith("The town's budget for 2026 is here instead.")


def test_other_years_that_are_missing_are_minor() -> None:
    [note] = budget_notes('1210', budgets({2025: 'adopted'}))
    assert (note.importance, note.years) == ('minor', (2024, 2026))


def test_an_introduced_budget_is_major_only_for_the_year_shown() -> None:
    stages = {2024: 'introduced', 2025: 'introduced', 2026: 'adopted'}
    notes = budget_notes('2020', budgets(stages))
    assert [(note.kind, note.importance, note.years) for note in notes] == [
        ('substitute', 'minor', (2024,)),
        ('substitute', 'major', (2025,)),
    ]


def test_grants_give_only_the_part_that_matching_money_leaves_open() -> None:
    contents = {
        'checks': [
            grants_check(2024, unexplained('3198.25', '1000.00')),
            grants_check(2025, unexplained('3198.25', '51000.00')),
            grants_check(2026, unexplained('0.76', '0.00')),
        ]
    }
    [note] = grant_notes(contents, [])
    assert note.years == (2024,)
    assert note.text.startswith('The 2024 budget spends $2,198.25 more on grant programs')


def test_the_same_grant_difference_in_two_years_is_one_note() -> None:
    contents = {'checks': [grants_check(year, unexplained('-500.00', '0.00')) for year in (2025, 2026)]}
    [note] = grant_notes(contents, [])
    assert note.years == (2025, 2026)
    assert note.text.startswith('The 2025 and 2026 budgets each list $500.00 more in grants')


def test_a_written_note_replaces_the_one_worked_out() -> None:
    written = DataNote(topic='budget', kind='as_printed', importance='minor', text='Five grants, $500.00, are missing.')
    contents = {'checks': [grants_check(2025, unexplained('500.00', '0.00'))]}
    assert grant_notes(contents, [written]) == []


def test_debt() -> None:
    detail = {'ufb_basis_rows': [{}]}
    [note] = debt_notes({'debt': None, 'debt_detail': detail})
    assert note.kind == 'substitute'
    [note] = debt_notes({'debt': None, 'debt_detail': {'ufb_basis_rows': []}})
    assert note.kind == 'missing'
    [note] = debt_notes({'debt': {'year': 2024}, 'debt_detail': detail})
    assert (note.kind, note.years) == ('older_year', (2024,))
    assert debt_notes({'debt': {'year': 2025}, 'debt_detail': detail}) == []


def test_surplus() -> None:
    [note] = surplus_notes({'surplus_detail': {'year': 2025, 'statements': []}})
    assert note.kind == 'missing'
    [note] = surplus_notes({'surplus_detail': {'year': 2024, 'statements': [{'found': True}]}})
    assert (note.kind, note.years) == ('older_year', (2024,))
    assert surplus_notes({'surplus_detail': {'year': 2025, 'statements': [{'found': True}]}}) == []


def test_the_written_notes_are_for_covered_towns_and_real_gaps() -> None:
    written = read_written_notes()
    assert set(written) <= set(read_covered_towns(ROOT))

    gaps = (ROOT / 'docs/gaps.md').read_text()
    for notes in written.values():
        for note in notes:
            assert note.gap is None or f'**{note.gap} ' in gaps


def test_the_written_notes_name_the_right_town() -> None:
    towns = read_covered_towns(ROOT)
    for code, entry in read_written_entries().items():
        assert entry.town == f'{towns[code].full_name}, {towns[code].county} County'


@pytest.mark.parametrize('name', TOWNS)
def test_each_town_has_its_notes(name: str) -> None:
    town = TOWNS[name]
    notes = [DataNote.model_validate(note) for note in town['data_notes']]

    # Major notes come first, and a reader never sees a path, a code or a link.
    importances = [note.importance for note in notes]
    assert importances == sorted(importances)
    for note in notes:
        assert note.text.endswith('.') and not re.search(r'https?:|\.(?:md|json|csv|py)\b|_|\bUFB\b|\bG-\d', note.text)

    written = read_written_notes().get(town['town']['dlgs_code'], [])
    assert set(written) <= set(notes)
