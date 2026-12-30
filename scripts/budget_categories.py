"""The site's category for each line of a town's budget, and the rule that chose it, which the town's file gives too."""

import re
from dataclasses import dataclass, field

from budget_lines import BudgetLine

# A payment in lieu of taxes, which some budgets write as "P.I.L.O.T."
PILOT = re.compile(r'p\.?i\.?l\.?o\.?t|in[\s-]*lieu', re.IGNORECASE)

# The names of grants that a budget lists among its other operations.
GRANT = re.compile(
    r'GRANT|BODY ARMOR|BULLETPROOF|OPIOID|TONNAGE|DRIVE SOBER|DRUNK DRIVING|COPS IN SHOPS|CLICK IT|FIREFIGHTER'
    r'|PEDESTRIAN|ENHANCEMENT|CLEAN COMMUNITIES'
)

# Headings over money that a town passes on to its schools, in place of a tax on businesses' property that the state
# ended. Haledon lists it with the accounts of grants, though no grant pays for it.
SCHOOL_PASS_THROUGH = re.compile(r'\bBPP ADJUSTMENT FOR SCHOOL')

# The account groups of public and private programs that revenues pay for.
GRANT_GROUPS = ('40-', '41-')

COURT = re.compile(r'COURT|DEFENDER|PROSECUTOR')

# The start of a label, in capitals, that says only what kind of expense a line is, or ends its heading's text. Whose
# expense it is, the heading above the line says.
EXPENSE_KIND = re.compile(
    r'[\W\d]*(?:SAL\w* *(?:AND|&|/|$)|SALAR|S *[&/] *W\b|WAGES|OTHER EXP|O\.? *[/&]? *E\b|MISC|CONTRACT|\(|$)'
)

# The group of codes for education and libraries. A library's own insurance and salaries can have one.
EDUCATION_GROUP = '29'

# Extra spending that the state let a town make. Several towns list it by department below an unrelated line.
CAP_WAIVER = 'CAP WAIVER'


@dataclass(frozen=True)
class Choice:
    """A category, and why a line is in it."""

    category: str
    rule: str


@dataclass(frozen=True)
class Rule:
    """A rule for appropriations. It fits a line with one of the codes, in one of the groups, or with the pattern."""

    choice: Choice

    # Whole codes, e.g. "25-240", and their first two digits, e.g. "25".
    codes: frozenset[str] = frozenset()
    groups: frozenset[str] = frozenset()

    # Searched for in the line's label, or its label and heading, in capitals.
    pattern: re.Pattern | None = None

    # What keeps the rule from fitting: a pattern in the same text, or not being in this group.
    unless: re.Pattern | None = None
    only_in_group: str | None = None

    # Whether the rule is only for lines outside the cap that have no code.
    is_for_uncoded_exclusions: bool = field(default=False)

    def fits(self, code: str, text: str, section: str) -> bool:
        group = code[:2]
        if self.only_in_group and group != self.only_in_group:
            return False

        if self.unless and self.unless.search(text):
            return False

        if self.is_for_uncoded_exclusions and (code or 'Excluded' not in section):
            return False

        return code in self.codes or group in self.groups or bool(self.pattern and self.pattern.search(text))


def rule(
    category: str,
    reason: str,
    *,
    codes: tuple[str, ...] = (),
    groups: tuple[str, ...] = (),
    pattern: str | None = None,
    **limits: object,
) -> Rule:
    return Rule(
        Choice(category, reason),
        frozenset(codes),
        frozenset(groups),
        re.compile(pattern) if pattern else None,
        **limits,
    )


