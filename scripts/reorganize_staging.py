"""The one-time move of the download session's files from munibudget-staging to munibudget-data.

It follows "Reorganizing staging" in the plan (docs/data-pipeline.md in acjay/munibudget):

  python3 -I scripts/reorganize_staging.py plan     choose the files, and write sources/staging-*.csv
  python3 -I scripts/reorganize_staging.py run      check, fetch again and upload each one
  python3 -I scripts/reorganize_staging.py records  write the source records from the results

Then run `scripts/source_files.py publish`, which stores sources/ in R2.

`run` appends each result to data/interim/reorganize/results.jsonl and skips files already there, so it
can be stopped and started again. It holds at most one file per website on disk at a time.
It reads the tables in data/tidy/, so run `scripts/tables.py fetch` first.

## Which files move

Those a table or a town's JSON file cites, and those a script reads to make or check them
(`RECIPE_INPUTS`). The rest are only listed, in sources/staging-unused.csv, for the user to decide on:
the gateway cannot delete, so an unwanted upload could not be taken back from here.
"""

import csv
import datetime
import email.utils
import fnmatch
import hashlib
import os
import re
import sys
import tempfile
import threading
import time
import zipfile
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Literal, NamedTuple
from urllib.parse import unquote, urlsplit

import requests
from pydantic import BaseModel

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import r2
from school_district_towns import read_district_towns
from source_records import SOURCES, Covers, Origin, SourceRecord, Version, write_record

ROOT = Path(__file__).resolve().parent.parent
TIDY = ROOT / 'data/tidy'
STAGED = '2026-12/raw/'
RESULTS = ROOT / 'data/interim/reorganize/results.jsonl'
PATHS_CSV = SOURCES / 'staging-paths.csv'
UNUSED_CSV = SOURCES / 'staging-unused.csv'

# Names the project and links to it, as the plan asks, rather than imitating a browser.
USER_AGENT = 'munibudget-data/1.0 (+https://github.com/acjay/munibudget-data)'

# Websites worked on at once. Each one gets a single request at a time.
WEBSITES_AT_ONCE = 8
SECONDS_BETWEEN_REQUESTS = 1.0

# Chatham Borough answers HTTP 429 above about 12 files a minute (docs/methodology.md, 2.4).
SLOW_WEBSITES = {'chathamborough.org': 6.0, 'www.chathamborough.org': 6.0}

# These sites refuse scripts, so a person saved their files. Never request them.
SAVED_BY_HAND = {'www.hpboro.com', 'www.middlesexcountynj.gov'}

# These sites began to answer with a bot check after some of their files had been downloaded. Never request them again:
# `run` stores the earlier download, if it is at its path under data/raw/.
BOT_CHECKED = {
    'www.camdencounty.com',
    'alexandrianj.gov',
    'belmar.com',
    'bernards.org',
    'bernardsville.gov',
    'chesterborough.org',
    'cresskillboro.com',
    'hamptonboro.org',
    'hardingnj.org',
    'historicflemington.com',
    'kingwoodtownship.gov',
    'lambertvillenj.org',
    'littleferrynj.org',
    'northhanovertwp.com',
    'parkridgeboro.com',
    'rutherfordboronj.com',
    'secaucusnj.gov',
    'springlakeboro.org',
    'teterboronj.org',
    'watchungnj.gov',
    'www.alexandrianj.gov',
    'www.belmar.com',
    'www.bernards.org',
    'www.bernardsville.gov',
    'www.chesterborough.org',
    'www.cresskillboro.com',
    'www.hamptonboro.org',
    'www.hardingnj.org',
    'www.historicflemington.com',
    'www.kingwoodtownship.gov',
    'www.lambertvillenj.org',
    'www.littleferrynj.org',
    'www.newmilfordnj.gov',
    'www.northhanovertwp.com',
    'www.parkridgeboro.com',
    'www.rutherfordboronj.com',
    'www.secaucusnj.gov',
    'www.springlakeboro.org',
    'www.teterboronj.org',
    'www.watchungnj.gov',
}

# Files a person uploaded after the download session. They are staged under this folder, not under STAGED, and
# the path in the manifest is the whole key. The number after it is the issue that asked for them.
UPLOADED = 'saved/'

# Read by a script, but named in no table: 17_demographics.py and 63_acs_towns.py for the Census tables,
# then 34_spot_checks.py.
RECIPE_INPUTS = {
    'census_boundaries/2024/cb_2024_34_cousub_500k.zip',
    'census_acs/2024/ACS2024_Table_Shells.xlsx',
    'census_acs/2024/acsdt5y2024-b01002.dat',
    'census_acs/2024/acsdt5y2024-b03002.dat',
    'census_acs/2024/acsdt5y2024-b11005.dat',
    'census_acs/2024/acsdt5y2024-b11007.dat',
    'census_acs/2024/acsdt5y2024-b17001.dat',
    'census_acs/2024/acsdt5y2024-b17010.dat',
    'census_acs/2024/acsdt5y2024-b19113.dat',
    'census_acs/2024/acsdt5y2024-b19301.dat',
    'census_acs/2024/acsdt5y2024-b25010.dat',
    'census_acs/2024/acsdt5y2024-b25032.dat',
    'census_acs/2024/acsdt5y2024-b25033.dat',
    'census_acs/2024/acsdt5y2024-b26001.dat',
    'nj_taxation/county_equalization/2024Middlesex.xlsx',
    'nj_taxation/avg_residential/AvgTax2024.pdf',
    'nj_taxation/general_tax_rates/2024taxrates.pdf',
    'town_piscataway/2024_municipal_budget_adopted.pdf',
    # Read before the city's debt statement was found, and kept because it confirms it.
    'town_perth_amboy/2025/Appendix_A_2026.pdf',
}

