"""Makes the list of New Jersey's municipalities, data/tidy/municipalities.csv.

  python3 -I scripts/10_build_municipalities.py

Run it in a folder made by rebuild.py. The state's Division of Local Government Services (DLGS) gives the names and the
codes that this repository uses. The Division of Taxation has codes of its own, which differ for a few towns, and the
Census Bureau has others. Neither lists the DLGS codes, so their entries are matched by county and name. The script
prints each match that it had to guess, and stops if a town has no match, or if two have the same one.
"""

import re
import sys
from pathlib import Path
from typing import NamedTuple

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from town_names import COUNTIES, NamedPlace, match_towns

RAW = Path('data/raw')
OUTPUT = Path('data/tidy/municipalities.csv')

DLGS_LIST = 'dlgs/budgets/Muniinfo_sheets_2026.xlsx'
ABSTRACTS = 'nj_taxation/abstract_of_ratables/*2024.xlsx'
GAZETTEER = 'census_gazetteer/2024_gaz_cousubs_34.txt'

# The first row of towns, and the columns of a town's code, name and county, from 0.
DLGS_FIRST_ROW = 2
DLGS_COLUMNS = {2: 'code', 3: 'name', 4: 'county'}
ABSTRACT_FIRST_ROW = 5

# How similar two names must be to match, from 0 to 1. Each guess that these allow has been checked.
TAXATION_SIMILARITY = 0.75
CENSUS_SIMILARITY = 0.7

# The six towns that were collected first, for the `tier` column.
FIRST_TOWNS = ('1210', '1205', '1225', '1207', '1222', '1217')


class Override(NamedTuple):
    """Codes for a town whose name in a source would match another town, or none."""

    reason: str
    tax_code: str
    census_id: str | None = None


SUSSEX_REASON = (
    "Taxation's Sussex files for 2023 to 2025 label 1922 to 1924 as Stillwater and Sussex. Its files for other years, and "
    "DLGS's, label them Vernon, Walpack and Wantage."
)
OVERRIDES = {
    '0717': Override(
        'It is Orange City Twp to Taxation, and City of Orange township to the Census.', '0717', '3401313045'
    ),
    '1112': Override('Taxation still lists it as Washington Township, its name until 2007.', '1112'),
    '1402': Override('Taxation misspells it as Boontown Twp.', '1402'),
    '1922': Override(SUSSEX_REASON, '1922'),
    '1923': Override(SUSSEX_REASON, '1923'),
    '1924': Override(SUSSEX_REASON, '1924'),
}

# Slips in DLGS's names, as listed and as corrected: a doubled "City", a misspelling, or the wrong kind of municipality.
# Each correction agrees with both the Census Gazetteer and the Division of Taxation, except Essex Fells: Taxation lists
# it as a township too, but the Census and the borough's own website call it a borough.
NAME_FIXES = {
    '0113': ('Hammonton Township', 'Hammonton Town'),
    '0115': ('Longport City', 'Longport Borough'),
    '0117': ('Mullica City', 'Mullica Township'),
    '0319': ('Maple Shade Borough', 'Maple Shade Township'),
    '0414': ('Gloucester City City', 'Gloucester City'),
    '0419': ('Hi-nella Borough', 'Hi-Nella Borough'),
    '0425': ('Mount Ephrain Borough', 'Mount Ephraim Borough'),
    '0508': ('Ocean City City', 'Ocean City'),
    '0605': ('Fairfield Borough', 'Fairfield Township'),
    '0706': ('Essex Fells Township', 'Essex Fells Borough'),
    '0707': ('Fairfield Borough', 'Fairfield Township'),
    '0711': ('Maplewood Township.', 'Maplewood Township'),
    '0906': ('Jersey City City', 'Jersey City'),
    '0910': ('Union City City', 'Union City'),
}


def read_dlgs_towns() -> list[NamedPlace]:
    """Every town, by its DLGS code."""
    sheet = pd.read_excel(RAW / DLGS_LIST, sheet_name='Crosswalk', header=None, dtype=str).iloc[DLGS_FIRST_ROW:]
    towns = sheet.rename(columns=DLGS_COLUMNS)[['code', 'name', 'county']].dropna()

    return [NamedPlace(town.code, town.county.strip(), town.name.strip()) for town in towns.itertuples(index=False)]