# In order: the first that fits a line gives its category.
APPROPRIATION_RULES = (
    rule('library', 'label or FCOA 29-390 is the free public library', codes=('29-390',), pattern='LIBRARY'),
    rule('debtService', 'FCOA 45 municipal debt service', groups=('45',)),
    rule('capital', 'FCOA 44 capital improvements', groups=('44',)),
    rule('uncollectedTaxReserve', 'FCOA 50-899 reserve for uncollected taxes', codes=('50-899',)),
    rule('insurance', 'FCOA 23 or insurance heading/label', groups=('23',)),
    rule(
        'pensions',
        'FCOA 36 statutory pension and social-security contributions',
        groups=('36',),
        pattern=r'RETIREMENT|PENSION|SOCIAL SECURITY|PFRS|\bPERS\b',
    ),
    rule(
        'insurance',
        'FCOA 23 or insurance heading/label',
        pattern=r"INSURANCE|\bINS CLAIM|WORKER'?S'? COMP|GENERAL LIABILITY|HEALTH BENEFIT|GROUP HEALTH",
    ),
    rule(
        'police',
        'heading names the police department (court and public defender share FCOA 25-240 but are general government)',
        pattern='POLICE',
        unless=COURT,
    ),
    rule(
        'police',
        'a section of the police department, budgeted under its own name (East Brunswick)',
        pattern=r'^(?:.*\| )?(?:PATROL SECTION|INVESTIGATION SECTION|TRAFFIC DIVISION|ADMINISTRATIVE SECTION)',
        only_in_group='25',
    ),
    rule(
        'generalGovernment',
        'municipal court, public defender and prosecutor are general government (as in the UFB mapping)',
        pattern='COURT|PUBLIC DEFENDER|PROSECUTOR',
    ),
    rule(
        'fireAndEms',
        'fire, fire safety, first aid, emergency management, length-of-service awards (LOSAP)',
        codes=('25-265', '25-252', '25-260'),
        pattern=r'FIRE(?!WORKS)|FIRST AID|EMERGENCY MANAGEMENT|EMERGENCY MEDICAL|AMBULANCE|RESCUE(?! PLAN)|\bEMS\b|E\.M\.S|LOSAP'
        '|LENGTH OF SERVICE',
    ),
    rule(
        'generalGovernment',
        'FCOA 20s general government, land use or construction code',
        groups=('20', '21', '22'),
    ),
    rule('police', 'FCOA 25-240', codes=('25-240',)),
    rule('generalGovernment', 'FCOA 25-275 prosecutor', codes=('25-275',)),
    rule(
        'publicWorks',
        'FCOA 26 and 32 public works, sanitation and landfill; sewer system and sewerage authority charges',
        codes=('31-455', '31-456'),
        groups=('26', '32'),
    ),
    rule(
        'utilities',
        'electricity, street lighting, telephone, gas and fuel (FCOA 31 utilities and bulk purchases)',
        codes=('31-430', '31-435', '31-440', '31-445', '31-446', '31-447', '31-448', '31-449', '31-460'),
        pattern='ELECTRIC|STREET LIGHT|TELEPHONE|NATURAL GAS|GASOLINE|DIESEL|FUEL',
    ),
    rule(
        'parksAndRecreation',
        'FCOA 28 recreation and parks (as printed, including items such as the cable channel and public events that '
        'carry code 28-370)',
        groups=('28',),
        pattern='RECREATION|PARKS',
    ),
    rule(
        'other',
        'shared service agreement; the counterpart function is not stated by the form',
        pattern='SHARED|INTERLOCAL|CONTRACT|COUNTY OF|TOWNSHIP OF|WOODBRIDGE|911',
        is_for_uncoded_exclusions=True,
    ),
    rule('other', 'health and human services', groups=('27',), pattern='HEALTH'),
    rule('other', 'judgments', groups=('37',)),
    rule(
        'debtService',
        'FCOA 48 debt of a Type I school district, which the town itself pays',
        groups=('48',),
    ),
    rule('other', 'deferred charges', groups=('46',)),
    rule('other', 'FCOA 30 unclassified', groups=('30',)),
    rule('other', 'senior citizen center (printed with FCOA 31-450)', codes=('31-450',)),
    rule(
        'publicWorks',
        'label names public works, stormwater, sewers, trash or recycling, which no code says',
        pattern='^PUBLIC WORKS|STORMWATER|WASTEWATER|^RECYCLING|^SEWER MAINTENANCE|^MCUA (?:OPERATING|SOLID WASTE)',
    ),
    rule('utilities', 'label names utilities, with no code', pattern='^UTILITIES'),
)

