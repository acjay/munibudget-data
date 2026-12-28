"""New Jersey's 21 counties, from the table of municipalities (data/tidy/municipalities.csv)."""

import csv
from collections import defaultdict
from pathlib import Path
from typing import NamedTuple

MUNICIPALITIES = 'data/tidy/municipalities.csv'


class Municipality(NamedTuple):
    """A town, with or without a file of its own here."""

    code: str

    # The Division of Taxation's code for it, which differs from the other one in a few counties.
    tax_code: str


class County(NamedTuple):
    # As the table gives it, e.g. "Cape May".
    name: str

    # The Census Bureau's code, e.g. "34009".
    census_code: str

    # In the order of their codes.
    municipalities: list[Municipality]

    @property
    def full_name(self) -> str:
        return f'{self.name} County'

    @property
    def slug(self) -> str:
        """The name in the county's file names, e.g. "cape-may"."""
        return self.name.lower().replace(' ', '-')

    @property
    def code(self) -> str:
        """The Division of Local Government Services' code, e.g. "0500": its towns' codes start with the same digits."""
        return self.municipalities[0].code[:2] + '00'


def read_counties(root: Path) -> list[County]:
    """Every county, by name. Raises ValueError if a county's towns do not share the first digits of their codes."""
    rows_by_county = defaultdict(list)
    with open(root / MUNICIPALITIES, newline='') as file:
        for row in csv.DictReader(file):
            rows_by_county[row['county']].append(row)

    counties = []
    for name, rows in sorted(rows_by_county.items()):
        [census_code] = {row['census_geoid'][:5] for row in rows}
        [_] = {row['muni_code'][:2] for row in rows}
        municipalities = sorted(Municipality(row['muni_code'], row['tax_cd_code']) for row in rows)
        counties.append(County(name, census_code, municipalities))

    return counties