# Documents whose names do not say what they are, by series and year. Piscataway's is the town's User-Friendly
# Budget, despite its name (34_spot_checks.py).
RECIPE_DOCUMENTS = {
    'town_piscataway/2024_municipal_budget_adopted.pdf': ('user-friendly-budget', '2024'),
    # Financial information for lenders. Its debt at the end of 2025 is the same as in the city's debt statement.
    'town_perth_amboy/2025/Appendix_A_2026.pdf': ('financial-appendix', '2025'),
}

MEDIA_TYPES = {
    'pdf': 'application/pdf',
    'xls': 'application/vnd.ms-excel',
    'xlsm': 'application/vnd.ms-excel.sheet.macroEnabled.12',
    'xlsx': 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
    'zip': 'application/zip',
    'txt': 'text/plain',
    'csv': 'text/csv',
    'dat': 'text/plain',
}

# 'web page' is a page in place of the file, which is usually a bot check. 'saved' and 'skipped' files were
# not requested: a person saved the first, and the website had refused an earlier file for the second.
Outcome = Literal['same', 'changed', 'gone', 'refused', 'web page', 'failed', 'saved', 'skipped']

# After one of these answers, nothing more is requested from the website: the project respects blocks.
REFUSALS = {'refused', 'web page'}


class Source(NamedTuple):
    """The parts of a source record that a staged file's path gives."""

    publisher: str
    series: str
    year: str
    scope: str
    title: str
    publisher_name: str
    towns: str

    @property
    def id(self) -> str:
        return f'{self.publisher}/{self.series}/{self.year}/{self.scope}'


class Fetched(BaseModel):
    """The file its original address gives now."""

    sha256: str
    bytes: int
    retrieved_at: datetime.datetime
    etag: str | None
    last_modified: datetime.datetime | None


class Result(BaseModel):
    """What `run` found for one staged file."""

    path: str
    sha256: str
    bytes: int
    outcome: Outcome
    detail: str
    checked_at: datetime.datetime
    fetched: Fetched | None = None


# --- Choosing the files ----------------------------------------------------------------------------


def read_manifest() -> dict[str, dict[str, str]]:
    """The manifest's rows by path under data/raw/. Where a path has two rows, the first one."""
    rows: dict[str, dict[str, str]] = {}
    with open(ROOT / 'data/raw/manifest.csv', newline='') as file:
        for row in csv.DictReader(file):
            rows.setdefault(row['path'].removeprefix('data/raw/'), row)

    return rows


def cited_paths(manifest: dict[str, dict[str, str]]) -> tuple[set[str], dict[str, tuple[str, str]]]:
    """The staged files that figures cite, and each cited town document's (table, year)."""
    csv.field_size_limit(2**31 - 1)
    citations: set[str] = set()
    documents: dict[str, tuple[str, str]] = {}

    tables = sorted(TIDY.glob('*.csv'))
    missing = {'muni_appropriations', 'muni_revenues', 'school_outcomes_2024'} - {table.stem for table in tables}
    if missing:
        sys.exit(f'Run scripts/tables.py fetch first: {", ".join(sorted(missing))} not found.')

    for table in tables:
        with open(table, newline='') as file:
            for row in csv.DictReader(file):
                citation = row.get('source_file') or ''
                citations.add(citation)
                if citation.startswith('town_'):
                    documents[citation] = (table.stem, row['year'])

    # A citation can name several files, a pattern, or a file inside a zip. Some of the manifest's paths
    # are percent-encoded, where the tables' are not.
    by_plain_path = {unquote(path): path for path in manifest}
    cited: set[str] = set()
    for citation in citations:
        for part in citation.split('; '):
            part = re.sub(r'\.zip:.*', '.zip', part)
            cited.update(by_plain_path[plain] for plain in fnmatch.filter(by_plain_path, part))

    for place_file in sorted([*(ROOT / 'data/munibudget').glob('*.json'), *(ROOT / 'data/counties').glob('*.json')]):
        text = place_file.read_text()
        cited.update(path for path in manifest if path in text)

    return cited, documents


# --- Naming the sources ----------------------------------------------------------------------------

TAXATION = 'New Jersey Division of Taxation'
DLGS = 'New Jersey Division of Local Government Services'
DOE = 'New Jersey Department of Education'
CENSUS = 'U.S. Census Bureau'
LABOR = 'NJ Department of Labor and Workforce Development'

SERIES_TITLES = {
    'municipal-budget': 'municipal budget',
    'county-budget': 'adopted county budget',
    'annual-debt-statement': 'annual debt statement',
    'annual-financial-statement': 'annual financial statement',
    'audit': 'audit report',
    'financial-appendix': 'appendix of financial information',
    'user-friendly-budget': 'User-Friendly Budget',
}

# A document that a person saved from a website that refuses scripts, in the folder of its issue on GitHub. It matches
# `saved/77/Secaucus - 2024 audit.pdf`: town `Secaucus`, year `2024`, document `audit`.
SAVED_BY_TOWN = re.compile(
    r'saved/(?:62|68|72|74|77|80|84|88|submitted)/(?P<town>[^/]+) - (?P<year>\d{4}) '
    r'(?P<document>adopted budget|annual debt statement|annual financial statement|audit)\.pdf'
)

# A document downloaded from a county's website. It matches `county_cape_may/2026/2026_Adopted_Budget.pdf`: county
# `cape_may`, year `2026`, document `Adopted_Budget`.
COUNTY_DOCUMENT = re.compile(
    r'county_(?P<county>[a-z_]+)/(?P<year>\d{4})/(?P=year)_(?P<document>Adopted_Budget|Annual_Debt_Statement|Audit_Report)'
    r'\.pdf'
)
COUNTY_SERIES = {
    'Adopted_Budget': 'county-budget',
    'Annual_Debt_Statement': 'annual-debt-statement',
    'Audit_Report': 'audit',
}

