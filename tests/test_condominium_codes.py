"""Tests of condominium_codes.py, with qualifiers from the 2025 tax lists."""

import pytest
from condominium_codes import is_condominium_code


@pytest.mark.parametrize(
    'qualifier',
    ['C0001', 'C-012', 'C-12B', 'C01', 'CA001', 'C01-2', 'CONDO', 'COOB', 'COO-A', 'COA2', 'CAA-1', 'C2.04', 'C01.1']
    + ['C0A5', 'C0G23', 'C00B1'],
)
def test_the_codes_that_towns_use(qualifier: str) -> None:
    assert is_condominium_code(qualifier)


# "CTAX" is the taxable part of an exempt lot in Bridgewater, and "D06" housing on Princeton University's land.
@pytest.mark.parametrize('qualifier', ['', 'C', 'CTAX', 'D06', 'QFARM', 'X'])
def test_other_codes(qualifier: str) -> None:
    assert not is_condominium_code(qualifier)
