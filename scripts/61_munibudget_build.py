"""Sorts the lines of a budget into the site's categories, and checks that they add up to the totals it prints.

  python3 -I scripts/61_munibudget_build.py <lines.json> <result.json> <budget>

The lines are from 60_munibudget_lines.py. The budget is the path of the document in data/raw/, which the result names as
its source.

Every line keeps its printed label and account code beside its category, with the rule that chose it
(budget_categories.py). Nothing is estimated.
"""

import argparse
import json
import re
import sys
from collections.abc import Iterable
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from budget_categories import categorize_appropriation, categorize_revenue
from budget_lines import BudgetLine, BudgetLines
from town_sections.checks import check

# The codes of the totals of the revenues' sections of local revenue, fees and other items.
SECTION_TOTAL_CODES = frozenset({'08-001', '08-002', '08-003', '08-004'})

# Codes of the form's totals, which are not lines of their own.
REVENUE_TOTAL_CODES = frozenset(
    {
        '07-199',
        *SECTION_TOTAL_CODES,
        '09-001',
        '10-001',
        '11-001',
        '13-099',
        '13-199',
        '13-299',
    }
)
APPROPRIATION_TOTAL_CODES = frozenset(
    {
        '22-999',
        '29-409',
        '29-410',
        '34-199',
        '34-201',
        '34-209',
        '34-299',
        '34-300',
        '34-303',
        '34-305',
        '34-309',
        '34-399',
        '34-400',
        '34-499',
        '36-999',
        '40-999',
        '42-999',
        '44-999',
        '45-999',
        '46-999',
        '48-999',
    }
)

# The lines that only the page that sums up the revenues has: the property tax, and delinquent taxes.
SUMMARY_LINE_CODES = frozenset({'07-190', '07-191', '07-192', '15-499'})

LIBRARY_TAX = '07-192'
ENERGY_RECEIPTS_TAX = '09-202'

# Aid that some budgets name as a total, though it is one line: "Total Municipal Relief Fund Aid" (Linden).
MUNICIPAL_RELIEF_FUND = '09-204'

SURPLUS_TOTAL = '08-100'
UNCOLLECTED_TAX_RESERVE = '50-899'
TRANSFER_TO_SCHOOLS = '29-405'
JUDGMENTS = '37-480'
MATCHING_FUNDS = '41-899'

# The label of a line for the part of a grant program that the town pays itself, e.g. "Municipal Alliance - Local Share".
# The other parts, such as the "State Share" and "County Share", are grants.
OWN_SHARE = re.compile(
    r"\b(?:local|municipal|municipality'?s?|borough|boro|township|twp|town|city|village)\b.{0,12}\bshare\b",
    re.IGNORECASE,
)
TOTAL_APPROPRIATIONS = '34-499'

# A cash deficit that the state's Local Finance Board let the town leave outside the cap (Paterson).
CASH_DEFICIT_OUTSIDE_CAP = '46-885'

# A cash deficit of the year before, which the form lists after the sections inside the cap and counts with them.
CASH_DEFICIT_INSIDE_CAP = '46-855'

# The school lines of a town whose school district is part of the town's government (Type I). They are outside the cap.
SCHOOL_CODE = re.compile(r'48-9|29-40[5-9]')

# The law that keeps some judgments outside the cap. The form lists judgments twice, and names it on those.
JUDGMENTS_OUTSIDE_CAP = '40A:4-45.3cc'

# The operations outside the cap, where Orange lists the cost of its settlements with the code for judgments.
OPERATIONS_OUTSIDE_CAP = re.compile(r'\(A\) Operations - Excluded')

# The start of a label that is a total, e.g. "Total Operations", or "(A) Total" and "H) Subtotal" on appropriations.
TOTAL_LABEL = re.compile(r'Total\b')

