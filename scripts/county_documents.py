"""Which documents each county's budget and debt are read from, as paths in data/raw/.

Counties are compared by their adopted budgets for 2025. An introduced budget may stand in for one only if its property
tax is the final levy (docs/methodology.md, 2.8).
"""

from dataclasses import dataclass, field


@dataclass(frozen=True)
class Audit:
    """An audit whose notes print a summary of the Annual Debt Statement, starting on this page of the PDF file."""

    path: str
    page: int


@dataclass(frozen=True)
class CopiedByEye:
    """A debt statement that software cannot read, by the name of the extraction that has its figures."""

    name: str


# The path of an Annual Debt Statement, or what stands in for one.
type DebtDocument = str | Audit | CopiedByEye


@dataclass(frozen=True)
class CountyDocuments:
    """A county's documents, by the year of the budget, or the year at whose end the debt was counted."""

    budgets: dict[int, str] = field(default_factory=dict)
    debt: dict[int, DebtDocument] = field(default_factory=dict)


def adopted_budgets(folder: str, *years: int) -> dict[int, str]:
    """The adopted budgets of these years that were downloaded from a county's website."""
    return {year: f'county_{folder}/{year}/{year}_Adopted_Budget.pdf' for year in years}


def debt_statements(folder: str, *years: int) -> dict[int, DebtDocument]:
    """The Annual Debt Statements of these years that were downloaded from a county's website."""
    return {year: f'county_{folder}/{year}/{year}_Annual_Debt_Statement.pdf' for year in years}


def audit(folder: str, year: int, page: int) -> Audit:
    return Audit(f'county_{folder}/{year}/{year}_Audit_Report.pdf', page)


# In the order of their names.
COUNTY_DOCUMENTS = {
    'Bergen': CountyDocuments(
        adopted_budgets('bergen', 2025),
        # The amounts on the statement for 2025 are not in its text.
        {**debt_statements('bergen', 2024), 2025: CopiedByEye('bergencounty_2025')},
    ),
    'Burlington': CountyDocuments(
        adopted_budgets('burlington', 2024, 2025, 2026), debt_statements('burlington', 2024, 2025)
    ),
    'Camden': CountyDocuments(adopted_budgets('camden', 2024, 2025)),
    'Cumberland': CountyDocuments(adopted_budgets('cumberland', 2025), debt_statements('cumberland', 2025)),
    # The latest statement that the county has posted is for 2023.
    'Essex': CountyDocuments(adopted_budgets('essex', 2024, 2025), debt_statements('essex', 2023)),
    'Gloucester': CountyDocuments(
        adopted_budgets('gloucester', 2024, 2025, 2026),
        {2024: audit('gloucester', 2024, 59), 2025: audit('gloucester', 2025, 51)},
    ),
    'Hudson': CountyDocuments(adopted_budgets('hudson', 2024, 2025, 2026), debt_statements('hudson', 2024, 2025)),
    # The text of its statement for 2024 cannot be read without its fonts.
    'Hunterdon': CountyDocuments(debt=debt_statements('hunterdon', 2025)),
    # A person saved these, because the county's site refuses scripts.
    'Middlesex': CountyDocuments(
        {year: f'saved/13/{year} Adopted Budget.pdf' for year in (2024, 2025, 2026)},
        {year: f'saved/13/{year} Annual Debt Statement.pdf' for year in (2024, 2025)},
    ),
    # The county's page for its 2025 budget has only the introduced one, whose property tax is not the final levy.
    'Monmouth': CountyDocuments(debt=debt_statements('monmouth', 2024, 2025)),
    'Ocean': CountyDocuments(adopted_budgets('ocean', 2025), debt_statements('ocean', 2025)),
    'Salem': CountyDocuments(adopted_budgets('salem', 2024, 2025, 2026), {2025: audit('salem', 2025, 59)}),
    'Sussex': CountyDocuments(debt={**debt_statements('sussex', 2024), 2025: audit('sussex', 2025, 56)}),
    # The text of its budget for 2026 cannot be read without its fonts. The link to its debt statement for 2025 is dead.
    'Union': CountyDocuments(
        adopted_budgets('union', 2024, 2025), {**debt_statements('union', 2024), 2025: audit('union', 2025, 46)}
    ),
}
