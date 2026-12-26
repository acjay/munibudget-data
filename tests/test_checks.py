"""Tests of the scripts that check the tables (30_checks.py) and read figures again (34_spot_checks.py)."""

import importlib
import sys
from pathlib import Path

import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / 'scripts'))
checks = importlib.import_module('30_checks')
spot_checks = importlib.import_module('34_spot_checks')


def test_reads_the_towns_of_a_school_district() -> None:
    cells = pd.Series(['1210(Metuchen);1205(Edison)', None, '0101 | 0102, 1210'])
    assert checks.read_members(cells) == {'1210', '1205', '0101', '0102'}


def test_finds_a_levy_whose_parts_do_not_add_up() -> None:
    rows = [
        ('1210', 'municipal', 40.0, 0.4),
        ('1210', 'school', 60.0, 0.6),
        ('1210', 'total_general', 100.0, 1.0),
        # A special district is not part of the general levy.
        ('1210', 'special: Fire 1', 5.0, 0.1),
        ('1205', 'municipal', 90.0, 0.9),
        ('1205', 'total_general', 100.0, 1.0),
    ]
    levies = pd.DataFrame(rows, columns=['muni_code', 'component', 'levy', 'rate']).assign(year=2024)
    amounts, rates = checks.check_levy_parts(levies)
    assert '2 town-years checked, 1 beyond tolerance: 1205/2024 -10.00%' in amounts
    assert '50.0% of 2; beyond 0.02: 1' in rates


@pytest.mark.parametrize(
    ('line', 'amount'),
    [
        ('Total Revenues  13-299  31,139,702.52  30,000,000.00', 31139702.52),
        ('Total Revenues  13-299  31 ,139,702.52', 31139702.52),
        ('Total Revenues  13-299  3 1,139,702.52', 31139702.52),
        ('Total Revenues  13-299', None),
        ('Total Revenues  31,139,702.52', None),
    ],
)
def test_reads_the_amount_after_an_account(monkeypatch: pytest.MonkeyPatch, line: str, amount: float | None) -> None:
    monkeypatch.setattr(spot_checks, 'read_text', lambda _document: f'Budget\n{line}\n')
    assert spot_checks.find_account('budget.pdf', '13-299').amount == amount


def test_says_when_an_amount_was_not_read() -> None:
    assert str(spot_checks.PrintedAmount(None)) == 'not read (scanned page)'
    assert str(spot_checks.PrintedAmount(1234.5)) == '1,234.50'


@pytest.mark.parametrize(
    ('first', 'second', 'result'), [(1.0, 1.4, 'MATCH'), (1.0, 2.0, 'DIFF'), (None, 2.0, 'n/a'), (1.0, None, 'n/a')]
)
def test_compares_amounts(first: float | None, second: float | None, result: str) -> None:
    assert spot_checks.compare(first, second) == result


def test_explains_a_difference_that_is_the_grants() -> None:
    printed, grants = spot_checks.PrintedAmount(110.0), spot_checks.PrintedAmount(10.0)
    assert spot_checks.compare_spending(100.0, printed, grants).startswith('DIFF, explained: gap 10.00')
    assert spot_checks.compare_spending(95.0, printed, grants) == 'DIFF'
    assert spot_checks.compare_spending(110.0, printed, grants) == 'MATCH'
