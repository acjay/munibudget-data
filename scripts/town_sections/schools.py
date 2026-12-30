"""The `school_district` section: the budget of the district that serves the town, and how much of it the town pays.

A few towns have their own district for the younger grades and share a regional one for the older. Their files have a
`regional_school_district` section too, of the same shape.
"""

import re
import subprocess
from itertools import product

from town_sections.checks import DOLLAR, check, format_amount
from town_sections.inputs import SITE_YEAR, TownInputs

# The school years that the state's budget form for 2025-26 prints, in the order of its columns.
SCHOOL_YEARS = ('2023-24', '2024-25', '2025-26')

# The accounts of the local tax levy: for the general fund, and for debt service.
LEVY_ACCOUNTS = ('10-1210', '40-1210')

# What the name of a second levy line for debt service has, in a district that merged with another. Its account is the same.
PREMERGER_DEBT = 'Premerger'

# The start of the accounts for tuition that the district pays to others.
TUITION_ACCOUNT = '11-000-100'

# The account for the teaching in the district's own preschool.
PRESCHOOL_ACCOUNT = '20-218-100-XXX'

# The last grade, in the way that the directory writes the grades of a district, e.g. "PK-12".
LAST_GRADE = '12'

# The parts of the Abstract's levy that go to schools: the town's own district, one that it shares, and schools that
# the town pays for in its own budget.
OWN_DISTRICT_LEVIES = ('school_district', 'school_local')
SHARED_DISTRICT_LEVY = 'school_regional_consolidated_joint'

# How the budget of a shared school district names a town, or the start of that, where its own name does not tell which
# one it is, by code. Medford's is here because Medford Lakes starts the same way.
SCHOOL_BUDGET_NAMES = {
    '0112': 'Hamilton Twp',
    '0212': 'E Rutherford',
    '0303': 'Bordentown City',
    '0304': 'Bordentown Twp',
    '0320': 'Medford Twp',
    '0324': 'Mt Laurel',
    '0328': 'Pemberton Borough',
    '0404': 'Bellwmar',
    '0405': 'Berlin Boro',
    '0719': 'So Orange Vil Twp',
    '0805': 'Franklin Twp',
    '0808': 'Harrison',
    '0823': 'Woodbury Hts',
    '1005': 'Clinton Town',
    '1016': 'Kingswood',
    '1018': 'Lebanon Boro',
    '1019': 'Lebanon Twp',
    '1021': 'Raritan Twp',
    '1106': 'Hopewell Twp',
    '1345': 'Shrewsbury Boro',
    '1346': 'Shrewsbury T',
    '1406': 'Chester Boro',
    '1410': 'E Hanover',
    '1434': 'Rockaway Boro',
    '1435': 'Rockaway Twp',
    '1407': 'Chester T',
    '1418': 'Mendham Boro',
    '1419': 'Mendham T',
    '1438': 'Washington Twp',
    '1525': 'Pt. Pleasant Beach',
    '1901': 'Andover B',
    '1906': 'Franklin Boro',
    '2122': 'Washington Twp',
}

# A whole amount, with or without commas, e.g. "45,573,917" or "0". Not part of a longer number.
WHOLE_AMOUNT = re.compile(r'(?<![\d,])\d{1,3}(?:,\d{3})+(?![\d,])|(?<![\d,])\d+(?![\d,])')


def is_regional(inputs: TownInputs, school: dict) -> bool:
    """Whether a school budget is the regional district's, in a town that has its own district too."""
    return inputs.regional_school is not None and school['district'] == inputs.regional_school['district']


