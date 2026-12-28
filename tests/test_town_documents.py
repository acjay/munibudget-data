"""Tests of town_documents.py, the table of the documents that each town's file is made from."""

import csv
import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / 'scripts'))
from copied_budget import COPIED_BUDGETS
from covered_towns import read_covered_towns
from town_documents import (
    COPIED_BY_EYE,
    TOWN_DOCUMENTS,
    BudgetStage,
    CopiedBudget,
    Introduced,
    RepeatedPages,
    Scan,
    TownDocuments,
    document_name,
)
from town_sections.inputs import read_copied

from extractions import FOLDER, Kind, read_statements

ROOT = Path(__file__).resolve().parent.parent


def test_every_town_is_covered() -> None:
    assert TOWN_DOCUMENTS.keys() <= read_covered_towns(ROOT).keys()


def test_every_document_has_a_source_record() -> None:
    """A document without one is not in R2, so a rebuild could not read it."""
    with open(ROOT / 'sources/staging-paths.csv', newline='') as file:
        recorded = {row['staged_path'] for row in csv.DictReader(file)}

    for documents in TOWN_DOCUMENTS.values():
        budgets = [documents.budget_document(year) for year in documents.budgets]
        budgets = [
            budget.path if isinstance(budget, Scan | RepeatedPages | CopiedBudget) else budget for budget in budgets
        ]
        statements = [*documents.surplus.values(), *documents.debt_statements.values()]
        assert {path for path in [*budgets, *statements] if path is not COPIED_BY_EYE} <= recorded


def test_every_copied_budget_has_its_lines() -> None:
    towns = read_covered_towns(ROOT)
    names = {
        document_name(towns[code].place, year)
        for code, documents in TOWN_DOCUMENTS.items()
        for year in documents.budgets
        if isinstance(documents.budget_document(year), CopiedBudget)
    }

    older = {path.stem for path in COPIED_BUDGETS.glob('*.csv')}
    extracted = {path.stem.removesuffix('_budget') for path in (ROOT / FOLDER).glob('*_budget.json')}
    assert names == older | extracted
    assert not older & extracted


def test_every_statement_copied_by_eye_has_its_figures() -> None:
    towns = read_covered_towns(ROOT)
    for field, kind in (('surplus', Kind.SURPLUS), ('debt_statements', Kind.DEBT)):
        older = json.loads((ROOT / f'data/manual/{kind}_statements.json').read_text())
        copied = read_copied(kind)
        assert not older.keys() & read_statements(kind).keys()
        for code, documents in TOWN_DOCUMENTS.items():
            for year, path in getattr(documents, field).items():
                assert (document_name(towns[code].place, year) in copied) == (path is COPIED_BY_EYE), (code, year)


def test_a_budget_is_adopted_unless_marked_as_introduced() -> None:
    scan = Scan('introduced.pdf', turn=90)
    documents = TownDocuments(budgets={2024: 'adopted.pdf', 2025: Introduced(scan)})

    assert [documents.budget_stage(year) for year in documents.budgets] == [BudgetStage.ADOPTED, BudgetStage.INTRODUCED]
    assert [documents.budget_document(year) for year in documents.budgets] == ['adopted.pdf', scan]


INTRODUCED_BUDGETS = [
    (code, year)
    for code, documents in TOWN_DOCUMENTS.items()
    for year in documents.budgets
    if documents.budget_stage(year) is BudgetStage.INTRODUCED
]


@pytest.mark.parametrize(('code', 'year'), INTRODUCED_BUDGETS)
def test_an_introduced_budget_has_the_final_levy(code: str, year: int) -> None:
    """An introduced budget stands in for the adopted one only if the tax was not changed in between."""
    towns = [json.loads(path.read_text()) for path in ROOT.glob('data/munibudget/*.json')]
    town = next(town for town in towns if town['town']['dlgs_code'] == code)
    levy_check = next(check for check in town['checks'] if check['name'].startswith(f'levy {year}: municipal purpose'))
    sections = [town['budget_revenues'], town['budget_appropriations']]
    budgets = [section if section['year'] == year else section['other_years'][str(year)] for section in sections]

    assert levy_check['result'] == 'passed'
    assert [budget['stage'] for budget in budgets] == [BudgetStage.INTRODUCED] * 2
    assert all('not as adopted' in budget['stage_note'] for budget in budgets)
