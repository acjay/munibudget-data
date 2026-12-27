"""Tests of 59_read_scanned_budget.py: clearing grid lines, laying out words, and correcting misread figures."""

import importlib.util
import json
import sys
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parent.parent
specification = importlib.util.spec_from_file_location('scan_reader', ROOT / 'scripts' / '59_read_scanned_budget.py')
reader = importlib.util.module_from_spec(specification)
sys.modules['scan_reader'] = reader
specification.loader.exec_module(reader)


def word(text: str, left: int, right: int, middle: float = 100) -> object:
    return reader.Word(text, left, right, middle, 30)


def test_grid_lines_are_cleared_and_letters_kept() -> None:
    page = np.full((400, 400), 255, dtype=np.uint8)
    page[200:203, :] = 0
    page[100:130, 50:60] = 0

    cleared = reader.without_grid_lines(page)

    assert cleared[201, 300] > reader.INK
    assert cleared[115, 55] == 0


def test_shading_is_cleared_and_letters_kept() -> None:
    page = np.full((60, 60), 190, dtype=np.uint8)
    page[20:40, 20:26] = 20

    # A speck of the kind that a scanner makes of grey.
    page[50, 50] = 40

    cleared = np.asarray(reader.without_shading(reader.Image.fromarray(page)))

    assert cleared[5, 5] == cleared[50, 50] == 255
    assert cleared[30, 23] == 0


def test_amounts_line_up_on_the_right() -> None:
    rows = reader.lay_out(
        [
            word('Police', 300, 400),
            word('1,000.00', 1900, 2080),
            word('Fire', 300, 360, 200),
            word('25.00', 1990, 2080, 200),
        ]
    ).split('\n')

    assert rows[0].startswith(' ' * 19 + 'Police')
    assert len(rows[0]) == len(rows[1]) == 130


@pytest.mark.parametrize(
    ('read', 'printed'),
    [
        ('1 728,653.00', '1,728,653.00'),
        ('2800.00', '2,800.00'),
        ('220,531 80', '220,531.80'),
        ('1,136,730,00', '1,136,730.00'),
        ('5,300.00.', '5,300.00'),
        ('“759,074.32', '759,074.32'),
        ('12, 345.67', '12,345.67'),
        ('20-1 30', '20-130'),
        ('1,234,567.89', '1,234,567.89'),
        ('(P.L. 1997, Chapters 162 & 167)', '(P.L. 1997, Chapters 162 & 167)'),
    ],
)
def test_broken_amounts_are_repaired(read: str, printed: str) -> None:
    assert reader.lay_out([word(read, 1600, 2080)]).strip() == printed


def test_a_correction_keeps_the_right_edge() -> None:
    line = 'Fire   25-265      42,891,220.50   12,031,173.98'
    corrected = reader.correct(line, [{'line': '25-265', 'read': '42,891,220.50', 'printed': '891,220.50'}])

    assert corrected == 'Fire   25-265         891,220.50   12,031,173.98'


@pytest.mark.parametrize('text', ['nothing here', '25-265 9.00\n25-265 9.00'])
def test_a_correction_must_match_one_line(text: str) -> None:
    with pytest.raises(ValueError, match='lines match'):
        reader.correct(text, [{'line': '25-265', 'read': '9.00', 'printed': '5.00'}])


def test_every_correction_changes_something() -> None:
    for corrections in json.loads(reader.CORRECTIONS.read_text())['scans'].values():
        for correction in corrections:
            assert set(correction) == {'page', 'line', 'read', 'printed'}
            assert correction['read'] != correction['printed']
