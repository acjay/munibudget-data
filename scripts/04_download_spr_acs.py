"""School Performance Reports databases (NJDOE) and ACS 5-year table-based summary files (no API key needed).
Usage: python3 -I scripts/04_download_spr_acs.py spr | acs [year ...]
"""
import os, sys
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fetch_lib import fetch

jobs = []
def spr():
    B = 'https://www.nj.gov/education/sprreports/download/'
    for y in ['2016-2017','2017-2018','2018-2019','2019-2020','2020-2021','2021-2022','2022-2023','2023-2024','2024-2025']:
        for f in ['Database_DistrictStateDetail.xlsx','Database_DistrictLayout.xlsx','Database_SchoolDetail.xlsx','Database_SchoolLayout.xlsx']:
            jobs.append((f'{B}DataFiles/{y}/{f}', 'njdoe_spr', f'{y}/{f}', 'School Performance Reports database'))
        jobs.append((f'{B}Documents/{y}/ReferenceGuide.pdf', 'njdoe_spr', f'{y}/ReferenceGuide.pdf', 'SPR reference guide (guessed URL)'))
    # 2015-16: school-level only on this page; district file via archive page (see docs/gaps.md)
    jobs.append((f'{B}DataFiles/2015-2016/Database_SchoolDetail.xlsx', 'njdoe_spr', '2015-2016/Database_SchoolDetail.xlsx', 'SPR 2015-16 school database'))

TABLES = ['b01003','b19013','b25003','b25024','b25064','b25077','b25004','b25002','b11001']
def acs(years):
    for y in years:
        B = f'https://www2.census.gov/programs-surveys/acs/summary_file/{y}/table-based-SF/'
        for t in TABLES:
            jobs.append((f'{B}data/5YRData/acsdt5y{y}-{t}.dat', 'census_acs', f'{y}/acsdt5y{y}-{t}.dat', f'ACS {y} 5-year table-based summary file, table {t.upper()}, all US geographies'))
        for f in ['Geos20245YR.txt'.replace('2024', str(y)), f'ACS{y}_Table_Shells.xlsx']:
            jobs.append((f'{B}documentation/{f}', 'census_acs', f'{y}/{f}', 'ACS geography index / table shells'))

if __name__ == '__main__':
    what = sys.argv[1]
    if what == 'spr': spr()
    else: acs(sys.argv[2:] or ['2021','2022','2023','2024','2025'])
    print(len(jobs), 'queued', flush=True)
    with ThreadPoolExecutor(4) as ex:
        res = list(ex.map(lambda j: fetch(*j), jobs))
    print('ok', sum(1 for r in res if r), 'failed', sum(1 for r in res if not r))
