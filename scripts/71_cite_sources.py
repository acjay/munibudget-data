"""Names the source records behind the figures in `data/munibudget/*.json` and `data/counties/*.json`.

Beside each field that cites a document (`source`, `source_file`, `source_file_pattern` or `file`), it writes a
`sources` list: the id of each document's record in `sources/`, and the SHA-256 of the exact file that was read.
The existing fields and every figure stay as they are. Running it again replaces its own lists.

Most citations are a file's path, which `sources/staging-paths.csv` ties to a record. The ones in words, such as
"MOD-IV 2024 tax list", are covered by WORDED_CITATIONS. A citation that neither explains stops the script.

Usage:
  python3 -I scripts/71_cite_sources.py           write the lists
  python3 -I scripts/71_cite_sources.py --check   change nothing, and fail if a list is missing, out of date,
                                                  or names a record or file that does not exist
"""

import argparse
import csv
import json
import re
import sys
from collections.abc import Callable
from pathlib import Path
from urllib.parse import unquote

sys.path.insert(0, str(Path(__file__).parent))
from source_records import SOURCES, read_records

DATA = Path(__file__).parent.parent / 'data'

CITING_FIELDS = ('source', 'source_file', 'source_file_pattern', 'file')

# The start of a citation that is a file's path. A description may follow the path, in brackets.
RAW_FOLDER = 'data/raw/'
DESCRIPTION = re.compile(r' \((?=[A-Z])[^()]*(?:\([^()]*\)[^()]*)*\)$')

BUDGET_DATABASE = 'dlgs/budgets/UFB Database - FINAL.xlsm'
CENSUS_PATTERN = 'census_acs/2024/acsdt5y2024-<table>.dat'

Town = dict[str, object]


def abstract(town: Town, year: int) -> str:
    """The path of the Abstract of Ratables for the town's county."""
    return f'nj_taxation/abstract_of_ratables/{town["town"]["county"]}{year}.xlsx'


def budget_of_year(town: Town, year: int | str) -> list[str]:
    """The adopted budget that a summary's totals were read from."""
    if year == 'FY2021':
        return ['town_woodbridge/ADID315__Fiscal_Year_2021_Adopted_Budget_PDF.pdf']

    revenues = town['budget_revenues']
    block = revenues if revenues['year'] == year else revenues['other_years'][str(year)]

    return [block['source']]


def debt_statements(town: Town, year: int | None = None) -> list[str]:
    """The town's Annual Debt Statements: all of them, or the one for a year."""
    statements = town['debt_detail']['annual_debt_statements']

    return [
        statement['source_file'] for name, statement in statements.items() if year is None or name.endswith(f'_{year}')
    ]


# What each citation in words refers to: the pattern it matches, and the paths of the files it means. The functions
# take the town's file and the section that holds the citation. Each was checked against the documents: they
# show the town's figure.
WORDED_CITATIONS: list[tuple[str, Callable[[Town, dict], list[str]]]] = [
    (r'Census ACS B01003', lambda town, section: [CENSUS_PATTERN.replace('<table>', 'b01003')]),
    (r'Taxation Abstract, Net Valuation for County', lambda town, section: [abstract(town, section['year'])]),
    (r'NJ Division of Taxation, Abstract of Ratables, .*', lambda town, section: [abstract(town, section['year'])]),
    (r'Abstract of Ratables, .*', lambda town, section: [abstract(town, section['year'])]),
    (r'Taxation special-district list, .*', lambda town, section: [abstract(town, section['year'])]),
    (r'MOD-IV \d{4} tax list', lambda town, section: [f'nj_taxation/modiv/modiv-{section["year"]}.zip']),
    (r'County equalization table \S+\.xlsx;.*', lambda town, section: [equalization_table(section)]),
    (r'Taxation AvgTax2024\.pdf', lambda town, section: ['nj_taxation/avg_residential/AvgTax2024.pdf']),
    (
        r'Taxation average residential report 2024|same Taxation file',
        lambda town, section: ['nj_taxation/avg_residential/2024AvgResStat.pdf'],
    ),
    (
        r'Taxation general tax rates 2024|Taxation rate report 2024',
        lambda town, section: ['nj_taxation/general_tax_rates/2024taxrates.pdf'],
    ),
    (r'.*adopted[- ]budget PDF, state-format budget', lambda town, section: budget_of_year(town, section['year'])),
    (
        r"Annual Debt Statement(?: \d{4} .*|, as summarized in the audit)?|the town's debt summary, in its appendix .*",
        lambda town, section: debt_statements(town, section['year']),
    ),
    (
        r'Annual Debt Statements \(NJ DCA form\).*UFB-basis rows are given',
        lambda town, section: [*debt_statements(town), BUDGET_DATABASE],
    ),
    (
        r'Annual Financial Statement \(current fund surplus sheet\) or audit',
        lambda town, section: [statement['source_file'] for statement in section['statements']],
    ),
    (r'UFB, reported as .*', lambda town, section: [BUDGET_DATABASE]),
]


