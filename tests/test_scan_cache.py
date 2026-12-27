"""Tests of scan_cache.py: when a scan's stored text is used, and when the scan is read again."""

import sys
from dataclasses import replace
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / 'scripts'))
from scan_cache import REREAD_VARIABLE, ScanInputs, text_of

INPUTS = ScanInputs(
    scan_sha256='aa', turn=0, is_shaded=False, is_reduced=False, reader_sha256='bb', versions={'tesseract': '5.3.4'}
)


@pytest.fixture(autouse=True)
def folder(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """An empty working folder, with no R2."""
    monkeypatch.chdir(tmp_path)
    monkeypatch.delenv('R2_GATEWAY_URL', raising=False)
    monkeypatch.delenv(REREAD_VARIABLE, raising=False)


def fail() -> str:
    raise AssertionError('the scan was read again')


def test_a_scan_is_read_once() -> None:
    assert text_of(INPUTS, lambda: 'page 1\fpage 2') == ('page 1\fpage 2', True)
    assert text_of(INPUTS, fail) == ('page 1\fpage 2', False)


@pytest.mark.parametrize(
    'change',
    [
        {'scan_sha256': 'cc'},
        {'turn': 90},
        {'is_shaded': True},
        {'is_reduced': True},
        {'reader_sha256': 'cc'},
        {'versions': {'tesseract': '5.4.0'}},
    ],
)
def test_a_change_to_anything_that_decides_the_text_reads_it_again(change: dict) -> None:
    text_of(INPUTS, lambda: 'old')
    assert text_of(replace(INPUTS, **change), lambda: 'new') == ('new', True)


def test_reading_again_on_request_checks_the_stored_text(monkeypatch: pytest.MonkeyPatch) -> None:
    text_of(INPUTS, lambda: 'old')
    monkeypatch.setenv(REREAD_VARIABLE, '1')

    assert text_of(INPUTS, lambda: 'old') == ('old', True)
    with pytest.raises(ValueError, match='differs'):
        text_of(INPUTS, lambda: 'new')
