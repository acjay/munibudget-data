"""The `data_notes` section: what a reader should know about the state of a town's figures, written for the site to show.

A note is one or two plain sentences, with the part of the page it belongs to, so that the site can put it beside the
figures that it is about. docs/gaps.md has the same facts for whoever works on the data, with what was tried and
which files are involved.

`data_notes` builds the list. Most notes are worked out from the rest of the town's file, so they go away by
themselves once the figure is found. The others are facts that a person or agent found by reading the documents, and
come from data/manual/town_notes.json, by town code.
"""

import re
from collections import defaultdict
from enum import StrEnum

from pydantic import BaseModel, ConfigDict, TypeAdapter

from town_sections.inputs import MANUAL, SITE_YEAR
from town_sections.missing import BUDGET_GAPS

NOTES_FILE = MANUAL / 'town_notes.json'


class Topic(StrEnum):
    """The part of a town's page that a note belongs to."""

    BUDGET = 'budget'
    PROPERTY_TAX = 'property_tax'
    SCHOOLS = 'schools'
    DEBT = 'debt'
    SURPLUS = 'surplus'
    CONDOMINIUMS = 'condominiums'
    POPULATION = 'population'
    INCOME = 'income'


class Kind(StrEnum):
    """What sort of thing a note says."""

    # A figure is not here.
    MISSING = 'missing'

    # The newest figure found is for an earlier year than other towns have.
    OLDER_YEAR = 'older_year'

    # The figure comes from a different document than it should, because that one was not found.
    SUBSTITUTE = 'substitute'

    # Two official documents give different figures.
    SOURCES_DISAGREE = 'sources_disagree'

    # The document itself has an oddity, which is kept.
    AS_PRINTED = 'as_printed'

    # Nothing is wrong, but the figure is easy to misread or to compare unfairly.
    CONTEXT = 'context'


class Importance(StrEnum):
    # A figure that the page leads with is missing, older, or from another source.
    MAJOR = 'major'

    # A detail, for a reader who looks closely.
    MINOR = 'minor'


class DataNote(BaseModel):
    """One note. `years` are the years of the figures that it is about, if it is about some years only."""

    model_config = ConfigDict(extra='forbid', frozen=True)

    topic: Topic
    kind: Kind
    importance: Importance
    years: tuple[int, ...] = ()
    text: str

    # The entry of docs/gaps.md with the details, e.g. "G-52".
    gap: str | None = None


# How 61_munibudget_build.py describes a difference between grants and what they pay for that the budget leaves open.
UNEXPLAINED_GRANTS = re.compile(
    r'difference (?P<difference>-?[\d.]+); lines labelled as matching funds total (?P<matching>[\d.]+); '
    r'the rest is not explained'
)
GRANTS_CHECK = re.compile(r'budget (?P<year>\d{4}): grantFundedPrograms equals grants')

# The smallest difference, in dollars, worth telling a reader about.
SMALLEST_DIFFERENCE = 1


class WrittenNotes(BaseModel):
    """One town's entry in NOTES_FILE."""

    model_config = ConfigDict(extra='forbid')

    # The town's full name and county, for people who read the file, which is keyed by town code. A test checks it.
    town: str
    notes: list[DataNote]


def read_written_entries() -> dict[str, WrittenNotes]:
    """The entries of NOTES_FILE, by town code. Raises ValidationError if one has an unknown topic, kind or field."""
    return TypeAdapter(dict[str, WrittenNotes]).validate_json(NOTES_FILE.read_text())


def read_written_notes() -> dict[str, list[DataNote]]:
    """The notes written by hand, by town code. Raises ValidationError as `read_written_entries` does."""
    return {code: entry.notes for code, entry in read_written_entries().items()}


def join_words(words: list[str]) -> str:
    """'2024', '2024 and 2026', or '2024, 2025 and 2026'."""
    return ' and '.join([', '.join(words[:-1]), words[-1]] if len(words) > 1 else words)