# The files of issue 62 that keep the names their websites gave them, which do not say whose they are: each one's town,
# series and year.
SAVED_FOR_ISSUE_62 = {
    'saved/62/2024 City of Newark Adopted Budget 09272024 (XLSM).xlsm': ('newark', 'municipal-budget', '2024'),
    'saved/62/P21957974.pdf': ('newark', 'municipal-budget', '2025'),
    'saved/62/P22005652.pdf': ('newark', 'annual-debt-statement', '2025'),
    'saved/62/P21995946.pdf': ('newark', 'annual-financial-statement', '2025'),
    'saved/62/Hamilton Twp -Mercer - 2024 Budget.pdf': ('hamilton-mercer', 'municipal-budget', '2024'),
    'saved/62/2025 Adopted Budget (PDF).pdf': ('hamilton-mercer', 'municipal-budget', '2025'),
    'saved/62/2025 Audit Report (PDF).pdf': ('hamilton-mercer', 'audit', '2025'),
}

# The words that name each series in the files of saved/36/.
SAVED_SERIES = {
    'municipal-budget': re.compile(r'budget', re.IGNORECASE),
    'annual-debt-statement': re.compile(r'debt.statement|(?<![a-z])ads(?![a-z])', re.IGNORECASE),
    'annual-financial-statement': re.compile(r'financial.statement|(?<![a-z])afs(?![a-z])', re.IGNORECASE),
}

# The folders of towns whose whole name another town has too, with the town's code and a name that tells them apart.
SHARED_TOWN_NAMES = {
    'mansfield-burlington': ('0318', 'Mansfield Township (Burlington)'),
    'washington-township-gloucester': ('0818', 'Washington Township (Gloucester)'),
    'franklin-gloucester': ('0805', 'Franklin Township (Gloucester)'),
    'boonton': ('1401', 'Boonton Town'),
    'hampton': ('1013', 'Hampton Borough'),
    'shrewsbury': ('1345', 'Shrewsbury Borough'),
    'ocean-ocean': ('1520', 'Ocean Township (Ocean)'),
    'washington-morris': ('1438', 'Washington Township (Morris)'),
    'washington-warren': ('2122', 'Washington Township (Warren)'),
    'lawrence-mercer': ('1107', 'Lawrence Township (Mercer)'),
    'hamilton-mercer': ('1103', 'Hamilton Township (Mercer)'),
    'franklin-borough': ('1906', 'Franklin Borough (Sussex)'),
    'union-hunterdon': ('1025', 'Union Township (Hunterdon)'),
    'springfield-union': ('2017', 'Springfield Township (Union)'),
    'franklin-somerset': ('1808', 'Franklin Township (Somerset)'),
    'washington-burlington': ('0336', 'Washington Township (Burlington)'),
    'chester-township': ('1407', 'Chester Township (Morris)'),
    'fairfield-essex': ('0707', 'Fairfield Township (Essex)'),
    'hopewell-mercer': ('1106', 'Hopewell Township (Mercer)'),
}

DLGS_TABLES = {
    'abstract': ('property-tax-abstract', 'Property tax abstract'),
    'taxes': ('property-tax-table', 'Property tax table'),
    'lirateables': ('property-value-by-class', 'Parcels and property value by class'),
}


def slug(text: str) -> str:
    return re.sub(r'[^a-z0-9]+', '-', text.lower()).strip('-')


def school_year(first: str) -> str:
    """The school year that starts in a two- or four-digit year: 24 or 2024 is 2024-2025."""
    start = int(first[-2:]) + 2000

    return f'{start}-{start + 1}'


def read_towns() -> tuple[dict[str, tuple[str, str]], dict[str, str]]:
    """Each town's (code, name) by its slug, with and without its form, and county codes by name."""
    towns: dict[str, tuple[str, str]] = {}
    counties: dict[str, str] = {}
    with open(TIDY / 'municipalities.csv', newline='') as file:
        rows = list(csv.DictReader(file))

    for row in rows:
        counties[slug(row['county'])] = row['muni_code'][:2]
        towns[slug(row['name'])] = (row['muni_code'], row['name'])

    # The download session's folders leave out "Borough" and so on, except where two towns share a name.
    short_names = Counter(re.sub(r'-(?:borough|township|city|town|village)$', '', name) for name in towns)
    for name in list(towns):
        short = re.sub(r'-(?:borough|township|city|town|village)$', '', name)
        if short_names[short] == 1:
            towns.setdefault(short, towns[name])

    towns |= SHARED_TOWN_NAMES

    return towns, counties


def town_scope(path: str) -> tuple[str, str]:
    """A town document's scope and a readable label, from its file name."""
    label = re.sub(r'__[0-9a-f]{8}$', '', Path(path).stem)
    label = re.sub(r'^(?:Archive\.aspx|file)__', '', label)
    label = re.sub(r'(?:__pdf)?_[\d.]+_[KM]B$', '', label)

    # The crawler joined the address's own name and the link's text, often the same words.
    head, _, link_text = label.partition('__')
    if link_text and slug(link_text) != 'file':
        label = link_text
    elif link_text:
        label = head

    label = re.sub(r'^pdf_|[_ ]pdf$', '', re.sub(r'[_\s]+', '_', label), flags=re.IGNORECASE)

    return slug(label)[:80].strip('-'), label.replace('_', ' ').strip()


