"""Tests of upright_scan.py: turning round the pages of a scan that are upside down."""

import sys
from pathlib import Path

import pytest
from pypdf import PdfReader, PdfWriter

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / 'scripts'))
from upright_scan import write_upright_copy


def write_blank_scan(path: Path, page_count: int) -> None:
    writer = PdfWriter()
    for _ in range(page_count):
        writer.add_blank_page(width=100, height=200)

    writer.write(path)


def test_turns_only_the_pages_named(tmp_path: Path) -> None:
    scan, copy = tmp_path / 'scan.pdf', tmp_path / 'upright' / 'scan.pdf'
    write_blank_scan(scan, 3)

    write_upright_copy(scan, copy, (2,))

    assert [page.rotation for page in PdfReader(copy).pages] == [0, 180, 0]


def test_the_same_scan_gives_the_same_copy(tmp_path: Path) -> None:
    """The text read from a scan is stored under its hash, so the copy must not change from one run to the next."""
    scan, first, second = tmp_path / 'scan.pdf', tmp_path / 'first.pdf', tmp_path / 'second.pdf'
    write_blank_scan(scan, 2)

    write_upright_copy(scan, first, (1,))
    write_upright_copy(scan, second, (1,))

    assert first.read_bytes() == second.read_bytes()


def test_a_page_that_does_not_exist_fails(tmp_path: Path) -> None:
    scan = tmp_path / 'scan.pdf'
    write_blank_scan(scan, 2)

    with pytest.raises(ValueError, match='no page 3'):
        write_upright_copy(scan, tmp_path / 'copy.pdf', (3,))
