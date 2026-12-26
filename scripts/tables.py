"""The derived tables: stored in R2, with an index of the current version of each in tables/index.json.

  python3 -I scripts/tables.py publish [--commit SHA] [file.csv ...]   store changed tables, update the index
  python3 -I scripts/tables.py fetch [table ...]                       download the current tables to data/tidy/
  python3 -I scripts/tables.py diff <git ref>                          Markdown summary of changes since a ref

`publish` takes CSV files, or every one in data/tidy/ that a script builds if none is named. SHA is the commit of the scripts
that built them. It fails, storing nothing, if a file is not in `KEYS`, or if its key does not tell its
rows apart. `fetch` and `diff` check each download against the index.

A table is stored gzipped at tables/<table>/<partition>/<sha256>.csv.gz. Old versions stay there, so a
change can always be compared with what came before it.
"""

import argparse
import gzip
import hashlib
import io
import os
import re
import subprocess
import sys
import tempfile
from collections.abc import Iterable
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Annotated, NamedTuple

import pandas
from pydantic import BaseModel, ConfigDict, Field, StringConstraints
from pydantic.alias_generators import to_camel

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import r2

ROOT = Path(__file__).resolve().parent.parent
INDEX = ROOT / 'tables/index.json'
TIDY = ROOT / 'data/tidy'

# Tables whose files are named for the year they hold, as in school_outcomes_2024.csv.
PARTITIONED_NAME = re.compile(r'(?P<table>school_outcomes)_(?P<partition>\d{4})')

# The partition of a table kept in one file.
WHOLE_TABLE = 'all'

# The columns that tell each table's rows apart. `diff` pairs old and new rows by them. A source column
# is included where two sources give the same figure, or where the other columns are not enough.
KEYS = {
    'avg_residential_bill': ['muni_code', 'year', 'source_file'],
    'budget_pdf_key_figures': ['muni_code', 'year', 'measure', 'source_file'],
    'debt': ['muni_code', 'entity', 'basis', 'year'],
    'demographics': ['muni_code', 'acs_period', 'measure'],
    'housing_units_parcels': ['muni_code', 'year', 'property_class', 'source_file'],
    'muni_appropriations': ['muni_code', 'year', 'basis', 'line_label'],
    'muni_revenues': ['muni_code', 'year', 'basis', 'line_label'],
    'muni_staffing': ['muni_code', 'year', 'measure'],
    'muni_state_aid': ['muni_code', 'year', 'aid_type'],
    'municipalities': ['muni_code'],
    'pilots': ['muni_code', 'ufb_year', 'project_or_property'],
    'ratables': ['muni_code', 'year', 'property_class', 'source_file'],
    'school_districts': ['district_code'],
    'school_finance': ['district_code', 'year', 'measure', 'source_file'],
    'school_outcomes': ['source_file', 'source_locator'],
    'service_providers': ['muni_code', 'service', 'provider_name', 'funded_by'],
    'state_context': ['year', 'measure'],
    'tax_levies': ['muni_code', 'year', 'component', 'source_file', 'source_locator'],
    'tier6_candidates': ['muni_code'],
}

# Tables people fill in, which no script builds. They stay in git, in data/tidy/, and are not published.
HAND_ENTERED = {'park_restrooms'}

# How many of a table's changes `diff` lists. The rest are only counted.
CHANGES_SHOWN = 20

Sha256 = Annotated[str, StringConstraints(pattern=r'^[0-9a-f]{64}$')]


class TableVersion(BaseModel):
    """The current version of one table, or of one partition of it."""

    model_config = ConfigDict(alias_generator=to_camel, populate_by_name=True, extra='forbid')

    table: str
    partition: str

    # The hash and size of the stored, compressed file, then the hash of the CSV inside it.
    sha256: Sha256
    bytes: int = Field(ge=0)
    csv_sha256: Sha256
    rows: int = Field(ge=0)
    columns: list[str]

    # The commit of the scripts that built it. Absent for tables the download session built.
    built_by_commit: Annotated[str, StringConstraints(pattern=r'^[0-9a-f]{40}$')] | None = None

    @property
    def key(self) -> str:
        return f'tables/{self.table}/{self.partition}/{self.sha256}.csv.gz'

    @property
    def file_name(self) -> str:
        return f'{self.table}.csv' if self.partition == WHOLE_TABLE else f'{self.table}_{self.partition}.csv'


