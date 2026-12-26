"""Source records: one JSON file per source, at sources/<publisher>/<series>/<year>/<scope>.json.

`SourceRecord` is the schema, from "Source records" in the plan
(https://github.com/acjay/munibudget/blob/main/docs/data-pipeline.md). `write_record` saves one, and
`read_records` reads them all, raising pydantic.ValidationError on a file that does not match.
"""

import datetime
import os
from collections.abc import Iterator
from pathlib import Path
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, StringConstraints
from pydantic.alias_generators import to_camel

SOURCES = Path(__file__).resolve().parent.parent / 'sources'

Sha256 = Annotated[str, StringConstraints(pattern=r'^[0-9a-f]{64}$')]
SourceId = Annotated[str, StringConstraints(pattern=r'^[a-z0-9-]+/[a-z0-9-]+/\d{4}(?:-\d{4})?/[a-z0-9-]+$')]

# "statewide", a county by its two-digit code, or towns by their four-digit DLGS codes, separated by commas.
Towns = Annotated[str, StringConstraints(pattern=r'^(?:statewide|county:\d{2}|\d{4}(?:,\d{4})*)$')]

# How a version was obtained. The plan explains each one.
Origin = Literal['fetched', 'staged', 'saved', 'request']


class Record(BaseModel):
    """The settings every part of a record shares: camelCase in the JSON, and no unknown fields."""

    model_config = ConfigDict(alias_generator=to_camel, populate_by_name=True, extra='forbid')


class Covers(Record):
    """What a source is about. A school or fiscal year is written with both its years, as 2024-2025."""

    year: Annotated[str, StringConstraints(pattern=r'^\d{4}(?:-\d{4})?$')]
    towns: Towns


class Version(Record):
    """One set of bytes a source has had. The file is stored at files/<sha256>.<extension>."""

    sha256: Sha256
    bytes: int = Field(ge=0)
    media_type: str

    # A date alone where the download session recorded no time.
    retrieved_at: datetime.datetime | datetime.date
    etag: str | None = None
    last_modified: datetime.datetime | None = None
    origin: Origin


class SourceRecord(Record):
    """One source, and every version of it that the project holds, oldest first."""

    id: SourceId
    title: str
    publisher: str
    covers: Covers
    original_url: str

    # Other addresses that gave the same bytes.
    also_at: list[str] = []
    found_at: str | None = None

    # The date the original was found to be gone (HTTP 404 or 410).
    original_unavailable: datetime.date | None = None
    recipe: str
    versions: list[Version] = Field(min_length=1)


def write_record(record: SourceRecord) -> None:
    """Save a record at the path its id gives, leaving out empty fields."""
    path = SOURCES / f'{record.id}.json'
    os.makedirs(path.parent, exist_ok=True)
    text = record.model_dump_json(by_alias=True, exclude_none=True, exclude_defaults=True, indent=2)
    path.write_text(text + '\n')


def read_records() -> Iterator[SourceRecord]:
    """Yield every record, checking that each one is at the path its id gives."""
    for path in sorted(SOURCES.rglob('*.json')):
        record = SourceRecord.model_validate_json(path.read_text())
        if path != SOURCES / f'{record.id}.json':
            raise ValueError(f'{path} has the id {record.id}')

        yield record
