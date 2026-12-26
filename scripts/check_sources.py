"""Check that every version in every source record is stored in munibudget-data.

  python3 -I scripts/check_sources.py

It reads all of sources/, lists the stored files through the R2 gateway, and compares each version's
size and SHA-256 (which R2 computed itself when it stored the file). It also checks that every row of
sources/staging-paths.csv names a record that has the row's file. It exits with an error that lists
what is wrong, if anything is.
"""

import csv
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import r2
from source_records import SOURCES, read_records


def main() -> None:
    stored = {item['sha256']: item for item in r2.list_objects('data', 'files/')}
    hashes_by_id: dict[str, set[str]] = {}
    problems: list[str] = []
    for record in read_records():
        hashes_by_id[record.id] = {version.sha256 for version in record.versions}
        for version in record.versions:
            item = stored.get(version.sha256)
            if item is None:
                problems.append(f'{record.id}: {version.sha256} is not stored')
            elif item['size'] != version.bytes or not item['key'].startswith(f'files/{version.sha256}.'):
                problems.append(f'{record.id}: {item["key"]} has {item["size"]} bytes, not {version.bytes}')

    with open(SOURCES / 'staging-paths.csv', newline='') as file:
        for row in csv.DictReader(file):
            if row['sha256'] not in hashes_by_id.get(row['source_id'], set()):
                problems.append(f'{row["staged_path"]}: {row["source_id"]} does not have its file')

    recorded = set().union(*hashes_by_id.values())
    problems += [
        f'{item["key"]}: stored, but in no record' for sha256, item in stored.items() if sha256 not in recorded
    ]
    if problems:
        sys.exit('\n'.join([*problems, f'{len(problems)} problems']))

    size = sum(stored[sha256]['size'] for sha256 in recorded)
    print(f'OK: {len(hashes_by_id)} records, {len(recorded)} stored files, {size / 1e9:.2f} GB')


if __name__ == '__main__':
    main()
