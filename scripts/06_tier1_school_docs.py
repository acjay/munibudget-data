"""School district ACFR (audit) + auditor management report + User Friendly Budget PDFs for the Tier 1 districts, from the state's server.
District codes are NJDOE codes used in the state's ACFR/UFB URLs."""
import os, sys
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fetch_lib import fetch
DISTRICTS = {'3120': 'Metuchen', '1290': 'Edison', '5850': 'Woodbridge', '2150': 'Highland Park', '4910': 'South Plainfield', '4130': 'Piscataway'}
jobs = []
for code, nm in DISTRICTS.items():
    for yy in range(15, 26):   # fiscal years ended June 30, 2015..2025
        jobs.append((f'https://www.nj.gov/education/finance/fp/acfr/search/{yy}/{code}.pdf', 'njdoe_acfr', f'{code}_{nm.replace(" ","_")}/FY20{yy}_ACFR.pdf', f'{nm} school district ACFR, FY ended 6/30/20{yy}'))
        jobs.append((f'https://www.nj.gov/education/finance/fp/acfr/search/{yy}/amr/{code}.pdf', 'njdoe_acfr', f'{code}_{nm.replace(" ","_")}/FY20{yy}_AuditorMgmtReport.pdf', f'{nm} auditor management report FY20{yy}'))
    for yy in range(15, 28):   # budget year 20(yy-1)-yy
        jobs.append((f'https://www.nj.gov/education/budget/ufb/{yy-1:02d}{yy:02d}/reports/23/UFB{yy}_{code}.pdf', 'njdoe_ufb', f'{code}_{nm.replace(" ","_")}/UFB_20{yy-1:02d}-{yy:02d}.pdf', f'{nm} school User Friendly Budget summary 20{yy-1:02d}-{yy:02d} (guessed URL pattern from search results)'))
with ThreadPoolExecutor(4) as ex:
    res = list(ex.map(lambda j: fetch(*j, retries=2), jobs))
print(len(jobs), 'queued; ok', sum(1 for r in res if r), 'failed', sum(1 for r in res if not r))
