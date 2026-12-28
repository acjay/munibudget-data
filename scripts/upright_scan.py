"""Copies of scans whose pages are not all the same way up, with the odd pages turned round.

59_read_scanned_budget.py turns every page of a scan by the same angle. A few budgets were scanned with some sheets upside
down, so they are copied first, and the copy is what gets read. This is apart from the reader because any change to the
reader makes every scan be read again (scan_cache.py).
"""

from pathlib import Path

from pypdf import PdfReader, PdfWriter


def write_upright_copy(scan: Path, copy: Path, upside_down_pages: tuple[int, ...]) -> None:
    """Copy a PDF, turning some of its pages, counted from 1, by half a turn. Raises ValueError if it lacks one."""
    writer = PdfWriter(clone_from=PdfReader(scan))
    missing = [page for page in upside_down_pages if not 1 <= page <= len(writer.pages)]
    if missing:
        raise ValueError(f'{scan} has {len(writer.pages)} pages, so no page {missing[0]}')

    for page in upside_down_pages:
        writer.pages[page - 1].rotate(180)

    copy.parent.mkdir(parents=True, exist_ok=True)
    writer.write(copy)