def describe(path: str, documents: dict[str, tuple[str, str]], towns, counties) -> Source:
    """The source a staged file is a copy of. Raises ValueError for a path with no rule here."""
    folder, _, _ = path.partition('/')
    name = Path(unquote(path)).stem

    def statewide(publisher: str, publisher_name: str, series: str, year: str, title: str, scope='statewide') -> Source:
        return Source(publisher, series, year, scope, title, publisher_name, 'statewide')

    if folder.startswith('town_'):
        code, town_name = towns[slug(folder.removeprefix('town_'))]
        if path in documents:
            table, year = documents[path]
            series = {'budget_pdf_key_figures': 'municipal-budget', 'debt': 'annual-debt-statement'}[table]
        elif path in RECIPE_DOCUMENTS:
            series, year = RECIPE_DOCUMENTS[path]
        else:
            # Cited only by a town's JSON file. All of these name their year.
            if re.search(r'debt.statement|(?<![a-z])ads(?![a-z])', name, re.IGNORECASE):
                series = 'annual-debt-statement'
            elif 'budget' in name.lower():
                series = 'municipal-budget'
            else:
                # An "unaudited" financial statement is not an audit.
                series = 'audit' if re.search(r'(?<!un)audit', name, re.IGNORECASE) else 'annual-financial-statement'
            years = re.findall(r'(?<!\d)20\d\d(?!\d)', name)
            # A few names start with a two-digit year, e.g. 23_Monroe_Audit_Final.pdf.
            year = years[-1] if years else '20' + re.match(r'(?P<short_year>\d\d)_', name)['short_year']

        scope, label = town_scope(path)
        title = f'{town_name} {SERIES_TITLES[series]}, {year} ({label})'

        return Source(slug(town_name), series, year, scope, title, town_name, code)

    if path == 'saved/12/2025 Budget Data Sheet.pdf':
        # Spotswood's budget as introduced, which its website names without the town or the stage.
        code, town_name = towns['spotswood']
        title = f'{town_name} municipal budget, 2025 (2025 Introduced Budget Data Sheet)'

        return Source(
            slug(town_name), 'municipal-budget', '2025', '2025-introduced-budget-data-sheet', title, town_name, code
        )

    if match := re.fullmatch(r'saved/12/(?P<town>[A-Z][a-z]+(?: [A-Z][a-z]+)?)(?: -)? (?P<document>.+)\.pdf', path):
        # Documents of Middlesex County towns, with the town's name in front of the document's own.
        code, town_name = towns[slug(match['town'])]
        is_budget = 'budget' in match['document'].lower()
        series = 'municipal-budget' if is_budget else 'annual-debt-statement'
        year = re.search(r'20\d\d', match['document'])[0]
        label = match['document'].replace('_', ' ')
        title = f'{town_name} {SERIES_TITLES[series]}, {year} ({label})'

        return Source(slug(town_name), series, year, slug(match['document']), title, town_name, code)

    if match := re.fullmatch(r'saved/36/(?P<town>[^/]+)/(?P<document>[^/]+)\.(?:pdf|xlsm)', path):
        # Documents of towns in Essex and Union Counties, in a folder for each town.
        code, town_name = towns[slug(match['town'])]
        series = next(series for series, pattern in SAVED_SERIES.items() if pattern.search(match['document']))
        # A name can start with the town's code, and Scotch Plains' is 2016.
        year = re.search(r'20(?!16_)\d\d', match['document'])[0]
        label = match['document'].replace('_', ' ')
        title = f'{town_name} {SERIES_TITLES[series]}, {year} ({label})'

        return Source(slug(town_name), series, year, slug(match['document']), title, town_name, code)

    if path in SAVED_FOR_ISSUE_62:
        town, series, year = SAVED_FOR_ISSUE_62[path]
        code, town_name = towns[town]
        label = f'{year} {series.replace("-", " ").replace("municipal", "adopted")}'
        title = f'{town_name} {SERIES_TITLES[series]}, {year} ({label})'

        return Source(slug(town_name), series, year, slug(label), title, town_name, code)

    if match := SAVED_BY_TOWN.fullmatch(path):
        # Documents of towns whose websites refuse scripts, each named for its town, year and kind.
        code, town_name = towns[slug(match['town'])]
        series = 'audit' if match['document'] == 'audit' else match['document'].replace(' ', '-')
        series = 'municipal-budget' if series == 'adopted-budget' else series
        label = f'{match["year"]} {match["document"]}'
        title = f'{town_name} {SERIES_TITLES[series]}, {match["year"]} ({label})'

        return Source(slug(town_name), series, match['year'], slug(label), title, town_name, code)

    if match := re.fullmatch(
        r'saved/54/(?P<year>\d{4})-(?P<document>Adopted-Budget|Annual-Financial-Statement|Voorhees-Audit)\.pdf', path
    ):
        # Voorhees' documents, which its website names without the town.
        code, town_name = towns['voorhees']
        series = {
            'Adopted-Budget': 'municipal-budget',
            'Annual-Financial-Statement': 'annual-financial-statement',
            'Voorhees-Audit': 'audit',
        }[match['document']]
        label = f'{match["year"]} {match["document"].replace("-", " ")}'
        title = f'{town_name} {SERIES_TITLES[series]}, {match["year"]} ({label})'

        return Source(slug(town_name), series, match['year'], slug(label), title, town_name, code)

    if match := re.fullmatch(r'saved/13/(?P<year>\d{4}) (?P<series>Adopted Budget|Annual Debt Statement)\.pdf', path):
        # Middlesex County's own documents.
        series = {'Adopted Budget': 'county-budget', 'Annual Debt Statement': 'annual-debt-statement'}[match['series']]
        title = f'Middlesex County {SERIES_TITLES[series]}, {match["year"]}'
        scope = slug(f'{match["year"]} {match["series"]}')

        return Source('middlesex-county', series, match['year'], scope, title, 'Middlesex County', 'county:12')

    if match := COUNTY_DOCUMENT.fullmatch(path):
        county = f'{match["county"].replace("_", " ").title()} County'
        series = COUNTY_SERIES[match['document']]
        title = f'{county} {SERIES_TITLES[series]}, {match["year"]}'
        scope = f'{match["year"]}-{slug(match["document"])}'
        county_code = counties[slug(county.removesuffix(' County'))]

        return Source(slug(county), series, match['year'], scope, title, county, f'county:{county_code}')

    if match := re.fullmatch(r'nj_taxation/abstract_of_ratables/(?P<county>\D+)(?P<year>\d{4})\.xlsx', path):
        county = slug(re.sub(r'(?<=[a-z])(?=[A-Z])', ' ', match['county'].replace('_', ' ').replace('%20', ' ')))
        title = f'{match["year"]} Abstract of Ratables, {county.replace("-", " ").title()} County'

        return Source(
            'nj-taxation', 'abstract-of-ratables', match['year'], county, title, TAXATION, f'county:{counties[county]}'
        )

    if match := re.fullmatch(r'nj_taxation/county_equalization/(?P<year>\d{4})(?P<county>\w+)\.xlsx', path):
        county = slug(match['county'])
        title = f'{match["year"]} Table of Equalized Valuations, {match["county"].title()} County'

        return Source(
            'nj-taxation', 'county-equalization', match['year'], county, title, TAXATION, f'county:{counties[county]}'
        )

    if match := re.fullmatch(r'nj_taxation/modiv/modiv-(?P<year>\d{4})\.zip', path):
        return statewide(
            'nj-taxation', TAXATION, 'mod-iv', match['year'], f'{match["year"]} MOD-IV tax list, all counties'
        )

    if match := re.fullmatch(r'nj_taxation/avg_residential/(?P<year>\d{4})AvgResStat\.pdf', path):
        title = f'{match["year"]} average residential statistics'

        return statewide('nj-taxation', TAXATION, 'average-residential-statistics', match['year'], title)

    if match := re.fullmatch(r'nj_taxation/avg_residential/AvgTax(?P<year>\d{4})\.pdf', path):
        return statewide(
            'nj-taxation',
            TAXATION,
            'average-residential-tax',
            match['year'],
            f'{match["year"]} average residential tax',
        )

    if match := re.fullmatch(r'nj_taxation/general_tax_rates/(?P<year>\d{4})taxrates\.pdf', path):
        return statewide(
            'nj-taxation', TAXATION, 'general-tax-rates', match['year'], f'{match["year"]} general tax rates'
        )

    if match := re.fullmatch(r'dlgs/property_tax/(?P<year>\d\d)(?P<table>abstract|taxes|lirateables)\.xls', path):
        series, title = DLGS_TABLES[match['table']]

        return statewide('nj-dlgs', DLGS, series, f'20{match["year"]}', f'{title}, 20{match["year"]}')

    if match := re.fullmatch(r'dlgs/property_tax/(?P<year>\d{4})aid\w+\.xls', path):
        return statewide(
            'nj-dlgs', DLGS, 'state-aid-calculator', match['year'], f'State aid calculator, {match["year"]}'
        )

    if name == 'UFB Database - FINAL':
        # One workbook with a sheet for each year. Its latest one places it.
        return statewide(
            'nj-dlgs', DLGS, 'user-friendly-budget-database', '2026', 'User-Friendly Budget database, 2016-2026'
        )

    if name == 'Muniinfo_sheets_2026':
        return statewide('nj-dlgs', DLGS, 'municipal-information', '2026', 'Municipal information sheets, 2026')

    if name == '2027 Regional School Reports':
        return statewide('nj-dlgs', DLGS, 'regional-school-reports', '2027', 'Regional school reports, 2027')

    if match := re.fullmatch(r'njdoe_spr/(?P<year>\d{4}-\d{4})/Database_(?P<part>\w+)\.xlsx', path):
        scope = slug(re.sub(r'(?<=[a-z])(?=[A-Z])', '-', match['part']))
        title = f'School Performance Reports database, {match["year"]}, {scope.replace("-", " ")}'

        return statewide('nj-doe', DOE, 'school-performance-reports', match['year'], title, scope)

    if match := re.fullmatch(r'njdoe_tges/(?P<year>\d{4})[_/](?P<part>\w+)\.(?:zip|xlsx)', path):
        scope = 'all-files' if path.endswith('.zip') else slug(match['part'])
        title = f"Taxpayers' Guide to Education Spending, {match['year']}, {scope.replace('-', ' ')}"

        return statewide('nj-doe', DOE, 'taxpayers-guide-to-education-spending', match['year'], title, scope)

    if match := re.fullmatch(r'njdoe_stateaid/(?P<first>\d\d)\d\d\.zip', path):
        year = school_year(match['first'])

        return statewide('nj-doe', DOE, 'school-state-aid', year, f'School state aid summaries, {year}')

    if path == 'njdoe_stateaid/FY27_GBM_District_Details.xlsx':
        title = 'School state aid district details, 2026-2027 (governor’s budget message)'

        return statewide('nj-doe', DOE, 'school-state-aid', '2026-2027', title, 'district-details')

    if match := re.fullmatch(r'njdoe_ufb/(?P<code>\d{4})_(?P<district>[\w-]+)/UFB_(?P<first>\d{4})-\d\d\.pdf', path):
        # The folders of the first six towns' districts have only the town's name.
        district = re.sub(r'(?:_Public|_Regional|_Board_of_Education)?_School_District$', '', match['district'])
        code = ','.join(sorted(read_district_towns(ROOT)[match['code']]))
        year = school_year(match['first'])
        title = f'{district.replace("_", " ")} school district user-friendly budget, {year}'

        return Source('nj-doe', 'school-user-friendly-budget', year, slug(district), title, DOE, code)

    if match := re.fullmatch(r'census_acs/(?P<year>\d{4})/acsdt5y\d{4}-(?P<table>\w+)\.dat', path):
        title = f'American Community Survey 5-year estimates to {match["year"]}, table {match["table"].upper()}'

        return statewide('census', CENSUS, 'acs-5-year', match['year'], title, match['table'])

    if match := re.fullmatch(r'census_acs/(?P<year>\d{4})/ACS\d{4}_Table_Shells\.xlsx', path):
        title = f'American Community Survey 5-year estimates to {match["year"]}, table shells'

        return statewide('census', CENSUS, 'acs-5-year', match['year'], title, 'table-shells')

    if match := re.fullmatch(r'census_boundaries/(?P<year>\d{4})/cb_\d{4}_34_cousub_500k\.zip', path):
        title = f'Boundaries of New Jersey county subdivisions, 1:500,000, {match["year"]}'

        return statewide('census', CENSUS, 'cartographic-boundaries', match['year'], title, 'nj-county-subdivisions')

    if match := re.fullmatch(r'census_gazetteer/(?P<year>\d{4})_gaz_cousubs_34\.txt', path):
        title = f'Gazetteer, New Jersey county subdivisions, {match["year"]}'

        return statewide('census', CENSUS, 'gazetteer', match['year'], title, 'nj-county-subdivisions')

    if path == 'census_decennial/2000/phc-3-32.pdf':
        title = 'Census of 2000: population and housing unit counts, New Jersey'

        return statewide('census', CENSUS, 'decennial-census', '2000', title, 'phc-3-32-new-jersey')

    if match := re.fullmatch(r'census_decennial/(?P<year>\d{4})/\w+\.pdf', path):
        title = f'Census of {match["year"]}, volume 1: population of counties by minor civil divisions, New Jersey'

        return statewide('census', CENSUS, 'decennial-census', match['year'], title, 'volume-1-new-jersey')

    if match := re.fullmatch(r'census_estimates/(?P<year>\d{4})/sub-est\d{4}_34\.csv', path):
        title = f'Population estimates of New Jersey municipalities to {match["year"]}'

        return statewide('census', CENSUS, 'population-estimates', match['year'], title, 'nj-municipalities')

    if path == 'nj_labor/population-trends-2000/njsdcp3.pdf':
        title = 'New Jersey Population Trends, 1790 to 2000'

        return statewide('nj-dol', LABOR, 'population-trends', '2000', title)

    if match := re.fullmatch(r'nj_labor/municipal-estimates-(?P<year>\d{4})/mcdest\.xlsx', path):
        title = f'Census counts and population estimates of New Jersey municipalities, 2010 to {match["year"]}'

        return statewide('nj-dol', LABOR, 'municipal-population-estimates', match['year'], title)

    raise ValueError(f'No rule for naming {path}')


