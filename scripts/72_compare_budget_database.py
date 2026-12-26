"""Compare the state's User-Friendly Budget (UFB) database with the budgets read line by line.

  python3 -I scripts/72_compare_budget_database.py     writes docs/budget-database-comparison.md

The database has every town's budget by category. This shows how far it can stand in for a budget that could not be
read. It takes the lines from the towns' files in data/munibudget/, and the database's general budget from the
muni_revenues and muni_appropriations tables (`scripts/tables.py fetch`).
"""

import csv
import json
from collections import defaultdict
from pathlib import Path
from typing import NamedTuple

ROOT = Path(__file__).resolve().parent.parent
REPORT = ROOT / 'docs/budget-database-comparison.md'

# The database's columns that hold the general budget alone, without utilities, open space and trust funds.
BASIS = 'ufb_general_budget'

# Each category of the towns' files, or several that the database does not tell apart, and the database's functions.
APPROPRIATIONS = {
    'General government': (['generalGovernment'], ['general_government']),
    'Police, fire and EMS': (['police', 'fireAndEms'], ['public_safety']),
    'Public works': (['publicWorks'], ['streets_sanitation_buildings']),
    'Parks and recreation': (['parksAndRecreation'], ['parks_recreation']),
    'Library': (['library'], ['library_education']),
    'Insurance': (['insurance'], ['insurance']),
    'Utilities': (['utilities'], ['utilities']),
    'Pensions': (['pensions'], ['pension_social_security']),
    'Capital': (['capital'], ['capital_improvement']),
    'Debt service': (['debtService'], ['debt_service']),
    'Reserve for uncollected taxes': (['uncollectedTaxReserve'], ['reserve_uncollected_taxes']),
    'Other': (['other'], ['health_human_services', 'shared_service_payments', 'other']),
}
REVENUES = {
    'Property tax': (['propertyTax'], ['share_of_property_tax']),
    'Surplus': (['surplus'], ['surplus_used']),
    'State aid': (['stateAid'], ['state_aid']),
    'Grants': (['grants'], ['grants_offset_by_appropriations']),
    'Local and other revenue, with PILOTs': (
        ['localRevenues', 'otherRevenue', 'pilots'],
        ['local_revenues', 'other'],
    ),
}

# The tables that hold a budget's two sides.
TABLES = ('muni_revenues', 'muni_appropriations')

# The year that the towns' files show, where there is a budget for it.
CANDIDATE_YEAR = '2025'

CANDIDATES_INTRODUCTION = [
    '## Towns whose 2025 budget was not read',
    '',
    (
        'An entry balances if revenue less spending is nothing, or about the grants. Matching funds can make the gap a '
        'little larger. The last column is the entry’s property tax for the town and its library, less the same levy in '
        'the Abstract of Ratables: anything but 0 means the entry is for another period, or wrong.'
    ),
    '',
    '| Town | Revenue | Revenue less spending | Grants in revenue | Levy difference |',
    '| --- | ---: | ---: | ---: | ---: |',
]

CANDIDATES_FINDINGS = [
    (
        '- **Usable:** Carteret, Highland Park, Middlesex, Perth Amboy, Piscataway, South Amboy, South River and '
        'Woodbridge. Woodbridge’s levy differs because its budget year runs from July to June.'
    ),
    (
        '- **Usable with a note:** Old Bridge and Plainsboro, whose gaps are about $400,000 more than their grants, and '
        'New Brunswick, whose property tax is $1,192,552 more than its levy. The causes were not found.'
    ),
    (
        '- **Not usable:** Milltown (its property tax is exactly 2024’s levy, so the entry is '
        'probably the 2024 budget) and Spotswood (none).'
    ),
    '',
]

COPIES_INTRODUCTION = [
    '## Entries copied from another town',
    '',
    (
        'These towns have the same entry as another, line for line, in the state’s own workbook. The levy shows whose it '
        'is: the town with a difference has the wrong entry.'
    ),
    '',
    '| Year | Town | Same as | Levy difference |',
    '| --- | --- | --- | ---: |',
]

# Two totals this close are the same. The database rounds some towns' figures to dollars.
SAME_TOTAL = 1.0

# Entries that are not the town's budget, or have an error of millions (docs/gaps.md, G-51). They are in the table of
# totals, but say nothing about how the database sorts a budget into categories.
WRONG_ENTRIES = {('Helmetta Borough', '2025'), ('Jamesburg Borough', '2024')}

# A category agrees if the two differ by no more than this share of the whole budget.
CLOSE_SHARE = 0.01