def levies_by_school_year(report: str) -> dict[str, int]:
    """The district's local tax levy in each of SCHOOL_YEARS, from the text of its budget form.

    Each levy account has a line that ends with an amount for each year. A district without debt has only the first,
    and one that merged with another can have a second line for debt service, for the debt from before the merger.
    A district that is newer than the first year has a blank there, so the earlier years are left out.
    """
    totals: dict[str, int] = {}
    for account, is_premerger in product(LEVY_ACCOUNTS, (False, True)):
        lines = (
            line
            for line in report.splitlines()
            if account in line and 'Local Tax Levy' in line and (PREMERGER_DEBT in line) == is_premerger
        )
        line = next(lines, None)
        if line is None:
            continue

        _, after_account = line.split(account, 1)
        amounts = [int(amount.replace(',', '')) for amount in WHOLE_AMOUNT.findall(after_account)]
        latest_amounts = amounts[-len(SCHOOL_YEARS) :]
        latest_years = SCHOOL_YEARS[-len(latest_amounts) :] if latest_amounts else ()
        for school_year, amount in zip(latest_years, latest_amounts, strict=True):
            totals[school_year] = totals.get(school_year, 0) + amount

    return totals


def abstract_levies(inputs: TownInputs, school: dict) -> dict[int, float]:
    """The town's levy for a school district in each tax year, from the Abstract of Ratables.

    The Abstract does not name districts. If the town has two, its own one's levy is apart from the regional one's.
    """
    if inputs.regional_school is None:
        parts = (*OWN_DISTRICT_LEVIES, SHARED_DISTRICT_LEVY)
    elif is_regional(inputs, school):
        parts = (SHARED_DISTRICT_LEVY,)
    else:
        parts = OWN_DISTRICT_LEVIES

    return {
        year: sum(levy['figures'][name]['value'] for name in parts if name in levy['figures'])
        for year, levy in inputs.levies.items()
    }


def levy_raised_by_town(inputs: TownInputs) -> float:
    """The school tax that the town raises in its own budget, not the school district's.

    Summit and Montclair do. The Abstract lists that part apart, as the local school levy. For the towns of the Long
    Beach Island district it has the district's levy there instead: a district that several towns share is not in the
    budget of any of them.
    """
    if len(inputs.school['levies_by_town']) > 1:
        return 0

    return inputs.levies[SITE_YEAR]['figures']['school_local']['value']


def state_aid_for_schools(inputs: TownInputs) -> float:
    """The part of the school levy that state aid pays, which the Abstract's levy leaves out. Mostly cities have any."""
    aid = inputs.levies[SITE_YEAR]['figures'].get('state_aid_for_schools')

    return aid['value'] if aid else 0


def state_aid_for_district(inputs: TownInputs, school: dict) -> float:
    """The part of one district's levy that state aid pays.

    The Abstract has one figure for all of the town's districts. If there are two, and what is missing from both levies
    adds up to that figure, each district's part is what is missing from its own. Otherwise it all goes to the first.
    """
    aid = state_aid_for_schools(inputs)
    if not aid or inputs.regional_school is None:
        return aid

    missing = {
        district['district']: town_levy_in_school_budget(inputs, district)
        - abstract_levies(inputs, district)[SITE_YEAR]
        for district in (inputs.school, inputs.regional_school)
    }
    if min(missing.values()) >= 0 and abs(sum(missing.values()) - aid) < DOLLAR:
        return missing[school['district']]

    return 0 if is_regional(inputs, school) else aid


def town_levy_in_school_budget(inputs: TownInputs, school: dict) -> float:
    """The town's levy as the school budget prints it. Raises ValueError unless exactly one of its towns fits."""
    levies = school['levies_by_town']
    if len(levies) == 1:
        [levy] = levies.values()

        return levy

    # The budgets shorten some names ("N Brunswick Twp"), which only matters in a district with several towns.
    town = inputs.town
    listed_name = SCHOOL_BUDGET_NAMES.get(town.code)
    starts = (listed_name,) if listed_name else (town.full_name, f'{town.place} ')
    [levy] = [levy for name, levy in levies.items() if name == town.place or name.startswith(starts)]

    return levy


