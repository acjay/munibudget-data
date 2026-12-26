"""Checks that the tables agree with themselves and with each other. Writes the report docs/checks.md.

  python3 -I <repository>/scripts/30_checks.py

Run it in a folder made by rebuild.py. The rows that fail a check are also written to data/interim/check_*.csv. A
failure is reported, not corrected: most are errors in what a town or the state published.
"""

import re
from collections.abc import Iterable
from pathlib import Path

import pandas as pd

TABLES = Path('data/tidy')
INTERIM = Path('data/interim')
REPORT = Path('docs/checks.md')

TOWN_YEAR = ['muni_code', 'year']

# The kinds of property that the general tax is on.
TAXABLE_CLASSES = ['1', '2', '3A', '3B', '4A', '4B', '4C']

# Tolerances: percent of the total, dollars, and the tax rate per $100 of value.
SUM_TOLERANCE = 1
LEVY_TOLERANCE = 0.2
DOLLAR = 1
RATE_TOLERANCE = 0.005
WIDE_RATE_TOLERANCE = 0.02

# Spending outside the general budget should be near the revenue that pays for it: within this part of it, or of
# $1,000 if it is less than that.
NEAR = 0.05
LEAST_COMPARED = 1000

# How many of the codes without a match are listed.
LISTED_CODES = 6

# The school districts of the six towns that were collected first, which the report calls Tier 1.
FIRST_DISTRICTS = ('233120', '231290', '235850', '232150', '234910', '234130')


def read_table(name: str, columns: list[str] | None = None) -> pd.DataFrame:
    """One of the tables, with its codes as text, because they can start with a zero."""
    return pd.read_csv(TABLES / f'{name}.csv', dtype={'muni_code': str, 'district_code': str}, usecols=columns)


def percent_over(amount: pd.Series, expected: pd.Series) -> pd.Series:
    """How much more an amount is than expected, in percent."""
    return (amount / expected - 1) * 100


def list_or_none(items: Iterable[str]) -> str:
    return ', '.join(items) or 'none'


def sum_by_town(table: pd.DataFrame, column: str) -> pd.Series:
    """A column's sum for each town and year."""
    return table.groupby(TOWN_YEAR)[column].sum()


def summarize_offenders(rows: pd.DataFrame, by: str | list[str]) -> str:
    """A table of how many rows are beyond the tolerance, and the middle difference."""
    groups = rows.groupby(by)

    return pd.DataFrame(
        {'rows': groups.size(), 'beyond_1pct': groups.off.sum(), 'median_pct_diff': groups.pct.median().round(3)}
    ).to_markdown()


def check_classes(ratables: pd.DataFrame, net_taxable: pd.DataFrame, first_towns: set[str]) -> list[str]:
    """Check that the values of the classes of property add up to the net taxable value."""
    classes = ratables[ratables.property_class.isin(TAXABLE_CLASSES)]
    is_tax_list = classes.source_file.str.contains('modiv')
    classes = classes.assign(source=is_tax_list.map({True: 'MOD-IV', False: 'DLGS lirateables'}))
    sums = classes.groupby(['source', *TOWN_YEAR]).assessed_value.sum().rename('class_sum').reset_index()
    sums = sums.merge(net_taxable, on=TOWN_YEAR)
    sums['pct'] = percent_over(sums.class_sum, sums.net_taxable)
    sums['off'] = sums.pct.abs() > SUM_TOLERANCE

    offenders = sums[sums.off]
    columns = [*TOWN_YEAR, 'class_sum', 'net_taxable', 'pct', 'source', 'off']
    offenders.sort_values('pct')[columns].to_csv(INTERIM / 'check_class_sum_offenders.csv', index=False)
    listed = list_or_none(
        f'{row.muni_code}/{row.year}/{row.source}: {row.pct:.2f}%'
        for row in offenders[offenders.muni_code.isin(first_towns)].itertuples()
    )

    return [
        '## 1. Taxable class values sum to net taxable value (tolerance 1%)',
        summarize_offenders(sums, ['source', 'year']),
        f'\nTier 1 towns beyond 1%: {listed}',
    ]


