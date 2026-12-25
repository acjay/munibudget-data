"""School-district ACFR, auditor management report (FY2015-FY2025) and User Friendly Budget (2014-15 .. 2026-27) PDFs for the districts that serve Tier 2 towns,
same state URL patterns as script 06. The district list comes from data/tidy/school_districts.csv (member_munis contains a Tier 2 DLGS code).
The URL file code is the last 4 digits of the NJDOE district code. Includes regional/sending-receiving districts that serve a Tier 2 town."""
import os, sys, pandas as pd
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fetch_lib import fetch, ROOT
T3 = ['2020','2003','2018','1806','2016','2011','2001','0712','0710','0711','0719','0713','0708','1404','1405','1417','0251','1114','1113']   # Tier 3 (north-central peers); pass the argument tier3
T2 = ['1201','1202','1203','1204','1206','1208','1209','1211','1212','1213','1214','1215','1216','1218','1219','1220','1221','1223','1224']
s = pd.read_csv(os.path.join(ROOT, 'data/tidy/school_districts.csv'), dtype=str)
T = T3 if 'tier3' in sys.argv else T2
s = s[s.member_munis.fillna('').apply(lambda v: any(c in __import__('re').split(r'\W+', v) for c in T))]
jobs = []
for r in s.itertuples():
    code = r.district_code[-4:]; nm = r.name.replace(' ', '_').replace('/', '-')
    for yy in range(15, 26):
        jobs.append((f'https://www.nj.gov/education/finance/fp/acfr/search/{yy}/{code}.pdf', 'njdoe_acfr', f'{code}_{nm}/FY20{yy}_ACFR.pdf', f'{r.name} ACFR FY20{yy}'))
        jobs.append((f'https://www.nj.gov/education/finance/fp/acfr/search/{yy}/amr/{code}.pdf', 'njdoe_acfr', f'{code}_{nm}/FY20{yy}_AuditorMgmtReport.pdf', f'{r.name} auditor mgmt report FY20{yy}'))
    for yy in range(15, 28):
        jobs.append((f'https://www.nj.gov/education/budget/ufb/{yy-1:02d}{yy:02d}/reports/23/UFB{yy}_{code}.pdf', 'njdoe_ufb', f'{code}_{nm}/UFB_20{yy-1:02d}-{yy:02d}.pdf', f'{r.name} UFB 20{yy-1:02d}-{yy:02d}'))
print(len(s), 'districts', len(jobs), 'files queued')
if '--list' in sys.argv: print(s[['district_code', 'name', 'member_munis']].to_string(index=False)); sys.exit()
with ThreadPoolExecutor(8) as ex:
    res = list(ex.map(lambda j: fetch(*j, retries=2), jobs))
print('ok', sum(1 for r in res if r), 'failed', sum(1 for r in res if not r))
