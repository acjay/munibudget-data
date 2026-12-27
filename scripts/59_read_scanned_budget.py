"""A reader for scanned budgets: turns each page's image into text laid out as `pdftotext -layout` lays it out, so that
60_munibudget_lines.py can read a scan as it reads other budgets.

  python3 -I scripts/59_read_scanned_budget.py <scan.pdf> <out.txt> [--turn 90] [--shaded] [--reduced]

--turn gives the degrees to turn each page counterclockwise, for a document scanned sideways. --shaded clears the grey
behind a table's cells, which a scanner turns into specks that hide the text. --reduced is for a budget scanned from
letter-size pages, on which the form, made for legal-size pages, is printed smaller.

Each page is turned, straightened and cleared of the table's grid lines, then read with Tesseract, which misreads
amounts that touch a line. A misread digit is still possible, so a budget read this way is used only if its lines add up
to the totals that it prints (61_munibudget_build.py runs those checks). Misread figures that were corrected by looking
at the scan are listed in data/manual/scan_corrections.json.

The text as read, before its corrections, is stored (scan_cache.py), so a scan is not read again when only its corrections
change. Set REREAD_SCANS=1 to read it again all the same, and check that the text is the one stored.
"""

import argparse
import concurrent.futures
import csv
import io
import json
import os
import re
import subprocess
import sys
import tempfile
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import PIL
from PIL import Image, ImageFilter

sys.path.insert(0, str(Path(__file__).resolve().parent))
import r2
from scan_cache import ScanInputs, text_of

CORRECTIONS = Path(__file__).resolve().parent.parent / 'data' / 'manual' / 'scan_corrections.json'

DOTS_PER_INCH = 300

# The same for letter-size pages, 11 inches wide rather than 14, so that the form has as many pixels as on the others.
REDUCED_DOTS_PER_INCH = round(DOTS_PER_INCH * 14 / 11)

# What `pdftotext` puts between pages.
PAGE_BREAK = '\f'

# Darkness, of 255, above which a pixel counts as ink.
INK = 110

# On a shaded page, the darkness of 255 (white is 0) up to which a pixel is background, and from which it is full ink.
SHADE = 105
FULL_INK = 185

# The shortest run of ink that is a grid line rather than part of a letter, in pixels at 300 dots an inch.
LINE_LENGTH = 130

# The steepest slant to look for, and the steps to try, in degrees.
STEEPEST_SLANT = 2.0
SLANT_STEP = 0.1

# The width of one character of the laid-out text, in pixels. Budgets are 4,200 pixels wide, so about 260 characters.
CHARACTER_WIDTH = 16

# The widest gap between two words of the same phrase, in pixels, and the furthest apart that two words of one row can be.
PHRASE_GAP = 45
ROW_DEPTH = 18

# The widest gap inside one word, which Tesseract sometimes reads as two.
LETTER_GAP = 7

# Specks and leftovers of grid lines that Tesseract reads as characters.
SPECKS = '_|—~‘[]{}'

# An amount's comma or point, with a space beside it, and a comma misread for the point before the cents.
AMOUNT_BREAK = re.compile(r'(?<=\d) ?(?P<mark>[,.]) ?(?=\d{2,3}(?!\d))')
COMMA_CENTS = re.compile(r'(?<=,\d{3}),(?=\d\d(?!\d))')

# An amount whose comma was not read at all: "1 728,653.00" or "2800.00".
COMMA_LOST = re.compile(r'(?<![\d.,])(?P<thousands>\d{1,3}) ?(?P<rest>\d{3}(?:,\d{3})*\.\d\d)(?!\d)')

# A budget line's code with a space in it: "20-1 30".
CODE_BREAK = re.compile(r'(?<!\d)(?P<first>\d) ?(?P<second>\d)-(?P<third>\d) ?(?P<last>\d\d)(?!\d)')

# Marks beside an amount that are not part of it: a quotation mark or dash before it, or a second point after the cents.
AMOUNT_MARKS = re.compile(r'^[“”‘"(-]*(?P<amount>\d{1,3}(?:,\d{3})*\.\d\d)[.”"-]*$')

# An amount whose point was not read: "220,531 80".
POINT_LOST = re.compile(r'(?<=\d,\d{3}) (?=\d\d$)')

# A leftover of a grid line, read as a dash between a code and its amount: "07-190 -41,124,051.63".
DASH_AFTER_CODE = re.compile(r'(?<=\d\d-\d{3}) -(?=\d)')


