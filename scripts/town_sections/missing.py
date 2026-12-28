"""The `missing_from_this_draft` section: what a town's file lacks, what was tried, and what to try next."""

from town_documents import BudgetStage, document_name

from town_sections.condominiums import condominium_problem
from town_sections.inputs import SITE_YEAR, TownInputs
from town_sections.levies import COUNTY_BUDGETS
from town_sections.surplus import WOODBRIDGE

# Why each town without a budget for SITE_YEAR has none, by code.
BUDGET_GAPS = {
    '1338': "the borough's website keeps its budgets in a document library that refuses scripts, so they have to be saved by hand",
    '1414': "the township's website keeps its budgets in a document library that refuses scripts, so they have to be saved by hand",
    '1420': "the township's website keeps its budgets in a document library that refuses scripts, so they have to be saved by hand",
    '1702': "the borough's website keeps its budgets in a document library that refuses scripts, so they have to be saved by hand",
    '1804': "the borough's website keeps its budgets in a document library that refuses scripts, so they have to be saved by hand",
    '1902': "the township's website keeps its budgets in a document library that refuses scripts, so they have to be saved by hand",
    '1410': "the township's website has its budgets for 2024 and 2026, but not for 2025",
    '1429': "no budget was found on the township's website",
    '0304': "the township's website has only its 2026 budget, as introduced",
    '0317': "the township's website keeps its budgets in a document library that refuses scripts, so they have to be saved by hand",
    '0407': "the borough's website has only its 2026 budget, as introduced",
    '0707': "the township's website has its budget for 2024, but not for 2025",
    '0817': "the borough's website keeps its budgets in a document library that refuses scripts, so they have to be saved by hand",
    '1012': "the borough's website keeps its budgets in a document library that refuses scripts, so they have to be saved by hand",
    '1021': "the township's website keeps its budgets in a document library that refuses scripts, so they have to be saved by hand",
    '1102': "the township's website keeps its budgets in a document library that refuses scripts, so they have to be saved by hand",
    '0112': "the township's website keeps its budgets in a document library that refuses scripts, so they have to be saved by hand",
    '0303': "the city's website keeps its budgets in a document library that refuses scripts, so they have to be saved by hand",
    '0220': 'the borough keeps its budgets in a document portal that refuses scripts, so they have to be saved by hand',
    '1009': "the borough's website began to refuse scripts after its 2024 budget was collected, so its 2025 budget has to be saved by hand",
    '1013': "the borough's website began to refuse scripts after its 2024 budget was collected, so its 2025 budget has to be saved by hand",
    '1112': "the township's website has its budget for 2026, and links to a site that refuses scripts for 2025, so that one has to be saved by hand",
    '1603': "the borough's website has its budget for 2026, but not for 2025",
    '1913': "the township's website has its budget for 2024, but not for 2025",
    '2102': "the borough's website has its budget for 2026, and links to a site that refuses scripts for 2025, so that one has to be saved by hand",
    '2109': "the township's website has its budgets for 2024 and 2026, but not for 2025",
    '0211': "the borough's website has only its 2026 budget, as introduced",
    '0247': "the borough's website refuses scripts, so its budget has to be saved by hand",
    '0309': "the township's website has its budget for 2026, but not for 2025",
    '0321': "the borough's website has its budget for 2024, but not for 2025",
    '0411': "the borough's website has its budgets for 2024 and 2026 (as introduced), but not for 2025",
    '0419': "the borough's website has only its 2026 budget, as introduced",
    '0812': "the borough's website has its budgets for 2024 and 2026, but not for 2025",
    '1817': "the borough's website has its budget for 2026, but not for 2025",
    '0119': "the city's website has its adopted budgets for 2024 and 2026, but not for 2025",
    '0516': "the borough's website has only its 2026 budget as introduced",
    '0601': "the city's website has its budgets for 2024 (as introduced) and 2026, but not for 2025",
    '0412': "the borough's website has only the budget as introduced in February 2025, and its tax was cut before adoption",
    '1201': 'the adopted budgets collected are for 2019 and 2022, and scanned',
    '1207': 'the adopted budgets collected are scanned, and could not be read line by line',
    '1217': "the town's documents for 2025 have only a summary with no budget lines",
    '1225': 'the adopted budgets collected are scanned, and could not be read line by line',
}


