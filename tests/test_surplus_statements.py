"""Checks on the surplus figures that were copied into data/manual/surplus_statements.json."""

import json
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
STATEMENTS = json.loads((ROOT / 'data/manual/surplus_statements.json').read_text())


@pytest.mark.parametrize('name', STATEMENTS)
def test_opening_balance_and_the_year_s_changes_give_the_closing_balance(name: str) -> None:
    statement = STATEMENTS[name]
    calculated = (
        statement['opening_balance_jan1']
        + statement['excess_from_operations']
        - statement['appropriated_in_budget_cash']
    )

    assert calculated == pytest.approx(statement['closing_balance_dec31'], abs=0.005)
