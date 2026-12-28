"""Tests of budget_workbook.py, on small workbooks laid out as the state's budget form is."""

import importlib
import sys
from pathlib import Path

import openpyxl

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / 'scripts'))
from budget_workbook import workbook_text

budget_lines = importlib.import_module('60_munibudget_lines')
read_budget = budget_lines.read_budget

REVENUES = [
    [None, 'CURRENT  FUND  -  ANTICIPATED  REVENUES'],
    [None, 'GENERAL  REVENUES', None, 'FCOA', '2025', 2024, 'Cash in 2024'],
    [None, '1.', 'Surplus Anticipated', '08-101', 3850000, 3700000, 3700000],
    [None, None, 'Municipal Relief Fund', None, 0, 232349.74, 232349.74],
    [None, 'a)', 'Local Tax for Municipal Purposes', '07-190', 18958714.560000002, 17435915.28, 'XXXXXXXXXXX'],
    [None, 'Sheet  4'],
    [None, None, None, None, 34656950, 36042575.6, 'Do Not Remove.'],
]
APPROPRIATIONS = [
    [None, 'CURRENT  FUND  -  APPROPRIATIONS'],
    [None, None, None, 'FCOA', None, None, None, 'for 2024  By'],
    [None, '(A)  Operations  -  within "CAPS"', None, None, None, 'for  2025', 'for  2024', 'Emergency'],
    [None, 'Emergency Management'],
    # One amount could be taken for a year.
    [None, None, 'Other Expenses', '25-252', 2, 4000, 5000, 2000],
    [None, 'Sheet  14'],
]


# A page that a town added to the form, with a sum of its own below the footer.
ADDED_PAGE = [
    *APPROPRIATIONS[:3],
    [None, None, 'Animal Shelter', '30-411', 2, 750000, 750000],
    [None, 'Sheet  17.1'],
    [None, None, None, None, None, 25662000],
]


def write_workbook(path: Path, *pages: list[list]) -> Path:
    workbook = openpyxl.Workbook()
    for page in pages:
        sheet = workbook.create_sheet()
        for row in page:
            sheet.append(row)

    workbook.save(path)

    return path


def test_the_lines_of_a_workbook_are_read(tmp_path: Path) -> None:
    text = workbook_text(write_workbook(tmp_path / 'budget.xlsm', REVENUES, APPROPRIATIONS))
    budget = read_budget(text, 'budget.xlsm', 2025, is_scan=False)

    # The first sheet of a new workbook is empty, so the budget's pages are the second and third.
    assert [(line.page, line.sheet, line.fcoa, line.amount) for line in budget.revenues_raw] == [
        (2, '4', '08-101', 3850000),
        (2, '4', '07-190', 18958714.56),
    ]
    assert [
        (line.page, line.parent, line.label, line.fcoa, line.suffix, line.amount) for line in budget.appropriations_raw
    ] == [(3, 'Emergency Management', 'Other Expenses', '25-252', '2', 4000)]


def test_a_workbook_without_macros_is_read_too(tmp_path: Path) -> None:
    path = write_workbook(tmp_path / 'budget.xlsx', REVENUES, APPROPRIATIONS)

    assert budget_lines.read_text(str(path)) == workbook_text(path)


def test_a_sheet_without_budget_lines_is_an_empty_page(tmp_path: Path) -> None:
    path = write_workbook(tmp_path / 'budget.xlsm', [['Budget Projection'], ['State Aid', 2254149.78]])

    assert workbook_text(path).strip('\f') == ''


def test_a_sum_below_an_added_page_is_not_a_budget_line(tmp_path: Path) -> None:
    text = workbook_text(write_workbook(tmp_path / 'budget.xlsm', ADDED_PAGE))
    budget = read_budget(text, 'budget.xlsm', 2025, is_scan=False)

    assert [(line.label, line.amount) for line in budget.appropriations_raw] == [('Animal Shelter', 750000)]