@dataclass(frozen=True)
class Word:
    """A word that Tesseract read, with its place on the page in pixels."""

    text: str
    left: int
    right: int
    middle: float
    height: int


def slant(page: Image.Image) -> float:
    """The angle, in degrees, that makes the page's rows of ink sharpest."""
    small = page.reduce(4)

    def sharpness(angle: float) -> float:
        rows = (255.0 - np.asarray(small.rotate(angle, fillcolor=255))).sum(axis=1)
        return float((np.diff(rows) ** 2).sum())

    angles = np.arange(-STEEPEST_SLANT, STEEPEST_SLANT + SLANT_STEP, SLANT_STEP)
    return float(max(angles, key=sharpness))


def without_shading(page: Image.Image) -> Image.Image:
    """The page with its grey background painted white, and the specks in it smoothed away."""
    darkness = 255 - np.asarray(page.filter(ImageFilter.MedianFilter(3))).astype(int)
    ink = np.clip((darkness - SHADE) / (FULL_INK - SHADE), 0, 1)

    return Image.fromarray((255 - ink * 255).astype(np.uint8))


def long_runs(ink: np.ndarray) -> np.ndarray:
    """The pixels that are in a horizontal run of ink at least LINE_LENGTH long."""
    padded = np.pad(ink, ((0, 0), (1, LINE_LENGTH))).astype(np.int32)
    running = padded.cumsum(axis=1)
    starts = running[:, LINE_LENGTH:-1] - running[:, : -LINE_LENGTH - 1] == LINE_LENGTH

    # A pixel is in a long run if one starts at it, or fewer than LINE_LENGTH pixels before it.
    started = np.pad(starts, ((0, 0), (LINE_LENGTH, 0))).astype(np.int32).cumsum(axis=1)
    return (started[:, LINE_LENGTH:] - started[:, :-LINE_LENGTH] > 0)[:, : ink.shape[1]]


def without_grid_lines(gray: np.ndarray) -> np.ndarray:
    """The page with its long horizontal and vertical lines painted white, with a pixel's margin on each side."""
    ink = gray < 255 - INK
    across = long_runs(ink)
    down = long_runs(ink.T).T
    lines = across | down
    lines[1:] |= across[:-1]
    lines[:-1] |= across[1:]
    lines[:, 1:] |= down[:, :-1]
    lines[:, :-1] |= down[:, 1:]

    return np.where(lines, 255, gray).astype(np.uint8)


def read_words(image: Image.Image) -> list[Word]:
    """The words on a page, read with Tesseract (https://tesseract-ocr.github.io/tessdoc/Command-Line-Usage.html).

    Page segmentation mode 11 finds text anywhere, which suits a table with wide gaps.
    """
    with tempfile.TemporaryDirectory() as folder:
        path = os.path.join(folder, 'page.png')
        image.save(path, dpi=(DOTS_PER_INCH, DOTS_PER_INCH))
        table = subprocess.run(
            ['tesseract', path, '-', '--psm', '11', 'tsv'],
            capture_output=True,
            text=True,
            check=True,
            env={**os.environ, 'OMP_THREAD_LIMIT': '1'},
        ).stdout

    words = []
    for row in csv.DictReader(io.StringIO(table), delimiter='\t', quoting=csv.QUOTE_NONE):
        text = (row['text'] or '').strip().strip(SPECKS)
        if not text or text in '=.,':
            continue

        left, top, width, height = (int(row[key]) for key in ('left', 'top', 'width', 'height'))
        words.append(Word(text, left, left + width, top + height / 2, height))

    return words


