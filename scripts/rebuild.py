"""Rebuild every derived table from the originals stored in R2, and compare them with tables/index.json.

  python3 -I scripts/rebuild.py <folder>

It downloads the originals (about 4 GB) and the text read from scanned documents to the folder, runs the
scripts in `STEPS` there, and prints how each table compares. It exits with an error if any differs, or
if a step fails. The repository's own data/ is not touched.

A second run with the same folder starts from the originals already there, and builds everything again.
"""

import csv
import hashlib
import os
import subprocess
import sys
from concurrent.futures import Future, ThreadPoolExecutor
from pathlib import Path
from typing import NamedTuple

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import r2
from source_records import SOURCES

import tables

SCRIPTS = Path(__file__).resolve().parent

# Text read from scanned documents by the download session. It is still only in staging.
STAGED_DATA = '2026-12/'
STAGED_OCR = f'{STAGED_DATA}interim/ocr/'

DOWNLOADS_AT_ONCE = 8

# The larger steps hold a few GB of tables in memory each.
STEPS_AT_ONCE = 4

# Where in a MOD-IV zip the tax list itself is.
MODIV_PATTERN = '*.txt'


class Step(NamedTuple):
    """One script, and the steps whose results it reads."""

    script: str
    needs: list[str]

    # The script is run once for each argument, at the same time. None means once, with no argument.
    arguments: list[str] | None = None


STEPS = {
    'municipalities': Step('10_build_municipalities.py', []),
    'modiv': Step('12_modiv_aggregate.py', [], [str(year) for year in range(2021, 2027)]),
    'taxes': Step('13_tax_tables.py', ['municipalities']),
    'ratables': Step('14_class_ratables_avgres.py', ['modiv', 'taxes']),
    'budget database': Step('15_ufb_extract.py', []),
    'budgets': Step('16_ufb_tidy.py', ['municipalities', 'budget database']),
    'demographics': Step('17_demographics.py', ['municipalities']),
    'school reports': Step('18_spr_extract.py', [], [f'{year}-{year + 1}' for year in range(2016, 2025)]),
    'schools': Step('19_school_tables.py', ['municipalities', 'school reports']),
    'state aid': Step('20_state_aid_calculators.py', ['municipalities']),
    'state context': Step('21_state_context.py', ['ratables', 'demographics', 'schools', 'state aid']),
    'housing': Step('22_housing_units_parcels.py', ['ratables', 'demographics']),
    'shore towns': Step('23_tier6_rule.py', ['demographics']),
    'budget documents': Step('31_budget_pdf_key_figures.py', []),
    'debt statements': Step('32_ads_debt.py', ['budgets']),
    'service providers': Step('33_service_providers.py', ['taxes', 'budgets', 'schools']),
    'spending outside the general budget': Step('35_outside_general_budget.py', ['service providers']),
}


def restore(folder: Path) -> None:
    """Download each original to the path the scripts expect, unless it is already there."""

    def restore_original(row: dict[str, str]) -> None:
        path = folder / 'data/raw' / row['staged_path']
        if path.exists() and r2.sha256_of(path) == row['sha256']:
            return

        path.parent.mkdir(parents=True, exist_ok=True)
        sha256 = r2.get('data', f'files/{row["sha256"]}{path.suffix.lower()}', str(path))
        if sha256 != row['sha256']:
            raise ValueError(f'{path} does not match its record')

    def restore_text(item: dict) -> None:
        path = folder / 'data' / item['key'].removeprefix(STAGED_DATA)
        if path.exists() and path.stat().st_size == item['size']:
            return

        path.parent.mkdir(parents=True, exist_ok=True)
        r2.get('staging', item['key'], str(path))

    with open(SOURCES / 'staging-paths.csv', newline='') as file:
        rows = list(csv.DictReader(file))

    # Single page readings are left out: the scripts read only whole documents.
    texts = [item for item in r2.list_objects('staging', STAGED_OCR) if '/_pages/' not in item['key']]
    with ThreadPoolExecutor(DOWNLOADS_AT_ONCE) as pool:
        list(pool.map(restore_original, rows))
        list(pool.map(restore_text, texts))


