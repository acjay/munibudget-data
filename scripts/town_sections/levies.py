"""The property tax: the `levy_split` section, which divides the town's levy among the governments that it pays for, and
the `county_share` section, which gives the town's part of its county's levy.
"""

from town_sections.budgets import FISCAL_YEAR_TOWNS, RAISED_BY_TAXES, RAISED_FOR_SCHOOLS, sum_of_account
from town_sections.checks import CENT, check, check_not_run, format_amount, with_prefix
from town_sections.inputs import SITE_YEAR, TownInputs, read_table

# The counties whose own budget is collected, with the file that has it (73_county_budgets.py).
COUNTY_BUDGETS = {'Middlesex': 'data/counties/middlesex.json'}


def levy_split(inputs: TownInputs) -> dict:
    """The `levy_split` section."""

    def parts_of(levy: dict) -> dict:
        return {name: levy[name] for name in ('figures', 'special_and_fire_districts', 'checks')}

    county = inputs.town.county

    return {
        'year': SITE_YEAR,
        'source': f'NJ Division of Taxation, Abstract of Ratables, {county} County files '
        f'(nj_taxation/abstract_of_ratables/{county.replace(" ", "")}<year>.xlsx); special districts from tidy tax_levies.csv built '
        'from the same file',
        **parts_of(inputs.levies[SITE_YEAR]),
        'other_years': {
            str(year): {'year': year, **parts_of(levy)} for year, levy in inputs.levies.items() if year != SITE_YEAR
        },
    }


def check_levy_against_budget(inputs: TownInputs, year: int) -> dict:
    """Check that the town's own part of the levy is what its budget says it raises by taxes."""
    unchecked_name = f'levy {year}: municipal purpose + municipal library = budget {RAISED_BY_TAXES}'
    if inputs.town.code in FISCAL_YEAR_TOWNS:
        return check_not_run(unchecked_name, FISCAL_YEAR_TOWNS[inputs.town.code])

    if year not in inputs.budgets:
        return check_not_run(unchecked_name, f'no line-level adopted budget for {year} for {inputs.town.place}')

    figures = inputs.levies[year]['figures']
    municipal = figures['municipal_purpose']['value']
    library = figures['municipal_library']['value']
    open_space = figures['municipal_open_space']['value']

    # A town with a Type I school district raises part of the school tax in its own budget, and the levy counts that
    # part as school tax. A town that raises nothing by taxes, such as Washington Township in Burlington County, prints
    # no total for them.
    budget = inputs.budgets[year]
    for_schools = sum_of_account(budget, RAISED_FOR_SCHOOLS)
    budgeted = round(budget['printed_totals']['revenues'].get(RAISED_BY_TAXES, 0) - for_schools, 2)

    # Some towns' budgets include the open space tax, and others keep it apart.
    is_equal_without_open_space = abs(municipal + library - budgeted) < CENT
    is_equal_with_open_space = abs(municipal + library + open_space - budgeted) < CENT
    includes_open_space = is_equal_with_open_space and not is_equal_without_open_space

    levied = municipal + library + (open_space if includes_open_space else 0)
    detail = f'municipal {format_amount(municipal)} + library {format_amount(library)}'
    if includes_open_space:
        detail += f' + open space {format_amount(open_space)}'

    detail += f' = {format_amount(levied)} vs {RAISED_BY_TAXES} {format_amount(budgeted)}'
    if for_schools:
        detail += f', without the {format_amount(for_schools)} for school purposes ({RAISED_FOR_SCHOOLS})'

    return check(
        f'levy {year}: municipal purpose + municipal library = budget amount to be raised by taxes ({RAISED_BY_TAXES})',
        is_equal_without_open_space or is_equal_with_open_space,
        detail,
    )


def levy_checks(inputs: TownInputs) -> list[dict]:
    checks = []
    for year, levy in inputs.levies.items():
        checks += with_prefix(f'levy split {year}: ', levy['checks'])
        checks.append(check_levy_against_budget(inputs, year))

    return checks


def county_share(inputs: TownInputs) -> dict:
    """The `county_share` section."""
    county = inputs.town.county
    section = {
        'year': SITE_YEAR,
        'source': f'Abstract of Ratables, {county} County files (county columns and printed county total row)',
        'county': county,
        **inputs.county_shares[SITE_YEAR],
        'other_years': {str(year): share for year, share in inputs.county_shares.items() if year != SITE_YEAR},
    }
    if county in COUNTY_BUDGETS:
        section['county_budget'] = COUNTY_BUDGETS[county]

    section['not_collected'] = 'a separately printed apportionment ratio; see missing_from_this_draft'

    return section


def county_checks(inputs: TownInputs) -> list[dict]:
    """Checks that the levies of all the county's municipalities add up to the county's printed totals."""
    municipalities = [row for row in read_table(inputs.root, 'municipalities') if row['county'] == inputs.town.county]

    return [
        check(
            f'county {year}: sum of the {len(municipalities)} municipalities equals the printed county total ({levy})',
            result['passed'],
            f'sum {format_amount(result["sum_of_municipality_rows"])} '
            f'vs printed {format_amount(result["printed_total"])}',
        )
        for year, share in inputs.county_shares.items()
        for levy, result in share['checks']['sum_of_municipality_rows_equals_printed_county_total'].items()
    ]
