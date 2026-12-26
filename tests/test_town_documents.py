"""Tests of town_documents.py, the table of the documents that each town's file is made from."""

import csv
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / 'scripts'))
from covered_towns import read_covered_towns
from town_documents import COPIED_BY_EYE, TOWN_DOCUMENTS, Scan, document_name

ROOT = Path(__file__).resolve().parent.parent


def test_every_town_is_covered() -> None:
    assert TOWN_DOCUMENTS.keys() <= read_covered_towns(ROOT).keys()


def test_every_document_has_a_source_record() -> None:
    """A document without one is not in R2, so a rebuild could not read it."""
    with open(ROOT / 'sources/staging-paths.csv', newline='') as file:
        recorded = {row['staged_path'] for row in csv.DictReader(file)}

    for documents in TOWN_DOCUMENTS.values():
        budgets = [budget.path if isinstance(budget, Scan) else budget for budget in documents.budgets.values()]
        statements = [*documents.surplus.values(), *documents.debt_statements.values()]
        assert {path for path in [*budgets, *statements] if path is not COPIED_BY_EYE} <= recorded


def test_every_statement_copied_by_eye_is_in_data_manual() -> None:
    towns = read_covered_towns(ROOT)
    for field, file_name in (('surplus', 'surplus_statements'), ('debt_statements', 'debt_statements')):
        copied = json.loads((ROOT / f'data/manual/{file_name}.json').read_text())
        for code, documents in TOWN_DOCUMENTS.items():
            for year, path in getattr(documents, field).items():
                assert (document_name(towns[code].place, year) in copied) == (path is COPIED_BY_EYE), (code, year)