# What each section of the form's revenues is, for the sections whose lines all get one category.
REVENUE_SECTIONS = {
    'A': Choice('localRevenues', 'budget Section A (local revenues)'),
    'B': Choice('stateAid', 'budget Section B state aid without offsetting appropriations'),
    'C': Choice(
        'localRevenues',
        'budget Section C (dedicated Uniform Construction Code fees, mapped to local revenues as in the UFB mapping)',
    ),
    'D': Choice('otherRevenue', 'budget Section D special item of revenue'),
    'E': Choice('otherRevenue', 'budget Section E special item of revenue'),
    'F': Choice('grants', 'budget Section F public and private revenues offset with appropriations'),
    'G': Choice('otherRevenue', 'budget Section G other special item'),
}

# The sections where a payment in lieu of taxes can be listed.
PILOT_SECTIONS = ('A', 'D', 'E', 'G')


def categorize_revenue(code: str | None, section: str | None, label: str) -> Choice:
    """The category of a revenue. `section` is the letter of its section of the form, or "surplus"."""
    if code in ('08-101', '08-102') or section == 'surplus':
        return Choice('surplus', 'FCOA 08-101 surplus anticipated')

    if code in ('07-190', '07-191'):
        return Choice('propertyTax', f'FCOA {code} amount to be raised by taxes (municipal purposes)')

    if code == '07-192':
        return Choice(
            'propertyTax',
            'FCOA 07-192 minimum library tax (counted in propertyTax; library part shown separately)',
        )

    if code == '15-499':
        return Choice('otherRevenue', 'receipts from delinquent taxes (no site category of its own)')

    if section in PILOT_SECTIONS and PILOT.search(label):
        return Choice('pilots', 'label names a payment in lieu of taxes')

    return REVENUE_SECTIONS.get(section, Choice('otherRevenue', 'section not recognised'))


def is_grant_funded(line: BudgetLine, code: str, text: str) -> bool:
    """Whether a grant pays for an appropriation."""
    if SCHOOL_PASS_THROUGH.search(text) and line.block != 'grants':
        return False

    if line.block == 'grants':
        return True

    # The form lists grants outside the cap. A department inside it can still have a grant's code (Linden).
    if code.startswith(GRANT_GROUPS):
        return not (line.section or '').startswith('(A) Operations - within')

    # Group 42 is shared services, some of which have a grant's words in their names.
    is_other_operation = (line.section or '').startswith('(A) Operations - Excluded') and not code.startswith('42')

    return is_other_operation and GRANT.search(text) is not None


def find_rule(code: str, text: str, section: str) -> Choice | None:
    """The category that the first fitting rule gives a line with this code and text, if one fits."""
    fitting = (candidate.choice for candidate in APPROPRIATION_RULES if candidate.fits(code, text, section))

    return next(fitting, None)


def categorize_appropriation(line: BudgetLine) -> Choice:
    """The category of an appropriation."""
    code = line.fcoa or line.parent_fcoa or ''
    section = line.section or ''
    label = line.label.upper()
    text = f'{label} | {line.parent.upper()}' if line.parent else label

    if is_grant_funded(line, code, text):
        return Choice('grantFundedPrograms', 'public and private programs offset by revenues (FCOA 40-999 block)')

    if section.upper().startswith('(C)') and not code.startswith('45-'):
        return Choice('capital', 'listed under (C) Capital Improvements on the budget form')

    if section.upper().startswith('(D)'):
        return Choice('debtService', 'listed under (D) Municipal Debt Service on the budget form')

    # A heading can be for a department whose lines have ended, so a line that says what it is for goes by its own name.
    is_named = not EXPENSE_KIND.match(label) and not code.startswith(EDUCATION_GROUP)
    choice = find_rule(code, label if is_named else text, section)
    if choice is None and not label.startswith(CAP_WAIVER):
        choice = find_rule(code, text, section)

    return choice or Choice('other', 'no rule matched; named line kept')
