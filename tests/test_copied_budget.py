"""Tests of the budgets whose lines were copied by eye (copied_budget.py)."""

import importlib
import sys
from pathlib import Path

import pytest
from pydantic import ValidationError

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / 'scripts'))
from copied_budget import COPIED_BUDGETS, read_copied_budget

builder = importlib.import_module('61_munibudget_build')

HEADER = 'table,page,sheet,section,block,heading,label,code,expense_kind,amount'

# The one check that a budget as printed can fail: a town can spend more on a program than its grant.
GRANTS_CHECK = 'grantFundedPrograms equals grants'


def test_rows_become_lines(tmp_path: Path) -> None:
    path = tmp_path / 'town_2025.csv'
    rows = [
        'revenues,11,4,A,,Licenses:,Other,08-104,,169648.00',
        'revenue summary,24,11,,,,Total General Revenues,13-299,,167387015.17',
        'appropriations,25,12,"(A) Operations - within ""CAPS""",,PLANNING BOARD,Other Expenses,21-180,2,44000.00',
    ]
    path.write_text('\n'.join([HEADER, *rows]))
    budget = read_copied_budget(path, 2025)
    licenses, total = budget.revenues_raw
    [planning] = budget.appropriations_raw

    assert (licenses.parent, licenses.fcoa, licenses.amount, licenses.summary_page) == (
        'Licenses:',
        '08-104',
        169648,
        False,
    )
    assert (total.page, total.section, total.summary_page) == (24, None, True)
    assert (planning.section, planning.parent, planning.suffix) == (
        '(A) Operations - within "CAPS"',
        'PLANNING BOARD',
        '2',
    )


def test_a_row_without_an_amount_is_refused(tmp_path: Path) -> None:
    path = tmp_path / 'town_2025.csv'
    path.write_text(f'{HEADER}\nrevenues,11,4,A,,,Other,08-104,,\n')

    with pytest.raises(ValidationError):
        read_copied_budget(path, 2025)


@pytest.mark.parametrize('path', sorted(COPIED_BUDGETS.glob('*.csv')), ids=lambda path: path.stem)
def test_a_copied_budget_adds_up(path: Path) -> None:
    year = int(path.stem.rsplit('_', 1)[1])
    checks = builder.build_budget(read_copied_budget(path, year), 'the scan')['checks']

    assert [result['name'] for result in checks if result['result'] != 'passed'] in ([], [GRANTS_CHECK])