# The labels of the lines with a section's total among the revenues. Jersey City gives two lines of its own the codes of
# such totals, so the code alone does not tell.
REVENUE_TOTAL_LABEL = re.compile(r'Total|Subtotal|Section|Consent of Director')
SECTION_TOTAL_LABEL = re.compile(r'\(?[A-Z]\)?\s*(?:Total|Subtotal|Reserve|\()')

# A label that only makes sense with the heading above it.
GENERIC_LABEL = re.compile(
    r'Salar(?:ies|y)\s*(?:&|and)\s*Wages|Other Expenses(?: \(Including Contingent\))?|Salaries|Wages|Grant|Match',
    re.IGNORECASE,
)

# A department's name on its line for salaries, as Cranbury prints it: "POLICE S&W".
SALARIES_LABEL = re.compile(r'(?P<department>.+?) S\s?&\s?W')

# The end of a line that the summary page repeats, naming the sheet it is from: "(F) Judgments (Sheet 28)" (Old Bridge).
REPEATED_FROM_SHEET = re.compile(r'\(Sheet \d+\)$')

EXPENSE_TYPES = {'1': 'salaries_and_wages', '2': 'other_expenses'}

# The most of a section's heading that is kept.
SECTION_LENGTH = 60

# Sums may differ from a printed total by less than this, because sums of cents are not exact.
TOLERANCE = 0.02


def round_cents(amount: float) -> float:
    """The amount to the nearest cent. The small addition is for halves of a cent that a float holds as slightly less."""
    return round(amount + 1e-9, 2)


def are_close(first: float | None, second: float | None) -> bool:
    """Whether two amounts are both known, and equal but for rounding."""
    return first is not None and second is not None and abs(first - second) < TOLERANCE


def describe_line(line: BudgetLine, label: str, category: str, rule: str, **details: object) -> dict:
    """The fields that every line of the result has. `details` go before the rule."""
    return {
        'category': category,
        'label_in_source': label,
        'fcoa': line.fcoa,
        'amount': round_cents(line.amount),
        **details,
        'category_rule': rule,
        'source_page': line.page,
        'source_sheet': line.sheet,
    }


def state_aid_type(code: str | None, label: str) -> str:
    if code == ENERGY_RECEIPTS_TAX:
        return 'energy_receipts_tax'

    return 'municipal_relief_fund' if re.search('relief', label, re.IGNORECASE) else 'other_formula_or_named_aid'


def describe_revenue(line: BudgetLine) -> dict:
    # Without the number or letter that the form puts first: "3. Miscellaneous", "a) Fees".
    label = re.sub(r'^[a-z]\)\s*', '', re.sub(r'^\d+\.\s*', '', line.label))
    choice = categorize_revenue(line.fcoa, line.section, label)
    section = 'summary' if line.summary_page else line.section
    revenue = describe_line(line, label, choice.category, choice.rule, budget_section=section)

    if choice.category == 'propertyTax':
        revenue['part'] = 'library' if line.fcoa == LIBRARY_TAX else 'municipal_purposes'
    elif choice.category == 'stateAid':
        revenue['state_aid_type'] = state_aid_type(line.fcoa, label)
    elif choice.category == 'otherRevenue':
        revenue['other_name'] = label

    if line.section == 'A' and re.search('service charge', label, re.IGNORECASE):
        revenue['note'] = (
            'label says municipal service charge; the budget does not say whether this is a payment in lieu of taxes'
        )
    elif line.fcoa == SURPLUS_TOTAL and not label.startswith('Total'):
        revenue['note'] = 'printed with FCOA 08-100, which is the code of the total-surplus line; kept as printed'

    return revenue


def is_revenue_total(line: BudgetLine) -> bool:
    if line.fcoa in SECTION_TOTAL_CODES and line.label:
        return REVENUE_TOTAL_LABEL.match(line.label) is not None

    if line.fcoa == MUNICIPAL_RELIEF_FUND:
        return False

    return line.fcoa in REVENUE_TOTAL_CODES or line.label.startswith(('Total', 'Subtotal'))


