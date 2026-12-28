"""The biggest services in a county's budget, such as its jail, and which of its lines pay for each.

Counties put a service under different account codes: Gloucester County's jail has the code that others use for the
prosecutor. So a service is found by the label of its lines. It is left out if no line names it, and a line is never
divided between two services.
"""

import re
from typing import NamedTuple

from county_budget_form import FUNCTIONS

# Grants, capital projects, debt and pensions are not a service's running costs, though some lines name one.
OPERATING_FUNCTIONS = {
    code
    for code, category in FUNCTIONS.items()
    if category not in ('grantFundedPrograms', 'capital', 'debtService', 'pensions') and code != '46'
}


class Service(NamedTuple):
    """How to tell the lines of a service."""

    name: str

    # What a line's label has.
    label: re.Pattern

    # What it does not have.
    other: re.Pattern | None = None

    # The first digits of its codes, where the label alone could mean something else.
    codes: tuple[str, ...] = ()


def words(pattern: str) -> re.Pattern:
    return re.compile(pattern, re.IGNORECASE)


# Payments for the county's residents at other places, which are not a service that the county runs.
ELSEWHERE = words(r'reimbursement|out.of.county|two.year|patients|child care|agency contributions|councils')

# The first one that fits a line is its service, so the sheriff's jail counts as the jail.
SERVICES = (
    Service('jail', words(r'\bjail\b|correction|inmate'), words('juvenile')),
    Service('sheriff', words('sheriff')),
    Service('prosecutor', words('prosecutor')),
    Service('countyCollege', words('college'), ELSEWHERE, ('29',)),
    Service(
        'vocationalSchools',
        words('vocational|technical school|institute of technology|magnet school'),
        ELSEWHERE,
        ('29',),
    ),
    Service('socialServices', words('social serv|welfare|family assistance'), ELSEWHERE, ('27',)),
    Service('hospital', words('hospital'), words('patients|contract|specialized|insurance'), ('27',)),
    Service('nursingHome', words('nursing home|care center'), ELSEWHERE, ('27',)),
    Service('parks', words(r'\bparks?\b'), None, ('28',)),
    Service('roadsAndBridges', words('road|highway|bridge'), words('lighting'), ('26',)),
    Service('library', words('library'), None, ('29',)),
    Service('elections', words('election')),
    Service('courts', words(r'\bcourts?\b'), words('court house|surrogate|juvenile|agreement')),
)


def find_service(line: dict) -> str | None:
    """The service that an appropriation line pays for. None if it is not one of SERVICES."""
    if not line['fcoa'] or line['fcoa'][:2] not in OPERATING_FUNCTIONS:
        return None

    label = line['label_in_source']
    for service in SERVICES:
        has_code = not service.codes or line['fcoa'].startswith(service.codes)
        if has_code and service.label.search(label) and not (service.other and service.other.search(label)):
            return service.name

    return None


def list_services(lines: list[dict]) -> list[dict]:
    """Each service that the budget has, with its amount and the positions of its lines."""
    positions: dict[str, list[int]] = {}
    for position, line in enumerate(lines):
        if name := find_service(line):
            positions.setdefault(name, []).append(position)

    return [
        {
            'service': service.name,
            'amount': sum(lines[position]['amount'] for position in positions[service.name]),
            'lines': positions[service.name],
        }
        for service in SERVICES
        if service.name in positions
    ]
