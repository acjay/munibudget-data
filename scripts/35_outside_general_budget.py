"""Adds to muni_appropriations.csv the spending outside each town's general budget, by service.

The User-Friendly Budget database gives two appropriation figures per service: the total for all operating
funds, and the general budget. The form behind it (sheet UFB-3) shows what else the total holds: public and
private programs offset by revenues (grants), open space, trust funds, and each utility. This script stores the
difference as rows with the basis `ufb_outside_general_budget`. The database does not split it any further, so
the rows must not be shown as grants: across the state, grants are about a seventh of the money.

Running it again replaces its own rows. It also writes `data/interim/check_outside_general_budget.csv`, which
sets the difference beside the revenue of the other funds plus grants, for scripts/30_checks.py.

Usage: python3 -I scripts/35_outside_general_budget.py, from the folder that holds data/, after 16_ufb_tidy.py.
"""

import pandas

TABLES = 'data/tidy'
CHECK_FILE = 'data/interim/check_outside_general_budget.csv'
BASIS = 'ufb_outside_general_budget'
TOWN_YEAR = ['muni_code', 'year']

# Differences smaller than this, in dollars, are rounding.
SMALLEST_DIFFERENCE = 0.005


def outside_general_budget(appropriations: pandas.DataFrame) -> pandas.DataFrame:
    """The new rows: for each town, year and service, all operating funds minus the general budget."""

    def by_service(basis: str) -> pandas.Series:
        rows = appropriations[appropriations.basis == basis]

        return rows.groupby([*TOWN_YEAR, 'function']).amount.sum()

    difference = (by_service('ufb_budget_by_service') - by_service('ufb_general_budget')).dropna()
    rows = difference[difference.abs() >= SMALLEST_DIFFERENCE].rename('amount').reset_index()

    return rows.assign(
        basis=BASIS,
        line_label=rows.function.str.replace('_', ' ') + ' (by-service minus general-budget)',
        object='',
        caps='',
        source_file='derived from muni_appropriations.csv bases ufb_budget_by_service and ufb_general_budget',
        source_locator='difference per function',
    )


def funding(rows: pandas.DataFrame, revenues: pandas.DataFrame) -> pandas.DataFrame:
    """Each town and year's difference, beside the revenue that should pay for it.

    On the revenue side the form counts grants inside the general budget, so the other funds' revenue leaves
    them out, and they are a column of their own.
    """

    def total(table: pandas.DataFrame) -> pandas.Series:
        return table.groupby(TOWN_YEAR).amount.sum()

    lines = revenues[revenues.category != 'total']
    general = lines[lines.basis == 'ufb_general_budget']

    return pandas.DataFrame(
        {
            'outside_general_budget': total(rows[rows.function != 'total']),
            'other_fund_revenue': total(lines[lines.basis == 'ufb_anticipated_budget']) - total(general),
            'grant_revenue': total(general[general.category == 'grants_offset_by_appropriations']),
        }
    ).dropna()


def main() -> None:
    appropriations = pandas.read_csv(f'{TABLES}/muni_appropriations.csv', dtype={'muni_code': str})
    revenues = pandas.read_csv(f'{TABLES}/muni_revenues.csv', dtype={'muni_code': str})

    appropriations = appropriations[appropriations.basis != BASIS]
    rows = outside_general_budget(appropriations)
    pandas.concat([appropriations, rows[appropriations.columns]]).to_csv(
        f'{TABLES}/muni_appropriations.csv', index=False
    )

    funding(rows, revenues).reset_index().to_csv(CHECK_FILE, index=False)
    print(f'{len(rows)} rows added')


if __name__ == '__main__':
    main()
