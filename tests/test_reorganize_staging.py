"""Tests of how staged files become sources. Run with: python3 -m pytest tests"""

import hashlib
import sys
import zipfile
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / 'scripts'))
import reorganize_staging
from reorganize_staging import describe, is_inside_zip, read_only_file, read_towns, town_scope


@pytest.fixture(autouse=True)
def sample_towns(monkeypatch: pytest.MonkeyPatch) -> None:
    """Reads a few towns from tests/data/, as the whole table is not in git."""
    monkeypatch.setattr(reorganize_staging, 'TIDY', Path(__file__).resolve().parent / 'data')


DOCUMENTS = {
    'town_metuchen/2020/301-2020-adopted-budget__pdf_2020_Adopted_Budget__pdf_37.12_MB.pdf': (
        'budget_pdf_key_figures',
        '2020',
    ),
    'town_sayreville/2021/2021-ADS.pdf': ('debt', '2022'),
}


@pytest.mark.parametrize(
    ('path', 'source_id', 'towns'),
    [
        (
            'nj_taxation/abstract_of_ratables/CapeMay2024.xlsx',
            'nj-taxation/abstract-of-ratables/2024/cape-may',
            'county:05',
        ),
        (
            'nj_taxation/abstract_of_ratables/Middlesex2024.xlsx',
            'nj-taxation/abstract-of-ratables/2024/middlesex',
            'county:12',
        ),
        ('dlgs/property_tax/2016aidcaluclator.xls', 'nj-dlgs/state-aid-calculator/2016/statewide', 'statewide'),
        (
            'dlgs/budgets/UFB%20Database%20-%20FINAL.xlsm',
            'nj-dlgs/user-friendly-budget-database/2026/statewide',
            'statewide',
        ),
        ('njdoe_stateaid/2122.zip', 'nj-doe/school-state-aid/2021-2022/statewide', 'statewide'),
        (
            'njdoe_ufb/3120_Metuchen/UFB_2025-26.pdf',
            'nj-doe/school-user-friendly-budget/2025-2026/metuchen',
            '1210',
        ),
        (
            next(iter(DOCUMENTS)),
            'metuchen-borough/municipal-budget/2020/2020-adopted-budget',
            '1210',
        ),
        # The year is the one the table read in the document, not the one in its name.
        ('town_sayreville/2021/2021-ADS.pdf', 'sayreville-borough/annual-debt-statement/2022/2021-ads', '1219'),
        # The first four digits are the town's code, not a year.
        (
            'saved/36/Scotch Plains/2016_certifiedadoptbudget_2024.pdf',
            'scotch-plains-township/municipal-budget/2024/2016-certifiedadoptbudget-2024',
            '2016',
        ),
        (
            'saved/36/Scotch Plains/2025_ADS_Template.xlsm',
            'scotch-plains-township/annual-debt-statement/2025/2025-ads-template',
            '2016',
        ),
        (
            'saved/36/Montclair/2025-afs-montclair.pdf',
            'montclair-township/annual-financial-statement/2025/2025-afs-montclair',
            '0713',
        ),
        (
            'saved/12/2025 Budget Data Sheet.pdf',
            'spotswood-borough/municipal-budget/2025/2025-introduced-budget-data-sheet',
            '1224',
        ),
        ('saved/54/2025-Voorhees-Audit.pdf', 'voorhees-township/audit/2025/2025-voorhees-audit', '0434'),
        ('saved/77/Secaucus - 2024 audit.pdf', 'secaucus-town/audit/2024/2024-audit', '0909'),
        ('saved/62/P21957974.pdf', 'newark-city/municipal-budget/2025/2025-adopted-budget', '0714'),
        (
            'saved/62/2025 Audit Report (PDF).pdf',
            'hamilton-township-mercer/audit/2025/2025-audit',
            '1103',
        ),
        (
            'saved/80/Chester Borough - 2025 adopted budget.pdf',
            'chester-borough/municipal-budget/2025/2025-adopted-budget',
            '1406',
        ),
        (
            'saved/74/North Hanover - 2025 annual debt statement.pdf',
            'north-hanover-township/annual-debt-statement/2025/2025-annual-debt-statement',
            '0326',
        ),
        ('saved/84/Watchung - 2025 audit.pdf', 'watchung-borough/audit/2025/2025-audit', '1821'),
    ],
)
def test_describe(path: str, source_id: str, towns: str) -> None:
    source = describe(path, DOCUMENTS, *read_towns())
    assert (source.id, source.towns) == (source_id, towns)


def test_describe_refuses_an_unknown_file() -> None:
    with pytest.raises(ValueError, match='No rule'):
        describe('somewhere/else.pdf', {}, *read_towns())


