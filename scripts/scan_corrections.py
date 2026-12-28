"""Corrections to scanned budgets: text that Tesseract misread, each corrected by looking at the scan, with its place.

A scan's corrections are an extraction (extractions.py): data/extractions/<town>_<year>_corrections.json, which is stored
in R2 (`ScanCorrections` describes it).

  python3 -I scripts/scan_corrections.py place <town>_<year> [--raw <folder>]    find where each one is printed

To correct a scan, write a file with `kind`, `document` and `corrections`, and check that the budget then adds up
(75_read_town_documents.py). `place` fills in the document's hash and the places. It reads the pages with corrections
again, so it takes a few seconds for each, and fails if the text differs from the stored one's. Then run
`extractions.py publish`.
"""

import argparse
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from typing import NamedTuple

sys.path.insert(0, str(Path(__file__).resolve().parent))
import r2
from covered_towns import read_covered_towns
from scan_reader import PageText, read_page
from town_documents import TOWN_DOCUMENTS, Introduced, Scan, document_name

from extractions import (
    FOLDER,
    ROOT,
    Correction,
    Covers,
    FoundBy,
    Kind,
    Place,
    make_box,
    read_corrections,
    write,
)


class Span(NamedTuple):
    """Some characters of a page's text. Lines count from 0."""

    line_number: int
    start: int
    end: int


def correct(text: str, corrections: list[Correction]) -> tuple[str, list[Span]]:
    """One page's text with its misread text corrected, and where each correction is in it.

    Raises ValueError if a correction does not match exactly one line.
    """
    lines = text.split('\n')
    spans = []
    for correction in corrections:
        read, printed = correction.read, correction.printed
        matches = [index for index, line in enumerate(lines) if correction.line in line and read in line]
        if len(matches) != 1:
            raise ValueError(f'{len(matches)} lines match the correction {correction}')

        # Keep the right edge where it was, because the budget's columns are told apart by it.
        before, after = lines[matches[0]].split(read, 1)
        start = len(before) + len(read) - len(printed)
        kept = before.rstrip().ljust(start)
        lines[matches[0]] = kept + printed + after

        # A correction that only removes text is where that text was.
        shown, offset = (printed, len(kept)) if printed.strip() else (read, len(before))
        blank = len(shown) - len(shown.lstrip())
        spans.append(Span(matches[0], offset + blank, offset + max(len(shown.rstrip()), blank + 1)))

    return '\n'.join(lines), spans


def find_scan(name: str) -> Scan:
    """The scanned budget with this name, e.g. "fredon_2025". Raises KeyError if there is none."""
    towns = read_covered_towns(ROOT)
    for code, documents in TOWN_DOCUMENTS.items():
        for year, budget in documents.budgets.items():
            document = budget.document if isinstance(budget, Introduced) else budget
            if isinstance(document, Scan) and document_name(towns[code].place, year) == name:
                return document

    raise KeyError(f'no scanned budget is named {name}')


def place_on_page(page: PageText, span: Span, number: int, is_upside_down: bool) -> Place:
    """The place of some of a page's text, on the page as the document shows it."""
    width, height = page.drawn_size
    left, top, right, bottom = page.box_of(*span)

    # The page was turned round before it was read.
    if is_upside_down:
        left, top, right, bottom = width - right, height - bottom, width - left, height - top

    return Place(
        page=number, box=make_box(left, top, right, bottom, width, height), covers=Covers.FIGURE, found_by=FoundBy.OCR
    )


def place(path: Path, scan: Scan, raw: Path, stored_text: Path) -> None:
    """Fill in the document's hash, and the places of a scan's corrections.

    Raises ValueError if the document is another version, or if a page is not read as it was before.
    """
    contents = read_corrections(path)
    sha256 = r2.sha256_of(raw / scan.path)
    if contents.document != scan.path or contents.document_sha256 not in (None, sha256):
        raise ValueError(f'{path} is not about {scan.path} as it is now')

    contents.document_sha256 = sha256
    numbers = sorted({correction.page for correction in contents.corrections if correction.place is None})
    corrected = stored_text.read_text().split('\f')

    # A scan with pages turned round is read from its copy (upright_scan.py).
    readable = stored_text.parent / 'upright' / scan.path if scan.upside_down_pages else raw / scan.path
    settings = (scan.turn, scan.is_shaded, scan.is_reduced)
    with ProcessPoolExecutor() as pool:
        reading = [pool.submit(read_page, str(readable), number, *settings) for number in numbers]
        pages = {number: page.result() for number, page in zip(numbers, reading, strict=True)}

    for number, page in pages.items():
        on_page = [correction for correction in contents.corrections if correction.page == number]
        text, spans = correct(page.text, on_page)
        if text != corrected[number - 1]:
            raise ValueError(f'page {number} of {scan.path} is not read as it was before')

        for correction, span in zip(on_page, spans, strict=True):
            correction.place = place_on_page(page, span, number, number in scan.upside_down_pages)

    write(path, contents)
    print(f'{path.name}: {len(contents.corrections)} corrections, {len(numbers)} pages read')


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('command', choices=['place'])
    parser.add_argument('names', nargs='+')
    parser.add_argument('--raw', type=Path, default=ROOT / 'data/raw', help='the folder of the documents')
    options = parser.parse_args()

    for name in options.names:
        # The corrected text, which 75_read_town_documents.py leaves in the working folder.
        stored_text = options.raw.parent / 'interim' / 'scans' / f'{name}.txt'
        place(ROOT / FOLDER / f'{name}_{Kind.CORRECTIONS}.json', find_scan(name), options.raw, stored_text)


if __name__ == '__main__':
    main()