def check_rates(levies: pd.DataFrame, net_taxable: pd.DataFrame, first_towns: set[str]) -> list[str]:
    """Check that the general tax rate, on the net taxable value, raises the total levy."""
    totals = levies[levies.component == 'total_general'][[*TOWN_YEAR, 'rate', 'levy']]
    totals = totals.merge(net_taxable, on=TOWN_YEAR)
    totals['calc'] = totals.rate / 100 * totals.net_taxable
    totals['pct'] = percent_over(totals.calc, totals.levy)
    totals['off'] = totals.pct.abs() > SUM_TOLERANCE

    offenders = totals[totals.off]
    offenders.to_csv(INTERIM / 'check_rate_levy_offenders.csv', index=False)
    listed = list_or_none(
        f'{row.muni_code}/{row.year}: {row.pct:.2f}%'
        for row in offenders[offenders.muni_code.isin(first_towns)].itertuples()
    )

    return [
        '\n## 2. Published general rate x net taxable ~ published total levy (tolerance 1%)',
        summarize_offenders(totals, 'year'),
        f'\nTier 1 beyond 1%: {listed}',
    ]


def check_levy_parts(levies: pd.DataFrame) -> list[str]:
    """Check that the parts of the levy, and of the rate, add up to the published totals."""
    totals = levies[levies.component == 'total_general']

    # A colon is in the names of special districts, whose taxes are apart from the general levy.
    parts = levies[~levies.component.str.contains(':') & (levies.component != 'total_general')]

    def compare(column: str) -> pd.DataFrame:
        sums = sum_by_town(parts, column).rename('part_sum').reset_index()

        return sums.merge(totals[[*TOWN_YEAR, column]], on=TOWN_YEAR)

    amounts = compare('levy')
    amounts['pct'] = percent_over(amounts.part_sum, amounts.levy)
    offenders = amounts[amounts.pct.abs() > LEVY_TOLERANCE]
    listed = ', '.join(f'{row.muni_code}/{row.year} {row.pct:.2f}%' for row in offenders.itertuples())

    rates = compare('rate')
    difference = (rates.part_sum - rates.rate).abs()

    return [
        (
            f'\n## 3. Levy components sum to total levy (0.2%)\n{len(amounts)} town-years checked, {len(offenders)} beyond '
            f'tolerance{": " if listed else ""}{listed}'
        ),
        (
            f'Component rates sum to published general rate within 0.005: {(difference <= RATE_TOLERANCE).mean() * 100:.1f}% '
            f'of {len(rates)}; beyond 0.02: {(difference > WIDE_RATE_TOLERANCE).sum()} (published rates are rounded to 3 '
            'decimals and component rates are computed, so small gaps are expected)'
        ),
    ]


def check_budgets_balance(revenues: pd.DataFrame, appropriations: pd.DataFrame, first_towns: set[str]) -> list[str]:
    """Check that each budget in the state's database has as much revenue as spending."""
    is_revenue_total = (revenues.basis == 'ufb_anticipated_budget') & (revenues.category == 'total')
    is_spending_total = (appropriations.basis == 'ufb_budget_by_service') & (appropriations.function == 'total')
    totals = pd.concat(
        [
            sum_by_town(revenues[is_revenue_total], 'amount').rename('rev'),
            sum_by_town(appropriations[is_spending_total], 'amount').rename('app'),
        ],
        axis=1,
    )
    totals = totals.dropna().reset_index()
    totals['diff'] = totals.rev - totals.app
    totals['off'] = totals['diff'].abs() > DOLLAR

    offenders = totals[totals.off]
    offenders.to_csv(INTERIM / 'check_ufb_rev_vs_app_offenders.csv', index=False)
    by_year = totals.groupby('year')
    first = offenders[offenders.muni_code.isin(first_towns)]
    listed = list_or_none(
        f'{code}/{year}: {difference:,.2f}'
        for code, year, difference in zip(first.muni_code, first.year, first['diff'], strict=True)
    )

    return [
        '\n## 4. UFB anticipated revenues total = appropriations by service total (tolerance $1)',
        pd.DataFrame({'town_years': by_year.size(), 'unequal': by_year.off.sum()}).to_markdown(),
        f'\nTier 1 town-years unequal: {listed}',
    ]


