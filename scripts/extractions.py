"""Figures copied by eye from documents, each with its place on the page, so that a person can check it at a glance.

An extraction is what was copied from one document: a JSON file in data/extractions/, named for the town, the year and
the kind (`Extraction` describes it). The files are stored in R2, and extractions/index.json in git says which version
of each is current. Older copies, without places, are still in data/manual/.

Corrections to misread scans are kept the same way (`ScanCorrections`). scan_corrections.py finds their places.

  python3 -I scripts/extractions.py place <file> [--raw <folder>]    find where each figure is printed
  python3 -I scripts/extractions.py set <file> <figure> <where>      say where one is, if `place` could not
  python3 -I scripts/extractions.py publish [--allow-removals]       store what changed, and update the index
  python3 -I scripts/extractions.py fetch                            download the current files
  python3 -I scripts/extractions.py diff <git ref>                   Markdown summary of what changed since a ref

To add one, write a file with `kind`, `document` and `values`, then run `place`. It fills in the document's hash and the
places that it is sure of, and lists the rest with the candidates it found. For each of those, `set` takes one of:

  --choose <number>        one of the candidates that `place` listed
  --box <l,t,r,b>          the figure's box, as parts of the page's width and height, from 0 to 1
  --row <t,b>              only the top and bottom of its row
  --whole-page             only the page
  --not-printed <reason>   the document does not print it, e.g. because it was calculated

Add `--page <number>` if the figure is on another page than the rest. `--choose` then counts the matches on that page.

`publish` refuses a file with a figure that has none of these.
"""

import argparse
import csv
import html
import json
import os
import re
import statistics
import subprocess
import sys
import tempfile
from collections import Counter, defaultdict
from collections.abc import Iterator
from concurrent.futures import ThreadPoolExecutor
from enum import StrEnum
from pathlib import Path
from typing import Annotated, Literal, NamedTuple, Self

from pydantic import BaseModel, ConfigDict, Field, StringConstraints, TypeAdapter, model_validator

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import r2
from stored_files import Sha256, StoredFile, describe, download_all, git, store_all

ROOT = Path(__file__).resolve().parent.parent
FOLDER = 'data/extractions'
INDEX_PATH = 'extractions/index.json'

# Numbers in `values` that say where to look, and are not figures.
NOT_FIGURES = {'page', 'source_page', 'year'}

# A page with fewer words than this in its text is taken to be a scan.
MIN_WORDS = 8
DOTS_PER_INCH = 300
PAGES_AT_ONCE = 4

# Amounts of one column end at the same place, give or take this part of the page's width. It is only looked for if this
# many amounts on the page are certain.
COLUMN_TOLERANCE = 0.015
MIN_COLUMN_FIGURES = 3

# Boxes are rounded to this many decimals, which is a hundredth of a line of text.
DECIMALS = 4


class Kind(StrEnum):
    BUDGET = 'budget'
    DEBT = 'debt'
    SURPLUS = 'surplus'

    # Text of a scanned budget that was misread (`ScanCorrections`). The others are an `Extraction`.
    CORRECTIONS = 'corrections'


class Covers(StrEnum):
    """How much of the page a box takes in."""

    FIGURE = 'figure'
    ROW = 'row'
    PAGE = 'page'


class FoundBy(StrEnum):
    """What found a figure's place."""

    # The words of the PDF file, or those that Tesseract read from a picture of the page.
    TEXT = 'text'
    OCR = 'ocr'

    # An agent, looking at the page.
    EYE = 'eye'


Part = Annotated[float, Field(ge=0, le=1)]


class Box(NamedTuple):
    """A rectangle on a page as it is shown, as parts of its width and height from the top left."""

    left: Part
    top: Part
    right: Part
    bottom: Part


WHOLE_PAGE = Box(0, 0, 1, 1)


class Place(BaseModel):
    """Where a figure is printed."""

    model_config = ConfigDict(extra='forbid')

    # Counting from 1, in the document.
    page: int = Field(ge=1)
    box: Box
    covers: Covers
    found_by: FoundBy


class Correction(BaseModel):
    """Text of a scan that was misread. The figures of a line that was not read at all are added in the same way."""

    model_config = ConfigDict(extra='forbid')

    # Counting from 1, in the document.
    page: int = Field(ge=1)

    # Text that picks out the line, as it was read or after the corrections before this one.
    line: str

    # What was read, and what the page shows.
    read: Annotated[str, StringConstraints(min_length=1)]
    printed: str

    # Where it is printed. None until scan_corrections.py has found it.
    place: Place | None = None

    @model_validator(mode='after')
    def _check_change(self) -> Self:
        if self.read == self.printed:
            raise ValueError(f'nothing is corrected: {self.read}')

        return self