def test_towns_that_share_a_name_need_their_form() -> None:
    towns, _ = read_towns()
    assert towns['chatham-borough'][0] == '1404'
    assert towns['chatham-township'][0] == '1405'
    assert 'chatham' not in towns


@pytest.mark.parametrize(
    ('path', 'scope'),
    [
        ('town_x/Archive.aspx__Annual_Debt_Statement__2c03e7f4.pdf', 'annual-debt-statement'),
        ('town_x/file__pdf_2020_Adopted_Municipal_Budget__pdf_1.14_MB.pdf', '2020-adopted-municipal-budget'),
        ('town_x/2026-Adopted-Budget__file.pdf', '2026-adopted-budget'),
    ],
)
def test_town_scope(path: str, scope: str) -> None:
    assert town_scope(path)[0] == scope


BOT_CHECKED_URL = 'https://www.teterboronj.org/budget/file'


def test_a_bot_checked_website_is_not_requested_again(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    path = 'town_teterboro/2025/2025_Adopted_Budget.pdf'
    download = tmp_path / 'data/raw' / path
    download.parent.mkdir(parents=True)
    download.write_bytes(b'%PDF-')
    sha256 = hashlib.sha256(b'%PDF-').hexdigest()
    stored = []

    def refuse_request(url: str, destination: str) -> None:
        raise AssertionError(f'{url} was requested')

    monkeypatch.setattr(reorganize_staging, 'ROOT', tmp_path)
    monkeypatch.setattr(reorganize_staging, 'fetch_original', refuse_request)
    monkeypatch.setattr(reorganize_staging.r2, 'put', lambda source, key, media_type: stored.append(key))

    row = {'url': BOT_CHECKED_URL, 'sha256': sha256}
    result = reorganize_staging.store_new_file(path, row, 'application/pdf')
    assert stored == [f'files/{sha256}.pdf']
    assert result.outcome == 'skipped'
    assert reorganize_staging.copy_origin(row, result) == 'fetched'

    with pytest.raises(ValueError, match='not the hash in the manifest'):
        reorganize_staging.store_new_file(path, {'url': BOT_CHECKED_URL, 'sha256': 'other'}, 'application/pdf')


def test_a_file_given_to_the_session_is_stored_without_a_request(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    path = 'saved/77/Secaucus - 2024 audit.pdf'
    copy = tmp_path / 'data/raw' / path
    copy.parent.mkdir(parents=True)
    copy.write_bytes(b'%PDF-')
    sha256 = hashlib.sha256(b'%PDF-').hexdigest()
    stored = []

    def refuse_request(url: str, destination: str) -> None:
        raise AssertionError(f'{url} was requested')

    monkeypatch.setattr(reorganize_staging, 'ROOT', tmp_path)
    monkeypatch.setattr(reorganize_staging, 'fetch_original', refuse_request)
    monkeypatch.setattr(reorganize_staging.r2, 'put', lambda source, key, media_type: stored.append(key))

    row = {'url': 'https://secaucusnj.gov/audit/file', 'sha256': sha256}
    result = reorganize_staging.store_new_file(path, row, 'application/pdf')
    assert stored == [f'files/{sha256}.pdf']
    assert result.outcome == 'saved'


def test_a_bot_checked_website_needs_an_earlier_download(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(reorganize_staging, 'ROOT', tmp_path)
    with pytest.raises(ValueError, match='no earlier download'):
        reorganize_staging.store_new_file('missing.pdf', {'url': BOT_CHECKED_URL, 'sha256': ''}, 'application/pdf')


@pytest.mark.parametrize(
    ('path', 'url', 'expected'),
    [
        ('town_clementon/2026/2026_Introduced_Budget.pdf', 'https://example.org/budget_2026.zip', True),
        ('njdoe_tges/2017_TGES.zip', 'https://example.org/2017_TGES.zip', False),
        ('town_metuchen/2025/budget.pdf', 'https://example.org/budget.pdf', False),
    ],
)
def test_is_inside_zip(path: str, url: str, expected: bool) -> None:
    assert is_inside_zip(path, url) is expected


def test_read_only_file(tmp_path: Path) -> None:
    archive = tmp_path / 'budget.zip'
    with zipfile.ZipFile(archive, 'w') as opened:
        opened.writestr('budget.pdf', b'the budget')

    assert read_only_file(str(archive)) == b'the budget'

    with zipfile.ZipFile(archive, 'a') as opened:
        opened.writestr('notes.txt', b'something else')

    with pytest.raises(ValueError, match='2 files'):
        read_only_file(str(archive))
