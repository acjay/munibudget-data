"""The files that the site is built from, one for each town and county: stored in R2, with an index of the current
version of each in site-files/index.json.

  python3 -I scripts/site_files.py publish [folder]   store the files that changed, and update the index
  python3 -I scripts/site_files.py fetch              download the current files to data/
  python3 -I scripts/site_files.py diff <git ref>     Markdown summary of changed figures since a ref

`publish` takes the files in the `data/` of a folder made by rebuild.py, or of the repository if none is named. It
copies the changed ones to the repository's `data/` too. A file whose only change is the date it was made is left as it
was. It fails, storing nothing, if a file in the index is missing from the folder. `fetch` and `diff` check each download
against the index.

A file is stored gzipped at tables/site_files/<name>/<sha256>.json.gz. Old versions stay there, so an older index still
gives the files it was committed with.
"""

import argparse
import gzip
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
from collections import Counter, defaultdict
from collections.abc import Iterable, Iterator
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path, PurePosixPath
from typing import Annotated, NamedTuple

from pydantic import BaseModel, ConfigDict, Field, StringConstraints
from pydantic.alias_generators import to_camel

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import r2

ROOT = Path(__file__).resolve().parent.parent
INDEX_PATH = 'site-files/index.json'

# The folders that hold the files.
FOLDERS = ('data/munibudget', 'data/counties')

# The day a file was made, which differs each time it is rebuilt.
DATE_FIELD = 'prepared'

# How many changed figures, and how many other kinds of change, `diff` lists. The rest are only counted.
CHANGES_SHOWN = 50

# The longest value that `diff` prints in full.
LONGEST_VALUE = 80

# What a place in a file is compared with when the other version has nothing there. JSON has its own null.
ABSENT = object()

TRANSFERS_AT_ONCE = 8

Sha256 = Annotated[str, StringConstraints(pattern=r'^[0-9a-f]{64}$')]


class FileVersion(BaseModel):
    """The current version of one file."""

    model_config = ConfigDict(alias_generator=to_camel, populate_by_name=True, extra='forbid')

    # Where the file belongs in the repository, e.g. "data/counties/middlesex.json".
    path: Annotated[str, StringConstraints(pattern=r'^data/(?:munibudget|counties)/[\w-]+\.json$')]

    # The hash and size of the stored, compressed file, then the hash of the JSON inside it.
    sha256: Sha256
    bytes: int = Field(ge=0)
    json_sha256: Sha256

    @property
    def key(self) -> str:
        return f'tables/site_files/{PurePosixPath(self.path).stem}/{self.sha256}.json.gz'


class Index(BaseModel):
    """site-files/index.json: the current version of every file."""

    model_config = ConfigDict(extra='forbid')

    files: list[FileVersion]

    def by_path(self) -> dict[str, FileVersion]:
        return {version.path: version for version in self.files}


class Change(NamedTuple):
    """One place where two versions of a file differ. A side that has nothing there is ABSENT."""

    # E.g. ".debt.net_debt.value" or ".budget_revenues.lines[3].amount".
    place: str
    old: object
    new: object

    @property
    def is_figure(self) -> bool:
        """Whether both sides are numbers."""
        return all(isinstance(side, int | float) and not isinstance(side, bool) for side in (self.old, self.new))


def read_index() -> Index:
    """The index in the working folder. Empty if there is none."""
    path = ROOT / INDEX_PATH

    return Index.model_validate_json(path.read_text()) if path.exists() else Index(files=[])


def files_in(folder: Path) -> dict[str, bytes]:
    """The contents of every file in a folder's data/, by path."""
    return {
        f'{name}/{path.name}': path.read_bytes() for name in FOLDERS for path in sorted((folder / name).glob('*.json'))
    }


def describe(path: str, content: bytes) -> tuple[FileVersion, bytes]:
    """A file's index entry, and its compressed content."""
    # Without a time in the header, the same file compresses to the same bytes.
    compressed = gzip.compress(content, mtime=0)
    version = FileVersion(
        path=path,
        sha256=hashlib.sha256(compressed).hexdigest(),
        bytes=len(compressed),
        json_sha256=hashlib.sha256(content).hexdigest(),
    )

    return version, compressed