def tuition_for_other_districts(school: dict) -> float:
    return sum(
        line['amount_2025_26'] or 0
        for line in school['appropriation_lines']
        if (line['account'] or '').startswith(TUITION_ACCOUNT)
    )


def goes_to_last_grade(school: dict) -> bool:
    """Whether a district teaches every grade up to the last. One that runs no schools has no grades."""
    return school['grades'] is not None and school['grades'].endswith(LAST_GRADE)


def read_budget_form(inputs: TownInputs, school: dict) -> str:
    """The text of the district's budget form."""
    folder = school['source_file'].split('/')[1]
    path = inputs.root / 'data/raw/njdoe_ufb' / folder / 'UFB_2025-26.pdf'

    return subprocess.run(['pdftotext', '-layout', path, '-'], capture_output=True, text=True, check=True).stdout


def notes_on_district(inputs: TownInputs, school: dict) -> dict:
    """The fields that only some kinds of district need.

    A district that several towns share gets `town_share`, the town's part of its levy. The section's amounts stay the
    whole district's. A district that stops before the last grade gets a note on where its older students go, and one
    that runs no schools gets a note on where all of them go.
    """
    notes = {}
    raised_by_town = levy_raised_by_town(inputs)
    if raised_by_town and not is_regional(inputs, school):
        notes['town_school_levy_note'] = (
            f'The town also raised {format_amount(raised_by_town)} in {SITE_YEAR} for schools in its own budget. It is '
            "not in the district's, so not in this section."
        )

    levies = school['levies_by_town']
    if len(levies) > 1:
        notes['town_share'] = {
            'value': round(town_levy_in_school_budget(inputs, school) / sum(levies.values()), 6),
            'source': school['source_file'].split(' (')[0],
            'note': "the town's levy / the levies of every town in the district, as the budget prints them under "
            'Estimated Tax Rates ("Total School Levy"): '
            + ', '.join(f'{name} {format_amount(levy)}' for name, levy in levies.items()),
        }
        notes['shared_district_note'] = "Every amount in this section is the whole district's, not the town's."

    grades = school['grades']
    if grades is None:
        tuition = format_amount(tuition_for_other_districts(school))
        notes['no_schools_note'] = (
            'The district runs no schools. It pays other districts tuition to teach its students, which is in '
            f'spending_lines ({TUITION_ACCOUNT}-XXX, {tuition}, with tuition for special education).'
        )
        if any(line['account'] == PRESCHOOL_ACCOUNT for line in school['appropriation_lines']):
            notes['no_schools_note'] += f' The only teaching it pays for itself is preschool ({PRESCHOOL_ACCOUNT}).'

        if inputs.regional_school:
            notes['no_schools_note'] += (
                f' Older students go to the {inputs.regional_school["district"]}, which is in regional_school_district.'
            )
    elif not goes_to_last_grade(school) and inputs.regional_school:
        notes['older_students_note'] = (
            f'The district teaches grades {grades}. Older students go to the {inputs.regional_school["district"]}, '
            'which is in regional_school_district.'
        )
    elif not goes_to_last_grade(school):
        tuition = format_amount(tuition_for_other_districts(school))
        notes['older_students_note'] = (
            f'The district teaches grades {grades}. It pays other districts tuition for its older students, which is '
            f'in spending_lines ({TUITION_ACCOUNT}-XXX, {tuition}, with tuition for special education).'
        )

    return notes


def costs_per_student(school: dict) -> dict:
    """The state's costs per student, with a note on them. It gives none for a district that runs no schools."""
    if not school['tges_2025_26']:
        return {}

    return {
        'cost_per_pupil_tges': school['tges_2025_26'],
        'tges_note': "NJDOE Taxpayers' Guide to Education Spending 2026 release: amounts per pupil, compared within "
        'the group each entry names; 2023-24 and 2024-25 actual, 2025-26 budgeted',
    }


