"""Tests of the index of the site's files and the summary of what changed in them, with a stand-in for R2."""

import hashlib
import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / 'scripts'))
import site_files

METUCHEN = 'data/munibudget/Metuchen-latest-finances-munibudget.json'
COUNTY = 'data/counties/middlesex.json'


def write(folder: Path, path: str, content: dict) -> None:
    (folder / path).parent.mkdir(parents=True, exist_ok=True)
    (folder / path).write_text(json.dumps(content))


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

    monkeypatch.setattr(site_files.r2, 'put', put)
    monkeypatch.setattr(site_files.r2, 'get', get)
    monkeypatch.setattr(site_files, 'ROOT', tmp_path / 'repository')

    return files


def test_publish_stores_a_change_and_copies_it_to_the_repository(tmp_path: Path, stored: dict[str, bytes]) -> None:
    rebuilt = tmp_path / 'rebuilt'
    write(rebuilt, METUCHEN, {'prepared': '2026-12-01', 'debt': 1})
    write(rebuilt, COUNTY, {'levy': 5})
    site_files.publish(rebuilt)
    write(rebuilt, METUCHEN, {'prepared': '2026-12-26', 'debt': 2})
    site_files.publish(rebuilt)

    assert len(stored) == 3
    assert json.loads((site_files.ROOT / METUCHEN).read_text())['debt'] == 2
    current = site_files.download_all(site_files.read_index().files)
    assert current == site_files.files_in(rebuilt)


def test_a_new_date_alone_is_not_published(tmp_path: Path, stored: dict[str, bytes]) -> None:
    rebuilt = tmp_path / 'rebuilt'
    write(rebuilt, METUCHEN, {'prepared': '2026-12-01', 'debt': 1})
    site_files.publish(rebuilt)
    index = site_files.read_index()
    write(rebuilt, METUCHEN, {'prepared': '2026-12-26', 'debt': 1})
    site_files.publish(rebuilt)

    assert site_files.read_index() == index
    assert len(stored) == 1


def test_publish_refuses_a_folder_that_lacks_a_file(tmp_path: Path, stored: dict[str, bytes]) -> None:
    write(tmp_path / 'whole', METUCHEN, {})
    write(tmp_path / 'whole', COUNTY, {})
    site_files.publish(tmp_path / 'whole')
    write(tmp_path / 'part', COUNTY, {'levy': 6})

    with pytest.raises(ValueError, match='Metuchen'):
        site_files.publish(tmp_path / 'part')

    assert len(stored) == 2


def test_a_file_can_be_removed_when_asked(tmp_path: Path, stored: dict[str, bytes]) -> None:
    write(tmp_path / 'whole', METUCHEN, {})
    write(tmp_path / 'whole', COUNTY, {})
    site_files.publish(tmp_path / 'whole')
    write(tmp_path / 'part', COUNTY, {})

    site_files.publish(tmp_path / 'part', can_remove=True)

    assert list(site_files.read_index().by_path()) == [COUNTY]
    assert not (site_files.ROOT / METUCHEN).exists()
    assert len(stored) == 2


def test_fetch_restores_missing_and_changed_files(tmp_path: Path, stored: dict[str, bytes]) -> None:
    write(site_files.ROOT, METUCHEN, {'debt': 1})
    write(site_files.ROOT, COUNTY, {'levy': 5})
    site_files.publish(site_files.ROOT)
    (site_files.ROOT / COUNTY).unlink()
    write(site_files.ROOT, METUCHEN, {'debt': 9})
    site_files.fetch()

    assert json.loads((site_files.ROOT / METUCHEN).read_text()) == {'debt': 1}
    assert json.loads((site_files.ROOT / COUNTY).read_text()) == {'levy': 5}


def test_a_download_that_does_not_match_the_index_is_refused(tmp_path: Path, stored: dict[str, bytes]) -> None:
    write(site_files.ROOT, COUNTY, {'levy': 5})
    site_files.publish(site_files.ROOT)
    [key] = stored
    stored[key] = b'something else'

    with pytest.raises(ValueError, match='does not match the index'):
        site_files.download_all(site_files.read_index().files)


def places(old: dict, new: dict) -> list[str]:
    return [change.place for change in site_files.find_changes(old, new)]


def test_find_changes_names_each_place() -> None:
    old = {'prepared': '2026-12-01', 'debt': {'net': 1, 'gross': None}, 'lines': [{'amount': 5}, {'amount': 6}]}
    new = {'prepared': '2026-12-26', 'debt': {'net': 1}, 'lines': [{'amount': 5}, {'amount': 7}], 'taxes': 3}
    assert places(old, new) == ['.debt.gross', '.lines[1].amount', '.taxes']


def test_find_changes_ignores_only_the_files_own_date() -> None:
    assert places({'debt': {'prepared': 1}}, {'debt': {'prepared': 2}}) == ['.debt.prepared']


def test_an_inserted_line_is_one_change() -> None:
    old = {'lines': [{'amount': 5}, {'amount': 6}]}
    new = {'lines': [{'amount': 4}, {'amount': 5}, {'amount': 6}]}
    assert list(site_files.find_changes(old, new)) == [
        site_files.Change('.lines[]', site_files.ABSENT, {'amount': 4}),
    ]


def test_summary_lists_figures_and_groups_the_rest() -> None:
    old = {METUCHEN: b'{"debt": 1000, "a": [{"note": "x"}, {"note": "y"}]}', COUNTY: b'{}'}
    new = {METUCHEN: b'{"debt": 2500.5, "a": [{"note": "w"}, {"note": "z|"}]}'}
    summary = site_files.summarize(old, new)
    assert '- **middlesex** is gone' in summary
    assert '| Metuchen | `.debt` | 1,000 | 2,500.5 |' in summary
    assert '| `.a[].note` | 1 | 2 | "x" | "w" |' in summary


def test_the_local_files_are_the_indexed_ones() -> None:
    """The other tests of the towns' files read the local copies, which are not in git."""
    indexed = {version.path: version.json_sha256 for version in site_files.read_index().files}
    local = {
        path: hashlib.sha256(content).hexdigest() for path, content in site_files.files_in(site_files.ROOT).items()
    }
    assert local == indexed, 'run `python3 -I scripts/site_files.py fetch`, or `publish` if you changed the files'