def make_plan() -> None:
    """Write which source each file that moves belongs to, and which files stay."""
    manifest = read_manifest()
    cited, documents = cited_paths(manifest)
    towns, counties = read_towns()
    moving = sorted(cited | RECIPE_INPUTS)

    # The same bytes at two addresses are one source. Different ones that would share an id are told
    # apart by the start of their hash.
    sources = {path: describe(path, documents, towns, counties) for path in moving}
    hashes_by_group: dict[tuple[str, str, str, str], str] = {}
    first_ids: dict[tuple[str, str, str, str], str] = {}
    hashes_by_id: dict[str, set[str]] = defaultdict(set)
    for path, source in sources.items():
        hashes_by_id[source.id].add(manifest[path]['sha256'])

    os.makedirs(SOURCES, exist_ok=True)
    with open(PATHS_CSV, 'w', newline='') as file:
        writer = csv.writer(file, lineterminator='\n')
        writer.writerow(['staged_path', 'sha256', 'source_id'])
        for path, source in sources.items():
            sha256 = manifest[path]['sha256']
            source_id = source.id if len(hashes_by_id[source.id]) == 1 else f'{source.id}-{sha256[:8]}'
            group = (source.publisher, source.series, source.year, sha256)
            hashes_by_group.setdefault(group, path)
            writer.writerow([path, sha256, first_ids.setdefault(group, source_id)])

    sizes = {item['key'].removeprefix(STAGED): item['size'] for item in r2.list_objects('staging', STAGED)}
    with open(UNUSED_CSV, 'w', newline='') as file:
        writer = csv.writer(file, lineterminator='\n')
        writer.writerow(['staged_path', 'bytes', 'url', 'note'])
        for path in sorted((manifest.keys() | sizes.keys()) - set(moving)):
            row = manifest.get(path)
            note = 'not in the manifest' if row is None else '' if path in sizes else 'in the manifest, but not staged'
            writer.writerow([path, sizes.get(path, ''), row['url'] if row else '', note])

    print(
        f'{len(moving)} files move, {sum(sizes.get(path, 0) for path in moving) / 1e9:.2f} GB, as {len(set(first_ids.values()))} sources'
    )


