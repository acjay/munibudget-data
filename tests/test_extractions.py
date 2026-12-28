"""Tests of extractions.py: how the places of figures are found, and that every stored figure has one."""

import csv
import json
import sys
from pathlib import Path

import pytest
from pydantic import ValidationError

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'scripts'))
from copied_budget import read_copied_budget
from r2 import sha256_of

from extractions import (
    BBOX_PAGE,
    BBOX_WORD,
    CONTENTS,
    FOLDER,
    Box,
    Covers,
    Extraction,
    Figure,
    FoundBy,
    Kind,
    ScanCorrections,
    Word,
    figures_of,
    find_in_columns,
    find_place,
    printed_forms,
    read_index,
    summarize,
    summarize_corrections,
    words_in_text,
    words_in_tsv,
)

SHA256 = 'a' * 64
VALUES = {'source_page': 3, 'rows': {'total': {'gross_debt': 1200000.0, 'net_debt': 0.0}}, 'percent': 2.726}


def word(text: str, left: float, top: float) -> Word:
    return Word(text, Box(left, top, left + 0.05, top + 0.01))


def make_extraction(**fields) -> Extraction:
    return Extraction(kind='debt', document='town/audit.pdf', document_sha256=SHA256, **{'values': VALUES, **fields})


# --- The stored files


def test_the_files_here_are_the_ones_in_the_index() -> None:
    versions = {version.path: version.json_sha256 for version in read_index().files}
    here = {path.relative_to(ROOT).as_posix(): sha256_of(path) for path in (ROOT / FOLDER).glob('*.json')}
    assert here == versions, 'Run python3 -I scripts/extractions.py fetch, or publish if you changed one'


@pytest.mark.parametrize('path', sorted((ROOT / FOLDER).glob('*.json')), ids=lambda path: path.stem)
def test_everything_stored_has_a_place_in_a_known_document(path: Path) -> None:
    extraction = CONTENTS.validate_json(path.read_text())
    assert path.stem.endswith(f'_{extraction.kind}')
    assert extraction.unplaced() == []

    with (ROOT / 'data/raw/manifest.csv').open(newline='') as file:
        # Some of the paths start at data/raw, and some inside it.
        hashes = {row['path'].removeprefix('data/raw/'): row['sha256'] for row in csv.DictReader(file)}
    assert hashes[extraction.document] == extraction.document_sha256


# --- Figures


def test_the_figures_of_a_statement() -> None:
    assert list(figures_of(VALUES)) == [
        Figure('rows.total.gross_debt', 1200000.0, 3, None),
        Figure('percent', 2.726, 3, None),
    ]


def test_the_figures_of_a_budget_have_their_own_page_and_code() -> None:
    lines = [{'page': 10, 'code': '08-101', 'amount': 5.0}, {'page': 11, 'code': None, 'amount': 6.0}]
    assert list(figures_of({'year': 2025, 'lines': lines})) == [
        Figure('lines.0.amount', 5.0, 10, '08-101'),
        Figure('lines.1.amount', 6.0, 11, None),
    ]


@pytest.mark.parametrize(
    ('amount', 'forms'),
    [
        (1200000.0, {'120000000', '1200000'}),
        (1200.5, {'120050'}),
        (2.726, {'2726', '27260', '272600'}),
        (-5.0, {'500', '5'}),
    ],
)
def test_how_an_amount_can_be_printed(amount: float, forms: set[str]) -> None:
    assert printed_forms(amount) == forms


def test_a_place_must_be_for_a_figure() -> None:
    with pytest.raises(ValidationError, match='no such figures'):
        make_extraction(not_printed={'rows.total.debt': 'Calculated'})


def test_a_figure_that_is_not_printed_needs_no_place() -> None:
    extraction = make_extraction(not_printed={'percent': 'Calculated'})
    assert [figure.path for figure in extraction.unplaced()] == ['rows.total.gross_debt']


# --- Finding places

FIGURE = Figure('lines.0.amount', 5000.0, 10, '08-101')


def test_a_figure_printed_once() -> None:
    place = find_place(FIGURE._replace(code=None), [word('Total', 0.1, 0.5), word('$5,000.00', 0.7, 0.5)], FoundBy.TEXT)
    assert (place.page, place.box, place.covers) == (10, Box(0.7, 0.5, 0.75, 0.51), Covers.FIGURE)


def test_the_account_code_tells_which_row_is_right() -> None:
    words = [word('08-101', 0.5, 0.2), word('5,000.00', 0.7, 0.2), word('08-102', 0.5, 0.4), word('5,000.00', 0.7, 0.4)]
    assert find_place(FIGURE, words, FoundBy.OCR).box.top == 0.2


