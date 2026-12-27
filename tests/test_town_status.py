"""Tests of 76_town_status.py and of the roadmap that it reads, data/manual/town_roadmap.csv."""

import csv
import importlib.util
import sys
from collections import Counter
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
specification = importlib.util.spec_from_file_location('town_status', ROOT / 'scripts' / '76_town_status.py')
town_status = importlib.util.module_from_spec(specification)
sys.modules['town_status'] = town_status
specification.loader.exec_module(town_status)

ROADMAP = town_status.read_roadmap()


def test_the_roadmap_has_every_town_once() -> None:
    with open(ROOT / 'data/tidy/municipalities.csv', newline='') as file:
        names = {row['muni_code']: row['name'] for row in csv.DictReader(file)}

    assert {town.code: town.name for town in ROADMAP} == names
    assert len(ROADMAP) == len(names)


def test_every_unfinished_town_has_a_batch() -> None:
    progress = town_status.read_progress()
    for town in ROADMAP:
        assert (town.group is None) == (town.batch is None), town.name
        if town.group is None:
            assert town_status.status_of(progress.get(town.code)) == town_status.Status.COMPLETE, town.name


def test_no_batch_is_larger_than_planned() -> None:
    assert max(Counter(town.batch for town in ROADMAP if town.batch).values()) <= town_status.BATCH_SIZE


def test_the_page_is_up_to_date() -> None:
    report = town_status.write_report(ROADMAP, town_status.read_progress())
    assert town_status.REPORT.read_text() == report, 'run scripts/76_town_status.py'


@pytest.mark.parametrize(
    ('progress', 'status'),
    [
        (None, 'Not started'),
        (town_status.Progress([], None, None), 'Statewide figures only'),
        (town_status.Progress([], 2025, None), 'Partial'),
        (town_status.Progress([2025], 2025, 2024), 'Complete'),
    ],
)
def test_the_status_says_what_a_file_has(progress: object, status: str) -> None:
    assert town_status.status_of(progress) == status