def sort_revenues(lines: Iterable[BudgetLine]) -> tuple[list[dict], dict[str, float]]:
    """The revenues, and the printed totals by code."""
    revenues, totals = [], {}
    for line in lines:
        if line.summary_page and line.fcoa not in SUMMARY_LINE_CODES:
            # The summary's own totals replace those printed on earlier pages.
            if line.fcoa:
                totals[line.fcoa] = line.amount

            continue

        if is_revenue_total(line) and not line.summary_page:
            if line.fcoa:
                totals.setdefault(line.fcoa, line.amount)

            continue

        revenues.append(describe_revenue(line))

    return revenues, totals


def is_inside_cap(line: BudgetLine) -> bool | None:
    """Whether the line counts toward the state's limit on spending. None if the budget does not say.

    This is currently only for cross-checking: the checks below compare the lines inside the limit, and those outside
    it, with the total that the budget prints for each. It changes no amount, category or total. The answer is also
    kept on each line of the town's file, as `inside_cap`.
    """
    if line.fcoa and SCHOOL_CODE.match(line.fcoa):
        return False

    if line.fcoa == CASH_DEFICIT_OUTSIDE_CAP:
        return False

    if line.fcoa == JUDGMENTS:
        is_excluded_operation = OPERATIONS_OUTSIDE_CAP.match(line.section or '') is not None

        return not is_excluded_operation and JUDGMENTS_OUTSIDE_CAP not in line.label

    section = (line.section or '').lower()

    # Two towns also give this code to the ordinances that they are paying off, in the section outside the cap (Pohatcong
    # and Shrewsbury Township).
    if line.fcoa == CASH_DEFICIT_INSIDE_CAP:
        return 'excluded' not in section

    if 'within' in section or 'statutory' in section:
        return True

    return False if 'excluded' in section else None


def describe_appropriation(line: BudgetLine) -> dict:
    choice = categorize_appropriation(line)
    is_generic = line.parent and GENERIC_LABEL.fullmatch(line.label)
    label = re.sub(r'^\([A-Z]\)\s*', '', f'{line.parent} - {line.label}' if is_generic else line.label)
    appropriation = describe_line(
        line,
        label,
        choice.category,
        choice.rule,
        inside_cap=is_inside_cap(line),
        budget_section=(line.section or '')[:SECTION_LENGTH],
    )
    if line.suffix:
        appropriation['expense_type'] = EXPENSE_TYPES[line.suffix]

    if choice.category == 'other':
        appropriation['other_name'] = label

    return appropriation


def is_appropriation_total(line: BudgetLine) -> bool:
    if line.fcoa in APPROPRIATION_TOTAL_CODES or TOTAL_LABEL.match(line.label):
        return True

    # The reserve for uncollected taxes is a line, though its label starts as a section's total does.
    return line.fcoa != UNCOLLECTED_TAX_RESERVE and SECTION_TOTAL_LABEL.match(line.label) is not None


def is_repeated(line: BudgetLine, appropriations: list[dict]) -> bool:
    """Whether the budget's closing summary page prints again a line that was already read."""
    same_code = [earlier for earlier in appropriations if earlier['fcoa'] == line.fcoa]
    if line.fcoa in (UNCOLLECTED_TAX_RESERVE, TRANSFER_TO_SCHOOLS):
        return bool(same_code)

    is_from_sheet = REPEATED_FROM_SHEET.search(line.label.strip()) is not None

    return (is_from_sheet or line.fcoa == CASH_DEFICIT_OUTSIDE_CAP) and any(
        earlier['amount'] == round_cents(line.amount) for earlier in same_code
    )


def name_other_expenses(line: BudgetLine, previous: BudgetLine | None) -> BudgetLine:
    """The line, with its department's name if it says only "OE".

    Cranbury prints a department's name only on its line for salaries ("POLICE S&W"), with a bare "OE" line below it.
    """
    if line.label.strip() != 'OE' or line.parent or not line.fcoa or previous is None or previous.fcoa != line.fcoa:
        return line

    salaries = SALARIES_LABEL.fullmatch(previous.label.strip())

    return line.model_copy(update={'label': f'{salaries["department"]} OE'}) if salaries else line


