"""Counts the condominium units in each covered town's tax list, and adds up their assessed value.

  python3 -I scripts/66_condos_modiv.py <year> [a text file taken from that year's modiv-<year>.zip]

Run it in a folder made by rebuild.py. It writes data/interim/munibudget/condos_<town code>.json.

The state's tax list (MOD-IV) has a line for every parcel. A condominium unit is a home (property class 2) whose
"qualifier" field says so (condominium_codes.py). The list does not say which building a unit is in, so units in
buildings of five or more cannot be counted. Two counts stand in for that: units on the same lot, which is too many, and
units at the same address, which is too few.
"""

import argparse
import io
import json
import re
import sys
import zipfile
from collections import Counter, defaultdict
from collections.abc import Callable, Hashable, Iterator
from dataclasses import dataclass, field
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from condominium_codes import is_condominium_code
from covered_towns import CoveredTown, read_covered_towns

# Where each field is on a line, from the state's description of the list (MODIV Layout Descrip Re.pdf), which counts
# characters from 1: the county and town are 1-4, and so on.
TOWN = slice(0, 4)
BLOCK = slice(4, 13)
LOT = slice(13, 22)
QUALIFIER = slice(22, 33)
PROPERTY_CLASS = slice(55, 58)
LOCATION = slice(58, 83)
NET_VALUE = slice(438, 447)

FIELDS_NOTE = (
    'COUNTY-DISTRICT 1-4, BLOCK 5-13, LOT 14-22, QUALIFIER 23-33, PROPERTY-CLASS 56-58, PROPERTY-LOCATION 59-83, '
    'BUILDING-DESCRIPTION 84-98, NET-VALUE 439-447'
)
LAYOUT = 'data/raw/nj_taxation/modiv_layout/MODIV Layout Descrip Re.pdf'

METHOD = (
    'Condo unit = class-2 parcel whose qualifier is C followed by a unit number (e.g. C0001, C-012 or CA001). Net value '
    '= MOD-IV net (land + improvement) assessed value. MOD-IV has no building identifier, so buildings of 5+ units '
    'cannot be counted directly. Two proxies: master lot with at least 5 condo units (an upper bound for building size: '
    'a complex of townhouse-style condos is counted although each building may hold fewer than 5 units), and units '
    'sharing the same property-location text with at least 5 units (a lower bound where addresses carry unit numbers).'
)

RESIDENTIAL_CLASS = '2'

# The site shows homes in buildings of this many units, or more, apart from the others.
UNITS_IN_LARGE_BUILDING = 5

# The end of an address that names the unit, e.g. "UNIT 12" or "APT B".
UNIT_NAME = re.compile(r'\s+(?:UNIT|APT|#)\s*\S+$')


@dataclass(frozen=True)
class Unit:
    """A condominium unit."""

    block: str
    lot: str
    location: str
    value: int

    def master_lot(self) -> tuple[str, str]:
        """The lot that all the units of a complex share."""
        return self.block, self.lot

    def address(self) -> tuple[str, str, str]:
        """The lot, and the street address without the unit."""
        location = re.sub(r'\s+', ' ', self.location.upper()).strip()

        return self.block, self.lot, UNIT_NAME.sub('', location)


@dataclass
class Homes:
    """What a town's list has of property class 2."""

    count: int = 0
    value: int = 0
    units: list[Unit] = field(default_factory=list)

    # The first letters of the qualifiers that do not mark a condominium, and how often each is used.
    other_qualifiers: Counter = field(default_factory=Counter)


def read_tax_lists(path: Path, counties: set[str]) -> Iterator[str]:
    """The lines of the counties' tax lists, from the state's zip or a text file taken from it."""
    if path.suffix != '.zip':
        with open(path, encoding='latin-1') as file:
            yield from file

        return

    with zipfile.ZipFile(path) as archive:
        for name in archive.namelist():
            if name.removesuffix('RE.txt') in counties:
                with archive.open(name) as file:
                    yield from io.TextIOWrapper(file, encoding='latin-1')


def read_homes(lines: Iterator[str], tax_codes: set[str]) -> dict[str, Homes]:
    """The homes in the towns with the given codes, by code."""
    towns = defaultdict(Homes)
    for line in lines:
        code = line[TOWN]
        if code not in tax_codes or line[PROPERTY_CLASS].strip() != RESIDENTIAL_CLASS:
            continue

        # The field is blank on a parcel without a value.
        value_text = line[NET_VALUE].strip()
        value = int(value_text) if value_text.isdigit() else 0

        homes = towns[code]
        homes.count += 1
        homes.value += value

        qualifier = line[QUALIFIER].strip()
        if is_condominium_code(qualifier):
            homes.units.append(Unit(line[BLOCK].strip(), line[LOT].strip(), line[LOCATION].strip(), value))
        elif qualifier:
            homes.other_qualifiers[qualifier[0]] += 1

    return towns


def units_in_large_groups(units: list[Unit], group_of: Callable[[Unit], Hashable]) -> list[Unit]:
    """The units in a group, such as a lot, that has enough of them to be a large building."""
    sizes = Counter(group_of(unit) for unit in units)

    return [unit for unit in units if sizes[group_of(unit)] >= UNITS_IN_LARGE_BUILDING]


def sum_values(units: list[Unit]) -> int:
    return sum(unit.value for unit in units)


def describe_condominiums(town: CoveredTown, homes: Homes, year: int) -> dict:
    units = homes.units
    on_same_lot = units_in_large_groups(units, Unit.master_lot)
    at_same_address = units_in_large_groups(units, Unit.address)

    return {
        'municipality': town.place,
        'taxation_code': town.tax_code,
        'dlgs_code': town.code,
        'year': year,
        'source': {
            'file': f'data/raw/nj_taxation/modiv/modiv-{year}.zip',
            'layout': LAYOUT,
            'fields': FIELDS_NOTE,
        },
        'class2_parcels_all': homes.count,
        'class2_net_value_all': homes.value,
        'condo_class2_parcels': len(units),
        'condo_class2_net_value': sum_values(units),
        'condo_share_of_class2_parcels': round(len(units) / homes.count, 4) if homes.count else None,
        'condo_share_of_class2_value': round(sum_values(units) / homes.value, 4) if homes.value else None,
        'master_lots_with_condos': len({unit.master_lot() for unit in units}),
        'units_in_master_lots_with_5plus_condo_units': len(on_same_lot),
        'value_in_master_lots_with_5plus_condo_units': sum_values(on_same_lot),
        'units_sharing_a_street_address_with_5plus_units': len(at_same_address),
        'value_sharing_a_street_address_with_5plus_units': sum_values(at_same_address),
        'method': METHOD,
        'qualifier_other_class2': dict(homes.other_qualifiers),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('year', type=int)
    parser.add_argument('tax_list', type=Path, nargs='?')
    options = parser.parse_args()

    root = Path.cwd()
    towns = {town.tax_code: town for town in read_covered_towns(root).values()}
    path = options.tax_list or root / f'data/raw/nj_taxation/modiv/modiv-{options.year}.zip'
    homes = read_homes(read_tax_lists(path, {town.county for town in towns.values()}), set(towns))
    for tax_code, town in towns.items():
        result = describe_condominiums(town, homes.get(tax_code, Homes()), options.year)
        (root / f'data/interim/munibudget/condos_{town.code}.json').write_text(json.dumps(result, indent=1))
        print(
            f'{town.place} {options.year}: {result["class2_parcels_all"]} homes, {result["condo_class2_parcels"]} of '
            f'them condominium units on {result["master_lots_with_condos"]} lots'
        )


if __name__ == '__main__':
    main()
