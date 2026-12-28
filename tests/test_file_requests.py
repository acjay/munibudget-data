"""Tests of file_requests.py, and of the list that it publishes."""

import csv
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from file_requests import PLACES_FILE, Upload, local_path, make_places, read_list


def upload(key: str) -> Upload:
    texts = dict.fromkeys(('id', 'request_id', 'shown_request_id', 'file_name', 'note', 'uploaded'), '')
    return Upload(key=key, kind='file', size=1, sha256=None, is_handled=False, **texts)


def test_the_requests_are_different_and_name_real_places() -> None:
    requests = read_list().requests
    assert len({request.id for request in requests}) == len(requests)

    with open(ROOT / 'data/tidy/municipalities.csv') as file:
        towns = {row['muni_code']: row for row in csv.DictReader(file)}
    for request in requests:
        # A county's own code ends in 00. No town's does.
        if request.town_code.endswith('00'):
            assert request.town == f'{request.county} County'
            assert request.county == towns[f'{request.town_code[:2]}01']['county']
            continue

        row = towns[request.town_code]
        assert row['name'].startswith(request.town) and row['county'] == request.county


def test_the_page_has_every_town_and_county() -> None:
    places = PLACES_FILE.read_text()
    assert places == make_places(), 'Run python3 -I scripts/file_requests.py places'
    assert places.count('"code"') == 564 + 21


def test_optional_requests_come_last() -> None:
    order = [request.is_optional for request in read_list().requests]
    assert order == sorted(order)


def test_where_an_upload_goes() -> None:
    path = local_path(Path('new'), upload('incoming/any/20261228T020000Z-0a1b2c3d/2025 budget.pdf'))
    assert path == Path('new/20261228T020000Z-0a1b2c3d/2025 budget.pdf')


@pytest.mark.parametrize(
    'key', ['incoming/any/../x.pdf', 'incoming/any/a/b/c.pdf', 'incoming/any', 'incoming/any/a/..']
)
def test_a_key_that_could_lead_elsewhere_is_refused(key: str) -> None:
    with pytest.raises(ValueError, match='Unexpected key'):
        local_path(Path('new'), upload(key))