class ScanCorrections(BaseModel):
    """The corrections to one scanned budget, in the order that they are made."""

    model_config = ConfigDict(extra='forbid')

    kind: Literal[Kind.CORRECTIONS]

    # As in `Extraction`. The hash is None until scan_corrections.py has found the places.
    document: str
    document_sha256: Sha256 | None = None

    corrections: list[Correction]

    def unplaced(self) -> list[Correction]:
        return [correction for correction in self.corrections if correction.place is None]


class Extraction(BaseModel):
    """What was copied by eye from one document."""

    model_config = ConfigDict(extra='forbid')

    kind: Literal[Kind.BUDGET, Kind.DEBT, Kind.SURPLUS]

    # The document's path under data/raw/, and its hash, so that the places cannot be taken for another version's.
    document: str
    document_sha256: Sha256

    # For debt and surplus, what the statements in data/manual/ hold, without `source_file`. For a budget, `lines`, each
    # with the fields of CopiedLine (copied_budget.py).
    values: dict

    # Where each figure is, by its path in `values`, e.g. "rows.total.net_debt" or "lines.12.amount".
    places: dict[str, Place] = {}

    # Why a figure is not in the document, by its path in `values`.
    not_printed: dict[str, Annotated[str, StringConstraints(min_length=1)]] = {}

    @model_validator(mode='after')
    def _check_places(self) -> Self:
        unknown = (self.places.keys() | self.not_printed.keys()) - {figure.path for figure in figures_of(self.values)}
        if unknown:
            raise ValueError(f'no such figures: {sorted(unknown)}')

        return self

    def unplaced(self) -> list['Figure']:
        """The figures that still need a place, or the reason that they have none."""
        known = self.places.keys() | self.not_printed.keys()

        return [figure for figure in figures_of(self.values) if figure.path not in known]


class ExtractionVersion(StoredFile):
    """The current version of one extraction."""

    path: Annotated[
        str, StringConstraints(pattern=r'^data/extractions/[\w-]+_(?:budget|debt|surplus|corrections)\.json$')
    ]


CONTENTS = TypeAdapter(Annotated[Extraction | ScanCorrections, Field(discriminator='kind')])


class Index(BaseModel):
    """extractions/index.json: the current version of every extraction."""

    model_config = ConfigDict(extra='forbid')

    files: list[ExtractionVersion]


# --- Figures and their places -------------------------------------------------


class Figure(NamedTuple):
    """One number that was copied."""

    # Where it is in `values`: the keys and list positions, joined by dots.
    path: str
    amount: float

    # The page it was copied from, and the account code printed beside it, if they are known.
    page: int | None
    code: str | None


class Word(NamedTuple):
    text: str
    box: Box


def figures_of(
    values: dict | list, path: str = '', page: int | None = None, code: str | None = None
) -> Iterator[Figure]:
    """Every figure in an extraction's values. Zeros are left out: documents mostly print them as a dash or nothing."""
    if isinstance(values, dict):
        page = values.get('page') or values.get('source_page') or page
        code = values.get('code') or code

    items = values.items() if isinstance(values, dict) else enumerate(values)
    for name, value in items:
        inner = f'{path}.{name}' if path else str(name)
        if isinstance(value, dict | list):
            yield from figures_of(value, inner, page, code)
        elif isinstance(value, int | float) and not isinstance(value, bool) and value and name not in NOT_FIGURES:
            yield Figure(inner, value, page, code)


def printed_forms(amount: float) -> set[str]:
    """The digits that an amount can be printed with: with cents or, if it has none, without."""
    if amount != round(amount, 2):
        return {
            re.sub(r'\D', '', f'{amount:.{decimals}f}') for decimals in range(3, 6) if round(amount, decimals) == amount
        }

    with_cents = re.sub(r'\D', '', f'{amount:.2f}')

    return {with_cents, with_cents[:-2]} if amount == int(amount) else {with_cents}


def digits_of(text: str) -> str:
    return re.sub(r'\D', '', text)


