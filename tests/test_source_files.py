"""Tests of the stored copy of sources/ and the summary of what changed in it, with a stand-in for R2."""

import csv
import hashlib
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'scripts'))
import source_files
import stored_files

BUDGET = 'metuchen-borough/municipal-budget/2025/2025-adopted-budget'
AUDIT = 'metuchen-borough/audit/2025/2025-audit-report'


def write_sources(folder: Path, titles: dict[str, str]) -> None:
    """Writes a record for each id with its title, and the two tables, with one path for each record."""
    for source_id, title in titles.items():
        path = folder / 'sources' / f'{source_id}.json'
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps({'id': source_id, 'title': title}, ensure_ascii=False, indent=2) + '\n')

    paths = [{'staged_path': f'{source_id}.pdf', 'sha256': '', 'source_id': source_id} for source_id in sorted(titles)]
    unused = [{'staged_path': 'a, "quoted" name.pdf', 'bytes': '5', 'url': '', 'note': ''}]
    for name, rows in (('staging-paths', paths), ('staging-unused', unused)):
        with open(folder / 'sources' / f'{name}.csv', 'w', newline='') as file:
            writer = csv.DictWriter(file, fieldnames=list(rows[0]), lineterminator='\n')
            writer.writeheader()
            writer.writerows(rows)


@pytest.fixture
def stored(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> dict[str, bytes]:
    """Points the script at a temporary repository, and returns what it stores by key."""
    files: dict[str, bytes] = {}

    def put(path: str, key: str, content_type: str) -> str:
        files[key] = Path(path).read_bytes()

        return 'stored'

    def get(bucket: str, key: str, destination: str) -> str:
        Path(destination).write_bytes(files[key])

        return hashlib.sha256(files[key]).hexdigest()

    monkeypatch.setattr(stored_files.r2, 'put', put)
    monkeypatch.setattr(stored_files.r2, 'get', get)
    monkeypatch.setattr(source_files, 'ROOT', tmp_path)

    return files


def test_fetch_gives_back_what_was_published(tmp_path: Path, stored: dict[str, bytes]) -> None:
    write_sources(tmp_path, {BUDGET: 'Budget', AUDIT: 'Audit’s report'})
    before = source_files.read_folder()
    source_files.publish(may_remove=False)
    for path in before:
        (tmp_path / path).unlink()

    source_files.fetch()
    assert source_files.read_folder() == before
    assert all(key.startswith('tables/site_files/source-') for key in stored)


def test_publish_stops_if_a_source_has_gone(tmp_path: Path, stored: dict[str, bytes]) -> None:
    write_sources(tmp_path, {BUDGET: 'Budget', AUDIT: 'Audit'})
    source_files.publish(may_remove=False)
    (tmp_path / 'sources' / f'{AUDIT}.json').unlink()
    write_sources(tmp_path, {BUDGET: 'Budget'})
    index = source_files.read_index()

    with pytest.raises(ValueError, match='2 gone from sources/'):
        source_files.publish(may_remove=False)

    assert source_files.read_index() == index
    source_files.publish(may_remove=True)
    assert source_files.read_index() != index


def catalog(titles: dict[str, str], folder: Path) -> source_files.Catalog:
    write_sources(folder, titles)
    files = {
        path.relative_to(folder).as_posix(): path.read_bytes()
        for path in (folder / 'sources').rglob('*')
        if path.is_file()
    }

    return source_files.read_catalog(source_files.pack(files))


def test_the_summary_names_what_is_new_changed_and_gone(tmp_path: Path) -> None:
    old = catalog({BUDGET: 'Budget', AUDIT: 'Audit'}, tmp_path / 'old')
    new = catalog({BUDGET: 'Adopted budget', 'nj-doe/report/2025/statewide': 'Report'}, tmp_path / 'new')
    summary = source_files.summarize(old, new)

    assert '| nj-doe | 1 report |' in summary
    assert f'- `{BUDGET}`: title' in summary
    assert f'### Sources gone: 1\n\n- `{AUDIT}`' in summary
    assert f'### Cited paths gone: 1\n\n- `{AUDIT}.pdf`' in summary
    assert source_files.summarize(old, old).endswith('None.')


def test_the_local_sources_are_the_indexed_ones() -> None:
    """Fails if sources/ was not fetched, or changed and was not published."""
    contents = source_files.pack(source_files.read_folder())
    described = [stored_files.describe(source_files.SourceFile, path, content)[0] for path, content in contents.items()]
    hashes = {version.path: version.json_sha256 for version in source_files.read_index().files}

    local = {version.path: version.json_sha256 for version in described}
    assert local == hashes, (
        'run `python3 -I scripts/source_files.py fetch`, and delete any file it names, or `publish` if you changed them'
    )