class Index(BaseModel):
    """tables/index.json: the current version of every table."""

    model_config = ConfigDict(extra='forbid')

    tables: list[TableVersion]

    def by_file(self) -> dict[str, TableVersion]:
        return {version.file_name: version for version in self.tables}


class TableChanges(NamedTuple):
    """How a table's rows differ between two versions."""

    added: pandas.DataFrame
    removed: pandas.DataFrame

    # One row for each changed cell: the table's key columns, then `column`, `old` and `new`.
    changed: pandas.DataFrame


def read_index(ref: str | None = None) -> Index:
    """The index in the working folder, or at a git ref. Empty if there was none."""
    if ref is None:
        return Index.model_validate_json(INDEX.read_text()) if INDEX.exists() else Index(tables=[])

    # Fail on a ref that does not exist, rather than call every table new.
    subprocess.run(
        ['git', 'rev-parse', '--verify', '--quiet', f'{ref}^{{commit}}'],
        cwd=ROOT,
        check=True,
        stdout=subprocess.DEVNULL,
    )
    shown = subprocess.run(
        ['git', 'show', f'{ref}:tables/index.json'], cwd=ROOT, capture_output=True, text=True, check=False
    )

    return Index.model_validate_json(shown.stdout) if shown.returncode == 0 else Index(tables=[])


def table_and_partition(file_name: str) -> tuple[str, str]:
    stem = file_name.removesuffix('.csv')
    match = PARTITIONED_NAME.fullmatch(stem)

    return (match['table'], match['partition']) if match else (stem, WHOLE_TABLE)


def parse_csv(content: bytes) -> pandas.DataFrame:
    """A table with every cell as the text in the file, so that nothing is lost or rounded."""
    return pandas.read_csv(io.BytesIO(content), dtype=str, keep_default_na=False)


def describe(file_name: str, content: bytes, commit: str | None) -> tuple[TableVersion, bytes]:
    """A table's index entry and its compressed file. Raises ValueError if its key does not fit it."""
    table, partition = table_and_partition(file_name)
    if table not in KEYS:
        raise ValueError(f'{file_name}: add its key columns to KEYS')

    rows = parse_csv(content)
    repeated = rows.duplicated(KEYS[table]).sum()
    if repeated:
        raise ValueError(f'{file_name}: {repeated} rows repeat the key {KEYS[table]}')

    # Without a time in the header, the same CSV compresses to the same file.
    compressed = gzip.compress(content, mtime=0)
    version = TableVersion(
        table=table,
        partition=partition,
        sha256=hashlib.sha256(compressed).hexdigest(),
        bytes=len(compressed),
        csv_sha256=hashlib.sha256(content).hexdigest(),
        rows=len(rows),
        columns=list(rows.columns),
        built_by_commit=commit,
    )

    return version, compressed


def publish(paths: Iterable[Path], commit: str | None) -> None:
    """Store the tables that differ from the index, then write the index."""
    current = read_index().by_file()
    changed = []
    for path in paths:
        content = path.read_bytes()
        known = current.get(path.name)
        if known and known.csv_sha256 == hashlib.sha256(content).hexdigest():
            continue

        changed.append(describe(path.name, content, commit))

    def store(item: tuple[TableVersion, bytes]) -> None:
        version, compressed = item
        with tempfile.NamedTemporaryFile() as file:
            file.write(compressed)
            file.flush()
            print(f'{r2.put(file.name, version.key, "application/gzip")} {version.key} ({version.rows} rows)')

    with ThreadPoolExecutor(4) as pool:
        list(pool.map(store, changed))

    current.update((version.file_name, version) for version, _ in changed)
    index = Index(tables=sorted(current.values(), key=lambda version: (version.table, version.partition)))
    INDEX.parent.mkdir(exist_ok=True)
    INDEX.write_text(index.model_dump_json(by_alias=True, exclude_none=True, indent=2) + '\n')
    print(f'{len(changed)} published; the index has {len(index.tables)} files')


def download(version: TableVersion) -> bytes:
    """A stored version's CSV. Raises ValueError if it is not the one in the index."""
    with tempfile.NamedTemporaryFile() as file:
        sha256 = r2.get('data', version.key, file.name)
        content = gzip.decompress(Path(file.name).read_bytes())

    if (sha256, hashlib.sha256(content).hexdigest()) != (version.sha256, version.csv_sha256):
        raise ValueError(f'{version.key} does not match the index')

    return content