def is_same_row(one: Box, other: Box) -> bool:
    """Whether the middle of one box is level with the other."""
    return other.top <= (one.top + one.bottom) / 2 <= other.bottom


def row_text(word: Word, words: list[Word]) -> str:
    """The text of a word's row, from left to right."""
    row = [other for other in words if is_same_row(other.box, word.box)]

    return ' '.join(other.text for other in sorted(row, key=lambda other: other.box.left))


def find_candidates(figure: Figure, words: list[Word]) -> list[Word]:
    """The words that print a figure. If any of them is in the row of its account code, only those."""
    forms = printed_forms(figure.amount)
    matches = [word for word in words if digits_of(word.text) in forms]
    if figure.code is None:
        return matches

    codes = [word for word in words if digits_of(word.text) == digits_of(figure.code)]
    beside = [match for match in matches if any(is_same_row(match.box, code.box) for code in codes)]

    return beside or matches


def find_place(figure: Figure, words: list[Word], found_by: FoundBy) -> Place | None:
    """Where a figure is, or else the row of its account code. None unless there is exactly one such place."""
    if figure.page is None:
        return None

    candidates = find_candidates(figure, words)
    if len(candidates) == 1:
        return Place(page=figure.page, box=candidates[0].box, covers=Covers.FIGURE, found_by=found_by)

    if candidates or figure.code is None:
        return None

    codes = [word.box for word in words if digits_of(word.text) == digits_of(figure.code)]
    if len(codes) != 1:
        return None

    row = Box(0, codes[0].top, 1, codes[0].bottom)

    return Place(page=figure.page, box=row, covers=Covers.ROW, found_by=found_by)


def find_in_columns(
    figures: list[Figure], words: list[Word], certain: list[Box], found_by: FoundBy
) -> dict[str, Place]:
    """Places of a budget page's figures that are printed more than once, by path.

    The budget form has the same line's amounts for other years beside this year's. This year's are in one column, whose
    place the page's certain figures show.
    """
    if len(certain) < MIN_COLUMN_FIGURES:
        return {}

    edge = statistics.median(box.right for box in certain)
    places = {}
    for figure in figures:
        in_column = [word for word in find_candidates(figure, words) if abs(word.box.right - edge) <= COLUMN_TOLERANCE]
        if len(in_column) == 1:
            box = in_column[0].box
            places[figure.path] = Place(page=figure.page, box=box, covers=Covers.FIGURE, found_by=found_by)

    return places


# --- Reading a page -----------------------------------------------------------

BBOX_PAGE = re.compile(r'<page width="(?P<width>[\d.]+)" height="(?P<height>[\d.]+)">')
BBOX_WORD = re.compile(
    r'<word xMin="(?P<left>-?[\d.]+)" yMin="(?P<top>-?[\d.]+)" xMax="(?P<right>-?[\d.]+)" yMax="(?P<bottom>-?[\d.]+)">'
    r'(?P<text>[^<]*)</word>'
)


def make_box(left: float, top: float, right: float, bottom: float, width: float, height: float) -> Box:
    """A box as parts of the page, cut off at the page's edges."""
    parts = (left / width, top / height, right / width, bottom / height)

    return Box(*(round(min(max(part, 0), 1), DECIMALS) for part in parts))


def words_in_text(bbox: str) -> list[Word]:
    """The words of one page, from what `pdftotext -bbox` prints."""
    page = BBOX_PAGE.search(bbox)
    if page is None:
        return []

    size = float(page['width']), float(page['height'])
    sides = ('left', 'top', 'right', 'bottom')

    return [
        Word(html.unescape(match['text']), make_box(*(float(match[side]) for side in sides), *size))
        for match in BBOX_WORD.finditer(bbox)
    ]


def words_in_tsv(tsv: str) -> list[Word]:
    """The words of one page, from Tesseract's table. Its first row is the page itself."""
    rows = list(csv.DictReader(tsv.splitlines(), delimiter='\t', quoting=csv.QUOTE_NONE))
    if not rows:
        return []

    size = float(rows[0]['width']), float(rows[0]['height'])
    words = []
    for row in rows:
        if not (row['text'] or '').strip():
            continue

        left, top = float(row['left']), float(row['top'])
        words.append(
            Word(row['text'], make_box(left, top, left + float(row['width']), top + float(row['height']), *size))
        )

    return words