# --- Moving the files ------------------------------------------------------------------------------


def fetch_original(url: str, destination: str) -> tuple[Outcome, str, Fetched | None]:
    """Download a file from its publisher. 'same' here only means that a file came back."""
    detail = ''
    for attempt in range(4):
        if attempt:
            time.sleep(15 * 2**attempt)
        try:
            with requests.get(url, headers={'User-Agent': USER_AGENT}, stream=True, timeout=120) as response:
                detail = f'HTTP {response.status_code}'
                if response.status_code in (404, 410):
                    return 'gone', detail, None

                # A refusal is an answer, not an error to work around: never retry it.
                if response.status_code in (401, 403, 406):
                    return 'refused', detail, None

                if response.status_code != 200:
                    continue

                digest = hashlib.sha256()
                size = 0
                first_bytes = b''
                with open(destination, 'wb') as file:
                    for chunk in response.iter_content(1024 * 1024):
                        first_bytes = first_bytes or chunk[:512]
                        digest.update(chunk)
                        size += len(chunk)
                        file.write(chunk)

                if first_bytes.lstrip().lower().startswith((b'<!doctype html', b'<html')):
                    return 'web page', f'a web page instead of the file, at {response.url}', None

                modified = response.headers.get('Last-Modified')
                fetched = Fetched(
                    sha256=digest.hexdigest(),
                    bytes=size,
                    retrieved_at=now(),
                    etag=response.headers.get('ETag'),
                    last_modified=email.utils.parsedate_to_datetime(modified) if modified else None,
                )

                return 'same', detail, fetched
        except (requests.RequestException, ValueError) as error:
            detail = type(error).__name__

    return 'failed', detail, None