def fetch(tables: list[str]) -> None:
    """Download the current version of the named tables, or of all of them, to data/tidy/."""
    index = read_index()
    unknown = set(tables) - {version.table for version in index.tables}
    if unknown:
        raise ValueError(f'not in the index: {", ".join(sorted(unknown))}')

    TIDY.mkdir(parents=True, exist_ok=True)

    def save(version: TableVersion) -> None:
        path = TIDY / version.file_name
        if path.exists() and r2.sha256_of(path) == version.csv_sha256:
            return

        path.write_bytes(download(version))
        print(f'fetched {version.file_name}')

    with ThreadPoolExecutor(4) as pool:
        list(pool.map(save, [version for version in index.tables if not tables or version.table in tables]))


def compare(old: pandas.DataFrame, new: pandas.DataFrame, key: list[str]) -> TableChanges:
    """Pair two versions' rows by the key, and find what differs. Cells are compared as text."""
    old = old.set_index(key)
    new = new.set_index(key)
    added = new[~new.index.isin(old.index)].reset_index()
    removed = old[~old.index.isin(new.index)].reset_index()

    shared = new.index[new.index.isin(old.index)]
    cells = []
    for column in new.columns.intersection(old.columns):
        before = old[column].reindex(shared)
        after = new[column].reindex(shared)
        differs = before.to_numpy() != after.to_numpy()
        changed_cells = pandas.DataFrame({'old': before[differs], 'new': after[differs]}).reset_index()
        changed_cells.insert(len(key), 'column', column)
        cells.append(changed_cells)

    changed = pandas.concat(cells) if cells else pandas.DataFrame(columns=[*key, 'column', 'old', 'new'])

    return TableChanges(added, removed, changed)


def to_markdown(rows: pandas.DataFrame) -> list[str]:
    """The first few rows as a Markdown table, and a count of the rest."""

    def line(cells: Iterable[object]) -> str:
        return '| ' + ' | '.join(str(cell).replace('|', '\\|').replace('\n', ' ')[:80] for cell in cells) + ' |'

    lines = [line(rows.columns), line('---' for _ in rows.columns)]
    lines += [line(row) for row in rows.head(CHANGES_SHOWN).itertuples(index=False)]
    if len(rows) > CHANGES_SHOWN:
        lines += ['', f'… and {len(rows) - CHANGES_SHOWN:,} more']

    return [*lines, '']


def summarize(ref: str) -> str:
    """Markdown that says what changed in every table since a git ref, for a pull request."""
    old_files = read_index(ref).by_file()
    new_files = read_index().by_file()
    lines = ['## Changes to the tables', '']
    for file_name in sorted(old_files.keys() | new_files.keys()):
        old = old_files.get(file_name)
        new = new_files.get(file_name)
        if old is None:
            lines += [f'- **`{file_name}`** is new: {new.rows:,} rows']
            continue

        if new is None:
            lines += [f'- **`{file_name}`** is gone: it had {old.rows:,} rows']
            continue

        if old.csv_sha256 == new.csv_sha256:
            continue

        changes = compare(parse_csv(download(old)), parse_csv(download(new)), KEYS[new.table])
        lines += [
            '',
            f'### `{file_name}`',
            '',
            f'{len(changes.added):,} rows added, {len(changes.removed):,} removed, {len(changes.changed):,} cells changed',
            '',
        ]
        columns = {'added': set(new.columns) - set(old.columns), 'removed': set(old.columns) - set(new.columns)}
        lines += [f'Columns {what}: {", ".join(sorted(names))}\n' for what, names in columns.items() if names]
        for title, rows in (('Changed', changes.changed), ('Added', changes.added), ('Removed', changes.removed)):
            if len(rows):
                lines += [f'**{title}**', '', *to_markdown(rows)]

    if len(lines) == 2:
        lines += ['None.']

    return '\n'.join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    commands = parser.add_subparsers(dest='command', required=True)
    publishing = commands.add_parser('publish')
    publishing.add_argument('--commit')
    publishing.add_argument('files', nargs='*', type=Path)
    commands.add_parser('fetch').add_argument('tables', nargs='*')
    commands.add_parser('diff').add_argument('ref')
    arguments = parser.parse_args()

    if arguments.command == 'publish':
        built = [path for path in sorted(TIDY.glob('*.csv')) if path.stem not in HAND_ENTERED]
        publish(arguments.files or built, arguments.commit)
    elif arguments.command == 'fetch':
        fetch(arguments.tables)
    else:
        print(summarize(arguments.ref))


if __name__ == '__main__':
    main()