def missing_item(item: str, tried: str, next_step: str) -> dict:
    return {'item': item, 'tried': tried, 'next': next_step}


def missing_debt_statement(inputs: TownInputs) -> dict:
    names = [document_name(inputs.town.place, year) for year in inputs.documents.debt_statements]
    collected = f'the most recent collected is {", ".join(names)}' if names else 'no statement was collected'

    return missing_item(
        f'Annual Debt Statement for December 31, {SITE_YEAR}',
        f'no {SITE_YEAR} statement collected; {collected}; UFB-basis debt rows for 2024-2026 are given separately',
        f'download the {SITE_YEAR} ADS from the municipality or DLGS',
    )


def missing_items(inputs: TownInputs, surplus: dict[int, dict]) -> list[dict]:
    """Everything that a town's file lacks. `surplus` holds its surplus statements by year."""
    county = inputs.town.county
    problem = condominium_problem(inputs.condominiums)
    items = []
    if problem:
        items.append(missing_item('condominiums', problem, "the municipal tax map, or the associations' filings"))

    if 2026 not in inputs.levies:
        items.append(
            missing_item(
                '2026 tax levy',
                f'the state had not published the 2026 Abstract of Ratables for {county} County',
                "check the Division of Taxation's site again",
            )
        )

    if county not in COUNTY_BUDGETS:
        items.append(
            missing_item(
                "the county's own budget",
                f'the budget of {county} County was not collected',
                "the county's website",
            )
        )

    if SITE_YEAR not in inputs.budgets:
        items.append(
            missing_item(
                f'{SITE_YEAR} municipal budget by line',
                BUDGET_GAPS.get(inputs.town.code, "the town's own documents have not been read yet"),
                'see docs/gaps.md',
            )
        )
    elif inputs.documents.budget_stage(SITE_YEAR) is BudgetStage.INTRODUCED:
        items.append(
            missing_item(
                f'{SITE_YEAR} municipal budget as adopted',
                "the town's website has it only as introduced, so that is the one used here",
                'ask the municipal clerk for the adopted budget',
            )
        )

    items.append(
        missing_item(
            'a printed apportionment ratio for the county levy',
            "the Abstract of Ratables gives each town's levy but not the ratio; the share here is computed from it",
            "the county board of taxation's equalization table may print it",
        )
    )
    if not problem:
        items.append(
            missing_item(
                'condominium parcels in buildings of 5 or more units',
                'MOD-IV has a qualifier (condo unit) and a master lot but no building identifier; two proxies are '
                'given (units in master lots with 5+ units: upper bound; units sharing the same street address text '
                'with 5+ units: lower bound)',
                'a building count needs the municipal tax map or the condominium association filings',
            )
        )

    items.append(
        missing_item(
            'PILOTs by agreement',
            'tidy pilots.csv holds the UFB aggregate by category only; adopted budget PILOT revenue lines are given; '
            'no per-agreement list was found in the files collected',
            "DLGS PILOT filings or the town's PILOT list",
        )
    )
    if SITE_YEAR not in inputs.documents.debt_statements:
        items.append(missing_debt_statement(inputs))

    # The first statement is the one shown.
    if not surplus or not next(iter(surplus.values()))['found']:
        items.append(
            missing_item(
                'opening and closing surplus (AFS/audit)',
                f'no {SITE_YEAR} Annual Financial Statement or audit was collected',
                'download from the town site',
            )
        )
    elif inputs.town.code == WOODBRIDGE:
        items.append(
            missing_item(
                'Woodbridge surplus on a calendar-year basis',
                'the audit reports fiscal years ended June 30; the opening and closing balances given are July 1, 2024 '
                'and June 30, 2025 (fields named opening_balance_jan1 and closing_balance_dec31 hold those dates)',
                'none needed unless the site wants a calendar year',
            )
        )

    items.append(
        missing_item(
            '2026 MOD-IV condominium counts and ACS vintages other than 2020-2024',
            'only the 2025 MOD-IV list was read for condominiums; ACS 2020-2024 is the latest 5-year file',
            'run script 66 on modiv-2026.zip if the site wants 2026',
        )
    )

    return items