def school_section(inputs: TownInputs, school: dict) -> dict:
    """The section on one of the town's school districts."""
    revenues = school['general_fund_summary']

    return {
        'year': '2025-26 school year',
        'source': school['source_file'],
        'district': school['district'],
        'district_code': school['district_code'],
        'grades': school['grades'],
        'revenues_general_fund': {
            'local_tax_levy_base_budget_10-1210': school['local_levy_general_fund'],
            'local_tax_levy_debt_service_40-1210': school['local_levy_debt_service'],
            'local_levy_total': school['local_levy_in_ufb'],
            'state_aid': revenues.get('state_aid'),
            'federal': revenues.get('federal'),
            'tuition': revenues.get('tuition', 0),
            'other_local': revenues.get('other_local'),
            'fund_balance_and_other_sources': revenues.get('fund_balance_and_other_sources'),
            'general_fund_total_printed': school['general_fund_total_printed'],
            'note': 'general-fund revenues (10-xxx); the local levy total adds the debt service fund levy (40-1210)',
        },
        'revenue_lines': school['revenue_lines'],
        'spending_lines': school['appropriation_lines'],
        'enrollment': {
            row['category']: {
                **dict(zip(('2023-24', '2024-25', '2025-26_estimate'), row['values'], strict=False)),
                'page': row['page'],
            }
            for row in school['advertised_enrollment_rows']
        },
        'enrollment_note': 'UFB enrollment table: 2023-24 and 2024-25 actual, 2025-26 estimate as printed',
        **costs_per_student(school),
        'local_levy_by_school_year': levies_by_school_year(read_budget_form(inputs, school)),
        'abstract_school_levy_by_tax_year': abstract_levies(inputs, school),
        **notes_on_district(inputs, school),
    }


def school_sections(inputs: TownInputs) -> dict[str, dict]:
    """The `school_district` section and, for a town that has a regional district too, `regional_school_district`."""
    sections = {'school_district': school_section(inputs, inputs.school)}
    if inputs.regional_school:
        sections['regional_school_district'] = school_section(inputs, inputs.regional_school)

    return sections


def checks_of_district(inputs: TownInputs, school: dict, label: str) -> list[dict]:
    """The checks of one of the town's districts. `label` starts the name of each."""
    town_levy = town_levy_in_school_budget(inputs, school)
    abstract_levy = abstract_levies(inputs, school)[SITE_YEAR]
    raised_by_town = 0 if is_regional(inputs, school) else levy_raised_by_town(inputs)
    state_aid = state_aid_for_district(inputs, school)
    detail = f'school budget {format_amount(town_levy)} vs Abstract tax-year {SITE_YEAR} {format_amount(abstract_levy)}'
    if raised_by_town:
        detail += f', without the {format_amount(raised_by_town)} that the town raises in its own budget'

    if state_aid:
        detail += f', and the {format_amount(state_aid)} of the levy that state aid pays'

    checks = [
        check(
            f"{label}: the town's levy printed in the school budget equals the Abstract school levy (item 1)",
            abs(town_levy - (abstract_levy - raised_by_town + state_aid)) < DOLLAR,
            detail,
        )
    ]
    if inputs.regional_school is None and not goes_to_last_grade(school):
        tuition = tuition_for_other_districts(school)
        checks.append(
            check(f'{label}: tuition for older students is in the spending lines', tuition > 0, format_amount(tuition))
        )

    line_sum = school['general_fund_lines_sum']
    printed = school['general_fund_total_printed']
    checks.append(
        check(
            f'{label}: general-fund revenue lines sum to the printed Total Operating Budget',
            abs(printed - line_sum) < DOLLAR,
            f'lines {format_amount(line_sum)} vs printed {format_amount(printed)}',
        )
    )

    return checks


def school_checks(inputs: TownInputs) -> list[dict]:
    checks = checks_of_district(inputs, inputs.school, 'school')
    if inputs.regional_school:
        checks += checks_of_district(inputs, inputs.regional_school, 'regional school')

    return checks