def budget_stages(contents: dict) -> dict[int, str]:
    """Whether each year's budget is `adopted` or `introduced`, for the years that the file has line by line."""
    revenues = contents['budget_revenues']
    years = {year: budget['stage'] for year, budget in revenues['other_years'].items()}
    if revenues.get('lines'):
        years[SITE_YEAR] = revenues['stage']

    return {int(year): stage for year, stage in sorted(years.items(), key=lambda item: int(item[0]))}


def budget_notes(code: str, contents: dict) -> list[DataNote]:
    """Budgets that are missing, or that are here only as introduced."""
    stages = budget_stages(contents)
    notes = []
    if SITE_YEAR not in stages:
        reason = BUDGET_GAPS.get(code, "the town's own documents have not been read yet")
        others = join_words([str(year) for year in stages])
        instead = f" The town's budget for {others} is here instead." if stages else ''
        notes.append(
            DataNote(
                topic=Topic.BUDGET,
                kind=Kind.MISSING,
                importance=Importance.MAJOR,
                years=(SITE_YEAR,),
                text=f"The town's {SITE_YEAR} budget is not here line by line: {reason}.{instead}",
            )
        )
    elif absent := [year for year in (SITE_YEAR - 1, SITE_YEAR + 1) if year not in stages]:
        budgets = 'budgets for' if len(absent) > 1 else 'budget for'
        verb = 'have' if len(absent) > 1 else 'has'
        notes.append(
            DataNote(
                topic=Topic.BUDGET,
                kind=Kind.MISSING,
                importance=Importance.MINOR,
                years=tuple(absent),
                text=f"The town's {budgets} {join_words([str(year) for year in absent])} {verb} not been found, or "
                'could not be read reliably.',
            )
        )

    for year, stage in stages.items():
        if stage == 'introduced':
            notes.append(
                DataNote(
                    topic=Topic.BUDGET,
                    kind=Kind.SUBSTITUTE,
                    importance=Importance.MAJOR if year == SITE_YEAR else Importance.MINOR,
                    years=(year,),
                    text=f'The {year} budget here is the one the town introduced, because the adopted one was not '
                    'found. Its property tax equals the final levy, but other lines may have changed.',
                )
            )

    if note := contents['budget_revenues'].get('fiscal_year_note'):
        notes.append(DataNote(topic=Topic.BUDGET, kind=Kind.CONTEXT, importance=Importance.MINOR, text=f'{note}.'))

    return notes


def grant_notes(contents: dict, written: list[DataNote]) -> list[DataNote]:
    """Budgets that spend more, or less, on grant programs than the grants that they list.

    `written` holds the town's notes written by hand. One that already gives the same amount explains it better.
    """
    years_by_difference: dict[float, list[int]] = defaultdict(list)
    for check in contents['checks']:
        name = GRANTS_CHECK.fullmatch(check['name'])
        detail = UNEXPLAINED_GRANTS.match(check.get('detail', ''))
        if not name or not detail:
            continue

        difference, matching = float(detail['difference']), float(detail['matching'])

        # More matching money than the difference needs is explained in a written note, if at all.
        if 0 <= difference < matching:
            continue

        unexplained = round(difference - matching, 2)
        is_written = any(f'${abs(unexplained):,.2f}' in note.text for note in written)
        if abs(unexplained) >= SMALLEST_DIFFERENCE and not is_written:
            years_by_difference[unexplained].append(int(name['year']))

    notes = []
    for difference, years in sorted(years_by_difference.items(), key=lambda item: item[1]):
        budgets = f'The {join_words([str(year) for year in years])} budget{"s" if len(years) > 1 else ""}'
        each = ' each' if len(years) > 1 else ''
        verb = '' if len(years) > 1 else 's'
        text = (
            f'{budgets}{each} spend{verb} ${difference:,.2f} more on grant programs than the grants and matching money '
            'listed to pay for them. The form does not say what covers the rest.'
            if difference > 0
            else f'{budgets}{each} list{verb} ${-difference:,.2f} more in grants than the spending on grant programs. '
            'The form does not say why.'
        )
        notes.append(
            DataNote(
                topic=Topic.BUDGET,
                kind=Kind.AS_PRINTED,
                importance=Importance.MINOR,
                years=tuple(sorted(years)),
                text=text,
            )
        )

    return notes


