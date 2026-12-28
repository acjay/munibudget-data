"""Which documents each county's budget and debt are read from, as paths in data/raw/.

A county is here once its adopted budget for 2025 is, because that is the year that counties are compared by. An
introduced budget may stand in for it only if its property tax is the final levy (docs/methodology.md, 2.8).
"""

from typing import NamedTuple


class CountyDocuments(NamedTuple):
    """A county's documents, by the year of the budget, or the year at whose end the debt was counted."""

    budgets: dict[int, str]
    debt_statements: dict[int, str]


def adopted_budgets(folder: str, *years: int) -> CountyDocuments:
    """The adopted budgets of these years that were downloaded from a county's website."""
    return CountyDocuments({year: f'county_{folder}/{year}/{year}_Adopted_Budget.pdf' for year in years}, {})


# In the order of their names.
COUNTY_DOCUMENTS = {
    'Bergen': adopted_budgets('bergen', 2025),
    'Burlington': adopted_budgets('burlington', 2024, 2025, 2026),
    'Camden': adopted_budgets('camden', 2024, 2025),
    'Cumberland': adopted_budgets('cumberland', 2025),
    'Essex': adopted_budgets('essex', 2024, 2025),
    'Gloucester': adopted_budgets('gloucester', 2024, 2025, 2026),
    'Hudson': adopted_budgets('hudson', 2024, 2025, 2026),
    # A person saved these, because the county's site refuses scripts.
    'Middlesex': CountyDocuments(
        budgets={year: f'saved/13/{year} Adopted Budget.pdf' for year in (2024, 2025, 2026)},
        debt_statements={year: f'saved/13/{year} Annual Debt Statement.pdf' for year in (2024, 2025)},
    ),
    'Ocean': adopted_budgets('ocean', 2025),
    'Salem': adopted_budgets('salem', 2024, 2025, 2026),
    # Its 2026 budget has text that cannot be read without its fonts.
    'Union': adopted_budgets('union', 2024, 2025),
}