def lay_out(words: list[Word]) -> str:
    """The words as lines of text, with each phrase or amount at the character that matches its place on the page."""
    rows: list[list[Word]] = []
    for word in sorted(words, key=lambda word: word.middle):
        # A title's words are taller than the table's, so their middles can be further apart.
        depth = max(ROW_DEPTH, min(word.height, 60) * 0.6)
        if rows and word.middle - np.mean([other.middle for other in rows[-1]]) < depth:
            rows[-1].append(word)
        else:
            rows.append([word])

    lines = []
    for row in rows:
        phrases: list[Word] = []
        for word in sorted(row, key=lambda word: word.left):
            if phrases and word.left - phrases[-1].right < PHRASE_GAP:
                last = phrases[-1]
                space = '' if word.left - last.right < LETTER_GAP else ' '
                phrases[-1] = Word(last.text + space + word.text, last.left, word.right, last.middle, last.height)
            else:
                phrases.append(word)

        line = ''
        for phrase in phrases:
            text = COMMA_CENTS.sub('.', AMOUNT_BREAK.sub(r'\g<mark>', phrase.text))
            text = COMMA_LOST.sub(r'\g<thousands>,\g<rest>', text)
            text = CODE_BREAK.sub(r'\g<first>\g<second>-\g<third>\g<last>', text)

            text = DASH_AFTER_CODE.sub('  ', text)
            text = AMOUNT_MARKS.sub(r'\g<amount>', POINT_LOST.sub('.', text))

            # Amounts line up on the right, and everything else on the left.
            is_amount = text[-1].isdigit()
            start = (
                round(phrase.right / CHARACTER_WIDTH) - len(text) if is_amount else round(phrase.left / CHARACTER_WIDTH)
            )
            line = line.ljust(max(start, len(line) + 2 if line else 0)) + text
        lines.append(line)

    return '\n'.join(lines)


def correct(text: str, corrections: list[dict]) -> str:
    """One page's text with its misread figures corrected. Fails if a correction does not match exactly one line."""
    lines = text.split('\n')
    for correction in corrections:
        read, printed = correction['read'], correction['printed']
        matches = [index for index, line in enumerate(lines) if correction['line'] in line and read in line]
        if len(matches) != 1:
            raise ValueError(f'{len(matches)} lines match the correction {correction}')

        # Keep the right edge where it was, because the budget's columns are told apart by it.
        before, after = lines[matches[0]].split(read, 1)
        start = len(before) + len(read) - len(printed)
        lines[matches[0]] = before.rstrip().ljust(start) + printed + after

    return '\n'.join(lines)


def corrections_for(scan: str) -> dict[int, list[dict]]:
    """The corrections to one scan, by page. A scan is known by its path under data/raw/."""
    by_page: dict[int, list[dict]] = {}
    for path, corrections in json.loads(CORRECTIONS.read_text())['scans'].items():
        if Path(scan).as_posix().endswith(path):
            for correction in corrections:
                by_page.setdefault(correction['page'], []).append(correction)

    return by_page


def read_page(pdf: str, number: int, turn: int, is_shaded: bool, is_reduced: bool) -> str:
    """One page of the scan, as laid-out text."""
    dots_per_inch = REDUCED_DOTS_PER_INCH if is_reduced else DOTS_PER_INCH

    # pdftoppm draws a page as an image (https://poppler.freedesktop.org/).
    drawn = subprocess.run(
        ['pdftoppm', '-r', str(dots_per_inch), '-gray', '-f', str(number), '-l', str(number), pdf],
        capture_output=True,
        check=True,
    ).stdout
    page = Image.open(io.BytesIO(drawn)).rotate(turn, expand=True, fillcolor=255)
    if is_shaded:
        page = without_shading(page)

    page = page.rotate(slant(page), fillcolor=255, resample=Image.Resampling.BICUBIC)

    return lay_out(read_words(Image.fromarray(without_grid_lines(np.asarray(page)))))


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
        reader_sha256=r2.sha256_of(__file__),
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
            read_page,
            [scan] * page_count,
            range(1, page_count + 1),
            [turn] * page_count,
            [is_shaded] * page_count,
            [is_reduced] * page_count,
        )
        return PAGE_BREAK.join(pages)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('scan')
    parser.add_argument('out')
    parser.add_argument('--turn', type=int, default=0)
    parser.add_argument('--shaded', action='store_true')
    parser.add_argument('--reduced', action='store_true')
    arguments = parser.parse_args()

    settings = (arguments.scan, arguments.turn, arguments.shaded, arguments.reduced)
    text, was_read = text_of(describe_inputs(*settings), lambda: read_scan(*settings))

    pages = text.split(PAGE_BREAK)
    corrections = corrections_for(arguments.scan)
    corrected = [correct(page, corrections.get(number, [])) for number, page in enumerate(pages, 1)]
    Path(arguments.out).write_text(PAGE_BREAK.join(corrected))

    print(f'{arguments.scan}: {len(pages)} pages {"read" if was_read else "found, read before"}')


if __name__ == '__main__':
    main()
