"""Tests of the table index and the change summary, with a stand-in for R2."""

import sys
from pathlib import Path

import pandas
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / 'scripts'))
import tables

OLD = b'muni_code,year,entity,basis,net_debt\n1210,2025,muni,ufb,100.0\n1205,2025,muni,ufb,7\n1217,2025,muni,ufb,\n'
NEW = b'muni_code,year,entity,basis,net_debt\n1210,2025,muni,ufb,100.5\n1217,2025,muni,ufb,\n1225,2025,muni,ufb,9\n'


@pytest.fixture
def stored(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> dict[str, bytes]:
    """Points the script at a temporary folder, and returns what it stores by key."""
    files: dict[str, bytes] = {}

    def put(path: str, key: str, content_type: str) -> str:
        files[key] = Path(path).read_bytes()

        return 'stored'

    def get(bucket: str, key: str, destination: str) -> str:
        Path(destination).write_bytes(files[key])

        return tables.hashlib.sha256(files[key]).hexdigest()

    monkeypatch.setattr(tables.r2, 'put', put)
    monkeypatch.setattr(tables.r2, 'get', get)
    monkeypatch.setattr(tables, 'INDEX', tmp_path / 'tables/index.json')
    monkeypatch.setattr(tables, 'TIDY', tmp_path / 'tidy')

    return files


def test_publish_then_fetch_gives_the_same_file(tmp_path: Path, stored: dict[str, bytes]) -> None:
    source = tmp_path / 'debt.csv'
    source.write_bytes(OLD)
    tables.publish([source], None)
    tables.fetch([])
    assert (tmp_path / 'tidy/debt.csv').read_bytes() == OLD
    assert [key.rsplit('/', 1)[0] for key in stored] == ['tables/debt/all']

    # An unchanged table is not stored again.
    stored.clear()
    tables.publish([source], None)
    assert not stored


def test_fetch_refuses_a_file_that_is_not_the_one_in_the_index(tmp_path: Path, stored: dict[str, bytes]) -> None:
    source = tmp_path / 'debt.csv'
    source.write_bytes(OLD)
    tables.publish([source], None)
    for key in stored:
        stored[key] = tables.gzip.compress(NEW, mtime=0)

    with pytest.raises(ValueError, match='does not match'):
        tables.fetch(['debt'])


def test_publish_refuses_repeated_keys_and_unknown_tables(tmp_path: Path, stored: dict[str, bytes]) -> None:
    repeated = tmp_path / 'debt.csv'
    repeated.write_bytes(OLD + b'1210,2025,muni,ufb,3\n')
    with pytest.raises(ValueError, match='1 rows repeat'):
        tables.publish([repeated], None)

    unknown = tmp_path / 'mystery.csv'
    unknown.write_bytes(OLD)
    with pytest.raises(ValueError, match='KEYS'):
        tables.publish([unknown], None)

    assert not stored


def test_the_table_the_site_copies_from_git_is_the_current_one() -> None:
    content = (tables.ROOT / 'data/tidy/municipalities.csv').read_bytes()
    version = tables.read_index().by_file()['municipalities.csv']
    assert tables.hashlib.sha256(content).hexdigest() == version.csv_sha256


def test_partitions() -> None:
    assert tables.table_and_partition('school_outcomes_2024.csv') == ('school_outcomes', '2024')
    assert tables.table_and_partition('tax_levies.csv') == ('tax_levies', 'all')


def test_compare() -> None:
    changes = tables.compare(tables.parse_csv(OLD), tables.parse_csv(NEW), tables.KEYS['debt'])
    assert list(changes.added.muni_code) == ['1225']
    assert list(changes.removed.muni_code) == ['1205']
    assert changes.changed[['muni_code', 'column', 'old', 'new']].to_numpy().tolist() == [
        ['1210', 'net_debt', '100.0', '100.5']
    ]


def test_compare_ignores_the_order_of_rows() -> None:
    rows = tables.parse_csv(OLD)
    assert all(part.empty for part in tables.compare(rows, rows[::-1], tables.KEYS['debt']))


def test_markdown_counts_what_it_leaves_out() -> None:
    lines = tables.to_markdown(pandas.DataFrame({'name': ['a|b'] * (tables.CHANGES_SHOWN + 3)}))
    assert '| a\\|b |' in lines
    assert '… and 3 more' in lines