def check_other_funds() -> list[str]:
    """Compare spending outside the general budget, from 35_outside_general_budget.py, with what pays for it."""
    rows = pd.read_csv(INTERIM / 'check_outside_general_budget.csv', dtype={'muni_code': str})
    spending = rows.outside_general_budget
    difference = (spending - (rows.other_fund_revenue + rows.grant_revenue)).abs()
    is_near = difference <= NEAR * spending.abs().clip(lower=LEAST_COMPARED)

    def billions(amounts: pd.Series) -> str:
        return f'${amounts.sum() / 1e9:.2f} billion'

    return [
        (
            '\n## 5. Spending outside the general budget vs the revenue that pays for it\n'
            'Spending outside the general budget = by-service appropriations minus general-budget appropriations '
            "(scripts/35): grants, open space, trust funds and utilities together. The revenue is the other funds' "
            'anticipated revenue plus the grants, which the form counts inside general-budget revenue.'
        ),
        (
            f'{len(rows)} town-years. All together: {billions(spending)} of spending, {billions(rows.other_fund_revenue)} of '
            f"other funds' revenue and {billions(rows.grant_revenue)} of grants. Within 5% in {is_near.sum()} town-years "
            f'({is_near.mean() * 100:.0f}%).'
        ),
        (
            'Towns do not all fill in the form the same way: in the 2024 budget of Piscataway (1217), for example, the '
            'grants column is empty and the grants are in the general budget. So this spending cannot be split into grants '
            'and other funds, and must not be shown as grants.'
        ),
    ]


def read_members(cells: pd.Series) -> set[str]:
    """The codes of the towns in every school district, from cells such as "1210(Metuchen);1205"."""
    without_names = (re.sub(r'\([^)]*\)', '', cell) for cell in cells.dropna())
    codes = {code.strip() for cell in without_names for code in re.split(r'[;|,]', cell)}

    return codes - {''}


def check_codes(tables: dict[str, pd.DataFrame], town_codes: set[str]) -> list[str]:
    """Check that every town and school district in the tables is in the table that lists them all."""

    def describe(codes: set[str]) -> tuple[int, list[str]]:
        unknown = sorted(codes - town_codes)

        return len(unknown), unknown[:LISTED_CODES]

    lines = ['\n## 6. Join orphans']
    for name, table in tables.items():
        count, listed = describe(set(table.muni_code))
        lines.append(f'- {name}: {count} muni_codes not in municipalities.csv {listed}')

    districts = read_table('school_districts')
    district_codes = set(districts.district_code)
    count, listed = describe(read_members(districts.member_munis))
    lines.append(f'- school_districts.member_munis: {count} not in municipalities {listed}')

    finance, outcomes = (
        len(set(read_table(name, ['district_code']).district_code) - district_codes)
        for name in ('school_finance', 'school_outcomes_2024')
    )
    present = ', '.join(f'{code}={code in district_codes}' for code in FIRST_DISTRICTS)

    return [
        *lines,
        f'- school_finance districts not in school_districts: {finance}; school_outcomes_2024: {outcomes}',
        f'- Tier 1 districts present: {present}',
    ]


