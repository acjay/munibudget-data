"""Each covered town's population at every census since 1900, and in the latest yearly estimate.

`read_population_history` gives the list that 70_munibudget_assemble.py puts in a town's file. Every figure is
printed in one of five official documents, and none is worked out:

- 1900 to 1920: the 1920 census, volume 1, table 53.
- 1930: the 1930 census, volume 1, table 4 of New Jersey.
- 1940 to 2000: the state's "New Jersey Population Trends", table 6.
- 2010 and 2020: the state's workbook of municipal estimates, which starts each decade with the census count.
- The latest year: the Census Bureau's Population Estimates Program.

The first two are scans, so data/manual/census_1900_1930.csv has a copy of them, made by eye, for each county that
has a covered town. The tests check that each county's places add up to the total printed for it.
"""

import csv
import re
import subprocess
from pathlib import Path

import openpyxl
from covered_towns import CoveredTown

SCANNED_COUNTS = Path(__file__).parent.parent / 'data' / 'manual' / 'census_1900_1930.csv'

# Paths under data/raw/.
CENSUS_1920 = 'census_decennial/1920/41084484v1ch4.pdf'
CENSUS_1930 = 'census_decennial/1930/03815512v1ch07.pdf'
POPULATION_TRENDS = 'nj_labor/population-trends-2000/njsdcp3.pdf'
STATE_ESTIMATES = 'nj_labor/municipal-estimates-2025/mcdest.xlsx'
CENSUS_ESTIMATES = 'census_estimates/2025/sub-est2025_34.csv'

# The workbook's sheet for each census year: the last one to start from that census.
CENSUS_SHEETS = {2010: 'Mcd2020', 2020: 'Mcd2025'}

# The summary level of a county subdivision, which is what a New Jersey municipality is to the Census Bureau.
COUNTY_SUBDIVISION = '061'

# What the scans call a town that was later renamed, or that is a village or town in them.
SCANNED_NAMES = {
    '0251': 'Ridgewood village',
    '0409': 'Delaware township',
    '0713': 'Montclair town',
    '0719': 'South Orange village',
    '1205': 'Raritan township',
    '1209': 'Madison township',
    '2001': 'New Providence township',
}

# What the state's report calls a town, where it is not the name with its kind.
TRENDS_NAMES = {'0251': 'Ridgewood village', '0719': 'South Orange Village township'}

# Princeton is the borough and the township that merged in 2013. Its 2010 row in the workbook has the borough's count
# alone, so 2020 is the first count of the whole town.
FIRST_CENSUS = {'1114': 2020}

# What a reader needs to know to compare a count with the ones beside it. From the notes in the 1910 census
# (volume 3, table 1 of New Jersey), the 1920 and 1930 censuses, and "New Jersey Population Trends".
RENAMED = {
    '0409': ('Delaware Township', (1900, 1910, 1920, 1930, 1940, 1950, 1960)),
    '0711': ('South Orange Township', (1900, 1910, 1920)),
    '1201': ('Roosevelt Borough', (1910, 1920)),
    '1205': ('Raritan Township', (1900, 1910, 1920, 1930, 1940, 1950)),
    '1209': ('Madison Township', (1900, 1910, 1920, 1930, 1940, 1950, 1960, 1970)),
    '2001': ('New Providence Township', (1900, 1910, 1920, 1930, 1940)),
    '2016': ('Fanwood Township', (1900, 1910)),
}
BOUNDARY_NOTES = {
    ('0322', 1930): 'Formed from part of Chester Township in 1922.',
    ('0412', 1930): 'Part of the borough joined Haddon Township in 1924.',
    ('0417', 1930): 'Part of Centre Township joined the borough in 1926.',
    ('0418', 1910): 'Formed from part of Haddon Township in 1904.',
    ('0418', 1930): 'Part of Centre Township joined the borough in 1925.',
    ('0434', 1930): 'Gibbsboro was formed from part of the town in 1924.',
    ('0710', 1910): 'Roseland was formed from part of the town in 1908.',
    ('0818', 1930): 'Part of the town joined Camden County in 1926.',
    ('1114', 2020): 'Princeton Borough and Princeton Township merged in 2013, so earlier censuses did not count the '
    'town as a whole.',
    ('1201', 1910): 'Formed from part of Woodbridge in 1906.',
    ('1202', 1920): 'Plainsboro was formed partly from the town after 1910.',
    ('1204', 1910): 'Spotswood was formed from part of the town in 1908, and part joined Milltown in 1902.',
    ('1205', 1910): 'Highland Park was formed from part of the town in 1905.',
    ('1207', 1910): 'Formed from part of what is now Edison in 1905.',
    ('1211', 1920): 'Formed from part of Piscataway after 1910.',
    ('1217', 1920): 'Middlesex Borough was formed from part of the town after 1910.',
    ('1217', 1930): 'South Plainfield was formed from part of the town in 1926.',
    ('1218', 1920): 'Formed from parts of Cranbury and South Brunswick after 1910.',
    ('1221', 1920): 'Plainsboro was formed partly from the town after 1910.',
    ('1222', 1930): 'Formed from part of Piscataway in 1926.',
    ('1224', 1910): 'Formed from part of East Brunswick in 1908.',
    ('1225', 1910): 'Carteret, then called Roosevelt, was formed from part of the town in 1906.',
    ('2020', 1910): 'Formed from part of Westfield Township in 1903.',
}