def read_words(document: Path, page: int) -> tuple[list[Word], FoundBy]:
    """A page's words with their boxes. Raises CalledProcessError if the page cannot be read."""
    only_page = ['-f', str(page), '-l', str(page)]
    words = words_in_text(
        subprocess.run(
            ['pdftotext', '-bbox', *only_page, document, '-'], capture_output=True, text=True, check=True
        ).stdout
    )
    if len(words) >= MIN_WORDS:
        return words, FoundBy.TEXT

    with tempfile.TemporaryDirectory() as folder:
        picture = Path(folder) / 'page'
        options = ['-r', str(DOTS_PER_INCH), '-gray', '-png', '-singlefile', *only_page]
        subprocess.run(['pdftoppm', *options, document, picture], capture_output=True, check=True)

        # Page segmentation mode 6 takes the page as one block, which keeps the rows of a table together
        # (https://tesseract-ocr.github.io/tessdoc/).
        command = ['tesseract', f'{picture}.png', '-', '--psm', '6', 'tsv']

        # Tesseract's own threads slow each other down when several pages are read at once.
        environment = {**os.environ, 'OMP_THREAD_LIMIT': '1'}
        tsv = subprocess.run(command, capture_output=True, text=True, check=True, env=environment).stdout

    return words_in_tsv(tsv), FoundBy.OCR


# --- The commands for one file ------------------------------------------------


def write(path: Path, extraction: Extraction | ScanCorrections) -> None:
    path.write_text(json.dumps(extraction.model_dump(mode='json'), ensure_ascii=False, indent=1) + '\n')


def place(path: Path, raw: Path) -> None:
    """Fill in the document's hash and the places that are certain, and list the figures that are left."""
    contents = json.loads(path.read_text())
    document = raw / contents['document']
    sha256 = r2.sha256_of(document)
    if contents.get('document_sha256', sha256) != sha256:
        raise ValueError(f'{document} is not the version that the figures were copied from')

    extraction = Extraction.model_validate({**contents, 'document_sha256': sha256})
    unplaced = extraction.unplaced()
    numbers = sorted({figure.page for figure in unplaced if figure.page})
    with ThreadPoolExecutor(PAGES_AT_ONCE) as pool:
        pages = dict(zip(numbers, pool.map(lambda number: read_words(document, number), numbers), strict=True))

    for figure in unplaced:
        found = find_place(figure, *pages[figure.page]) if figure.page else None
        if found:
            extraction.places[figure.path] = found

    if extraction.kind is Kind.BUDGET:
        by_page = defaultdict(list)
        for figure in extraction.unplaced():
            by_page[figure.page].append(figure)

        for page, figures in by_page.items():
            on_page = [found for found in extraction.places.values() if found.page == page]
            certain = [found.box for found in on_page if found.covers is Covers.FIGURE]
            if page in pages:
                extraction.places |= find_in_columns(figures, pages[page][0], certain, pages[page][1])

    write(path, extraction)
    print(summarize_places(extraction))
    for figure in extraction.unplaced():
        print(f'{figure.path} = {figure.amount:,} on page {figure.page}')
        words = pages[figure.page][0] if figure.page else []
        for number, word in enumerate(find_candidates(figure, words), start=1):
            print(f'  {number}. {",".join(map(str, word.box))}  {row_text(word, words)[:150]}')


def set_place(path: Path, raw: Path, options: argparse.Namespace) -> None:
    """Record where one figure is, as the agent says. Raises ValueError if there is no such figure or candidate."""
    extraction = Extraction.model_validate_json(path.read_text())
    figure = next((known for known in figures_of(extraction.values) if known.path == options.figure), None)
    if figure is None:
        raise ValueError(f'no figure {options.figure}')

    figure = figure._replace(page=options.page or figure.page)
    extraction.places.pop(figure.path, None)
    extraction.not_printed.pop(figure.path, None)
    if options.not_printed:
        extraction.not_printed[figure.path] = options.not_printed
    elif figure.page is None:
        raise ValueError(f'{figure.path} has no page in `values`')
    elif options.choose:
        words, found_by = read_words(raw / extraction.document, figure.page)
        box = find_candidates(figure, words)[options.choose - 1].box
        extraction.places[figure.path] = Place(page=figure.page, box=box, covers=Covers.FIGURE, found_by=found_by)
    else:
        if options.box:
            box, covers = Box(*options.box), Covers.FIGURE
        elif options.row:
            box, covers = Box(0, options.row[0], 1, options.row[1]), Covers.ROW
        else:
            box, covers = WHOLE_PAGE, Covers.PAGE

        extraction.places[figure.path] = Place(page=figure.page, box=box, covers=covers, found_by=FoundBy.EYE)

    # Check the new place before writing it.
    write(path, Extraction.model_validate(extraction.model_dump()))


