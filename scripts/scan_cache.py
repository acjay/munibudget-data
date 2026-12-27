"""The stored text of scans that were read before, so that a scan is read again only if something that decides its text
has changed.

A text is stored under a key made from everything that decides it: the scan's own bytes, the settings that it is read
with, the reading script, and the versions of the programs and libraries that do the reading (`ScanInputs`). A change to
any of them gives another key, so a stored text is never out of date, and nothing has to be cleared.

Texts are stored in two places: a folder of the working data, and `derived/scan-text/` in R2, which a new machine starts
from. Without R2_GATEWAY_URL, only the folder is used.
"""

import hashlib
import json
import os
import tempfile
from collections.abc import Callable
from dataclasses import asdict, dataclass
from pathlib import Path

import r2

# Set to read every scan again, and to check that the text is the one stored. `rebuild.py --reread-scans` sets it.
REREAD_VARIABLE = 'REREAD_SCANS'

FOLDER = Path('data/interim/scan_text')
R2_FOLDER = 'derived/scan-text'

NOT_FOUND = 404


@dataclass(frozen=True)
class ScanInputs:
    """Everything that decides the text read from a scan."""

    scan_sha256: str

    # The options of 59_read_scanned_budget.py.
    turn: int
    is_shaded: bool
    is_reduced: bool

    reader_sha256: str

    # The version of each program and library that takes part, by name.
    versions: dict[str, str]

    def key(self) -> str:
        return hashlib.sha256(json.dumps(asdict(self), sort_keys=True).encode()).hexdigest()


def find_text(key: str) -> str | None:
    """The stored text, from the folder or else from R2. None if there is none."""
    path = FOLDER / f'{key}.txt'
    if path.exists():
        return path.read_text()

    if 'R2_GATEWAY_URL' not in os.environ:
        return None

    FOLDER.mkdir(parents=True, exist_ok=True)
    try:
        r2.get('data', f'{R2_FOLDER}/{key}.txt', str(path))
    except r2.GatewayError as error:
        if error.status != NOT_FOUND:
            raise

        return None

    return path.read_text()


def store_text(key: str, text: str) -> None:
    """Store a text in the folder, and in R2 if its address is set."""
    FOLDER.mkdir(parents=True, exist_ok=True)
    path = FOLDER / f'{key}.txt'

    # Written under another name first, so that a run that is stopped never leaves half a text under the key.
    with tempfile.NamedTemporaryFile('w', dir=FOLDER, suffix='.part', delete=False) as file:
        file.write(text)
    os.replace(file.name, path)

    if 'R2_GATEWAY_URL' in os.environ:
        r2.put(str(path), f'{R2_FOLDER}/{key}.txt', 'text/plain; charset=utf-8')


def text_of(inputs: ScanInputs, read: Callable[[], str]) -> tuple[str, bool]:
    """The scan's text, and whether it was read now rather than found.

    `read` reads the scan, and is called only if its text is not stored, or if REREAD_SCANS is set. Raises ValueError if a
    scan that is read again gives another text than the stored one, because then `ScanInputs` has missed something.
    """
    key = inputs.key()
    stored = find_text(key)
    should_reread = bool(os.environ.get(REREAD_VARIABLE))
    if stored is not None and not should_reread:
        return stored, False

    text = read()
    if stored is None:
        store_text(key, text)
    elif text != stored:
        raise ValueError(f'the scan {inputs.scan_sha256} was read again, and its text differs from the stored {key}')

    return text, True