Count = dict[str, object]


def read_scanned_counts(town: CoveredTown) -> dict[int, int]:
    """The town's counts from 1900 to 1930, by year. A year before it existed is left out."""
    name = SCANNED_NAMES.get(town.code, town.full_name).lower()
    with SCANNED_COUNTS.open(newline='') as file:
        [row] = [row for row in csv.DictReader(file) if row['county'] == town.county and row['place'].lower() == name]

    return {year: int(row[str(year)]) for year in (1900, 1910, 1920, 1930) if row[str(year)]}


def read_trends_counts(pages: str, town: CoveredTown) -> dict[int, int]:
    """The town's counts from 1940 to 2000, by year, from the text of the state's report."""
    table = pages[pages.index('Table 6. New Jersey Resident Population by Municipality') :]
    table = table[: table.index('Table 7')]

    # Each county starts with its name in capitals. A long one continues on the next page under the same name.
    parts = re.split(r'^\s*(?P<county>[A-Z][A-Z ]+) County', table, flags=re.MULTILINE)
    sections = ''.join(
        text for county, text in zip(parts[1::2], parts[2::2], strict=True) if county == town.county.upper()
    )

    name = TRENDS_NAMES.get(town.code, town.full_name)
    pattern = rf'^{re.escape(name)}\**\s{{2,}}(?P<counts>[\d,NA ]+)$'
    [match] = re.finditer(pattern, sections, flags=re.MULTILINE | re.IGNORECASE)
    counts = match['counts'].split()

    return {
        year: int(count.replace(',', ''))
        for year, count in zip(range(1940, 2001, 10), counts, strict=True)
        if count != 'NA'
    }


def read_workbook_counts(path: Path, town: CoveredTown) -> dict[int, int]:
    """The town's 2010 and 2020 counts, by year, from the state's workbook."""
    county, subdivision = town.census_geoid[2:5], int(town.census_geoid[5:])
    workbook = openpyxl.load_workbook(path, read_only=True)
    counts = {}
    for year, sheet in CENSUS_SHEETS.items():
        rows = list(workbook[sheet].iter_rows(values_only=True))
        headings = next(row for row in rows if row[2] == 'Area Name')
        assert headings[3].strip() == 'Census' and rows[rows.index(headings) - 1][3] == f'April 1, {year}'

        [row] = [row for row in rows if row[0] == county and str(row[1]).isdigit() and int(row[1]) == subdivision]
        counts[year] = int(row[3])

    return counts


def read_latest_estimate(path: Path, town: CoveredTown) -> tuple[int, int]:
    """The year of the Census Bureau's latest estimate, and the town's population in it."""
    with path.open(newline='', encoding='latin-1') as file:
        [row] = [
            row
            for row in csv.DictReader(file)
            if row['SUMLEV'] == COUNTY_SUBDIVISION
            and row['STATE'] + row['COUNTY'].zfill(3) + row['COUSUB'].zfill(5) == town.census_geoid
        ]

    column = max(column for column in row if column.startswith('POPESTIMATE'))

    return int(column.removeprefix('POPESTIMATE')), int(row[column])


def note_on(town: CoveredTown, year: int) -> str | None:
    """What to know about the town's count in a year, if anything."""
    former_name, years = RENAMED.get(town.code, ('', ()))
    notes = [f'Counted as {former_name}, its name then.'] if year in years else []
    if boundary_note := BOUNDARY_NOTES.get((town.code, year)):
        notes.append(boundary_note)

    return ' '.join(notes) or None


def read_population_history(raw: Path, town: CoveredTown) -> list[Count]:
    """The town's counts and latest estimate, oldest first. `raw` is the folder of the original files."""
    trends = subprocess.run(
        ['pdftotext', '-layout', raw / POPULATION_TRENDS, '-'], capture_output=True, text=True, check=True
    ).stdout
    scanned = read_scanned_counts(town) if town.code not in FIRST_CENSUS else {}
    printed = read_trends_counts(trends, town) if town.code not in FIRST_CENSUS else {}
    counts = {
        **{year: (count, CENSUS_1920 if year <= 1920 else CENSUS_1930) for year, count in scanned.items()},
        **{year: (count, POPULATION_TRENDS) for year, count in printed.items()},
        **{year: (count, STATE_ESTIMATES) for year, count in read_workbook_counts(raw / STATE_ESTIMATES, town).items()},
    }

    history = []
    for year, (population, path) in sorted(counts.items()):
        if year < FIRST_CENSUS.get(town.code, 0):
            continue

        entry = {'year': year, 'population': population, 'kind': 'census', 'source_file': path}
        if note := note_on(town, year):
            entry['note'] = note
        history.append(entry)

    year, population = read_latest_estimate(raw / CENSUS_ESTIMATES, town)
    history.append({'year': year, 'population': population, 'kind': 'estimate', 'source_file': CENSUS_ESTIMATES})

    return history
