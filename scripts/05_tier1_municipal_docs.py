"""Crawl each Tier 1 town's finance document pages and download budgets, AFS, audits, debt statements, user-friendly budgets.
Each town is a config: seed pages, a regex a followed page URL must match, and a regex a document URL must match.
Usage: python3 -I scripts/05_tier1_municipal_docs.py [town ...]        towns: metuchen edison piscataway south_plainfield woodbridge highland_park
Raw bytes are saved unchanged; the link text and the page it was found on go in the manifest notes.
"""
import os, re, sys, html
from urllib.parse import urljoin, urlparse, unquote
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fetch_lib import fetch, S

DOC = r'\.(pdf|xlsx|xlsm|xls|doc|docx)(\?|$)'
TOWNS = {
 'metuchen': dict(code='1210', source='town_metuchen', seeds=['https://www.metuchennj.org/government/budgets'],
     follow=r'metuchennj\.org/government/budgets', doc=r'/government/budgets/.+/file$'),
 'edison': dict(code='1205', source='town_edison', seeds=['https://www.edisonnj.org/departments/finance/budget_documents.php'],
     follow=r'^$', doc=r'Departments/Finance/'),
 'piscataway': dict(code='1217', source='town_piscataway', seeds=['https://www.piscatawaynj.org/departments/finance_department/financial_documents.php'],
     follow=r'^$', doc=r'Department/Finance/|Finance/'),
 'south_plainfield': dict(code='1222', source='town_south_plainfield', seeds=['https://www.southplainfieldnj.com/spnj/Mayor%20%26%20Council/Budget%20Information/'] + [f'https://www.southplainfieldnj.com/spnj/Mayor%20%26%20Council/Budget%20Information/Archives/{y}%20Budget%20%26%20Audit/' for y in range(2015, 2025)] + [f'https://www.southplainfieldnj.com/spnj/Mayor%20%26%20Council/Budget%20Information/{y}%20Budget%20%26%20Audit/' for y in range(2023, 2028)],
     follow=r'Budget%20Information/(?!Labor)', doc=r'Budget%20Information/.*' + DOC),
 'woodbridge': dict(code='1225', source='town_woodbridge', seeds=[f'https://www.twp.woodbridge.nj.us/Archive.aspx?AMID={i}' for i in (36, 37, 38)],
     follow=r'^$', doc=r'Archive\.aspx\?ADID=\d+|ArchiveCenter/ViewFile'),
}

def links(url):
    r = S.get(url, timeout=60)
    if r.status_code != 200:
        print('page', r.status_code, url, file=sys.stderr); return []
    out = []
    bm = re.search(r'<base\s+href=["\']([^"\']+)', r.text, re.I)
    if bm: url = urljoin(url, bm.group(1))
    for m in re.finditer(r'<a\b[^>]*?href\s*=\s*(?:"([^"]*)"|\'([^\']*)\')[^>]*>(.*?)</a>', r.text, flags=re.S | re.I):
        h = html.unescape(m.group(1) or m.group(2)).strip()
        t = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', m.group(3)))).strip()
        out.append((urljoin(url, h.replace(' ', '%20')), t))
    return out

def safe(s):
    s = re.sub(r'[^A-Za-z0-9 ._-]+', '', unquote(s)).strip().replace(' ', '_')
    return s[:100] or 'file'

def crawl(name, cfg):
    seen, queue, docs = set(), list(cfg['seeds']), {}
    while queue:
        p = queue.pop(0)
        if p in seen: continue
        seen.add(p)
        for u, t in links(p):
            if re.search(cfg['doc'], u, re.I) and (re.search(DOC, u, re.I) or u.endswith('/file') or 'ADID' in u or 'ViewFile' in u):
                docs.setdefault(u.split('#')[0], (t, p))
            elif re.search(cfg['follow'], u, re.I) and u not in seen and urlparse(u).netloc == urlparse(cfg['seeds'][0]).netloc and len(seen) < 80:
                queue.append(u)
    print(name, 'pages crawled', len(seen), 'documents found', len(docs), flush=True)
    return docs

def run(name):
    cfg = TOWNS[name]
    docs = crawl(name, cfg)
    jobs = []
    for i, (u, (t, page)) in enumerate(sorted(docs.items())):
        base = os.path.basename(urlparse(u).path.rstrip('/')) or 'file'
        if 'ADID' in u: base = 'ADID' + re.search(r'ADID=(\d+)', u).group(1)
        rel = f"{safe(re.sub(r'[?&].*', '', base)) if u.endswith('/file') is False else safe(urlparse(u).path.split('/')[-2])}"
        if not re.search(DOC, rel, re.I): rel += '__' + safe(t)[:60] + '.pdf'
        # keep path hints (year folder) from the URL to avoid collisions
        yr = re.search(r'/(20[12]\d)[^/]*/', unquote(u))
        rel = (yr.group(1) + '/' if yr else '') + rel
        jobs.append((u, cfg['source'], rel, f'link text: {t} | found on: {page}'))
    with ThreadPoolExecutor(1 if name == 'metuchen' else 3) as ex:
        res = list(ex.map(lambda j: fetch(*j), jobs))
    print(name, 'downloaded ok', sum(1 for r in res if r), 'failed', sum(1 for r in res if not r), flush=True)

if __name__ == '__main__':
    for n in (sys.argv[1:] or list(TOWNS)): run(n)
