"""The town's own budget: the `budget_revenues` and `budget_appropriations` sections, which list every line.

New Jersey's budget form gives each line an account code (FCOA), e.g. 08-101 for the surplus used.
"""

from itertools import takewhile

from town_documents import BudgetStage

from town_sections.checks import CENT, check, format_amount, with_prefix
from town_sections.inputs import SITE_YEAR, TownInputs

TOTAL_REVENUES = '13-299'
RAISED_BY_TAXES = '07-199'

# The part of the school tax that a town with a Type I school district raises in its own budget.
RAISED_FOR_SCHOOLS = '07-191'

SURPLUS_USED = '08-101'

# Surplus that a town may use only with the written consent of the state's Division of Local Government Services.
SURPLUS_USED_WITH_CONSENT = '08-102'

# Codes of a utility's own budget. The first is a caption, not a line.
UTILITY_SURPLUS_CAPTION = '08-500'
UTILITY_SURPLUS_USED = '08-501'
UTILITY_TOTAL_REVENUES = '08-599'
UTILITY_TOTAL_APPROPRIATIONS = '55-599'
UTILITY_APPROPRIATION_PREFIX = '55-'

INTRODUCED_NOTE = (
    'This is the budget as introduced, not as adopted, because the adopted one is not available. Its property tax equals '
    'the final levy, but other lines may have changed before it was adopted.'
)

UNLABELED_LINE_NOTE = (
    'amount printed on an unlabelled line between the Rents (08-503) and Miscellaneous (08-505) captions; '
    'not attributed to either'
)

# Towns whose budget year does not match the calendar year that the levy is for.
FISCAL_YEAR_TOWNS = {
    '0409': 'Cherry Hill budgets by state fiscal year (July to June), so its 2025 budget is for July 2024 to June 2025, '
    'and the levy, for the calendar year, draws on two budgets',
    '2004': 'Elizabeth budgets by state fiscal year (July to June), so its 2025 budget is for July 2024 to June 2025, '
    'and the levy, for the calendar year, draws on two budgets',
    '1225': 'Woodbridge budgets by state fiscal year (July to June), so its 2025 budget is for July 2024 to June 2025, '
    'and the levy, for the calendar year, draws on two budgets',
    '1215': 'North Brunswick budgets by state fiscal year (July to June), so its 2025 budget is for July 2024 to June '
    '2025, and the levy, for the calendar year, draws on two budgets',
}


def sum_of_account(budget: dict, account: str) -> float:
    """The sum of a budget's revenue lines with an account code."""
    return sum(line['amount'] for line in budget['revenue_lines'] if line['fcoa'] == account)


def describe_utility_line(row: dict) -> dict:
    label = row['label'] or None
    line = {
        'label_in_source': label,
        'fcoa': row['fcoa'],
        'amount': row['amount'],
        'source_page': row['page'],
        'source_sheet': row['sheet'],
    }

    return line if label else {**line, 'note': UNLABELED_LINE_NOTE}


def find_account(rows: list[dict], account: str) -> dict | None:
    return next((row for row in rows if row['fcoa'] == account), None)


def describe_total(row: dict | None, account: str) -> dict:
    """A printed total, with blanks if the budget does not print one."""
    return {
        'value': row['amount'] if row else None,
        'fcoa': account,
        'source_page': row['page'] if row else None,
    }


def is_utility_revenue(row: dict) -> bool:
    """Whether a line is above the end of a utility's revenues.

    The form gives the revenues first, down to their total, and then the appropriations. A budget can leave the total
    blank, as Linden's did for its landfill in 2024. Then the revenues end at the first appropriation.
    """
    account = row['fcoa'] or ''

    return account != UTILITY_TOTAL_REVENUES and not account.startswith(UTILITY_APPROPRIATION_PREFIX)


