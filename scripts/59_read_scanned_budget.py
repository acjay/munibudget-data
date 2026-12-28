"""Reads a scanned budget: turns each page's image into text laid out as `pdftotext -layout` lays it out, so that
60_munibudget_lines.py can read a scan as it reads other budgets.

  python3 -I scripts/59_read_scanned_budget.py <scan.pdf> <out.txt> [--turn 90] [--shaded] [--reduced]
      [--corrections <file>]

--turn gives the degrees to turn each page counterclockwise, for a document scanned sideways. --shaded clears the grey
behind a table's cells, which a scanner turns into specks that hide the text. --reduced is for a budget scanned from
letter-size pages, on which the form, made for legal-size pages, is printed smaller.

--corrections is a file of misread text that was corrected by looking at the scan (scan_corrections.py).

Each page is turned, straightened and cleared of the table's grid lines, then read with Tesseract, which misreads
amounts that touch a line (scan_reader.py). A misread digit is still possible, so a budget read this way is used only if
its lines add up to the totals that it prints (61_munibudget_build.py runs those checks).

The text as read, before its corrections, is stored (scan_cache.py), so a scan is not read again when only its corrections
change. Set REREAD_SCANS=1 to read it again all the same, and check that the text is the one stored.
"""

import argparse
import concurrent.futures
import subprocess
import sys
from pathlib import Path

import numpy as np
import PIL

sys.path.insert(0, str(Path(__file__).resolve().parent))
import r2
import scan_reader
from scan_cache import ScanInputs, text_of
from scan_corrections import correct

from extractions import read_corrections

# What `pdftotext` puts between pages.
PAGE_BREAK = '\f'


def first_line(command: list[str]) -> str:
    """The first line that a program prints, on either output: its name and version."""
    result = subprocess.run(command, capture_output=True, text=True, check=True)
    return (result.stdout or result.stderr).splitlines()[0]


def describe_inputs(scan: str, turn: int, is_shaded: bool, is_reduced: bool) -> ScanInputs:
    """Everything that decides the scan's text, which is what its text is stored under."""
    return ScanInputs(
        scan_sha256=r2.sha256_of(scan),
        turn=turn,
        is_shaded=is_shaded,
        is_reduced=is_reduced,
        reader_sha256=r2.sha256_of(scan_reader.__file__),
        versions={
            'tesseract': first_line(['tesseract', '--version']),
            'pdftoppm': first_line(['pdftoppm', '-v']),
            'numpy': np.__version__,
            'pillow': PIL.__version__,
        },
    )


def read_scan(scan: str, turn: int, is_shaded: bool, is_reduced: bool) -> str:
    """The whole scan as laid-out text, with a form feed between pages, as `pdftotext` puts it."""
    information = subprocess.run(['pdfinfo', scan], capture_output=True, check=True).stdout
    page_count = next(int(line.split()[1]) for line in information.splitlines() if line.startswith(b'Pages:'))

    with concurrent.futures.ProcessPoolExecutor() as pool:
        pages = pool.map(
            scan_reader.read_page,
            [scan] * page_count,
            range(1, page_count + 1),
            [turn] * page_count,
            [is_shaded] * page_count,
            [is_reduced] * page_count,
        )
        return PAGE_BREAK.join(page.text for page in pages)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('scan')
    parser.add_argument('out')
    parser.add_argument('--turn', type=int, default=0)
    parser.add_argument('--shaded', action='store_true')
    parser.add_argument('--reduced', action='store_true')
    parser.add_argument('--corrections', type=Path)
    arguments = parser.parse_args()

    settings = (arguments.scan, arguments.turn, arguments.shaded, arguments.reduced)
    text, was_read = text_of(describe_inputs(*settings), lambda: read_scan(*settings))

    pages = text.split(PAGE_BREAK)
    corrections = read_corrections(arguments.corrections).corrections if arguments.corrections else []
    corrected = [
        correct(page, [correction for correction in corrections if correction.page == number])[0]
        for number, page in enumerate(pages, 1)
    ]
    Path(arguments.out).write_text(PAGE_BREAK.join(corrected))

    print(f'{arguments.scan}: {len(pages)} pages {"read" if was_read else "found, read before"}')


if __name__ == '__main__':
    main()
