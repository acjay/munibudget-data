"""Download statewide bulk sources (section A of the brief), small files first, MOD-IV zips last.
Re-runnable: files already in the manifest are skipped.
Usage: python3 -I scripts/01_download_statewide.py [group ...]   (groups: tax dlgs doe census misc modiv)
"""
import os, sys, re
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fetch_lib import fetch, scrape_links, S

TAX = 'https://www.nj.gov/treasury/taxation/lpt/statdata.shtml'
jobs = []   # (url, source, rel, notes)


def add(u, s, rel=None, notes=''):
    jobs.append((u, s, rel or u.rsplit('/', 1)[-1].replace('%20', '_'), notes))


def group_tax():
    # Abstract of Ratables (county xlsx, 2018-2026) + county equalization tables + tax rates + average residential
    for u in scrape_links(TAX, r'absractratables/.*\.xlsx$'):
        add(u, 'nj_taxation', 'abstract_of_ratables/' + u.rsplit('/', 1)[-1], 'Abstract of Ratables, one county-year')
    for u in scrape_links(TAX, r'CountyEqualizationTables/.*\.xlsx$'):
        add(u, 'nj_taxation', 'county_equalization/' + u.rsplit('/', 1)[-1], 'Table of Equalized Valuations, one county-year')
    for u in scrape_links(TAX, r'county_equalized/201[5-7]/.*\.pdf$'):
        add(u, 'nj_taxation', 'county_equalization_pdf/' + u.rsplit('/', 1)[-1], 'Equalization table PDF (no xlsx before 2018)')
    for u in scrape_links(TAX, r'/gtr/.*\.pdf$'):
        add(u, 'nj_taxation', 'general_tax_rates/' + u.rsplit('/', 1)[-1], 'General Tax Rates by county and municipality')
    for u in scrape_links(TAX, r'class4/.*(AvgResStat|Class4bycode)\.pdf$'):
        add(u, 'nj_taxation', 'avg_residential/' + u.rsplit('/', 1)[-1])
    for y in (2021, 2022, 2023, 2024):
        add(f'https://www.nj.gov/treasury/taxation/pdf/lpt/AvgResAsmt/{y}AvgResAsmnt.pdf'.replace('2024AvgResAsmnt', '2024AvgResAsmnt'), 'nj_taxation', f'avg_residential/{y}AvgResAsmnt.pdf', 'guessed URL pattern from search result')
    for u in ['https://www.nj.gov/treasury/taxation/pdf/lpt/AvgResTax/AvgTax2024.pdf', 'https://www.nj.gov/treasury/taxation/pdf/lpt/AvgResTax/AvgTax2023.pdf',
              'https://www.nj.gov/treasury/taxation/pdf/lpt/AvgResTax/2022AvgResTax.pdf', 'https://www.nj.gov/treasury/taxation/pdf/lpt/AvgResTax/2021AvgResTax.pdf']:
        add(u, 'nj_taxation', 'avg_residential/' + u.rsplit('/', 1)[-1], 'Average residential tax bill')
    add('https://www.nj.gov/treasury/taxation/pdf/lpt/SR1Afilelayout.pdf', 'nj_taxation', 'SR1Afilelayout.pdf', 'MOD-IV file layout')


def group_modiv():
    for u in scrape_links(TAX, r'modiv-20\d\d\.zip$'):
        add(u, 'nj_taxation', 'modiv/' + u.rsplit('/', 1)[-1], 'Statewide MOD-IV tax list, one tax year')


def group_dlgs():
    P = 'https://www.nj.gov/dca/dlgs/Property_Tax_info.shtml'
    for u in scrape_links(P, r'property_docs/(1[6-9]|2\d)_data/.*\.xls$'):
        add(u, 'dlgs', 'property_tax/' + u.rsplit('/', 1)[-1], 'DLGS statewide property tax table (abstract / taxes / LI rateables / aid calculator)')
    for u in scrape_links(P, r'Property_Tax/.*\.xls$|property_docs/2022aidcalculator\.xls$'):
        add(u, 'dlgs', 'property_tax/' + u.rsplit('/', 1)[-1])
    M = 'https://www.nj.gov/dca/dlgs/programs/mc_budgets.shtml'
    for u in scrape_links(M, r'UFB%20Database|Muniinfo_sheets|Budget_FCOA_Codes|levycapcalc|Regional%20School'):
        add(u, 'dlgs', 'budgets/' + u.rsplit('/', 1)[-1], 'DLGS municipal budget page file')


def group_doe():
    base = 'https://www.nj.gov/education/stateaid/'
    for tag in ['1617', '1718', '1819', '1920', '2021', '2122', '2223', '2324', '2425', '2526']:
        add(f'{base}zippedfiles/{tag}.zip', 'njdoe_stateaid', f'{tag}.zip', 'State Aid Summaries, all districts')
    for u in scrape_links(base, r'2627/.*\.xlsx$|docs/ear/.*\.xlsx$'):
        add(u, 'njdoe_stateaid', u.rsplit('/', 1)[-1], 'FY27 governor budget message / Educational Adequacy Report appendix')
    for y in range(2016, 2024):
        add(f'https://www.nj.gov/education/guide/docs/{y}_TGES.zip', 'njdoe_tges', f'{y}_TGES.zip', 'Taxpayers Guide to Education Spending, full data')
    for y in (2024, 2025, 2026):
        for u in scrape_links(f'https://www.nj.gov/education/guide/{y}tges.shtml', rf'guide/docs/{y}/.*\.(xlsx|xls|zip)$'):
            add(u, 'njdoe_tges', f'{y}/' + u.rsplit('/', 1)[-1], 'Taxpayers Guide to Education Spending, full data')


def group_census():
    G = 'https://www2.census.gov/geo/docs/maps-data/data/gazetteer/'
    for y in (2020, 2023, 2024, 2025):
        add(f'{G}{y}_Gazetteer/{y}_gaz_cousubs_34.txt', 'census_gazetteer', f'{y}_gaz_cousubs_34.txt', 'County subdivision gazetteer, NJ (land area)')
    add('https://www2.census.gov/geo/docs/reference/codes2020/cou/st34_nj_cousub2020.txt', 'census_gazetteer', 'st34_nj_cousub2020.txt', 'County subdivision FIPS codes, NJ')


def group_misc():
    for u in scrape_links('https://njdatabook.rutgers.edu/', r'\.(xlsx|xls|csv|zip)$'):
        add(u, 'rutgers_databook', u.rsplit('/', 1)[-1])
    add('https://njdatabook.rutgers.edu/', 'rutgers_databook', 'index.html', 'landing page snapshot')


GROUPS = dict(tax=group_tax, dlgs=group_dlgs, doe=group_doe, census=group_census, misc=group_misc, modiv=group_modiv)
if __name__ == '__main__':
    sel = sys.argv[1:] or ['tax', 'dlgs', 'doe', 'census', 'misc']
    for g in sel:
        try:
            GROUPS[g]()
        except Exception as e:
            print('group', g, 'failed to enumerate:', repr(e), file=sys.stderr)
    print(len(jobs), 'files queued', flush=True)
    workers = 2 if 'modiv' in sel else 4
    with ThreadPoolExecutor(workers) as ex:
        res = list(ex.map(lambda j: fetch(*j), jobs))
    print('ok', sum(1 for r in res if r), 'failed', sum(1 for r in res if not r))