def sort_appropriations(lines: Iterable[BudgetLine]) -> tuple[list[dict], dict[str, float]]:
    """The appropriations, and the printed totals by code."""
    appropriations, totals = [], {}
    previous = None
    for line in lines:
        if is_appropriation_total(line):
            if line.fcoa:
                totals.setdefault(line.fcoa, line.amount)

            continue

        if line.label.startswith('9. Total'):
            totals[TOTAL_APPROPRIATIONS] = line.amount
            continue

        # The summary page's line for a whole section, e.g. "(A-1) Operations".
        is_section = not line.fcoa and re.match(r'\([A-Z]-?\d?\)', line.label)
        if is_section or is_repeated(line, appropriations):
            continue

        previous = name_other_expenses(line, previous)
        appropriations.append(describe_appropriation(previous))

    return appropriations, totals


def sum_amounts(lines: Iterable[dict]) -> float:
    return round_cents(sum(line['amount'] for line in lines))


def sum_by_category(lines: list[dict], *always: str) -> dict[str, float]:
    """The sum of each category that has lines, in the order they appear, and of those in `always`."""
    categories = dict.fromkeys([line['category'] for line in lines] + list(always))

    return {category: sum_amounts(line for line in lines if line['category'] == category) for category in categories}


def is_matching_funds(line: dict) -> bool:
    """Whether the line is labelled as the money that a town adds to match its grants."""
    return line['fcoa'] == MATCHING_FUNDS or 'MATCH' in line['label_in_source'].upper()


def is_own_share(line: dict) -> bool:
    """Whether the line is labelled as the town's own share of a grant program."""
    return OWN_SHARE.search(line['label_in_source']) is not None


def explain_grants_difference(difference: float, matching: float, own: float) -> str:
    """Say how much of the difference between a town's grants and the programs they pay for is its own money.

    `matching` is the sum of the lines labelled as matching funds, and `own` the same with the town's own shares added.
    A town's own part of a program is not in the grants. Some towns list a share that a grant also covers, so the
    matching funds are tried alone first.
    """
    if are_close(difference, matching):
        return (
            f'difference {difference:.2f} is the local matching-funds line(s) (labelled match / {MATCHING_FUNDS}, '
            f'{matching:.2f}); '
        )

    if are_close(difference, own):
        return f"difference {difference:.2f} is the town's own share of the programs (labelled match or share); "

    return (
        f'difference {difference:.2f}; lines labelled as matching funds total {own:.2f}; the rest is not explained by '
        'the form; '
    )


def check_grants(budget: dict) -> dict:
    """Check that grants, which are revenues, equal the appropriations that they pay for."""
    revenue = budget['revenue_by_category']['grants']
    spending = budget['appropriation_by_category']['grantFundedPrograms']
    programs = [line for line in budget['appropriation_lines'] if line['category'] == 'grantFundedPrograms']
    matching = sum_amounts(line for line in programs if is_matching_funds(line))
    own = sum_amounts(line for line in programs if is_matching_funds(line) or is_own_share(line))
    is_equal = are_close(revenue, spending)
    explanation = '' if is_equal else explain_grants_difference(spending - revenue, matching, own)

    totals = budget['printed_totals']

    return check(
        'grantFundedPrograms equals grants',
        is_equal,
        f'{explanation}revenue grants {revenue:.2f}, grant-funded appropriations {spending:.2f}, printed 10-001 '
        f'{totals["revenues"].get("10-001")}, printed 40-999 {totals["appropriations"].get("40-999")}',
    )


