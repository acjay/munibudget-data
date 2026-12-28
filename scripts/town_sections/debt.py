"""The town's debt: the `debt` section, from its latest Annual Debt Statement, and `debt_detail`, which has every
statement that was collected and what the state's budget database says.
"""

from extractions import Kind
from town_documents import document_name
from town_summary import debt_from_statement

from town_sections.checks import check
from town_sections.inputs import SITE_YEAR, TownInputs, read_copied, read_interim, read_table

DATABASE_YEARS = ('2024', '2025', '2026')

DATABASE_FIELDS = (
    'year',
    'gross_debt',
    'net_debt',
    'annual_debt_service',
    'total_principal_outstanding_service',
    'total_interest_service',
    'source_file',
    'source_locator',
)

# How far a printed percentage may be from the one that its figures give. The form prints three decimals; some audits
# round to two.
FORM_TOLERANCE = 0.001
AUDIT_TOLERANCE = 0.005


def debt_statements(inputs: TownInputs) -> dict[int, dict]:
    """The town's Annual Debt Statements by year, copied by eye or read by 68_ads_summary.py."""
    if not inputs.documents.debt_statements:
        return {}

    copied = read_copied(Kind.DEBT)
    names = {year: document_name(inputs.town.place, year) for year in inputs.documents.debt_statements}
    has_read_statement = any(name not in copied for name in names.values())
    read = read_interim(inputs.root, f'ads_{inputs.town.code}') if has_read_statement else {}

    return {year: copied[name] if name in copied else read[name] for year, name in names.items()}


def debt_section(statements: dict[int, dict]) -> dict | None:
    """The `debt` section, from the latest statement. None if there is no statement."""
    if not statements:
        return None

    latest = max(statements)

    return debt_from_statement(latest, statements[latest])


def debt_detail_section(inputs: TownInputs, statements: dict[int, dict]) -> dict:
    """The `debt_detail` section."""

    def describe_statement(year: int, statement: dict) -> dict:
        # A summary printed elsewhere can be for another day than the end of the year.
        as_of = statement['statement_date'] if statement.get('printed_in') else f'December 31, {year}'

        return {**statement, 'statement_as_of': as_of}

    return {
        'year': SITE_YEAR,
        'source': 'Annual Debt Statements (NJ DCA form) filed by the municipality; where none was collected, only the '
        'UFB-basis rows are given',
        'annual_debt_statements': {
            document_name(inputs.town.place, year): describe_statement(year, statement)
            for year, statement in statements.items()
        },
        'debt_service_in_budget_appropriations': {
            'definition': 'sum of lines categorised debtService in the adopted budget (item 3)',
            'by_year': {
                year: budget['appropriation_by_category'].get('debtService') for year, budget in inputs.budgets.items()
            },
        },
        'ufb_basis_rows': [
            {field: row[field] for field in DATABASE_FIELDS}
            for row in read_table(inputs.root, 'debt')
            if row['muni_code'] == inputs.town.code and row['basis'] == 'ufb' and row['year'] in DATABASE_YEARS
        ],
        'ufb_basis_note': 'Rows from the Division of Local Government Services UFB database (tidy debt.csv, basis '
        'ufb). Never added to the ADS rows: the two bases differ for some towns (e.g. Edison).',
    }


def debt_checks(inputs: TownInputs, statements: dict[int, dict]) -> list[dict]:
    checks = [
        check(
            f'ADS {document_name(inputs.town.place, year)}: {name.replace("_", " ")}',
            has_passed,
            str(statement['rows'].get('total')),
        )
        for year, statement in statements.items()
        for name, has_passed in (statement.get('checks') or {}).items()
    ]

    debt = debt_section(statements)
    if debt is None:
        return checks

    basis = debt['equalized_valuation_basis_3yr_avg']['value']
    if basis is None:
        return checks

    printed = debt['net_debt_pct_of_basis']['value']
    calculated = 100 * debt['net_debt']['value'] / basis
    is_from_audit = statements[debt['year']].get('printed_in') == 'audit'
    checks.append(
        check(
            f'ADS {document_name(inputs.town.place, debt["year"])}: net debt / valuation basis equals '
            'the printed percent',
            abs(printed - calculated) < (AUDIT_TOLERANCE if is_from_audit else FORM_TOLERANCE),
            f'{calculated:.4f} vs {printed}',
        )
    )

    return checks