def test_the_row_stands_in_for_a_figure_that_was_misread() -> None:
    place = find_place(FIGURE, [word('08-101', 0.5, 0.25), word('S,0OO.00', 0.7, 0.25)], FoundBy.OCR)
    assert (place.box, place.covers) == (Box(0, 0.25, 1, 0.26), Covers.ROW)


@pytest.mark.parametrize(
    'words',
    [
        [word('5,000.00', 0.7, 0.2), word('5,000.00', 0.8, 0.2)],
        [word('08-101', 0.5, 0.2), word('08-101', 0.5, 0.4)],
        [],
    ],
    ids=['printed twice', 'code printed twice', 'not there'],
)
def test_no_place_is_guessed(words: list[Word]) -> None:
    assert find_place(FIGURE, words, FoundBy.TEXT) is None


def test_the_column_of_the_certain_figures_tells_the_year() -> None:
    words = [word('5,000.00', 0.7, 0.2), word('5,000.00', 0.8, 0.2)]
    certain = [Box(0.7, top, 0.75, top + 0.01) for top in (0.3, 0.4, 0.5)]
    assert find_in_columns([FIGURE], words, certain, FoundBy.TEXT)[FIGURE.path].box.left == 0.7
    assert find_in_columns([FIGURE], words, certain[:2], FoundBy.TEXT) == {}


# --- Reading a page

PAGE = '<page width="200.000000" height="100.000000">'
WORD = '<word xMin="20.000000" yMin="-1.000000" xMax="40.000000" yMax="10.000000">A&amp;B</word>'


def test_the_patterns_read_pdftotext() -> None:
    assert BBOX_PAGE.search(PAGE).groupdict() == {'width': '200.000000', 'height': '100.000000'}
    assert BBOX_WORD.search(WORD)['text'] == 'A&amp;B'
    assert BBOX_WORD.search('<word xMin="1">A</word>') is None


def test_words_in_a_text_page() -> None:
    assert words_in_text(f'{PAGE}\n{WORD}\n</page>') == [Word('A&B', Box(0.1, 0, 0.2, 0.1))]


def test_words_in_a_scan() -> None:
    header = 'level\tpage_num\tblock_num\tpar_num\tline_num\tword_num\tleft\ttop\twidth\theight\tconf\ttext'
    rows = ['1\t1\t0\t0\t0\t0\t0\t0\t1000\t500\t-1\t', '5\t1\t1\t1\t1\t1\t100\t50\t200\t10\t96\t"1,200']
    assert words_in_tsv('\n'.join([header, *rows])) == [Word('"1,200', Box(0.1, 0.1, 0.3, 0.12))]


# --- What reads and describes them


def test_a_copied_budget_reads_the_same_from_either_kind_of_file(tmp_path: Path) -> None:
    table = ROOT / 'data/manual/copied_budgets/oradell_2025.csv'
    with table.open(newline='') as file:
        lines = [{column: cell or None for column, cell in row.items()} for row in csv.DictReader(file)]
    lines = [{**line, 'page': int(line['page']), 'amount': float(line['amount'])} for line in lines]
    contents = {'kind': 'budget', 'document': 'x.pdf', 'document_sha256': SHA256, 'values': {'lines': lines}}
    extraction = tmp_path / 'oradell_2025_budget.json'
    extraction.write_text(json.dumps(contents))

    older, newer = read_copied_budget(table, 2025), read_copied_budget(extraction, 2025)
    assert newer.model_copy(update={'pdf': older.pdf}) == older


def test_the_summary_for_a_pull_request() -> None:
    old = {'data/extractions/a_debt.json': make_extraction(), 'data/extractions/b_debt.json': make_extraction()}
    changed = make_extraction(values={**VALUES, 'percent': 2.8})
    new = {'data/extractions/a_debt.json': changed, 'data/extractions/c_debt.json': make_extraction()}
    summary = summarize(old, new)
    assert '| c_debt | `town/audit.pdf` | 2 figures: 2 without a place |' in summary
    assert '**b_debt** is gone' in summary
    assert '**a_debt**: `percent` 2.726 → 2.8' in summary


def test_the_summary_of_corrections() -> None:
    def scan(*printed: str) -> ScanCorrections:
        corrections = [{'page': 1, 'line': 'Fire', 'read': 'x', 'printed': text} for text in printed]
        return ScanCorrections(kind=Kind.CORRECTIONS, document='scan.pdf', corrections=corrections)

    summary = summarize_corrections({'a_2025_corrections': scan('1', '2')}, {'a_2025_corrections': scan('2', '3', '4')})

    assert summary.endswith('- **a_2025**: 2 added, 1 removed')