def summarize_places(extraction: Extraction) -> str:
    """How exactly the figures are placed, e.g. "12 figures: 10 figure, 1 row, 1 not printed"."""
    counts = Counter(place.covers.value for place in extraction.places.values())
    counts['not printed'] = len(extraction.not_printed)
    counts['without a place'] = len(extraction.unplaced())
    parts = ', '.join(f'{count} {name}' for name, count in counts.items() if count)

    return f'{sum(counts.values())} figures: {parts}'


# --- What other scripts read --------------------------------------------------


def extraction_path(name: str, kind: Kind) -> Path | None:
    """The file with what was copied by eye from a document of this kind, or None if there is none.

    Raises FileNotFoundError if the index has it, but it was not fetched.
    """
    path = f'{FOLDER}/{name}_{kind}.json'
    if (ROOT / path).exists():
        return ROOT / path

    if any(version.path == path for version in read_index().files):
        raise FileNotFoundError(f'{path}: run python3 -I scripts/extractions.py fetch')

    return None


def read_corrections(path: Path) -> ScanCorrections:
    """The corrections to one scan, from its file."""
    return ScanCorrections.model_validate_json(path.read_text())


def read_statements(kind: Kind) -> dict[str, dict]:
    """The debt or surplus statements, in the form of those in data/manual/, by name.

    Raises FileNotFoundError if the files in the index were not fetched.
    """
    suffix = f'_{kind}'
    stems = {Path(version.path).stem for version in read_index().files}
    stems |= {path.stem for path in (ROOT / FOLDER).glob('*.json')}

    statements = {}
    for name in sorted(stem.removesuffix(suffix) for stem in stems if stem.endswith(suffix)):
        extraction = Extraction.model_validate_json(extraction_path(name, kind).read_text())
        statements[name] = {'source_file': extraction.document, **extraction.values}

    return statements


# --- Storing them -------------------------------------------------------------


def read_index() -> Index:
    """The index in the working folder. Empty if there is none."""
    path = ROOT / INDEX_PATH

    return Index.model_validate_json(path.read_text()) if path.exists() else Index(files=[])


def publish(may_remove: bool) -> None:
    """Store the files that differ from the index, then write the index. Raises ValueError if one is not complete."""
    contents = {path.relative_to(ROOT).as_posix(): path.read_bytes() for path in sorted((ROOT / FOLDER).glob('*.json'))}
    for path, content in contents.items():
        unplaced = CONTENTS.validate_json(content).unplaced()
        if unplaced:
            raise ValueError(f'{path}: {len(unplaced)} have no place, e.g. {unplaced[0]}')

    current = {version.path: version for version in read_index().files}
    missing = sorted(current.keys() - contents.keys())
    if missing and not may_remove:
        raise ValueError(f'in the index but not in {FOLDER}/ (fetch, or --allow-removals): {missing}')

    versions = [describe(ExtractionVersion, path, content) for path, content in contents.items()]
    changed = [(version, compressed) for version, compressed in versions if current.get(version.path) != version]
    store_all(changed)

    index_path = ROOT / INDEX_PATH
    index_path.parent.mkdir(exist_ok=True)
    index = Index(files=[version for version, _ in versions])
    index_path.write_text(index.model_dump_json(by_alias=True, indent=2) + '\n')
    print(f'{len(changed)} published, {len(missing)} removed; the index has {len(index.files)} files')


def fetch() -> None:
    """Download the current files, leaving out those already here."""
    outdated = [
        version
        for version in read_index().files
        if not (ROOT / version.path).exists() or r2.sha256_of(ROOT / version.path) != version.json_sha256
    ]
    (ROOT / FOLDER).mkdir(parents=True, exist_ok=True)
    for path, content in download_all(outdated).items():
        (ROOT / path).write_bytes(content)

    print(f'{len(outdated)} files fetched')


def index_at(ref: str) -> Index:
    """The index at a git ref. Empty if the ref is older than it."""
    if not git('ls-tree', '--name-only', ref, '--', INDEX_PATH):
        return Index(files=[])

    return Index.model_validate_json(git('show', f'{ref}:{INDEX_PATH}'))


