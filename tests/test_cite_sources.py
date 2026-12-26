"""Tests for scripts/71_cite_sources.py."""

import importlib
import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent.parent / 'scripts'))
cite_sources = importlib.import_module('71_cite_sources')

RATABLES = 'nj_taxation/abstract_of_ratables/Middlesex2025.xlsx'


@pytest.fixture
def sources_by_path() -> dict[str, dict[str, str]]:
    return cite_sources.read_sources_by_path()


def test_every_file_names_its_sources(sources_by_path: dict[str, dict[str, str]]) -> None:
    paths = [*cite_sources.DATA.glob('munibudget/*.json'), *cite_sources.DATA.glob('counties/*.json')]
    assert paths
    for path in paths:
        town = json.loads(path.read_text())
        assert cite_sources.with_sources(town, sources_by_path) == town, path.name


def test_a_list_follows_the_citation_and_nothing_else_changes(sources_by_path: dict[str, dict[str, str]]) -> None:
    town = {'town': {'name': 'Metuchen Borough', 'county': 'Middlesex'}, 'levy': {'source_file': RATABLES, 'value': 1}}
    cited = cite_sources.with_sources(town, sources_by_path)
    assert list(cited['levy']) == ['source_file', 'sources', 'value']
    assert [source['id'] for source in cited['levy']['sources']] == ['nj-taxation/abstract-of-ratables/2025/middlesex']


def test_an_unknown_citation_stops_the_script(sources_by_path: dict[str, dict[str, str]]) -> None:
    town = {'town': {'name': 'Metuchen Borough', 'county': 'Middlesex'}, 'levy': {'source': 'a letter'}}
    with pytest.raises(ValueError, match='a letter'):
        cite_sources.with_sources(town, sources_by_path)