def utility_budget(name: str, rows: list[dict], year: int, source: str) -> dict:
    """The budget of one utility, such as water or sewer. `rows` are its lines and totals, in the form's order."""
    revenue_rows = list(takewhile(is_utility_revenue, rows))
    revenue_total = find_account(rows, UTILITY_TOTAL_REVENUES)
    appropriation_rows = [row for row in rows[len(revenue_rows) :] if row['fcoa'] != UTILITY_TOTAL_REVENUES]
    appropriation_total = find_account(appropriation_rows, UTILITY_TOTAL_APPROPRIATIONS)

    revenue_lines = [describe_utility_line(row) for row in revenue_rows if row['fcoa'] != UTILITY_SURPLUS_CAPTION]
    appropriation_lines = [
        describe_utility_line(row) for row in appropriation_rows if row['fcoa'] != UTILITY_TOTAL_APPROPRIATIONS
    ]
    revenue_sum = sum(line['amount'] for line in revenue_lines)
    appropriation_sum = sum(line['amount'] for line in appropriation_lines)
    surplus_row = find_account(revenue_rows, UTILITY_SURPLUS_USED)
    surplus = surplus_row['amount'] if surplus_row else None

    printed_revenues = revenue_total['amount'] if revenue_total else None
    printed_appropriations = appropriation_total['amount'] if appropriation_total else None

    return {
        'year': year,
        'source': source,
        'revenue_lines': revenue_lines,
        'appropriation_lines': appropriation_lines,
        'total_revenues': describe_total(revenue_total, UTILITY_TOTAL_REVENUES),
        'total_appropriations': describe_total(appropriation_total, UTILITY_TOTAL_APPROPRIATIONS),
        'funding_source': {
            'operating_surplus_anticipated_08-501': surplus,
            'other_revenue': round(revenue_sum - (surplus or 0), 2),
            'note': 'funding source = the utility revenue lines above (operating surplus plus the remaining revenue '
            'lines)',
        },
        'checks': [
            check_printed_total(
                f'{name} utility: revenue lines sum to total revenues ({UTILITY_TOTAL_REVENUES})',
                revenue_sum,
                printed_revenues,
            ),
            check_printed_total(
                f'{name} utility: appropriation lines sum to total appropriations ({UTILITY_TOTAL_APPROPRIATIONS})',
                appropriation_sum,
                printed_appropriations,
            ),
            check(
                f'{name} utility: total revenues equal total appropriations',
                are_equal(printed_revenues, printed_appropriations),
                f'{printed_revenues} vs {printed_appropriations}',
            ),
        ],
    }


def are_equal(first: float | None, second: float | None) -> bool:
    """Whether two amounts are both known, and equal to the cent."""
    return first is not None and second is not None and abs(first - second) < CENT


def check_printed_total(name: str, line_sum: float, printed: float | None) -> dict:
    printed_text = None if printed is None else format_amount(printed)

    return check(name, are_equal(line_sum, printed), f'lines {format_amount(line_sum)} vs printed {printed_text}')


def utility_budgets(year: int, budget: dict) -> dict[str, dict]:
    """The budget of each utility the town runs, by its name."""
    rows = budget['utility_budget_lines']

    return {
        name: utility_budget(name, [row for row in rows if row['utility'] == name], year, budget['source_pdf'])
        for name in dict.fromkeys(row['utility'] for row in rows)
    }


def describe_stage(stage: BudgetStage) -> dict:
    """Whether a budget is as adopted or as introduced, with a note for readers if it is not the adopted one."""
    if stage is BudgetStage.ADOPTED:
        return {'stage': stage}

    return {'stage': stage, 'stage_note': INTRODUCED_NOTE}


def revenues_of_year(year: int, budget: dict, stage: BudgetStage) -> dict:
    return {
        'year': year,
        **describe_stage(stage),
        'source': budget['source_pdf'],
        'lines': budget['revenue_lines'],
        'by_category': budget['revenue_by_category'],
        'printed_totals': budget['printed_totals']['revenues'],
    }


def appropriations_of_year(year: int, budget: dict, stage: BudgetStage) -> dict:
    return {
        'year': year,
        **describe_stage(stage),
        'source': budget['source_pdf'],
        'lines': budget['appropriation_lines'],
        'by_category': budget['appropriation_by_category'],
        'printed_totals': budget['printed_totals']['appropriations'],
        'utility_budgets': utility_budgets(year, budget),
    }


def budget_sections(inputs: TownInputs) -> dict:
    """The `budget_revenues` and `budget_appropriations` sections. Without a budget for SITE_YEAR, they say so."""
    sections = {}
    for name, describe in (
        ('budget_revenues', revenues_of_year),
        ('budget_appropriations', appropriations_of_year),
    ):
        if SITE_YEAR in inputs.budgets:
            section = describe(SITE_YEAR, inputs.budgets[SITE_YEAR], inputs.documents.budget_stage(SITE_YEAR))
        else:
            reason = f'No line-level (FCOA) municipal budget for {SITE_YEAR} was readable for {inputs.town.place}.'
            section = {'year': SITE_YEAR, 'lines': None, 'not_available': reason}

        section['other_years'] = {
            str(year): describe(year, budget, inputs.documents.budget_stage(year))
            for year, budget in inputs.budgets.items()
            if year != SITE_YEAR
        }
        if inputs.town.code in FISCAL_YEAR_TOWNS:
            section['fiscal_year_note'] = FISCAL_YEAR_TOWNS[inputs.town.code]

        sections[name] = section

    return sections


def budget_checks(inputs: TownInputs) -> list[dict]:
    """The checks of every year's budget, and of its utilities' budgets."""
    checks = []
    for year, budget in inputs.budgets.items():
        checks += with_prefix(f'budget {year}: ', budget['checks'])
        for utility in utility_budgets(year, budget).values():
            checks += with_prefix(f'budget {year}: ', utility['checks'])

    return checks
