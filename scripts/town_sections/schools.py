"""The `school_district` section: the budget of the district that serves the town, and how much of it the town pays."""

import re
import subprocess

from town_sections.checks import DOLLAR, check, format_amount
from town_sections.inputs import SITE_YEAR, TownInputs, read_table

# The school years that the state's budget form for 2025-26 prints, in the order of its columns.
SCHOOL_YEARS = ('2023-24', '2024-25', '2025-26')

# The accounts of the local tax levy: for the general fund, and for debt service.
LEVY_ACCOUNTS = ('10-1210', '40-1210')

# The start of the accounts for tuition that the district pays to others.
TUITION_ACCOUNT = '11-000-100'

# The last grade, in the way that the directory writes the grades of a district, e.g. "PK-12".
LAST_GRADE = '12'

# The parts of the Abstract's levy that go to schools.
SCHOOL_LEVIES = ('school_district', 'school_regional_consolidated_joint', 'school_local')

# Towns that share a school district and that its budget names in another way.
SCHOOL_BUDGET_NAMES = {'0719': 'So Orange Vil Twp'}

# A whole amount, with or without commas, e.g. "45,573,917" or "0". Not part of a longer number.
WHOLE_AMOUNT = re.compile(r'(?<![\d,])\d{1,3}(?:,\d{3})+(?![\d,])|(?<![\d,])\d+(?![\d,])')


def levies_by_school_year(report: str) -> dict[str, int]:
    """The district's local tax levy in each of SCHOOL_YEARS, from the text of its budget form.

    Each levy account has a line that ends with an amount for each year. A district without debt has only the first.
    """
    totals = [0, 0, 0]
    for account in LEVY_ACCOUNTS:
        lines = (line for line in report.splitlines() if account in line and 'Local Tax Levy' in line)
        line = next(lines, None)
        if line is None:
            continue

        _, after_account = line.split(account, 1)
        amounts = [int(amount.replace(',', '')) for amount in WHOLE_AMOUNT.findall(after_account)]
        totals = [total + amount for total, amount in zip(totals, amounts[-3:], strict=True)]

    return dict(zip(SCHOOL_YEARS, totals, strict=True))


def abstract_levies(inputs: TownInputs) -> dict[int, float]:
    """The town's school levy in each tax year, from the Abstract of Ratables."""
    return {
        year: sum(levy['figures'][name]['value'] for name in SCHOOL_LEVIES if name in levy['figures'])
        for year, levy in inputs.levies.items()
    }


def levy_raised_by_town(inputs: TownInputs) -> float:
    """The school tax that the town raises in its own budget, not the school district's.

    Summit and Montclair do. The Abstract lists that part apart, as the local school levy.
    """
    return inputs.levies[SITE_YEAR]['figures']['school_local']['value']


def town_levy_in_school_budget(inputs: TownInputs) -> float:
    """The town's levy as the school budget prints it. Raises ValueError unless exactly one of its towns fits."""
    levies = inputs.school['levies_by_town']
    if len(levies) == 1:
        [levy] = levies.values()

        return levy

    # The budgets shorten some names ("N Brunswick Twp"), which only matters in a district with several towns.
    town = inputs.town
    starts = [town.full_name, f'{town.place} ']
    if town.code in SCHOOL_BUDGET_NAMES:
        starts.append(SCHOOL_BUDGET_NAMES[town.code])

    [levy] = [levy for name, levy in levies.items() if name.startswith(tuple(starts))]

    return levy


def tuition_for_other_districts(inputs: TownInputs) -> float:
    return sum(
        line['amount_2025_26'] or 0
        for line in inputs.school['appropriation_lines']
        if (line['account'] or '').startswith(TUITION_ACCOUNT)
    )


def district_row(inputs: TownInputs) -> dict[str, str]:
    """The district's row in the school_districts table."""
    # The folder of its budget is named for its code within its county, e.g. "njdoe_ufb/3120_Metuchen/". In the table,
    # the county's two digits come first.
    code_in_county = inputs.school['source_file'].split('/')[1].split('_')[0]

    return next(
        row for row in read_table(inputs.root, 'school_districts') if row['district_code'][2:] == code_in_county
    )