def equalization_table(section: dict) -> str:
    """The path of the county equalization table that a citation names."""
    name = re.search(r'(?P<file>\S+\.xlsx)', section['source'])['file']

    return f'nj_taxation/county_equalization/{name}'


def cited_paths(citation: str, town: Town, section: dict, known: set[str]) -> list[str]:
    """The paths of the files a citation means. Raises ValueError if it cannot tell."""
    path = DESCRIPTION.sub('', citation).removeprefix(RAW_FOLDER)
    if path in known:
        return [path]

    if path.startswith(CENSUS_PATTERN):
        # A figure names its own table. The whole section reads every table it holds, and the file of row labels.
        if 'table' in section:
            return [CENSUS_PATTERN.replace('<table>', section['table'].lower())]

        tables = [CENSUS_PATTERN.replace('<table>', table.lower()) for table in section['tables']]

        return [*tables, 'census_acs/2024/ACS2024_Table_Shells.xlsx']

    for pattern, paths in WORDED_CITATIONS:
        if re.fullmatch(pattern, citation):
            return paths(town, section)

    raise ValueError(f'{town["town"]["name"]}: no source is known for {citation!r}')


def with_sources(town: Town, sources_by_path: dict[str, dict[str, str]]) -> Town:
    """A copy of a town's file with a `sources` list after each citation, and nothing else changed."""

    def annotate(value: object) -> object:
        if isinstance(value, list):
            return [annotate(item) for item in value]

        if not isinstance(value, dict):
            return value

        annotated = {}
        for name, content in value.items():
            if name == 'sources':
                continue

            annotated[name] = annotate(content)
            if name in CITING_FIELDS and isinstance(content, str):
                paths = cited_paths(content, town, value, set(sources_by_path))
                annotated['sources'] = [sources_by_path[path] for path in dict.fromkeys(paths)]

        return annotated

    return annotate(town)


def read_sources_by_path() -> dict[str, dict[str, str]]:
    """The record and file that each path stands for. Raises ValueError if a record does not have its file."""
    versions = {record.id: {version.sha256 for version in record.versions} for record in read_records()}
    with open(SOURCES / 'staging-paths.csv', newline='') as file:
        rows = list(csv.DictReader(file))

    for row in rows:
        if row['sha256'] not in versions.get(row['source_id'], set()):
            raise ValueError(f'{row["source_id"]} has no version for {row["staged_path"]}')

    # Some files were saved under the encoded name from their address (`UFB%20Database`), but are cited by the plain one.
    return {
        path: {'id': row['source_id'], 'sha256': row['sha256']}
        for row in rows
        for path in (row['staged_path'], unquote(row['staged_path']))
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--check', action='store_true', help='change nothing, and fail if a file is out of date')
    is_check = parser.parse_args().check

    sources_by_path = read_sources_by_path()
    outdated = []
    for path in sorted([*(DATA / 'munibudget').glob('*.json'), *(DATA / 'counties').glob('*.json')]):
        before = path.read_text()
        after = json.dumps(with_sources(json.loads(before), sources_by_path), indent=1, ensure_ascii=False)
        if after == before:
            continue

        outdated.append(path.name)
        if not is_check:
            path.write_text(after)

    if is_check and outdated:
        sys.exit(f'Run scripts/71_cite_sources.py, because these are out of date: {", ".join(outdated)}')

    print(f'{len(outdated)} files written' if outdated else 'Every citation names its source')


if __name__ == '__main__':
    main()
