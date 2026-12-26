"""The towns that have a file in data/munibudget/: the 25 municipalities of Middlesex County, and the towns outside it
that are compared with them (docs/tiers.md).

`read_covered_towns` lists them from data/tidy/municipalities.csv, with the codes and names that each source uses, so
that the scripts that build data/munibudget/ (60 to 72) do not each keep a list.
"""

import csv
from collections import Counter
from pathlib import Path
from typing import NamedTuple

# The county whose towns are all covered.
HOME_COUNTY = 'Middlesex'

# Prepared first, with sections written by hand from the towns' documents (70_munibudget_assemble.py), so the
# scripts must keep giving these the same results. In the order those files were made.
TIER_1_CODES = ('1210', '1205', '1225', '1207', '1222', '1217')

# Covered towns outside the home county, by code: Tier 3 of docs/tiers.md, nearby towns that people compare with Middlesex
# County's.
TIER_3_CODES = (
    '0251',  # Ridgewood
    '0708',  # Glen Ridge
    '0710',  # Livingston
    '0711',  # Maplewood
    '0712',  # Millburn
    '0713',  # Montclair
    '0719',  # South Orange
    '1113',  # West Windsor
    '1114',  # Princeton
    '1404',  # Chatham Borough
    '1405',  # Chatham Township
    '1417',  # Madison
    '1806',  # Bridgewater
    '2001',  # Berkeley Heights
    '2003',  # Cranford
    '2011',  # New Providence
    '2016',  # Scotch Plains
    '2018',  # Summit
    '2020',  # Westfield
)


class CoveredTown(NamedTuple):
    """One municipality."""

    # The Division of Local Government Services' code, which this repository uses everywhere.
    code: str

    # The Division of Taxation's code, which differs for a few towns, such as Metuchen.
    tax_code: str

    # Its name with its kind ("South River Borough"), and without ("South River"). Towns that share a name keep the
    # kind in both ("Chatham Borough" and "Chatham Township").
    full_name: str
    place: str

    county: str
    census_geoid: str


def read_covered_towns(root: Path | str) -> dict[str, CoveredTown]:
    """Every covered town by its code, the Tier 1 towns first. `root` is the folder that holds data/."""
    with open(Path(root) / 'data/tidy/municipalities.csv', newline='') as file:
        rows = {
            row['muni_code']: row
            for row in csv.DictReader(file)
            if row['county'] == HOME_COUNTY or row['muni_code'] in TIER_3_CODES
        }

    # A name of one word, such as "Princeton", has no kind.
    places = {code: row['name'].rsplit(' ', 1)[0] for code, row in rows.items()}
    times_used = Counter(places.values())
    codes = [*TIER_1_CODES, *sorted(set(rows) - {*TIER_1_CODES, *TIER_3_CODES}), *sorted(TIER_3_CODES)]

    return {
        code: CoveredTown(
            code=code,
            tax_code=rows[code]['tax_cd_code'],
            full_name=rows[code]['name'],
            place=places[code] if times_used[places[code]] == 1 else rows[code]['name'],
            county=rows[code]['county'],
            census_geoid=rows[code]['census_geoid'],
        )
        for code in codes
    }


def towns_by_county(root: Path | str) -> dict[str, list[CoveredTown]]:
    """The covered towns of each county, for the sources that have a file for each county."""
    counties: dict[str, list[CoveredTown]] = {}
    for town in read_covered_towns(root).values():
        counties.setdefault(town.county, []).append(town)

    return counties