def read_budget_form(inputs: TownInputs) -> str:
    """The text of the district's budget form."""
    folder = inputs.school['source_file'].split('/')[1]
    path = inputs.root / 'data/raw/njdoe_ufb' / folder / 'UFB_2025-26.pdf'

    return subprocess.run(['pdftotext', '-layout', path, '-'], capture_output=True, text=True, check=True).stdout


def notes_on_district(inputs: TownInputs, grades: str) -> dict:
    """The fields that only some kinds of district need.

    A district that several towns share gets `town_share`, the town's part of its levy. The section's amounts stay the
    whole district's. A district that stops before the last grade gets a note that its spending includes tuition for
    older students.
    """
    notes = {}
    raised_by_town = levy_raised_by_town(inputs)
    if raised_by_town:
        notes['town_school_levy_note'] = (
            f'The town also raised {format_amount(raised_by_town)} in {SITE_YEAR} for schools in its own budget. It is '
            "not in the district's, so not in this section."
        )

    levies = inputs.school['levies_by_town']
    if len(levies) > 1:
        notes['town_share'] = {
            'value': round(town_levy_in_school_budget(inputs) / sum(levies.values()), 6),
            'source': inputs.school['source_file'].split(' (')[0],
            'note': "the town's levy / the levies of every town in the district, as the budget prints them under "
            'Estimated Tax Rates ("Total School Levy"): '
            + ', '.join(f'{name} {format_amount(levy)}' for name, levy in levies.items()),
        }
        notes['shared_district_note'] = "Every amount in this section is the whole district's, not the town's."

    if not grades.endswith(LAST_GRADE):
        tuition = format_amount(tuition_for_other_districts(inputs))
        notes['older_students_note'] = (
            f'The district teaches grades {grades}. It pays other districts tuition for its older students, which is '
            f'in spending_lines ({TUITION_ACCOUNT}-XXX, {tuition}, with tuition for special education).'
        )

    return notes


def school_section(inputs: TownInputs) -> dict:
    """The `school_district` section."""
    school = inputs.school
    district = district_row(inputs)
    revenues = school['general_fund_summary']

    return {
        'year': '2025-26 school year',
        'source': school['source_file'],
        'district': district['name'],
        'district_code': district['district_code'],
        'grades': district['grades'],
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
        'cost_per_pupil_tges': school['tges_2025_26'],
        'tges_note': "NJDOE Taxpayers' Guide to Education Spending 2026 release: amounts per pupil, compared within "
        'the group each entry names; 2023-24 and 2024-25 actual, 2025-26 budgeted',
        'local_levy_by_school_year': levies_by_school_year(read_budget_form(inputs)),
        'abstract_school_levy_by_tax_year': abstract_levies(inputs),
        **notes_on_district(inputs, district['grades']),
    }


def school_checks(inputs: TownInputs) -> list[dict]:
    school = inputs.school
    town_levy = town_levy_in_school_budget(inputs)
    abstract_levy = abstract_levies(inputs)[SITE_YEAR]
    raised_by_town = levy_raised_by_town(inputs)
    detail = f'school budget {format_amount(town_levy)} vs Abstract tax-year {SITE_YEAR} {format_amount(abstract_levy)}'
    if raised_by_town:
        detail += f', without the {format_amount(raised_by_town)} that the town raises in its own budget'

    checks = [
        check(
            "school: the town's levy printed in the school budget equals the Abstract school levy (item 1)",
            abs(town_levy - (abstract_levy - raised_by_town)) < DOLLAR,
            detail,
        )
    ]
    if not district_row(inputs)['grades'].endswith(LAST_GRADE):
        tuition = tuition_for_other_districts(inputs)
        checks.append(
            check('school: tuition for older students is in the spending lines', tuition > 0, format_amount(tuition))
        )

    line_sum = school['general_fund_lines_sum']
    printed = school['general_fund_total_printed']
    checks.append(
        check(
            'school: general-fund revenue lines sum to the printed Total Operating Budget',
            abs(printed - line_sum) < DOLLAR,
            f'lines {format_amount(line_sum)} vs printed {format_amount(printed)}',
        )
    )

    return checks
