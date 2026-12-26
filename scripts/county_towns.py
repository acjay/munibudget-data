"""The towns that the town files cover: the 25 municipalities of Middlesex County.

`read_county_towns` lists them from data/tidy/municipalities.csv, with the codes that each source uses, so that
the scripts that build data/munibudget/ (60 to 72) do not each keep a list.
"""

import csv
from pathlib import Path
from typing import NamedTuple

COUNTY = 'Middlesex'

# Prepared first, with sections written by hand from the towns' documents (70_munibudget_assemble.py), so the
# scripts must keep giving these the same results. In the order those files were made.
TIER_1_CODES = ('1210', '1205', '1225', '1207', '1222', '1217')


class CountyTown(NamedTuple):
    """One municipality."""

    # The Division of Local Government Services' code, which this repository uses everywhere.
    code: str

    # The Division of Taxation's code, which differs for a few towns, such as Metuchen.
    tax_code: str

    # Its name with its kind ("South River Borough"), and without ("South River").
    full_name: str
    place: str

    census_geoid: str


def read_county_towns(root: Path | str) -> dict[str, CountyTown]:
    """Every town by its code, the Tier 1 towns first. `root` is the folder that holds data/."""
    with open(Path(root) / 'data/tidy/municipalities.csv', newline='') as file:
        towns = {
            row['muni_code']: CountyTown(
                code=row['muni_code'],
                tax_code=row['tax_cd_code'],
                full_name=row['name'],
                place=row['name'].rsplit(' ', 1)[0],
                census_geoid=row['census_geoid'],
            )
            for row in csv.DictReader(file)
            if row['county'] == COUNTY
        }

    return {code: towns[code] for code in (*TIER_1_CODES, *sorted(set(towns) - set(TIER_1_CODES)))}