def make_checks(budget: dict) -> list[dict]:
    """The checks of a budget's lines against the totals that it prints."""
    revenues, appropriations = budget['printed_totals']['revenues'], budget['printed_totals']['appropriations']
    revenue_sum = sum_amounts(budget['revenue_lines'])
    appropriation_sum = sum_amounts(budget['appropriation_lines'])
    property_tax = budget['revenue_by_category']['propertyTax']
    outside_cap = sum_amounts(line for line in budget['appropriation_lines'] if line['inside_cap'] is False)
    inside_cap = sum_amounts(line for line in budget['appropriation_lines'] if line['inside_cap'] is True)

    total_revenues, total_appropriations = revenues.get('13-299'), appropriations.get(TOTAL_APPROPRIATIONS)

    # A town that raises nothing by taxes prints no total for them. If the total were there but unread, the check of
    # total revenues would fail.
    raised_by_taxes = revenues.get('07-199', None if property_tax else 0.0)

    total_outside_cap = appropriations.get('34-399', appropriations.get('34-309'))
    total_inside_cap = appropriations.get('34-299')

    return [
        check(
            'revenue lines sum to total revenues (13-299)',
            are_close(revenue_sum, total_revenues),
            f'lines {revenue_sum:.2f} vs printed total {total_revenues}',
        ),
        check(
            'appropriation lines sum to total appropriations (34-499)',
            are_close(appropriation_sum, total_appropriations),
            f'lines {appropriation_sum:.2f} vs printed total {total_appropriations}',
        ),
        check(
            'total revenues equal total appropriations',
            are_close(total_revenues, total_appropriations),
            f'revenues {total_revenues}, appropriations {total_appropriations}',
        ),
        check_grants(budget),
        check(
            'property tax lines (07-190, 07-191, 07-192) equal 07-199',
            are_close(property_tax, raised_by_taxes),
            f'lines {property_tax:.2f} vs printed 07-199 {raised_by_taxes}',
        ),
        check(
            'lines excluded from the cap (before the uncollected-tax reserve) sum to printed 34-399 (34-309)',
            are_close(outside_cap, total_outside_cap),
            f'lines {outside_cap:.2f} vs printed 34-399 {total_outside_cap}',
        ),
        check(
            'lines inside the cap sum to printed 34-299 (operations 34-199 plus deferred/statutory 34-209)',
            are_close(inside_cap, total_inside_cap),
            f'lines {inside_cap:.2f} vs printed 34-299 {total_inside_cap} (34-199 {appropriations.get("34-199")}, '
            f'34-209 {appropriations.get("34-209")})',
        ),
    ]


def build_budget(lines: BudgetLines, source: str) -> dict:
    """The budget with its lines in categories, its printed totals, and the checks."""
    revenues, revenue_totals = sort_revenues(lines.revenues_raw)
    appropriations, appropriation_totals = sort_appropriations(lines.appropriations_raw)
    budget = {
        'year': lines.year,
        'source_pdf': source,
        'revenue_lines': revenues,
        'appropriation_lines': appropriations,
        'printed_totals': {'revenues': revenue_totals, 'appropriations': appropriation_totals},
        'revenue_by_category': sum_by_category(revenues, 'grants', 'propertyTax'),
        'appropriation_by_category': sum_by_category(appropriations, 'grantFundedPrograms'),
        'utility_budget_lines': [line.model_dump(exclude_unset=True) for line in lines.utilities_raw],
    }

    return {**budget, 'checks': make_checks(budget)}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('lines', type=Path)
    parser.add_argument('result', type=Path)
    parser.add_argument('budget')
    options = parser.parse_args()

    budget = build_budget(BudgetLines.model_validate_json(options.lines.read_text()), options.budget)
    options.result.write_text(json.dumps(budget, indent=1))

    print(f'{len(budget["revenue_lines"])} revenue lines, {len(budget["appropriation_lines"])} appropriation lines')
    for result in budget['checks']:
        print(result['result'], result['name'], '-', result['detail'])


if __name__ == '__main__':
    main()