def debt_notes(contents: dict) -> list[DataNote]:
    """Debt that is missing, or older than other towns'."""
    debt = contents['debt']
    if debt is None:
        has_state_figures = bool(contents['debt_detail']['ufb_basis_rows'])
        instead = " The state's budget database has the only figures here." if has_state_figures else ''

        return [
            DataNote(
                topic=Topic.DEBT,
                kind=Kind.SUBSTITUTE if has_state_figures else Kind.MISSING,
                importance=Importance.MAJOR,
                years=(SITE_YEAR,),
                text=f"The town's own statement of its debt has not been found or read.{instead}",
            )
        ]

    if debt['year'] >= SITE_YEAR:
        return []

    return [
        DataNote(
            topic=Topic.DEBT,
            kind=Kind.OLDER_YEAR,
            importance=Importance.MAJOR,
            years=(debt['year'],),
            text=f'The latest debt figures found are for the end of {debt["year"]}, not {SITE_YEAR}.',
        )
    ]


def surplus_notes(contents: dict) -> list[DataNote]:
    """Surplus that is missing, or older than other towns'."""
    detail = contents['surplus_detail']
    if not any(statement['found'] for statement in detail.get('statements', [])):
        return [
            DataNote(
                topic=Topic.SURPLUS,
                kind=Kind.MISSING,
                importance=Importance.MAJOR,
                years=(SITE_YEAR,),
                text="The town's surplus is not here, because no financial statement or audit has been found or read.",
            )
        ]

    year = detail['year']
    if year >= SITE_YEAR:
        return []

    return [
        DataNote(
            topic=Topic.SURPLUS,
            kind=Kind.OLDER_YEAR,
            importance=Importance.MAJOR,
            years=(year,),
            text=f'The latest surplus found is for the end of {year}, not {SITE_YEAR}.',
        )
    ]


def statewide_notes(contents: dict) -> list[DataNote]:
    """What the statewide sources leave out for this town, and its school districts."""
    notes = []
    county = contents['town']['county']
    if str(SITE_YEAR + 1) not in contents['levy_split']['other_years']:
        notes.append(
            DataNote(
                topic=Topic.PROPERTY_TAX,
                kind=Kind.MISSING,
                importance=Importance.MINOR,
                years=(SITE_YEAR + 1,),
                text=f"The state had not published {county} County's {SITE_YEAR + 1} property taxes when these figures "
                'were collected.',
            )
        )

    if contents['condominiums'] is None:
        notes.append(
            DataNote(
                topic=Topic.CONDOMINIUMS,
                kind=Kind.MISSING,
                importance=Importance.MINOR,
                text="Condominiums are not counted, because the town's tax list does not mark them reliably.",
            )
        )

    if 'regional_school_district' in contents:
        notes.append(
            DataNote(
                topic=Topic.SCHOOLS,
                kind=Kind.CONTEXT,
                importance=Importance.MINOR,
                text="Two school districts teach the town's students, each in its own grades. Their costs per student "
                'cannot be added together, or compared with a district that teaches every grade.',
            )
        )

    if 'no_schools_note' in contents['school_district']:
        notes.append(
            DataNote(
                topic=Topic.SCHOOLS,
                kind=Kind.CONTEXT,
                importance=Importance.MINOR,
                text="The town's school district runs no schools of its own, and pays other districts to teach its "
                'students, so it has no cost per student.',
            )
        )

    return notes


def data_notes(code: str, contents: dict) -> list[dict]:
    """The notes for a town's file, from the rest of its contents. Major ones come first."""
    written = read_written_notes().get(code, [])
    notes = [
        *budget_notes(code, contents),
        *debt_notes(contents),
        *surplus_notes(contents),
        *statewide_notes(contents),
        *written,
        *grant_notes(contents, written),
    ]
    notes.sort(key=lambda note: note.importance is Importance.MINOR)

    return [note.model_dump(mode='json', exclude_none=True) for note in notes]