def download(version: FileVersion) -> bytes:
    """A stored version's content. Raises ValueError if it is not the one in the index."""
    with tempfile.NamedTemporaryFile() as file:
        sha256 = r2.get('data', version.key, file.name)
        if sha256 != version.sha256:
            raise ValueError(f'{version.key} does not match the index')

        content = gzip.decompress(Path(file.name).read_bytes())

    if hashlib.sha256(content).hexdigest() != version.json_sha256:
        raise ValueError(f'{version.key} does not match the index')

    return content


def download_all(versions: Iterable[FileVersion]) -> dict[str, bytes]:
    """The contents of several stored versions, by path."""
    versions = list(versions)
    with ThreadPoolExecutor(TRANSFERS_AT_ONCE) as pool:
        return dict(zip([version.path for version in versions], pool.map(download, versions), strict=True))


def find_changes(old: object, new: object, place: str = '') -> Iterator[Change]:
    """Every place where two versions of a file differ, leaving out the date each was made.

    Items of lists of the same length are paired by position. In lists of different lengths, only the items that the
    other list lacks are given, each as added or removed.
    """
    if isinstance(old, dict) and isinstance(new, dict):
        for name in dict.fromkeys([*old, *new]):
            if not place and name == DATE_FIELD:
                continue

            yield from find_changes(old.get(name, ABSENT), new.get(name, ABSENT), f'{place}.{name}')
    elif isinstance(old, list) and isinstance(new, list) and len(old) == len(new):
        for position, (old_item, new_item) in enumerate(zip(old, new, strict=True)):
            yield from find_changes(old_item, new_item, f'{place}[{position}]')
    elif isinstance(old, list) and isinstance(new, list):
        old_items, new_items = (Counter(json.dumps(item, sort_keys=True) for item in side) for side in (old, new))
        for item in (old_items - new_items).elements():
            yield Change(f'{place}[]', json.loads(item), ABSENT)

        for item in (new_items - old_items).elements():
            yield Change(f'{place}[]', ABSENT, json.loads(item))
    elif old != new:
        yield Change(place, old, new)


def changes_between(old: bytes, new: bytes) -> list[Change]:
    """The changes between two versions of a file, from their contents."""
    return [] if old == new else list(find_changes(json.loads(old), json.loads(new)))


def publish(folder: Path) -> None:
    """Store a folder's files that differ from the index, copy them to the repository's data/, then write the index."""
    current = read_index().by_path()
    contents = files_in(folder)
    missing = current.keys() - contents.keys()
    if missing:
        raise ValueError(f'not in {folder}: {", ".join(sorted(missing))}')

    differing = {
        path: content
        for path, content in contents.items()
        if path not in current or current[path].json_sha256 != hashlib.sha256(content).hexdigest()
    }
    stored = download_all(current[path] for path in differing if path in current)
    changed = [
        describe(path, content)
        for path, content in differing.items()
        if path not in stored or changes_between(stored[path], content)
    ]

    def store(item: tuple[FileVersion, bytes]) -> None:
        version, compressed = item
        with tempfile.NamedTemporaryFile() as file:
            file.write(compressed)
            file.flush()
            print(f'{r2.put(file.name, version.key, "application/gzip")} {version.key}')

    with ThreadPoolExecutor(TRANSFERS_AT_ONCE) as pool:
        list(pool.map(store, changed))

    for version, _ in changed:
        destination = ROOT / version.path
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_bytes(contents[version.path])

    current.update((version.path, version) for version, _ in changed)
    index = Index(files=sorted(current.values(), key=lambda version: version.path))
    index_path = ROOT / INDEX_PATH
    index_path.parent.mkdir(exist_ok=True)
    index_path.write_text(index.model_dump_json(by_alias=True, indent=2) + '\n')
    print(f'{len(changed)} published; the index has {len(index.files)} files')


