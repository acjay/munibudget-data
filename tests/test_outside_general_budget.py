"""Tests for scripts/35_outside_general_budget.py."""

import importlib
import sys
from pathlib import Path

import pandas

sys.path.insert(0, str(Path(__file__).parent.parent / 'scripts'))
outside = importlib.import_module('35_outside_general_budget')


def table(rows: list[tuple], kind: str) -> pandas.DataFrame:
    return pandas.DataFrame(rows, columns=['basis', kind, 'amount']).assign(muni_code='1217', year=2024)


def test_the_difference_is_kept_per_service_and_not_called_a_grant() -> None:
    appropriations = table(
        [
            ('ufb_budget_by_service', 'public_works', 500.0),
            ('ufb_general_budget', 'public_works', 300.0),
            ('ufb_budget_by_service', 'insurance', 100.0),
            ('ufb_general_budget', 'insurance', 100.0),
        ],
        'function',
    )
    rows = outside.outside_general_budget(appropriations)
    assert rows[['basis', 'function', 'amount']].values.tolist() == [
        ['ufb_outside_general_budget', 'public_works', 200.0]
    ]


def test_grants_are_counted_apart_from_other_funds_revenue() -> None:
    spending = table([('ufb_outside_general_budget', 'public_works', 200.0)], 'function')
    revenues = table(
        [
            ('ufb_anticipated_budget', 'local_revenues', 650.0),
            ('ufb_general_budget', 'local_revenues', 500.0),
            ('ufb_anticipated_budget', 'grants_offset_by_appropriations', 50.0),
            ('ufb_general_budget', 'grants_offset_by_appropriations', 50.0),
            ('ufb_anticipated_budget', 'total', 700.0),
        ],
        'category',
    )
    assert outside.funding(spending, revenues).values.tolist() == [[200.0, 150.0, 50.0]]
