"""Tests of scan_corrections.py: correcting a page's text, and where each correction is."""

import sys
from pathlib import Path

import pytest
from pydantic import ValidationError

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'scripts'))
from scan_corrections import correct, find_scan

from extractions import FOLDER, Correction, read_corrections


def correction(line: str, read: str, printed: str) -> Correction:
    return Correction(page=1, line=line, read=read, printed=printed)


def test_a_correction_keeps_the_right_edge() -> None:
    line = 'Fire   25-265      42,891,220.50   12,031,173.98'
    corrected, spans = correct(line, [correction('25-265', '42,891,220.50', '891,220.50')])

    assert corrected == 'Fire   25-265         891,220.50   12,031,173.98'
    assert corrected[spans[0].start : spans[0].end] == '891,220.50'


def test_removed_text_is_placed_where_it_was() -> None:
    text = 'Police\nFire   25-265   9.00'
    corrected, spans = correct(text, [correction('25-265', '9.00', '')])

    assert corrected == 'Police\nFire   25-265       '
    assert spans == [(1, 16, 20)]


@pytest.mark.parametrize('text', ['nothing here', '25-265 9.00\n25-265 9.00'])
def test_a_correction_must_match_one_line(text: str) -> None:
    with pytest.raises(ValueError, match='lines match'):
        correct(text, [correction('25-265', '9.00', '5.00')])


def test_a_correction_must_change_something() -> None:
    with pytest.raises(ValidationError, match='nothing is corrected'):
        correction('25-265', '9.00', '9.00')


def test_every_file_is_about_the_scan_it_is_named_for() -> None:
    paths = list((ROOT / FOLDER).glob('*_corrections.json'))

    assert paths
    for path in paths:
        assert read_corrections(path).document == find_scan(path.stem.removesuffix('_corrections')).path
