"""Tests for scripts/72_compare_budget_database.py."""

import importlib
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / 'scripts'))
compare = importlib.import_module('72_compare_budget_database')


def test_a_difference_adds_up_the_categories_on_each_side() -> None:
    ours = {'police': 60.0, 'fireAndEms': 30.0}
    assert compare.difference(ours, {'public_safety': 100.0}, compare.APPROPRIATIONS['Police, fire and EMS']) == 10


def test_every_group_is_counted_once() -> None:
    for groups in (compare.APPROPRIATIONS, compare.REVENUES):
        for side in (0, 1):
            names = [name for group in groups.values() for name in group[side]]
            assert len(names) == len(set(names))


def test_rounding_to_dollars_is_not_a_difference() -> None:
    assert compare.dollars(0.4) == '0'
    assert compare.dollars(-2579) == '-2,579'