def read_taxation_towns() -> list[NamedPlace]:
    """Every town in the Division of Taxation's Abstracts of Ratables, one for each county, by its Taxation code."""
    towns = []
    for path in sorted(RAW.glob(ABSTRACTS)):
        sheet = pd.read_excel(path, header=None, dtype=str).iloc[ABSTRACT_FIRST_ROW:]
        for cell, name in zip(sheet[0], sheet[1], strict=True):
            # Excel has the codes as numbers. Rows without one are totals or notes.
            if not re.fullmatch(r'\d+(?:\.0)?', str(cell).strip()):
                continue

            code = f'{int(float(cell)):04}'
            towns.append(NamedPlace(code, COUNTIES[int(code[:2]) - 1], str(name).strip()))

    return towns


def read_gazetteer() -> pd.DataFrame:
    """The Census Gazetteer's entry for each town, by GEOID, as published."""
    gazetteer = pd.read_csv(RAW / GAZETTEER, sep='\t', dtype=str)
    gazetteer.columns = gazetteer.columns.str.strip()

    # Open water, which is in no town.
    gazetteer = gazetteer[gazetteer.NAME != 'County subdivisions not defined']

    return gazetteer.set_index('GEOID')


def list_census_towns(gazetteer: pd.DataFrame) -> list[NamedPlace]:
    """Every town in the Gazetteer, by GEOID: the state's number, the county's and the town's."""
    # The Census Bureau gives the counties odd numbers, in the same order: 001, 003 and so on.
    return [
        NamedPlace(census_id, COUNTIES[int(census_id[2:5]) // 2], name) for census_id, name in gazetteer.NAME.items()
    ]


def correct_name(town: NamedPlace) -> str:
    """The town's name, corrected if it is in NAME_FIXES."""
    listed, corrected = NAME_FIXES.get(town.key, (town.name, town.name))
    if town.name != listed:
        sys.exit(f'{town.key} is no longer listed as {listed!r}: remove its correction from NAME_FIXES')

    return corrected


def check_matches(source: str, towns: list[NamedPlace], matches: dict[str, str]) -> None:
    """Stop unless every town has an entry of its own in a source."""
    unmatched = [f'{town.key} {town.name}' for town in towns if town.key not in matches]
    if unmatched:
        sys.exit(f'no match in the {source} list for {", ".join(unmatched)}')

    if len(set(matches.values())) < len(matches):
        sys.exit(f'two towns match the same entry in the {source} list')


def main() -> None:
    towns = read_dlgs_towns()
    gazetteer = read_gazetteer()
    tax_codes, tax_guesses = match_towns(towns, read_taxation_towns(), TAXATION_SIMILARITY)
    census_ids, census_guesses = match_towns(towns, list_census_towns(gazetteer), CENSUS_SIMILARITY)
    for guess in [*tax_guesses, *census_guesses]:
        print(guess)

    for code, override in OVERRIDES.items():
        tax_codes[code] = override.tax_code
        if override.census_id:
            census_ids[code] = override.census_id

    check_matches('Taxation', towns, tax_codes)
    check_matches('Census', towns, census_ids)

    rows = []
    for town in sorted(towns):
        place = gazetteer.loc[census_ids[town.key]]
        rows.append(
            {
                'muni_code': town.key,
                'tax_cd_code': tax_codes[town.key],
                'census_geoid': census_ids[town.key],
                'name': correct_name(town),
                'county': town.county,
                'form': '',
                'land_area_sq_mi': place.ALAND_SQMI,
                # A point inside the town's boundary, in degrees.
                'latitude': place.INTPTLAT.strip(),
                'longitude': place.INTPTLONG.strip(),
                'tier': '1' if town.key in FIRST_TOWNS else '',
                'source_file': f'{DLGS_LIST}; {ABSTRACTS}; {GAZETTEER}',
                'source_locator': 'Crosswalk sheet (code,name,county); Abstract col A/B by county+name; Gazetteer '
                'GEOID/ALAND_SQMI/INTPTLAT/INTPTLONG by county FIPS+name',
            }
        )

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(rows).to_csv(OUTPUT, index=False)
    print(f'{len(rows)} municipalities')


if __name__ == '__main__':
    main()
