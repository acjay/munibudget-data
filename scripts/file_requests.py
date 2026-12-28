"""The files that a person is asked to download, and the ones that they have sent.

The list is data/manual/file_requests.json, most wanted first. People see it on the gateway's page /submit/, and send
the files there (r2-gateway/README.md, "The file submission page").

  python3 -I scripts/file_requests.py publish         shows the page the list as it is in this folder
  python3 -I scripts/file_requests.py list            prints what was sent and not dealt with yet
  python3 -I scripts/file_requests.py fetch <folder>  downloads those files, each to <folder>/<upload ID>/<file name>
  python3 -I scripts/file_requests.py places          writes the page's list of towns and counties

`list` also gives each file's `label`, which says what it is. A label is a model's guess unless its `source` is
"person", so look at the file before relying on it.

After dealing with an upload, add its ID to `handled_uploads`, set its request's `status` to "finished" (or to
"unavailable" if the file is not online), and publish. A request that stays "wanted" is asked for again, so say in its
`hint` what was wrong with the file that was sent.

R2_GATEWAY_URL holds the gateway's address, as for r2.py.
"""

import csv
import json
import re
import sys
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, ConfigDict

sys.path.insert(0, str(Path(__file__).parent))
import r2

LIST_FILE = Path(__file__).parents[1] / 'data/manual/file_requests.json'

# The places that a file can be from, for the page and for the model that identifies files. The gateway is built from its
# own folder alone, so it needs a copy of the names in municipalities.csv.
TOWNS_FILE = Path(__file__).parents[1] / 'data/tidy/municipalities.csv'
PLACES_FILE = Path(__file__).parents[1] / 'r2-gateway/public/submit/places.json'

# The parts of an upload's key that become a path here. The gateway makes only such keys, but a file can also be put in
# the bucket by hand.
SAFE_NAME = re.compile(r'[A-Za-z0-9_][A-Za-z0-9._ -]*')


class FileRequest(BaseModel):
    """One file wanted. `fileRequestSchema` in r2-gateway/src/schemas.ts explains the fields."""

    model_config = ConfigDict(extra='forbid')

    id: str
    town_code: str
    town: str
    county: str
    document: str
    link: str
    is_direct_link: bool
    list_link: str | None = None
    hint: str | None = None
    is_optional: bool = False
    status: Literal['wanted', 'finished', 'unavailable']


class RequestList(BaseModel):
    """What LIST_FILE holds."""

    model_config = ConfigDict(extra='forbid')

    requests: list[FileRequest]
    handled_uploads: list[str]


class Label(BaseModel):
    """What a file is. `labelSchema` in r2-gateway/src/schemas.ts explains the fields."""

    source: Literal['model', 'person']
    town_code: str | None
    kind: str
    year: int | None
    is_sure: bool


class Upload(BaseModel):
    """A file that a person sent, or their report that one is not there. `file_name` and `note` are untrusted text."""

    id: str
    key: str
    kind: Literal['file', 'missing']

    # The request it answers, or '' if it was sent as any other file. `shown_request_id` was on screen at the time.
    request_id: str
    shown_request_id: str
    file_name: str
    note: str
    size: int
    uploaded: str
    sha256: str | None
    is_handled: bool
    label: Label | None = None

    # The request that it answers according to its label, which can differ from `request_id`.
    answers: str | None = None


def read_list() -> RequestList:
    """The list in this folder. Raises ValidationError if it is not valid."""
    return RequestList.model_validate_json(LIST_FILE.read_text())


def make_places() -> str:
    """The contents of PLACES_FILE: each county, with the code that ends in 00, followed by its municipalities."""
    with TOWNS_FILE.open() as file:
        towns = sorted(csv.DictReader(file), key=lambda town: town['muni_code'])

    counties = {town['muni_code'][:2] + '00': town['county'] for town in towns}
    places = [{'code': code, 'name': f'{county} County', 'county': county} for code, county in counties.items()]
    places += [{'code': town['muni_code'], 'name': town['name'], 'county': town['county']} for town in towns]

    # One place to a line, spaced as Prettier would.
    texts = [json.dumps(place, ensure_ascii=False) for place in sorted(places, key=lambda place: place['code'])]
    lines = [f'{{ {text[1:-1]} }}' for text in texts]
    return '[\n  ' + ',\n  '.join(lines) + '\n]\n'


def publish() -> None:
    """Replaces the list that the page shows. The gateway checks it again and refuses one that is not valid."""
    contents = LIST_FILE.read_bytes()
    RequestList.model_validate_json(contents)
    headers = {'Content-Type': 'application/json'}
    answer = r2._json('PUT', '/submissions/requests', {}, lambda: contents, headers)
    print(f'{answer["requests"]} requests published')


def read_new_uploads() -> list[Upload]:
    """The uploads that the published list does not name as dealt with, oldest first."""
    answer = r2._json('GET', '/submissions', {})
    uploads = [Upload.model_validate(upload) for upload in answer['uploads']]
    return [upload for upload in uploads if not upload.is_handled]


def local_path(folder: Path, upload: Upload) -> Path:
    """Where `fetch` puts an upload. Raises ValueError if its key could lead outside the folder."""
    _, _, *names = upload.key.split('/')
    if len(names) != 2 or not all(SAFE_NAME.fullmatch(name) for name in names):
        raise ValueError(f'Unexpected key {upload.key!r}')

    return folder.joinpath(*names)


def fetch(folder: Path) -> None:
    """Downloads each new file that is not in the folder yet, checking its hash."""
    for upload in read_new_uploads():
        if upload.kind == 'missing':
            continue

        path = local_path(folder, upload)
        if path.exists():
            continue

        path.parent.mkdir(parents=True, exist_ok=True)
        sha256 = r2.get('staging', upload.key, str(path))
        if upload.sha256 not in (None, sha256):
            path.unlink()
            raise ValueError(f'{upload.key} arrived damaged')

        print(path)


def main(arguments: list[str]) -> None:
    match arguments:
        case ['publish']:
            publish()
        case ['list']:
            for upload in read_new_uploads():
                fields = upload.model_dump(
                    include={'id', 'kind', 'request_id', 'shown_request_id', 'file_name', 'note', 'label', 'answers'}
                )
                print(json.dumps(fields, ensure_ascii=False))
        case ['fetch', folder]:
            fetch(Path(folder))
        case ['places']:
            PLACES_FILE.write_text(make_places())
        case _:
            sys.exit(__doc__)


if __name__ == '__main__':
    main(sys.argv[1:])
