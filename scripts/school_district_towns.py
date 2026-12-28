"""Which towns each school district serves.

The school_districts table has most of them. This module adds what the table leaves out: towns whose own district was
merged into a neighbor's, and districts that run no schools.
"""

import csv
from pathlib import Path

# A district's code starts with its county's two digits. The names of the budgets' folders leave them out.
COUNTY_DIGITS = 2

# Towns that the school_districts table leaves out of the district that taxes them, by code, and the district's code.
# Each district's budget prints the town's levy. Avon-by-the-Sea has a district of its own, under a shorter name. The
# others' districts were merged into a neighbor's, such as Helmetta's into Spotswood's on July 1, 2009 (Spotswood's
# audit for 2025, note 1).
OTHER_MEMBERS = {
    '0262': '2080',  # Teterboro, in Hasbrouck Heights's
    '0328': '4050',  # Pemberton Borough, in Pemberton Township's
    '0402': '0150',  # Audubon Park, in Audubon's
    '0433': '1900',  # Tavistock, in Haddonfield's
    '0611': '2270',  # Shiloh, in Hopewell Township's
    '1206': '4970',  # Helmetta, in Spotswood's
    '1305': '0180',  # Avon-by-the-Sea
    '1343': '3830',  # Sea Bright, in Oceanport's
    '1519': '4220',  # Mantoloking, in Point Pleasant Beach's
    '1702': '4150',  # Elmer, whose district merged into Pittsgrove's
    '1812': '2170',  # Millstone, in Hillsborough's
    '1817': '3320',  # Rocky Hill, in Montgomery's
    '1903': '1560',  # Branchville, in Frankford's
    '2109': '0400',  # Hardwick, in Blairstown's
}

# Districts that run no schools, and pay others to teach all their students, by the town's code: each one's code and
# name. The school_districts table leaves them out, because it is made from reports on schools.
DISTRICTS_WITHOUT_SCHOOLS = {
    '0106': ('010960', 'Corbin City School District'),
    '0115': ('012780', 'Longport School District'),
    '0255': ('034500', 'Rockleigh School District'),
    '0336': ('055490', 'Washington Township School District'),
    '0410': ('070810', 'Chesilhurst School District'),
    '0419': ('072130', 'Hi Nella School District'),
    '0503': ('090730', 'Cape May Point School District'),
    '0509': ('094700', 'Sea Isle City School District'),
    '0513': ('095700', 'West Wildwood School District'),
    '0813': ('153580', 'Newfield Borough School District'),
    '1301': ('250050', 'Allenhurst School District'),
    '1320': ('252320', 'Interlaken School District'),
    '1324': ('255645', 'Loch Arbour School District'),
    '1347': ('254840', 'Lake Como School District'),
    '1527': ('294720', 'Seaside Park School District'),
}


def read_district_rows(root: Path) -> list[dict[str, str]]:
    """The rows of the school_districts table for the districts that serve towns, so not the charter schools."""
    with open(root / 'data/tidy/school_districts.csv', newline='') as file:
        return [row for row in csv.DictReader(file) if row['grades'] and 'Charter' not in row['name']]


def read_members(row: dict[str, str]) -> set[str]:
    """The codes of the towns in a district, from its row in the school_districts table."""
    listed = {member.split('(')[0] for member in row['member_munis'].split(';') if member}
    others = {town for town, code in OTHER_MEMBERS.items() if code == row['district_code'][COUNTY_DIGITS:]}

    return listed | others


def read_district_towns(root: Path) -> dict[str, set[str]]:
    """The codes of the towns in every district, by the district's code without its county's digits."""
    towns = {row['district_code'][COUNTY_DIGITS:]: read_members(row) for row in read_district_rows(root)}
    without_schools = {code[COUNTY_DIGITS:]: {town} for town, (code, _) in DISTRICTS_WITHOUT_SCHOOLS.items()}

    return towns | without_schools
