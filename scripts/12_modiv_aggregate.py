"""Adds up a year's statewide property tax list (MOD-IV) by town and class of property.

  unzip -p data/raw/nj_taxation/modiv/modiv-<year>.zip '*.txt' | python3 -I scripts/12_modiv_aggregate.py <year>

Run it in a folder made by rebuild.py. The list has a line for each of about 3.2 million properties. It is read from
standard input because Python cannot unzip it. The result is data/interim/modiv_class_<year>.csv.
"""

import argparse
import csv
import sys
from collections import defaultdict
from collections.abc import Iterable
from pathlib import Path

INTERIM = Path('data/interim')

# Where each field is in a line, from "MODIV Layout Descrip Re.pdf" in the zip for 2021. The layout counts from 1.
TOWN = slice(0, 4)
DWELLINGS = slice(350, 352)
PROPERTY_CLASS = slice(55, 58)
LAND_VALUE = slice(420, 429)
IMPROVEMENT_VALUE = slice(429, 438)
NET_VALUE = slice(438, 447)

# A line shorter than this is damaged. A whole one is longer.
LEAST_LENGTH = 600

# The town is by its Division of Taxation code. The last two columns are the sum of the dwellings, and how many
# properties the list gives a number of dwellings for.
COLUMNS = (
    'muni_tax_code',
    'property_class',
    'parcels',
    'land',
    'improvement',
    'net_value',
    'dwellings_field_sum',
    'records_with_dwellings',
)


def add_up(lines: Iterable[bytes]) -> dict[tuple[str, str], list[int]]:
    """The totals, in the order of COLUMNS, for each town and class. Raises ValueError if a line is damaged."""
    totals: dict[tuple[str, str], list[int]] = defaultdict(lambda: [0] * (len(COLUMNS) - 2))
    for number, raw_line in enumerate(lines, start=1):
        line = raw_line.decode('latin-1').rstrip('\r\n')
        if len(line) < LEAST_LENGTH:
            raise ValueError(f'line {number} is only {len(line)} characters long')

        total = totals[line[TOWN], line[PROPERTY_CLASS].strip()]
        total[0] += 1
        total[1] += int(line[LAND_VALUE])
        total[2] += int(line[IMPROVEMENT_VALUE])
        total[3] += int(line[NET_VALUE])

        dwellings = line[DWELLINGS].strip()
        if dwellings.isdigit():
            total[4] += int(dwellings)
            total[5] += 1

    return totals


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('year', type=int)
    year = parser.parse_args().year

    totals = add_up(sys.stdin.buffer)
    if not totals:
        sys.exit('the tax list is empty')

    with (INTERIM / f'modiv_class_{year}.csv').open('w', newline='') as file:
        writer = csv.writer(file)
        writer.writerow(COLUMNS)
        writer.writerows([*key, *total] for key, total in sorted(totals.items()))

    print(f'{year}: {sum(total[0] for total in totals.values()):,} properties in {len(totals):,} groups')


if __name__ == '__main__':
    main()