def run_script(folder: Path, script: str, argument: str | None) -> None:
    """Run one script in the folder, with its output in a log there. Raises an error if it fails."""
    command = [sys.executable, '-I', str(SCRIPTS / script), *([argument] if argument else [])]
    label = '-'.join([script.removesuffix('.py'), *([argument] if argument else [])])
    log_path = folder / 'logs' / f'{label}.log'
    with open(log_path, 'w') as log:
        if script == STEPS['modiv'].script:
            archive = folder / f'data/raw/nj_taxation/modiv/modiv-{argument}.zip'
            with subprocess.Popen(['unzip', '-p', str(archive), MODIV_PATTERN], stdout=subprocess.PIPE) as unzip:
                result = subprocess.run(
                    command, cwd=folder, stdin=unzip.stdout, stdout=log, stderr=subprocess.STDOUT, check=False
                )
            has_failed = result.returncode != 0 or unzip.returncode != 0
        else:
            result = subprocess.run(command, cwd=folder, stdout=log, stderr=subprocess.STDOUT, check=False)
            has_failed = result.returncode != 0

    if has_failed:
        raise RuntimeError(f'{label} failed: see {log_path}')

    print(f'ran {label}', flush=True)


def run_steps(folder: Path) -> None:
    """Run every step, each as soon as those it needs are done."""
    for name in ('data/tidy', 'data/interim', 'docs', 'logs'):
        (folder / name).mkdir(parents=True, exist_ok=True)

    # Some scripts add to a table that is already there, so start without any.
    for path in (folder / 'data/tidy').glob('*.csv'):
        path.unlink()

    finished: dict[str, Future[None]] = {}

    # The pools close in reverse order, and the workers must stay open until every step has finished.
    with (
        ThreadPoolExecutor(STEPS_AT_ONCE) as workers,
        ThreadPoolExecutor(len(STEPS)) as coordinators,
    ):

        def run_step(step: Step) -> None:
            for need in step.needs:
                finished[need].result()

            list(workers.map(lambda argument: run_script(folder, step.script, argument), step.arguments or [None]))

        # STEPS lists each step after the ones it needs, so those are always submitted first.
        for name, step in STEPS.items():
            finished[name] = coordinators.submit(run_step, step)

    failures = [str(error) for future in finished.values() if (error := future.exception())]
    if failures:
        sys.exit('\n'.join(sorted(set(failures))))


def compare_tables(folder: Path) -> bool:
    """Print how each rebuilt table compares with the index. True if all are the same."""
    index = tables.read_index().by_file()
    rebuilt = {path.name: path for path in (folder / 'data/tidy').glob('*.csv')}
    are_same = True
    for file_name in sorted(index.keys() | rebuilt.keys()):
        if file_name not in rebuilt or file_name not in index:
            print(f'{file_name}: {"not rebuilt" if file_name in index else "not in the index"}')
            are_same = False
            continue

        content = rebuilt[file_name].read_bytes()
        version = index[file_name]
        if hashlib.sha256(content).hexdigest() == version.csv_sha256:
            print(f'{file_name}: the same')
            continue

        are_same = False
        old = tables.parse_csv(tables.download(version))
        changes = tables.compare(old, tables.parse_csv(content), tables.KEYS[version.table])
        counts = (
            f'{len(changes.added)} rows added, {len(changes.removed)} removed, {len(changes.changed)} cells changed'
        )
        print(f'{file_name}: DIFFERENT: {counts}')
        for rows in changes:
            if len(rows):
                print(rows.head(3).to_string())

    return are_same


def main() -> None:
    if len(sys.argv) != 2:
        sys.exit(__doc__)

    folder = Path(sys.argv[1]).resolve()
    restore(folder)
    run_steps(folder)
    if not compare_tables(folder):
        sys.exit(1)


if __name__ == '__main__':
    main()