def fetch() -> None:
    """Download the current files to data/, leaving out those already there."""
    outdated = [
        version
        for version in read_index().files
        if not (ROOT / version.path).exists() or r2.sha256_of(ROOT / version.path) != version.json_sha256
    ]
    for path, content in download_all(outdated).items():
        destination = ROOT / path
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_bytes(content)

    print(f'{len(outdated)} files fetched')


def git(*words: str) -> bytes:
    """What a git command prints. Raises CalledProcessError if it fails."""
    return subprocess.run(['git', *words], cwd=ROOT, check=True, capture_output=True).stdout


def files_at(ref: str) -> dict[str, bytes]:
    """The files' contents at a git ref: from its index, or from git itself if the ref is older than the index."""
    # Fail on a ref that does not exist, rather than call every file new.
    git('rev-parse', '--verify', '--quiet', f'{ref}^{{commit}}')
    paths = git('ls-tree', '-r', '--name-only', ref, '--', INDEX_PATH, *FOLDERS).decode().splitlines()
    if INDEX_PATH in paths:
        return download_all(Index.model_validate_json(git('show', f'{ref}:{INDEX_PATH}')).files)

    return {path: git('show', f'{ref}:{path}') for path in paths}


def to_text(value: object) -> str:
    """One side of a change, for a cell of a Markdown table."""
    if value is ABSENT:
        return '(none)'

    text = f'{value:,}' if isinstance(value, int | float) and not isinstance(value, bool) else json.dumps(value)
    text = text if len(text) <= LONGEST_VALUE else f'{text[:LONGEST_VALUE]}…'

    return text.replace('|', '\\|')


def summarize(old_files: dict[str, bytes], new_files: dict[str, bytes]) -> str:
    """Markdown that says what changed between two sets of files, for a pull request.

    It lists changed figures one by one, and groups every other change by its field.
    """
    lines = ["## Changes to the site's files", '']
    figures: list[tuple[str, Change]] = []
    others: dict[str, list[tuple[str, Change]]] = defaultdict(list)
    for path in sorted(old_files.keys() | new_files.keys()):
        name = PurePosixPath(path).stem.removesuffix('-latest-finances-munibudget')
        if path not in old_files or path not in new_files:
            lines += [f'- **{name}** is {"new" if path in new_files else "gone"}']
            continue

        for change in changes_between(old_files[path], new_files[path]):
            if change.is_figure:
                figures.append((name, change))
            else:
                others[re.sub(r'\[\d+\]', '[]', change.place)].append((name, change))

    if figures:
        lines += [
            '',
            f'### {len(figures):,} changed figures',
            '',
            '| File | Figure | Old | New |',
            '| --- | --- | --- | --- |',
        ]
        lines += [
            f'| {name} | `{change.place}` | {to_text(change.old)} | {to_text(change.new)} |'
            for name, change in figures[:CHANGES_SHOWN]
        ]
        if len(figures) > CHANGES_SHOWN:
            lines += ['', f'… and {len(figures) - CHANGES_SHOWN:,} more']

    if others:
        lines += ['', '### Other changes', '', 'By field, each with its first change.', '']
        lines += ['| Field | Files | Changes | Old | New |', '| --- | --- | --- | --- | --- |']
        for field, changes in list(others.items())[:CHANGES_SHOWN]:
            files = len({name for name, _ in changes})
            first = changes[0][1]
            lines += [f'| `{field}` | {files} | {len(changes):,} | {to_text(first.old)} | {to_text(first.new)} |']

        if len(others) > CHANGES_SHOWN:
            lines += ['', f'… and {len(others) - CHANGES_SHOWN:,} more fields']

    if len(lines) == 2:
        lines += ['None.']

    return '\n'.join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    commands = parser.add_subparsers(dest='command', required=True)
    commands.add_parser('publish').add_argument('folder', nargs='?', type=Path, default=ROOT)
    commands.add_parser('fetch')
    commands.add_parser('diff').add_argument('ref')
    arguments = parser.parse_args()

    if arguments.command == 'publish':
        publish(arguments.folder.resolve())
    elif arguments.command == 'fetch':
        fetch()
    else:
        print(summarize(files_at(arguments.ref), download_all(read_index().files)))


if __name__ == '__main__':
    main()
