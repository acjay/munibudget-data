"""How the towns mark a condominium unit in the MOD-IV tax list: the codes that they write in its "qualifier" field.

The state's form is C and a four-digit unit number, e.g. "C0001". Several towns write it in their own way, so each
form here was seen in a covered town's list, on parcels that are condominiums.
"""

import re

CONDOMINIUM_CODE = re.compile(
    r"""
    C(?:
        [A-Z]?-?\d{1,4}(?:-\d)?[A-Z]?   # C0001, C-012, C-12B, C01, CA001, C01-2: most towns
        | ONDO                          # CONDO, with no unit number: Berkeley Heights
        | O[O0]-?[A-Z]                  # COOB, COO-A, with the letter O for zero: Millburn and Madison
        | OA\d                          # COA2: Madison
        | AA-\d                         # CAA-1: Madison
        | \d{1,2}\.\d{1,2}              # C2.04, C01.1, the building and the unit: Montclair
        | \d{1,2}[A-Z]\d{1,2}           # C0A5, C0G23, C00B1, the building's letter and the unit: Cranford
    )
    """,
    re.VERBOSE,
)


def is_condominium_code(qualifier: str) -> bool:
    """Whether a parcel's qualifier marks it as a condominium unit."""
    return CONDOMINIUM_CODE.fullmatch(qualifier) is not None