# What the tables below show, written by hand after reading them. Read them again if the numbers change.
CONCLUSIONS = [
    '## What it shows',
    '',
    (
        '- **Use the general budget columns.** They leave out utilities, open space and trust funds, as the documents’ '
        'own totals do. The by-service columns mix those in.'
    ),
    '- **Revenue agrees.** The total is the same to the dollar in 19 of 23 budgets.',
    (
        '- **Spending often leaves out grants.** Where the spending total is short, the gap is almost always exactly the '
        'spending paid for by grants. Other towns include it, spread among the categories. A budget must balance, so '
        'revenue less spending shows which a town did, and how much grant spending is missing.'
    ),
    (
        '- **Some towns’ entries are wrong.** Jamesburg’s 2024 spending is $7.7 million more than its budget. An entry '
        'should be used only if its spending is no more than its revenue, and the gap is about its grants or nothing.'
    ),
    (
        '- **Check the levy too.** A few towns’ entries in the state’s workbook are another town’s. Helmetta’s for 2025 is '
        'Cranbury’s. Such an entry balances, but its property tax does not match the town’s levy.'
    ),
    (
        '- **Categories mostly agree, but towns file some costs differently.** Metuchen, Cranbury and Sayreville count '
        'costs as utilities that their budgets, as read here, put in public works. Police and fire are one figure. '
        'So categories should not be compared too finely between a town read this way and one read by line.'
    ),
    '- **It is less detailed.** There are no named lines, and PILOTs are not separate.',
    '',
]


class Budget(NamedTuple):
    """One town's budget for a year, by category, from its own document and from the database."""

    town: str
    year: str
    revenues: dict[str, float]
    appropriations: dict[str, float]
    database_revenues: dict[str, float]
    database_appropriations: dict[str, float]


def read_database() -> dict[tuple[str, str, str], dict[str, float]]:
    """The general budget by (town code, year, table), as amounts by category, with 'total' for the printed total."""
    amounts: dict[tuple[str, str, str], dict[str, float]] = defaultdict(lambda: defaultdict(float))
    for table, category in (('muni_revenues', 'category'), ('muni_appropriations', 'function')):
        with open(ROOT / f'data/tidy/{table}.csv', newline='') as file:
            for row in csv.DictReader(file):
                if row['basis'] == BASIS and row['amount']:
                    amounts[row['muni_code'], row['year'], table][row[category]] += float(row['amount'])

    return amounts


def read_levies() -> dict[tuple[str, str], float]:
    """Each town's property tax for itself and its library, by (town code, year), from the Abstract of Ratables."""
    levies: dict[tuple[str, str], float] = defaultdict(float)
    with open(ROOT / 'data/tidy/tax_levies.csv', newline='') as file:
        for row in csv.DictReader(file):
            if row['component'] in ('municipal', 'library'):
                levies[row['muni_code'], row['year']] += float(row['levy'] or 0)

    return levies


def copied_entries() -> list[str]:
    """Pairs of towns whose entries for a year are the same, line for line, with how far each is from its own levy.

    The database has mistaken copies. The town whose entry is really the other's is the one whose levy differs.
    """
    with open(ROOT / 'data/tidy/municipalities.csv', newline='') as file:
        names = {row['muni_code']: row['name'] for row in csv.DictReader(file)}

    database, levies = read_database(), read_levies()
    codes_by_entry = defaultdict(list)
    for (code, year, table), amounts in database.items():
        if table == 'muni_revenues' and amounts['total'] > 0:
            spending = database.get((code, year, 'muni_appropriations'), {})
            codes_by_entry[year, tuple(amounts.items()), tuple(spending.items())].append(code)

    return [
        f'| {year} | {names[code]} | {", ".join(names[other] for other in codes if other != code)} '
        f'| {dollars(database[code, year, "muni_revenues"]["share_of_property_tax"] - levies[code, year])} |'
        for (year, _, _), codes in sorted(codes_by_entry.items(), key=lambda item: item[0][0])
        if len(codes) > 1
        for code in codes
    ]


def read_budgets() -> tuple[list[Budget], list[str]]:
    """Every budget that was read line by line and is in the database, and the ones that the database lacks."""
    database = read_database()
    budgets, missing = [], []
    for path in sorted((ROOT / 'data/munibudget').glob('*.json')):
        town = json.loads(path.read_text())
        by_year = {}
        for side in ('budget_revenues', 'budget_appropriations'):
            latest = town[side]
            sides = {str(latest.get('year')): latest, **latest['other_years']}
            for year, budget in sides.items():
                if budget and budget.get('lines'):
                    by_year.setdefault(year, {})[side] = budget['by_category']

        name, code = town['town']['name'], town['town']['dlgs_code']
        for year, both in sorted(by_year.items()):
            if (code, year, 'muni_revenues') not in database:
                missing.append(f'{name} {year}')
                continue

            budgets.append(
                Budget(
                    name,
                    year,
                    both['budget_revenues'],
                    both['budget_appropriations'],
                    database[code, year, 'muni_revenues'],
                    database[code, year, 'muni_appropriations'],
                )
            )

    return budgets, missing


