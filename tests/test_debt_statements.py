"""Checks on the debt statements that were copied by eye."""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / 'scripts'))
from town_sections.inputs import read_copied

from extractions import Kind

STATEMENTS = read_copied(Kind.DEBT)

# New Jersey limits a town's net debt to this part of its property value.
LIMIT_SHARE = 0.035
AMOUNTS = ('gross_debt', 'deduction', 'net_debt')


@pytest.mark.parametrize('name', STATEMENTS)
def test_parts_add_up_to_the_total(name: str) -> None:
    # Wildwood's audit rounds the parts to the dollar, so its total can be a dollar off.
    tolerance = 1 if name == 'wildwood_2025' else 0.01
    rows = STATEMENTS[name]['rows']
    parts = [row for label, row in rows.items() if label != 'total']

    for amount in AMOUNTS:
        assert sum(part[amount] for part in parts) == pytest.approx(rows['total'][amount], abs=tolerance)


# The audit's property value does not go with its percentage, so it is left out, and there is nothing to compare.
WITHOUT_PROPERTY_VALUE = {'englishtown_2024'}


@pytest.mark.parametrize('name', sorted(STATEMENTS.keys() - WITHOUT_PROPERTY_VALUE))
def test_printed_percent_is_the_debt_over_the_property_value(name: str) -> None:
    statement = STATEMENTS[name]
    valuations = statement.get('equalized_valuations_3yr')
    if 'borrowing_limit' in statement:
        basis = statement['borrowing_limit'] / LIMIT_SHARE
    else:
        basis = statement.get('equalized_valuation_basis') or sum(valuations.values()) / len(valuations)

    percent = 100 * statement['rows']['total']['net_debt'] / basis

    # Woodbridge's and Monroe's audits print two decimals.
    assert percent == pytest.approx(statement['net_debt_pct_of_basis'], abs=0.005)
