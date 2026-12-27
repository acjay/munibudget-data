"""JSON files that are stored in R2, gzipped, with an index in git of the current version of each.

`site_files.py` and `source_files.py` keep their files this way. A file is stored at
tables/site_files/<name>/<sha256>.json.gz, which the gateway lets anyone read (r2-gateway/README.md). Old versions stay
there, so an older index still gives the files it was committed with.

`describe` gives a file's entry in the index, `store_all` uploads files, and `download_all` gets them back. A download
that does not match its entry raises ValueError.
"""

import gzip
import hashlib
import os
import subprocess
import sys
import tempfile
from collections.abc import Iterable
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path, PurePosixPath
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field, StringConstraints
from pydantic.alias_generators import to_camel

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import r2

ROOT = Path(__file__).resolve().parent.parent

TRANSFERS_AT_ONCE = 8

Sha256 = Annotated[str, StringConstraints(pattern=r'^[0-9a-f]{64}$')]


class StoredFile(BaseModel):
    """The current version of one file, as an index lists it."""

    model_config = ConfigDict(alias_generator=to_camel, populate_by_name=True, extra='forbid')

    # What the file is called in the index. Its last part, without ".json", is the name it is stored under.
    path: Annotated[str, StringConstraints(pattern=r'^(?:[\w-]+/)+[\w-]+\.json$')]

    # The hash and size of the stored, compressed file, then the hash of the JSON inside it.
    sha256: Sha256
    bytes: int = Field(ge=0)
    json_sha256: Sha256

    @property
    def key(self) -> str:
        return f'tables/site_files/{PurePosixPath(self.path).stem}/{self.sha256}.json.gz'


def describe[Version: StoredFile](version_type: type[Version], path: str, content: bytes) -> tuple[Version, bytes]:
    """A file's index entry, and its compressed content."""
    # Without a time in the header, the same file compresses to the same bytes.
    compressed = gzip.compress(content, mtime=0)
    version = version_type(
        path=path,
        sha256=hashlib.sha256(compressed).hexdigest(),
        bytes=len(compressed),
        json_sha256=hashlib.sha256(content).hexdigest(),
    )

    return version, compressed


def store(version: StoredFile, compressed: bytes) -> None:
    """Upload one version, unless it is stored already."""
    with tempfile.NamedTemporaryFile() as file:
        file.write(compressed)
        file.flush()
        print(f'{r2.put(file.name, version.key, "application/gzip")} {version.key}')


def store_all(items: Iterable[tuple[StoredFile, bytes]]) -> None:
    """Upload several versions, each with its compressed content."""
    with ThreadPoolExecutor(TRANSFERS_AT_ONCE) as pool:
        list(pool.map(lambda item: store(*item), items))


def download(version: StoredFile) -> bytes:
    """A stored version's content. Raises ValueError if it is not the one in the index."""
    with tempfile.NamedTemporaryFile() as file:
        sha256 = r2.get('data', version.key, file.name)
        if sha256 != version.sha256:
            raise ValueError(f'{version.key} does not match the index')

        content = gzip.decompress(Path(file.name).read_bytes())

    if hashlib.sha256(content).hexdigest() != version.json_sha256:
        raise ValueError(f'{version.key} does not match the index')

    return content


def download_all(versions: Iterable[StoredFile]) -> dict[str, bytes]:
    """The contents of several stored versions, by path."""
    versions = list(versions)
    with ThreadPoolExecutor(TRANSFERS_AT_ONCE) as pool:
        return dict(zip([version.path for version in versions], pool.map(download, versions), strict=True))


def git(*words: str) -> bytes:
    """What a git command prints. Raises CalledProcessError if it fails."""
    return subprocess.run(['git', *words], cwd=ROOT, check=True, capture_output=True).stdout
