"""Writes the school tables: the districts, their finances and their outcomes.

  python3 -I scripts/19_school_tables.py

Run it in a folder made by rebuild.py, after 10_build_municipalities.py and 18_spr_extract.py. The modules of
school_tables/ say where each table's figures come from.

A `district_code` is the state's two digits for the county and four for the district. Years are the ones that a school
year ends in: 2022 is 2021-22.
"""

import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from school_tables.districts import make_districts
from school_tables.finance import make_finances
from school_tables.outcomes import make_outcomes


def main() -> None:
    root = Path.cwd()
    results = root / 'data/tidy'
    towns = pd.read_csv(results / 'municipalities.csv', dtype=str)

    districts = make_districts(root, towns)
    districts.to_csv(results / 'school_districts.csv', index=False)
    print('school_districts', len(districts), 'with members', (districts.member_munis != '').sum())

    finances = make_finances(root, districts)
    finances.to_csv(results / 'school_finance.csv', index=False)
    print('school_finance', len(finances), finances.groupby('year').size().to_dict())

    # A file for each year, because one for all of them would be very large.
    for year, outcomes in make_outcomes(root, districts).groupby('year'):
        outcomes.to_csv(results / f'school_outcomes_{year}.csv', index=False)
        print('school_outcomes', year, len(outcomes))


if __name__ == '__main__':
    main()
