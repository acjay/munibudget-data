"""Checks on the surplus figures that were copied by eye."""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / 'scripts'))
from town_sections.inputs import read_copied

from extractions import Kind

STATEMENTS = read_copied(Kind.SURPLUS)


@pytest.mark.parametrize('name', STATEMENTS)
def test_opening_balance_and_the_year_s_changes_give_the_closing_balance(name: str) -> None:
    statement = STATEMENTS[name]
    calculated = (
        statement['opening_balance_jan1']
        + statement['excess_from_operations']
        - statement['appropriated_in_budget_cash']
    )

    assert calculated == pytest.approx(statement['closing_balance_dec31'], abs=0.005)
