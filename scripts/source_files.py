"""The contents of sources/, stored in R2, with an index of the current version in source-files/index.json.

  python3 -I scripts/source_files.py publish [--allow-removals]   store what changed, and update the index
  python3 -I scripts/source_files.py fetch                        write the current version to sources/
  python3 -I scripts/source_files.py diff <git ref>               Markdown summary of what changed since a ref

Three files are stored, each a JSON list:

- source-records: every source record (source_records.py), in the order of their ids.
- source-paths: sources/staging-paths.csv, which gives the source of each path that the tables cite.
- source-unused: sources/staging-unused.csv, the staged files that nothing cites.

`publish` fails, storing nothing, if a record or a path in the current version is gone, unless --allow-removals is given:
a figure may still cite it. `fetch` replaces the files in sources/, and names any record there that the current version
lacks, but does not delete it, as it may be new. stored_files.py says where a file is stored.
"""

import argparse
import csv
import io
import json
import os
import sys
import tarfile
from collections import Counter, defaultdict
from pathlib import Path
from typing import Annotated, NamedTuple

from pydantic import BaseModel, ConfigDict, StringConstraints

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from stored_files import StoredFile, describe, download_all, git, store_all

ROOT = Path(__file__).resolve().parent.parent
INDEX_PATH = 'source-files/index.json'
FOLDER = 'sources'

RECORDS = 'sources/source-records.json'

# The stored files that hold a table, with the CSV file that each one is in sources/.
PATHS = 'sources/source-paths.json'
UNUSED = 'sources/source-unused.json'
CSV_FILES = {PATHS: 'sources/staging-paths.csv', UNUSED: 'sources/staging-unused.csv'}

# How many sources and paths each part of the summary lists. The rest are only counted.
ITEMS_SHOWN = 50


class SourceFile(StoredFile):
    """The current version of one of the three files."""

    path: Annotated[str, StringConstraints(pattern=r'^sources/source-(?:records|paths|unused)\.json$')]


class Index(BaseModel):
    """source-files/index.json: the current version of each file."""

    model_config = ConfigDict(extra='forbid')

    files: list[SourceFile]


class Catalog(NamedTuple):
    """What sources/ holds. Each part is keyed by what identifies an item in it."""

    # Each source record's JSON, by id.
    records: dict[str, dict]

    # Each row of the two tables, by path.
    paths: dict[str, dict]
    unused: dict[str, dict]


def read_csv(content: bytes) -> list[dict]:
    return list(csv.DictReader(io.StringIO(content.decode(), newline='')))


def write_csv(rows: list[dict]) -> bytes:
    text = io.StringIO(newline='')
    writer = csv.DictWriter(text, fieldnames=list(rows[0]), lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)

    return text.getvalue().encode()


def pack(files: dict[str, bytes]) -> dict[str, bytes]:
    """The contents of the three stored files, from the files in sources/ by path. An empty folder gives empty lists."""
    records = [json.loads(files[path]) for path in sorted(files) if path.endswith('.json')]
    lists = {RECORDS: sorted(records, key=lambda record: record['id'])}
    lists |= {name: read_csv(files[path]) if path in files else [] for name, path in CSV_FILES.items()}

    return {name: json.dumps(items, ensure_ascii=False).encode() for name, items in lists.items()}


def unpack(stored: dict[str, bytes]) -> dict[str, bytes]:
    """The files of sources/ by path, from the contents of the three stored files."""
    files = {
        f'{FOLDER}/{record["id"]}.json': (json.dumps(record, ensure_ascii=False, indent=2) + '\n').encode()
        for record in json.loads(stored[RECORDS])
    }
    files |= {path: write_csv(json.loads(stored[name])) for name, path in CSV_FILES.items()}

    return files


def read_catalog(stored: dict[str, bytes]) -> Catalog:
    return Catalog(
        records={record['id']: record for record in json.loads(stored[RECORDS])},
        paths={row['staged_path']: row for row in json.loads(stored[PATHS])},
        unused={row['staged_path']: row for row in json.loads(stored[UNUSED])},
    )


def read_index() -> Index:
    """The index in the working folder. Empty if there is none."""
    path = ROOT / INDEX_PATH

    return Index.model_validate_json(path.read_text()) if path.exists() else Index(files=[])


def read_folder() -> dict[str, bytes]:
    """The files in sources/, by path."""
    paths = [*(ROOT / FOLDER).rglob('*.json'), *(ROOT / FOLDER).glob('*.csv')]

    return {path.relative_to(ROOT).as_posix(): path.read_bytes() for path in paths}


def find_removals(old: Catalog, new: Catalog) -> list[str]:
    """The records and cited paths that only the old version has."""
    return sorted([*(old.records.keys() - new.records.keys()), *(old.paths.keys() - new.paths.keys())])


