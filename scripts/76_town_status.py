"""The status of every town in New Jersey: what its file has so far, and the batch that it is planned for.

  python3 -I scripts/76_town_status.py          writes docs/town-status.md
  python3 -I scripts/76_town_status.py --check  fails if docs/town-status.md is out of date

The status comes from the towns' files (data/munibudget/, `scripts/site_files.py fetch`), so it cannot drift from what the
site is given. The plan comes from data/manual/town_roadmap.csv, which a person or an agent edits: each town's group, its
batch, and what is known about its website.
"""

import argparse
import csv
import json
import sys
from collections import Counter
from enum import StrEnum
from pathlib import Path
from typing import NamedTuple

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))
from covered_towns import read_covered_towns

ROADMAP = ROOT / 'data/manual/town_roadmap.csv'
REPORT = ROOT / 'docs/town-status.md'
TOWN_FILES = ROOT / 'data/munibudget'

BATCH_SIZE = 30


class Group(StrEnum):
    """What a town's own documents need, from the least work to the most. The batches follow this order."""

    TEXT = 'text'
    SCAN = 'scan'
    RECONCILE = 'reconcile'
    BY_HAND = 'by hand'


GROUP_MEANINGS = {
    Group.TEXT: 'Its latest budget is online as text, and nothing known makes it unusual.',
    Group.SCAN: 'Its budget needs more processing: it is a scan or a workbook, or is behind a document portal or viewer.',
    Group.RECONCILE: 'Its budget is online, but figures from different sources disagree, or its budget is unusual.',
    Group.BY_HAND: 'Its website refuses scripts, or no recent budget was found on it, so a person may have to help.',
}


class Status(StrEnum):
    """How much of a town's file is there."""

    COMPLETE = 'Complete'
    PARTIAL = 'Partial'
    STATEWIDE = 'Statewide figures only'
    NOT_STARTED = 'Not started'


STATUS_MEANINGS = {
    Status.COMPLETE: 'Its file has a budget by line, and debt and year-end surplus from its own documents.',
    Status.PARTIAL: 'Its file has some of those three.',
    Status.STATEWIDE: 'Its file has the taxes, property values, population and schools that statewide sources give.',
    Status.NOT_STARTED: 'It has no file yet.',
}


class PlannedTown(NamedTuple):
    """One row of the roadmap."""

    code: str
    name: str
    county: str

    # None for a town that needs no more work.
    group: Group | None
    batch: int | None

    # The page of its website with its budgets, or the closest page found. Empty if there is none.
    finance_page: str
    reason: str


class Progress(NamedTuple):
    """What a town's file has from its own documents."""

    budget_years: list[int]
    debt_year: int | None
    surplus_year: int | None


def read_roadmap() -> list[PlannedTown]:
    with open(ROADMAP, newline='') as file:
        return [
            PlannedTown(
                row['muni_code'],
                row['name'],
                row['county'],
                Group(row['group']) if row['group'] else None,
                int(row['batch']) if row['batch'] else None,
                row['finance_page'],
                row['reason'],
            )
            for row in csv.DictReader(file)
        ]


def progress_of(town: dict) -> Progress:
    """What one town's file has, from the file as parsed JSON."""
    budget = town['budget_revenues']
    years = [int(year) for year in budget.get('other_years') or {}]
    if budget.get('lines'):
        years.append(budget['year'])

    debt = town['debt']
    surplus = town['surplus_detail'] or {}
    surplus_year = surplus['year'] if surplus.get('statements') else None

    return Progress(sorted(years), debt['year'] if debt else None, surplus_year)


def status_of(progress: Progress | None) -> Status:
    if progress is None:
        return Status.NOT_STARTED

    parts = [bool(progress.budget_years), progress.debt_year is not None, progress.surplus_year is not None]
    if all(parts):
        return Status.COMPLETE

    return Status.PARTIAL if any(parts) else Status.STATEWIDE


def read_progress() -> dict[str, Progress]:
    """Each covered town's progress, by code."""
    progress = {}
    for code, town in read_covered_towns(ROOT).items():
        path = TOWN_FILES / f'{town.place.replace(",", "").replace(" ", "-")}-latest-finances-munibudget.json'
        progress[code] = progress_of(json.loads(path.read_text()))

    return progress


def years_text(years: list[int]) -> str:
    return ', '.join(map(str, years))


def write_report(towns: list[PlannedTown], progress: dict[str, Progress]) -> str:
    """The whole of docs/town-status.md."""
    statuses = {town.code: status_of(progress.get(town.code)) for town in towns}
    counts = Counter(statuses.values())
    lines = [
        '# Town status and roadmap',
        '',
        '> 🤖 **Agent-written.** This document was written by an AI agent.',
        '',
        (
            f"Where each of New Jersey's {len(towns)} towns stands. `scripts/76_town_status.py` writes this page, from the "
            "towns' files and the plan in `data/manual/town_roadmap.csv`, so change those rather than this page. What each "
            'town lacks, and why, is in `docs/gaps.md`.'
        ),
        '',
        '## Status',
        '',
        '| Status | Towns | Meaning |',
        '| --- | ---: | --- |',
        *(f'| {status} | {counts[status]} | {meaning} |' for status, meaning in STATUS_MEANINGS.items()),
        '',
        '## Roadmap',
        '',
        (
            f'The towns that still need work are added {BATCH_SIZE} at a time, the easiest first. In each group, the towns that '
            "already have a file come first. A town can move to another group once its documents are opened. The groups come from a survey of the towns' "
            'websites in December 2026, by a program that opened a few pages of each. Where it found no budget, one may still be there.'
        ),
        '',
        '| Group | Towns | Meaning |',
        '| --- | ---: | --- |',
    ]
    groups = Counter(town.group for town in towns)
    lines += [f'| {group} | {groups[group]} | {meaning} |' for group, meaning in GROUP_MEANINGS.items()]

    lines += ['', '| Batch | Group | Done | Towns |', '| ---: | --- | ---: | --- |']
    for batch in sorted({town.batch for town in towns if town.batch is not None}):
        members = [town for town in towns if town.batch == batch]
        done = sum(statuses[town.code] == Status.COMPLETE for town in members)
        kinds = ', '.join(group for group in Group if any(town.group == group for town in members))
        names = ', '.join(town.name for town in members)
        lines.append(f'| {batch} | {kinds} | {done} of {len(members)} | {names} |')

    lines += ['', '## Every town', '']
    for county in sorted({town.county for town in towns}):
        lines += [
            f'### {county} County',
            '',
            '| Town | Status | Budgets | Debt | Surplus | Batch | Group | Website | Notes |',
            '| --- | --- | --- | --- | --- | ---: | --- | --- | --- |',
        ]
        for town in towns:
            if town.county != county:
                continue

            has = progress.get(town.code) or Progress([], None, None)
            cells = [
                f'{town.name} ({town.code})',
                statuses[town.code],
                years_text(has.budget_years),
                has.debt_year or '',
                has.surplus_year or '',
                town.batch or '',
                town.group or '',
                f'[Page]({town.finance_page})' if town.finance_page else '',
                town.reason,
            ]
            lines.append('| ' + ' | '.join(map(str, cells)) + ' |')
        lines.append('')

    return '\n'.join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--check', action='store_true')
    arguments = parser.parse_args()

    report = write_report(read_roadmap(), read_progress())
    if not arguments.check:
        REPORT.write_text(report)
    elif not REPORT.exists() or REPORT.read_text() != report:
        sys.exit('docs/town-status.md is out of date: run scripts/76_town_status.py')


if __name__ == '__main__':
    main()