def difference(ours: dict[str, float], theirs: dict[str, float], group: tuple[list[str], list[str]]) -> float:
    """The database's amount for a group of categories, less the document's."""
    categories, functions = group

    return sum(theirs.get(name, 0) for name in functions) - sum(ours.get(name, 0) for name in categories)


def dollars(amount: float) -> str:
    return f'{amount:+,.0f}' if abs(amount) > SAME_TOTAL else '0'


def read_candidates() -> list[str]:
    """Table rows for the towns with no budget by line for 2025: whether the database's entry balances."""
    database, levies = read_database(), read_levies()
    rows = []
    for path in sorted((ROOT / 'data/munibudget').glob('*.json')):
        town = json.loads(path.read_text())
        if town['budget_revenues'].get('lines'):
            continue

        code = town['town']['dlgs_code']
        revenues, spending = (database.get((code, CANDIDATE_YEAR, table)) for table in TABLES)
        if not revenues or not spending:
            rows.append(f'| {town["town"]["name"]} | not in the database | | | |')
            continue

        rows.append(
            f'| {town["town"]["name"]} | {revenues["total"]:,.0f} | {revenues["total"] - spending["total"]:,.0f} '
            f'| {revenues["grants_offset_by_appropriations"]:,.0f} '
            f'| {dollars(revenues["share_of_property_tax"] - levies[code, CANDIDATE_YEAR])} |'
        )

    return rows


def report(budgets: list[Budget], missing: list[str], candidates: list[str]) -> str:
    """The comparison, as the document's Markdown."""
    totals, by_category = [], []
    for budget in budgets:
        revenue, spending = sum(budget.revenues.values()), sum(budget.appropriations.values())
        grants = budget.appropriations.get('grantFundedPrograms', 0)
        gap = budget.database_appropriations['total'] - spending
        totals.append(
            f'| {budget.town} | {budget.year} | {revenue:,.0f} | {dollars(budget.database_revenues["total"] - revenue)} '
            f'| {dollars(gap)} | {grants:,.0f} |'
        )

    for groups, ours, theirs in (
        (REVENUES, 'revenues', 'database_revenues'),
        (APPROPRIATIONS, 'appropriations', 'database_appropriations'),
    ):
        for label, group in groups.items():
            shares = sorted(
                abs(difference(getattr(budget, ours), getattr(budget, theirs), group))
                / sum(getattr(budget, ours).values())
                for budget in budgets
                if (budget.town, budget.year) not in WRONG_ENTRIES
            )
            close = sum(share <= CLOSE_SHARE for share in shares)
            by_category.append(
                f'| {ours.title()} | {label} | {close} of {len(shares)} | {100 * shares[len(shares) // 2]:.1f}% '
                f'| {100 * shares[-1]:.1f}% |'
            )

    return '\n'.join(
        [
            '# The state budget database, compared with budgets read line by line',
            '',
            '> 🤖 **Agent-written.** This document was written by an AI agent.',
            '',
            (
                'Written by `scripts/72_compare_budget_database.py`. It compares the general budget columns of the '
                'User-Friendly Budget database (`basis` `ufb_general_budget`) with the adopted budgets in the towns’ files.'
            ),
            '',
            *CONCLUSIONS,
            '## Totals',
            '',
            (
                'Differences are the database less the document. Grants are the document’s spending paid for by grants, '
                'with the towns’ matching funds.'
            ),
            '',
            '| Town | Year | Revenue in the document | Revenue difference | Spending difference | Grants |',
            '| --- | --- | ---: | ---: | ---: | ---: |',
            *totals,
            '',
            f'Not in the database for that year: {", ".join(missing)}.',
            '',
            *CANDIDATES_INTRODUCTION,
            *candidates,
            '',
            *CANDIDATES_FINDINGS,
            *COPIES_INTRODUCTION,
            *copied_entries(),
            '',
            '## Categories',
            '',
            (
                'How many budgets have a category within 1% of the whole budget, and the middle and largest differences as '
                'a share of the whole budget. Helmetta 2025 and Jamesburg 2024 are left out, as their entries are wrong.'
            ),
            '',
            '| Side | Category | Within 1% | Middle | Largest |',
            '| --- | --- | ---: | ---: | ---: |',
            *by_category,
            '',
        ]
    )


if __name__ == '__main__':
    REPORT.write_text(report(*read_budgets(), read_candidates()))
