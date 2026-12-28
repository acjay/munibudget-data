"""Reads the pages of a scan: turns each page's image into words with their places, and those into lines of text laid out
as `pdftotext -layout` lays them out.

`read_page` is the entry point. It returns a `PageText`: the lines, and where each phrase of them is on the page, so that
a place in the text can be shown on the scan (`PageText.box_of`).

A scan's text is stored under a key that has this file's hash (scan_cache.py), so any change to it makes every scan be
read again. Whatever does not decide the text belongs in another file: 59_read_scanned_budget.py, which stores the text,
or scan_corrections.py, which corrects it.
"""

import csv
import io
import math
import os
import re
import subprocess
import tempfile
from dataclasses import dataclass
from typing import NamedTuple

import numpy as np
from PIL import Image, ImageFilter

DOTS_PER_INCH = 300

# The same for letter-size pages, 11 inches wide rather than 14, so that the form has as many pixels as on the others.
REDUCED_DOTS_PER_INCH = round(DOTS_PER_INCH * 14 / 11)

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


class Phrase(NamedTuple):
    """A phrase or amount of one line, with its characters in the line and its place on the straightened page in pixels."""

    start: int
    end: int
    left: float
    top: float
    right: float
    bottom: float


class Line(NamedTuple):
    text: str
    phrases: list[Phrase]


class Pixels(NamedTuple):
    """A rectangle in pixels."""

    left: float
    top: float
    right: float
    bottom: float


@dataclass(frozen=True)
class PageText:
    """The text of one page, and what is needed to find it on the page."""

    lines: list[Line]

    # The size in pixels of the page as drawn, and of its image after it was turned and straightened.
    drawn_size: tuple[int, int]
    straight_size: tuple[int, int]

    # The degrees counterclockwise from the one to the other.
    angle: float

    @property
    def text(self) -> str:
        return '\n'.join(line.text for line in self.lines)

    def box_of(self, line_number: int, start: int, end: int) -> Pixels:
        """The rectangle of the page as drawn that some characters of a line take up. Lines count from 0."""
        phrases = self.lines[line_number].phrases
        inside = [phrase for phrase in phrases if phrase.start < end and start < phrase.end]

        # Characters that were not read have no phrase, so the nearest one gives their height.
        level = inside or [min(phrases, key=lambda phrase: max(phrase.start - end, start - phrase.end))]
        corners = [
            self._on_drawn_page(x, y)
            for x in (self._across(phrases, start), self._across(phrases, end))
            for y in (min(phrase.top for phrase in level), max(phrase.bottom for phrase in level))
        ]

        return Pixels(
            min(x for x, _ in corners),
            min(y for _, y in corners),
            max(x for x, _ in corners),
            max(y for _, y in corners),
        )

    @staticmethod
    def _across(phrases: list[Phrase], character: int) -> float:
        """How far across the straightened page the left edge of a character is, in pixels."""
        for phrase in phrases:
            if phrase.start <= character <= phrase.end:
                part = (character - phrase.start) / (phrase.end - phrase.start)
                return phrase.left + part * (phrase.right - phrase.left)

        return character * CHARACTER_WIDTH

    def _on_drawn_page(self, x: float, y: float) -> tuple[float, float]:
        """A point of the straightened page, on the page as drawn. Both images have the same middle."""
        across = x - self.straight_size[0] / 2
        down = y - self.straight_size[1] / 2
        cosine, sine = math.cos(math.radians(self.angle)), math.sin(math.radians(self.angle))

        return (
            cosine * across - sine * down + self.drawn_size[0] / 2,
            sine * across + cosine * down + self.drawn_size[1] / 2,
        )


def lay_out(words: list[Word]) -> list[Line]:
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
        members: list[list[Word]] = []
        for word in sorted(row, key=lambda word: word.left):
            if phrases and word.left - phrases[-1].right < PHRASE_GAP:
                last = phrases[-1]
                space = '' if word.left - last.right < LETTER_GAP else ' '
                phrases[-1] = Word(last.text + space + word.text, last.left, word.right, last.middle, last.height)
                members[-1].append(word)
            else:
                phrases.append(word)
                members.append([word])

        line = ''
        placed = []
        for phrase, words_of_phrase in zip(phrases, members, strict=True):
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

            top = min(word.middle - word.height / 2 for word in words_of_phrase)
            bottom = max(word.middle + word.height / 2 for word in words_of_phrase)
            placed.append(Phrase(len(line) - len(text), len(line), phrase.left, top, phrase.right, bottom))

        lines.append(Line(line, placed))

    return lines


def read_page(pdf: str, number: int, turn: int, is_shaded: bool, is_reduced: bool) -> PageText:
    """One page of a scan, counting from 1, with the settings of `Scan` in town_documents.py."""
    dots_per_inch = REDUCED_DOTS_PER_INCH if is_reduced else DOTS_PER_INCH

    # pdftoppm draws a page as an image (https://poppler.freedesktop.org/).
    drawn = subprocess.run(
        ['pdftoppm', '-r', str(dots_per_inch), '-gray', '-f', str(number), '-l', str(number), pdf],
        capture_output=True,
        check=True,
    ).stdout
    drawn_page = Image.open(io.BytesIO(drawn))
    page = drawn_page.rotate(turn, expand=True, fillcolor=255)
    if is_shaded:
        page = without_shading(page)

    slant_angle = slant(page)
    page = page.rotate(slant_angle, fillcolor=255, resample=Image.Resampling.BICUBIC)
    lines = lay_out(read_words(Image.fromarray(without_grid_lines(np.asarray(page)))))

    return PageText(lines, drawn_page.size, page.size, turn + slant_angle)
