"""Reads one town's own documents, as listed in town_documents.py, into data/interim/munibudget/.

  python3 -I scripts/75_read_town_documents.py <town code>

Run it in a folder made by rebuild.py, which has the documents in data/raw/. It runs, for each document, the script that
reads its kind: 59 to 61 for a budget, 67 for a surplus statement and 68 for the debt statements. It writes, for the
assembler (70_munibudget_assemble.py):

- `<town>_<year>_lines.json`, the lines of each budget;
- `surplus_<town>_<year>.json`, each surplus statement;
- `ads_<town code>.json`, all of the town's debt statements.

It stops if one of those scripts fails. Statements copied by eye are left to the assembler, and a budget copied by eye is
read from data/extractions/, or data/manual/copied_budgets/ if it is an older copy.
"""

import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from copied_budget import COPIED_BUDGETS
from covered_towns import read_covered_towns
from town_documents import COPIED_BY_EYE, TOWN_DOCUMENTS, CopiedBudget, RepeatedPages, Scan, document_name
from upright_scan import write_upright_copy

from extractions import Kind, extraction_path

SCRIPTS = Path(__file__).resolve().parent
RAW = Path('data/raw')
RESULTS = Path('data/interim/munibudget')
SCANS = Path('data/interim/scans')
UPRIGHT_COPIES = SCANS / 'upright'

# Woodbridge's surplus is in an audit for a fiscal year, laid out in its own way, which the assembler reads itself.
READ_BY_ASSEMBLER = '1225'


def run(script: str, *arguments: str | Path) -> None:
    """Run another script of this folder. Raises CalledProcessError if it fails."""
    subprocess.run([sys.executable, '-I', str(SCRIPTS / script), *map(str, arguments)], check=True)


def read_budget(name: str, year: int, budget: str | Scan | RepeatedPages | CopiedBudget) -> None:
    """Read one budget into its lines, by way of a text file if it is a scan, or from the file they were copied into."""
    repeated_pages = ()
    if isinstance(budget, Scan):
        path = budget.path
        readable = SCANS / f'{name}.txt'
        turn = ['--turn', str(budget.turn)] if budget.turn else []
        shaded = ['--shaded'] if budget.is_shaded else []
        reduced = ['--reduced'] if budget.is_reduced else []
        repeated_pages = budget.repeated_pages
        scan = RAW / path
        if budget.upside_down_pages:
            scan = UPRIGHT_COPIES / path
            write_upright_copy(RAW / path, scan, budget.upside_down_pages)

        found = extraction_path(name, Kind.CORRECTIONS)
        corrections = ['--corrections', found] if found else []
        run('59_read_scanned_budget.py', scan, readable, *turn, *shaded, *reduced, *corrections)
    elif isinstance(budget, RepeatedPages):
        path = budget.path
        readable = RAW / path
        repeated_pages = budget.pages
    elif isinstance(budget, CopiedBudget):
        path = budget.path
        readable = extraction_path(name, Kind.BUDGET) or COPIED_BUDGETS / f'{name}.csv'
    else:
        path = budget
        readable = RAW / path

    left_out = [f'--repeated-page={page}' for page in repeated_pages]
    unsorted_lines = RESULTS / f'{name}_raw.json'
    run('60_munibudget_lines.py', readable, str(year), unsorted_lines, *left_out)
    run('61_munibudget_build.py', unsorted_lines, RESULTS / f'{name}_lines.json', path)


def main() -> None:
    if len(sys.argv) != 2 or sys.argv[1] not in TOWN_DOCUMENTS:
        sys.exit(__doc__)

    code = sys.argv[1]
    documents = TOWN_DOCUMENTS[code]
    place = read_covered_towns('.')[code].place
    RESULTS.mkdir(parents=True, exist_ok=True)
    SCANS.mkdir(parents=True, exist_ok=True)

    for year in documents.budgets:
        read_budget(document_name(place, year), year, documents.budget_document(year))

    for year, path in documents.surplus.items():
        if path is not COPIED_BY_EYE and code != READ_BY_ASSEMBLER:
            run('67_afs_surplus.py', document_name(place, year), path, str(year))

    statements = [
        f'{document_name(place, year)}={path}'
        for year, path in documents.debt_statements.items()
        if path is not COPIED_BY_EYE
    ]
    if statements:
        run('68_ads_summary.py', RESULTS / f'ads_{code}.json', *statements)


if __name__ == '__main__':
    main()