def now() -> datetime.datetime:
    return datetime.datetime.now(datetime.UTC).replace(microsecond=0)


def staged_key(path: str) -> str:
    """Where a file in the manifest is stored in munibudget-staging."""
    return path if path.startswith(UPLOADED) else STAGED + path


def file_key(sha256: str, path: str) -> str:
    """Where a file is stored in munibudget-data. The extension is only for people."""
    return f'files/{sha256}{Path(path).suffix.lower()}'


def is_inside_zip(path: str, url: str) -> bool:
    """Whether the publisher's address gives a zip that holds the file, rather than the file itself."""
    return urlsplit(url).path.lower().endswith('.zip') and not path.lower().endswith('.zip')


def read_only_file(archive: str) -> bytes:
    """The contents of the one file in a zip. Raises ValueError if the zip has none, or several."""
    with zipfile.ZipFile(archive) as opened:
        members = [member for member in opened.infolist() if not member.is_dir()]
        if len(members) != 1:
            raise ValueError(f'the zip has {len(members)} files, not one')

        return opened.read(members[0])


def store_new_file(path: str, row: dict[str, str], media_type: str) -> Result:
    """Store a file found after the download session, so it was never staged, straight from its publisher.

    Its row in the manifest is added by hand. Raises ValueError if the publisher's file is not the one in the row.
    A file from a website in BOT_CHECKED, or one that a person saved, comes from its copy under data/raw/ instead.
    """
    if path.startswith(UPLOADED) or urlsplit(row['url']).hostname in BOT_CHECKED:
        return store_earlier_download(path, row, media_type)

    with tempfile.TemporaryDirectory() as folder:
        original = f'{folder}/original'
        outcome, detail, fetched = fetch_original(row['url'], original)
        if fetched and is_inside_zip(path, row['url']):
            contents = read_only_file(original)
            Path(original).write_bytes(contents)
            fetched = fetched.model_copy(
                update={'sha256': hashlib.sha256(contents).hexdigest(), 'bytes': len(contents), 'etag': None}
            )
            detail = 'the only file in the zip at its address'

        if fetched is None or fetched.sha256 != row['sha256']:
            raise ValueError(f'{path}: not staged, and its address gave: {outcome}, {detail}')

        r2.put(original, file_key(fetched.sha256, path), media_type)

        return Result(
            path=path,
            sha256=fetched.sha256,
            bytes=fetched.bytes,
            outcome=outcome,
            detail=detail,
            checked_at=now(),
            fetched=fetched,
        )


def store_earlier_download(path: str, row: dict[str, str], media_type: str) -> Result:
    """Store a file from its copy under data/raw/, without a request to its website, which refuses scripts.

    The copy was downloaded before the website began to show a bot check, or a person saved it and gave it to this
    session, not to the staging bucket. Raises ValueError if there is no copy, or if it is not the file in the manifest's
    row.
    """
    download = ROOT / 'data/raw' / path
    if not download.exists():
        raise ValueError(f'{path}: its website shows a bot check, and there is no earlier download of it')

    contents = download.read_bytes()
    sha256 = hashlib.sha256(contents).hexdigest()
    if sha256 != row['sha256']:
        raise ValueError(f'{path}: the earlier download is {sha256}, not the hash in the manifest')

    r2.put(str(download), file_key(sha256, path), media_type)
    is_saved = path.startswith(UPLOADED)

    return Result(
        path=path,
        sha256=sha256,
        bytes=len(contents),
        outcome='saved' if is_saved else 'skipped',
        detail='saved by a person'
        if is_saved
        else 'not requested again: the website began to show a bot check after this download',
        checked_at=now(),
    )