def publish(may_remove: bool) -> None:
    """Store the files that differ from the index, then write the index. Raises ValueError if something is gone."""
    current = {version.path: version for version in read_index().files}
    contents = pack(read_folder())
    if current and not may_remove:
        removals = find_removals(read_catalog(download_all(current.values())), read_catalog(contents))
        if removals:
            raise ValueError(f'{len(removals)} gone from {FOLDER}/: {", ".join(removals[:ITEMS_SHOWN])}')

    described = [describe(SourceFile, path, content) for path, content in contents.items()]
    changed = [
        (version, compressed)
        for version, compressed in described
        if version.path not in current or current[version.path].json_sha256 != version.json_sha256
    ]
    store_all(changed)
    current.update((version.path, version) for version, _ in changed)
    index = Index(files=sorted(current.values(), key=lambda version: version.path))
    index_path = ROOT / INDEX_PATH
    index_path.parent.mkdir(exist_ok=True)
    index_path.write_text(index.model_dump_json(by_alias=True, indent=2) + '\n')
    print(f'{len(changed)} of {len(index.files)} files published')


def fetch() -> None:
    """Write the current version to sources/."""
    files = unpack(download_all(read_index().files))
    for path, content in files.items():
        destination = ROOT / path
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_bytes(content)

    print(f'{len(files)} files written')
    for path in sorted(read_folder().keys() - files.keys()):
        print(f'not in the current version, and left as it is: {path}')


def stored_at(ref: str) -> dict[str, bytes]:
    """The contents of the three files at a git ref: from its index, or from git if the ref is older than the index."""
    # Fail on a ref that does not exist, rather than call every source new.
    git('rev-parse', '--verify', '--quiet', f'{ref}^{{commit}}')
    if git('ls-tree', '--name-only', ref, '--', INDEX_PATH):
        return download_all(Index.model_validate_json(git('show', f'{ref}:{INDEX_PATH}')).files)

    with tarfile.open(fileobj=io.BytesIO(git('archive', '--format=tar', ref, FOLDER))) as archive:
        return pack({member.name: archive.extractfile(member).read() for member in archive if member.isfile()})


def list_items(title: str, items: list[str]) -> list[str]:
    """A heading with a count, and a bullet for each item up to ITEMS_SHOWN. Nothing if there are no items."""
    if not items:
        return []

    more = [f'- … and {len(items) - ITEMS_SHOWN:,} more'] if len(items) > ITEMS_SHOWN else []

    return ['', f'### {title}: {len(items):,}', '', *(f'- {item}' for item in items[:ITEMS_SHOWN]), *more]


def find_changed_fields(old: dict, new: dict) -> list[str]:
    """The names of the fields that differ between two versions of a record."""
    return [field for field in {**old, **new} if old.get(field) != new.get(field)]


def summarize(old: Catalog, new: Catalog) -> str:
    """Markdown that says what changed between two versions, for a pull request.

    New sources are counted by publisher and series, as a batch of towns adds many. What is gone or different is listed.
    """
    added: dict[str, Counter[str]] = defaultdict(Counter)
    for source_id in sorted(new.records.keys() - old.records.keys()):
        publisher, series, *_ = source_id.split('/')
        added[publisher][series] += 1

    changed = [
        f'`{source_id}`: {", ".join(find_changed_fields(record, new.records[source_id]))}'
        for source_id, record in old.records.items()
        if source_id in new.records and record != new.records[source_id]
    ]
    moved = [
        f'`{path}`: `{row["source_id"]}` to `{new.paths[path]["source_id"]}`'
        for path, row in old.paths.items()
        if path in new.paths and row != new.paths[path]
    ]
    lines = ['## Changes to the sources']
    if added:
        total = sum(series.total() for series in added.values())
        lines += ['', f'### New sources: {total:,}', '', '| Publisher | Sources |', '| --- | --- |']
        lines += [
            f'| {publisher} | {", ".join(f"{count} {name}" for name, count in series.items())} |'
            for publisher, series in added.items()
        ]

    lines += list_items('Sources gone', [f'`{name}`' for name in sorted(old.records.keys() - new.records.keys())])
    lines += list_items('Sources changed, with the fields that differ', changed)
    lines += list_items('Cited paths gone', [f'`{path}`' for path in sorted(old.paths.keys() - new.paths.keys())])
    lines += list_items('Cited paths with another source or file', moved)
    if len(new.unused) != len(old.unused):
        lines += ['', f'Staged files that nothing cites: {len(old.unused):,} before, {len(new.unused):,} now.']

    return '\n'.join(lines if len(lines) > 1 else [*lines, '', 'None.'])


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    commands = parser.add_subparsers(dest='command', required=True)
    commands.add_parser('publish').add_argument('--allow-removals', action='store_true')
    commands.add_parser('fetch')
    commands.add_parser('diff').add_argument('ref')
    arguments = parser.parse_args()

    if arguments.command == 'publish':
        publish(arguments.allow_removals)
    elif arguments.command == 'fetch':
        fetch()
    else:
        print(summarize(read_catalog(stored_at(arguments.ref)), read_catalog(download_all(read_index().files))))


if __name__ == '__main__':
    main()