def compare_documents(levies: pd.DataFrame, revenues: pd.DataFrame, appropriations: pd.DataFrame) -> list[str]:
    """Compare the figures in the first towns' own budget documents with the tables."""
    figures = read_table('budget_pdf_key_figures').drop_duplicates([*TOWN_YEAR, 'measure'], keep='first')
    documents = figures.pivot_table(index=TOWN_YEAR, columns='measure', values='amount', aggfunc='first').reset_index()

    is_revenue_total = (revenues.basis == 'ufb_general_budget') & (revenues.category == 'total')
    is_spending_total = (appropriations.basis == 'ufb_general_budget') & (appropriations.function == 'total')
    parts = levies.pivot_table(index=TOWN_YEAR, columns='component', values='levy', aggfunc='sum')
    for column in (
        sum_by_town(revenues[is_revenue_total], 'amount').rename('ufb_gen_rev'),
        sum_by_town(appropriations[is_spending_total], 'amount').rename('ufb_gen_app'),
        parts[['municipal', 'library']],
    ):
        documents = documents.merge(column.reset_index(), how='left')

    total_revenues, total_spending = documents.total_general_revenues, documents.total_general_appropriations
    levied = documents.municipal.fillna(0) + documents.library.fillna(0)
    documents = documents.assign(
        rev_eq_app_in_pdf=(total_revenues - total_spending).abs() < DOLLAR,
        pdf_rev_vs_ufb=total_revenues - documents.ufb_gen_rev,
        pdf_app_vs_ufb=total_spending - documents.ufb_gen_app,
        local_tax_vs_taxation_municipal=documents.local_tax_municipal_purposes - documents.municipal,
        raised_vs_taxation_municipal_plus_library=documents.amount_to_be_raised_by_taxes_municipal_budget - levied,
        grant_rev_minus_grant_app=documents.revenue_public_private_offset_by_appropriations
        - documents.appropriations_public_private_offset_by_revenues,
    )
    documents.to_csv(INTERIM / 'check_tier1_budget_pdf_vs_tidy.csv', index=False)
    shown = [
        *TOWN_YEAR,
        'rev_eq_app_in_pdf',
        'pdf_rev_vs_ufb',
        'local_tax_vs_taxation_municipal',
        'raised_vs_taxation_municipal_plus_library',
        'grant_rev_minus_grant_app',
    ]

    return [
        '\n## 7. Tier 1 adopted-budget PDFs vs tidy tables (data/interim/check_tier1_budget_pdf_vs_tidy.csv)',
        documents[shown].round(2).to_markdown(index=False),
    ]


def main() -> None:
    towns = pd.read_csv(TABLES / 'municipalities.csv', dtype=str)
    first_towns = set(towns[towns.tier == '1'].muni_code)
    ratables, levies = read_table('ratables'), read_table('tax_levies')
    revenues, appropriations = read_table('muni_revenues'), read_table('muni_appropriations')

    is_net_taxable = ratables.property_class == 'net_taxable'
    net_taxable = ratables[is_net_taxable].groupby(TOWN_YEAR).assessed_value.first().rename('net_taxable').reset_index()
    tables_of_towns = {
        'ratables': ratables,
        'tax_levies': levies,
        'muni_revenues': revenues,
        'muni_appropriations': appropriations,
        'demographics': read_table('demographics', ['muni_code']),
        'avg_residential_bill': read_table('avg_residential_bill', ['muni_code']),
    }

    report = '\n'.join(
        [
            '# Automated checks (scripts/30_checks.py)\n',
            *check_classes(ratables, net_taxable, first_towns),
            *check_rates(levies, net_taxable, first_towns),
            *check_levy_parts(levies),
            *check_budgets_balance(revenues, appropriations, first_towns),
            *check_other_funds(),
            *check_codes(tables_of_towns, set(towns.muni_code)),
            *compare_documents(levies, revenues, appropriations),
        ]
    )
    REPORT.parent.mkdir(exist_ok=True)
    REPORT.write_text(f'{report}\n')
    print(report)


if __name__ == '__main__':
    main()