def move_file(path: str, row: dict[str, str], has_refused: bool) -> Result:
    """Check one staged file against the manifest, compare it with its original, and store both.

    `has_refused` says that the file's website refused an earlier request, so this one is not made.
    """
    media_type = MEDIA_TYPES[Path(path).suffix.lower().removeprefix('.')]
    with tempfile.TemporaryDirectory() as folder:
        staged = f'{folder}/staged'
        try:
            sha256 = r2.get('staging', staged_key(path), staged)
        except r2.GatewayError as error:
            if error.status != 404:
                raise

            return store_new_file(path, row, media_type)

        if sha256 != row['sha256']:
            raise ValueError(f'{path}: staged file is {sha256}, not the hash in the manifest')

        original = f'{folder}/original'
        if path.startswith(UPLOADED) or urlsplit(row['url']).hostname in SAVED_BY_HAND:
            # The address of an uploaded file can be that of the page it was found on, so it is not compared.
            outcome, detail, fetched = 'saved', 'saved by a person', None
        elif has_refused:
            outcome, detail, fetched = 'skipped', 'not requested: the site had refused an earlier file', None
        else:
            outcome, detail, fetched = fetch_original(row['url'], original)

        r2.put(staged, file_key(sha256, path), media_type)
        if fetched and fetched.sha256 != sha256:
            outcome = 'changed'
            r2.put(original, file_key(fetched.sha256, path), media_type)

        return Result(
            path=path,
            sha256=sha256,
            bytes=os.path.getsize(staged),
            outcome=outcome,
            detail=detail,
            checked_at=now(),
            fetched=fetched,
        )


def read_results() -> dict[str, Result]:
    if not RESULTS.exists():
        return {}

    results = [Result.model_validate_json(line) for line in RESULTS.read_text().splitlines()]

    return {result.path: result for result in results}


def run() -> None:
    """Move every planned file that has no result yet, one at a time for each website."""
    manifest = read_manifest()
    done = read_results()
    refusing = {urlsplit(manifest[path]['url']).hostname for path in done if done[path].outcome in REFUSALS}
    by_website: dict[str, list[str]] = defaultdict(list)
    with open(PATHS_CSV, newline='') as file:
        for row in csv.DictReader(file):
            path = row['staged_path']
            if path not in done:
                by_website[urlsplit(manifest[path]['url']).hostname or ''].append(path)

    os.makedirs(RESULTS.parent, exist_ok=True)
    lock = threading.Lock()

    def move_website(website: str) -> None:
        for path in by_website[website]:
            try:
                result = move_file(path, manifest[path], website in refusing)
            except Exception as error:  # noqa: BLE001
                # One file's failure must not stop the rest. It has no result, so the next run retries it.
                print(f'NOT MOVED {path}: {error!r}', flush=True)
                continue

            with lock, open(RESULTS, 'a') as results:
                results.write(result.model_dump_json() + '\n')
            if result.outcome in REFUSALS:
                refusing.add(website)
            time.sleep(SLOW_WEBSITES.get(website, SECONDS_BETWEEN_REQUESTS))

    # The websites with the most files start first, as each one is a single queue.
    websites = sorted(by_website, key=lambda website: -len(by_website[website]))
    with ThreadPoolExecutor(WEBSITES_AT_ONCE) as pool:
        list(pool.map(move_website, websites))

    print(f'DONE: {len(read_results())} results')


# --- Writing the records ---------------------------------------------------------------------------


def copy_origin(row: dict[str, str], result: Result) -> Origin:
    """Where the project's own copy of a file came from."""
    if result.outcome == 'saved':
        return 'saved'

    return 'fetched' if urlsplit(row['url']).hostname in BOT_CHECKED else 'staged'


def write_records() -> None:
    """Write a source record for every planned file. Fails if any of them has no result."""
    manifest = read_manifest()
    results = read_results()
    documents = cited_paths(manifest)[1]
    towns, counties = read_towns()
    paths_by_id: dict[str, list[str]] = defaultdict(list)
    with open(PATHS_CSV, newline='') as file:
        for row in csv.DictReader(file):
            paths_by_id[row['source_id']].append(row['staged_path'])

    unmoved = [path for paths in paths_by_id.values() for path in paths if path not in results]
    if unmoved:
        sys.exit(f'{len(unmoved)} files have no result yet, such as {unmoved[0]}. Run "run" first.')

    for source_id, paths in paths_by_id.items():
        # Where one address of several still gives the file, it is the one to link to.
        preference = ['same', 'changed', 'saved', 'failed', 'skipped', 'refused', 'web page', 'gone']
        paths.sort(key=lambda path: preference.index(results[path].outcome))
        path = paths[0]
        row = manifest[path]
        result = results[path]
        source = describe(path, documents, towns, counties)
        urls = list(dict.fromkeys(manifest[each]['url'] for each in paths))

        media_type = MEDIA_TYPES[Path(path).suffix.lower().removeprefix('.')]
        staged = Version(
            sha256=result.sha256,
            bytes=result.bytes,
            media_type=media_type,
            retrieved_at=datetime.date.fromisoformat(row['retrieved_at']),
            origin=copy_origin(row, result),
        )
        versions = [staged]
        if result.fetched:
            fetched = Version(**result.fetched.model_dump(), media_type=media_type, origin='fetched')
            versions = [fetched] if result.outcome == 'same' else [staged, fetched]

        write_record(
            SourceRecord(
                id=source_id,
                title=source.title,
                publisher=source.publisher_name,
                covers=Covers(year=source.year, towns=source.towns),
                original_url=urls[0],
                also_at=urls[1:],
                found_at=row['found_on'] or None,
                original_unavailable=result.checked_at.date() if result.outcome == 'gone' else None,
                recipe=f'towns/{source.publisher}'
                if path.startswith(('town_', 'saved/12/', 'saved/36/', 'saved/54/'))
                or SAVED_BY_TOWN.fullmatch(path)
                or path in SAVED_FOR_ISSUE_62
                else f'{source.publisher}/{source.series}',
                versions=versions,
            )
        )

    print(f'{len(paths_by_id)} records;', dict(Counter(result.outcome for result in results.values())))


COMMANDS = {'plan': make_plan, 'run': run, 'records': write_records}

if __name__ == '__main__':
    if len(sys.argv) != 2 or sys.argv[1] not in COMMANDS:
        sys.exit(__doc__)

    COMMANDS[sys.argv[1]]()