def summarize(old: dict[str, Extraction], new: dict[str, Extraction]) -> str:
    """Markdown that says which extractions differ, for a pull request. It gives changed figures, but not new ones."""
    lines = ['## Changes to the figures copied by eye', '']
    added = [path for path in new if path not in old]
    if added:
        lines += ['| New | Copied from | Figures |', '| --- | --- | --- |']
        lines += [f'| {Path(path).stem} | `{new[path].document}` | {summarize_places(new[path])} |' for path in added]
        lines += ['']

    lines += [f'- **{Path(path).stem}** is gone' for path in old if path not in new]
    for path in sorted(old.keys() & new.keys()):
        if old[path] == new[path]:
            continue

        before = {figure.path: figure.amount for figure in figures_of(old[path].values)}
        after = {figure.path: figure.amount for figure in figures_of(new[path].values)}
        changes = [
            f'`{figure}` {before.get(figure, "(none)")} → {after.get(figure, "(none)")}'
            for figure in sorted(before.keys() | after.keys())
            if before.get(figure) != after.get(figure)
        ]
        lines += [
            f'- **{Path(path).stem}**: {"; ".join(changes) or "no figure changed, only its description or places"}'
        ]

    return '\n'.join(lines if len(lines) > 2 else [*lines, 'None.'])


def summarize_corrections(old: dict[str, ScanCorrections], new: dict[str, ScanCorrections]) -> str:
    """Markdown that says how many corrections to each scan differ, for a pull request."""
    lines = ['## Changes to the corrections of misread scans', '']
    for path in sorted(old.keys() | new.keys()):
        before, after = (
            Counter(
                (correction.page, correction.line, correction.read, correction.printed)
                for correction in (files[path].corrections if path in files else [])
            )
            for files in (old, new)
        )
        added, removed = (after - before).total(), (before - after).total()
        if added or removed:
            lines += [f'- **{Path(path).stem.removesuffix("_corrections")}**: {added} added, {removed} removed']
        elif path not in old or path not in new or old[path] != new[path]:
            lines += [f'- **{Path(path).stem.removesuffix("_corrections")}**: only its description or places']

    return '\n'.join(lines if len(lines) > 2 else [*lines, 'None.'])


def diff(ref: str) -> None:
    git('rev-parse', '--verify', '--quiet', f'{ref}^{{commit}}')
    old, new = (
        {path: CONTENTS.validate_json(content) for path, content in download_all(index.files).items()}
        for index in (index_at(ref), read_index())
    )
    figures, corrections = (
        [{path: item for path, item in files.items() if isinstance(item, kind)} for files in (old, new)]
        for kind in (Extraction, ScanCorrections)
    )
    print(summarize(*figures))
    print()
    print(summarize_corrections(*corrections))


def parts(count: int):
    """A reader of an option with several parts of the page's width or height, e.g. "0.1,0.2,0.3,0.4"."""

    def read(text: str) -> list[float]:
        numbers = [float(number) for number in text.split(',')]
        if len(numbers) != count:
            raise argparse.ArgumentTypeError(f'needs {count} numbers')

        return numbers

    return read


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    commands = parser.add_subparsers(dest='command', required=True)
    for command in ('place', 'set'):
        for_one_file = commands.add_parser(command)
        for_one_file.add_argument('file', type=Path)
        for_one_file.add_argument('--raw', type=Path, default=ROOT / 'data/raw', help='the folder of the documents')
        if command == 'set':
            for_one_file.add_argument('figure')
            for_one_file.add_argument('--page', type=int)
            where = for_one_file.add_mutually_exclusive_group(required=True)
            where.add_argument('--choose', type=int)
            where.add_argument('--box', type=parts(4))
            where.add_argument('--row', type=parts(2))
            where.add_argument('--whole-page', action='store_true')
            where.add_argument('--not-printed')

    commands.add_parser('publish').add_argument('--allow-removals', action='store_true')
    commands.add_parser('fetch')
    commands.add_parser('diff').add_argument('ref')
    options = parser.parse_args()

    match options.command:
        case 'place':
            place(options.file, options.raw)
        case 'set':
            set_place(options.file, options.raw, options)
        case 'publish':
            publish(options.allow_removals)
        case 'fetch':
            fetch()
        case 'diff':
            diff(options.ref)


if __name__ == '__main__':
    main()
