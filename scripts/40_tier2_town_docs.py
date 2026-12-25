"""Tier 2 and Tier 3: generic crawler for municipal finance documents on town websites.
For each town: start from seed pages, follow same-site links whose URL or text looks finance-related (depth <= 3, <= 120 pages),
collect document links (pdf/xls/xlsx/xlsm/doc/docx or CMS download patterns) whose URL or link text looks like a budget, audit, AFS, ADS, UFB or ACFR.
Every candidate is written to data/raw/town_<slug>/_links.tsv (url, link text, page found on, year hint) BEFORE downloading, so a run can be audited or repeated.
Raw bytes are saved unchanged and registered in data/raw/manifest.csv by fetch_lib.fetch.
Usage: python3 -I scripts/40_tier2_town_docs.py [--list] [town ...]       (--list = discover only, no download; --reuse = skip crawling, download from the saved _links.tsv, so a run cut off by the 3-minute call limit resumes)
Politeness: 3 workers, browser-like User-Agent; never retries 403/404; a site that answers with a bot-challenge page is logged as blocked and skipped (not worked around).
"""
import os, re, sys, html, time, csv, hashlib
from urllib.parse import urljoin, urlparse, unquote
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fetch_lib import fetch, S, RAW, ROOT, MANIFEST

DOCEXT = r'\.(pdf|xlsx|xlsm|xls|docx|doc)(\?|#|$)'
CMS = r'(DocumentCenter/View|showpublisheddocument|ArchiveCenter/ViewFile|Archive\.aspx\?ADID|/ViewFile/|/download|/file$|document_center|/documents?/|/_Content/pdf/|/uppages/|cms\d*files\.revize|wp-content/uploads|/images/)'
DOCKW = re.compile(r'budget|audit|afs|annual[ _-]*financ|financial[ _-]*statement|debt|ads\b|ufb|friendly|acfr|cafr|synopsis|fcoa|certified|adopted|introduced|tax[ _-]*rate', re.I)
EXCL = re.compile(r'minutes|agenda|ordinance|bid[ _-]|rfp|newsletter|flyer|application|menu|calendar|resolution', re.I)
FOLLOW = re.compile(r'financ|budget|audit|transparen|document|report|treasur|cfo|annual|statement|debt|archive|publication|center|government|department|clerk|administrat', re.I)

TOWNS = {  # slug: (DLGS code, home/seed pages). Tier 2 towns NOT listed: Old Bridge 1209 (bot-challenge, blocked), Monroe 1213 (HTML pages bot-challenged; see 41), Middlesex Borough 1211 (site not yet identified)
 'carteret': ('1201', ['https://www.carteret.net/']),
 'cranbury': ('1202', ['https://www.cranburytownship.org/']),
 'plainsboro': ('1218', ['https://www.plainsboronj.com/']),
 'south_brunswick': ('1221', ['https://southbrunswicknj.gov/']),
 'east_brunswick': ('1204', ['https://www.eastbrunswick.org/']),
 'dunellen': ('1203', ['https://dunellen-nj.gov/departments/finance/documents.php', 'https://dunellen-nj.gov/departments/finance/index.php']),
 'helmetta': ('1206', ['https://www.helmettaboro.com/cn/departments/?tpid=10559', 'https://www.helmettaboro.com/cn/webpage.cfm?TID=102&TPID=17473']),
 'jamesburg': ('1208', ['https://jamesburgborough.org/government/borough_council/financial_transparency.php']),
 'milltown': ('1212', ['https://www.milltownnj.org/']),
 'new_brunswick': ('1214', ['https://www.cityofnewbrunswick.org/']),
 'north_brunswick': ('1215', ['https://www.northbrunswicknj.gov/']),
 'perth_amboy': ('1216', ['https://www.perthamboynj.org/']),
 'sayreville': ('1219', ['https://www.sayreville.com/']),
 'south_amboy': ('1220', ['https://www.southamboynj.gov/Departments/finance']),
 'south_river': ('1223', ['https://www.southrivernj.org/']),
 'spotswood': ('1224', ['https://www.spotswoodboro.com/']),
 # --- Tier 3 (north-central peers, added 2026-12-23). Not listed: Millburn 1712->0712 (www.millburn.org answers with a bot-challenge page), Maplewood 0711 and Montclair 0713 (HTTP 403 on the home page),
 #     Berkeley Heights 2001 (official site not identified: berkeleyheights.org and berkeleyheightsnj.com are parked domains). Never crawl these without the user's say-so; see docs/gaps.md section F.
 'westfield': ('2020', ['https://www.westfieldnj.gov/']),
 'cranford': ('2003', ['https://www.cranfordnj.org/']),
 'summit': ('2018', ['https://www.cityofsummit.org/233/Finance-Taxes', 'https://www.cityofsummit.org/']),
 'bridgewater': ('1806', ['https://www.bridgewaternj.gov/government/documents/resident-forms/financial-documents/2026', 'https://www.bridgewaternj.gov/government/documents/resident-forms/financial-documents/2025', 'https://www.bridgewaternj.gov/government/documents/resident-forms/financial-documents/2024', 'https://www.bridgewaternj.gov/government/documents/resident-forms/financial-documents/2023', 'https://www.bridgewaternj.gov/government/documents/resident-forms/financial-documents/2022', 'https://www.bridgewaternj.gov/government/documents/resident-forms/financial-documents/2021', 'https://www.bridgewaternj.gov/government/documents/resident-forms/financial-documents/2020', 'https://www.bridgewaternj.gov/government/documents/resident-forms/financial-documents/2019', 'https://www.bridgewaternj.gov/government/documents/resident-forms/financial-documents/2018', 'https://www.bridgewaternj.gov/government/documents/resident-forms/financial-documents/2017', 'https://www.bridgewaternj.gov/government/documents/resident-forms/financial-documents/2016', 'https://www.bridgewaternj.gov/government/documents/resident-forms/financial-documents']),
 'scotch_plains': ('2016', ['https://www.scotchplainsnj.gov/government/budgets-financial-documents', 'https://www.scotchplainsnj.gov/how-do-i/view/budget-and-audit-reports', 'https://www.scotchplainsnj.gov/departments/finance']),
 'new_providence': ('2011', ['https://www.newprov.us/']),
 'livingston': ('0710', ['https://www.livingstonnj.org/']),
 'south_orange': ('0719', ['https://www.southorange.org/']),
 'glen_ridge': ('0708', ['https://www.glenridgenj.org/']),
 'chatham_borough': ('1404', ['https://www.chathamborough.org/government/budgets', 'https://www.chathamborough.org/departments/finance']),
 'chatham_township': ('1405', ['https://chathamtownship.org/departments/finance/documents-files/', 'https://chathamtownship.org/departments/finance/']),
 'madison': ('1417', ['https://www.rosenet.org/']),
 'ridgewood': ('0251', ['https://www.ridgewoodnj.net/']),
 'princeton': ('1114', ['https://www.princetonnj.gov/']),
 'west_windsor': ('1113', ['https://www.westwindsortwp.gov/']),
}
BLOCK_MARKERS = ('Client Challenge', '_Incapsula_Resource', 'Just a moment', 'cf-browser-verification', 'Attention Required')

def page(url):
    try:
        r = S.get(url, timeout=25)
    except Exception as e:
        return None, repr(e)[:80]
    if r.status_code != 200:
        return None, f'HTTP {r.status_code}'
    t = r.text
    if any(m in t[:6000] for m in BLOCK_MARKERS) and len(t) < 20000:
        return None, 'bot-challenge page'
    return (r.url, t), None

def links(url, text):
    out = []
    bm = re.search(r'<base\s+href=["\']([^"\']+)', text, re.I)
    base = urljoin(url, bm.group(1)) if bm else url
    for m in re.finditer(r'<a\b[^>]*?href\s*=\s*(?:"([^"]*)"|\'([^\']*)\')[^>]*>(.*?)</a>', text, flags=re.S | re.I):
        h = html.unescape(m.group(1) or m.group(2) or '').strip()
        if not h or h.startswith(('mailto:', 'tel:', 'javascript:', '#')): continue
        t = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', m.group(3)))).strip()
        out.append((urljoin(base, h.replace(' ', '%20')).split('#')[0], t))
    return out

def host(u): return urlparse(u).netloc.lower().replace('www.', '')

def yearhint(u, t):
    m = re.findall(r'(?<!\d)(20[012]\d)(?!\d)', unquote(u) + ' ' + t)
    return m[0] if m else 'undated'

def crawl(slug, seeds, maxpages=120, maxdepth=3):
    seen, queue, docs, status = set(), [(s, 0) for s in seeds], {}, 'ok'
    h0 = host(seeds[0])
    while queue and len(seen) < maxpages:
        p, d = queue.pop(0)
        if p in seen: continue
        seen.add(p)
        res, err = page(p)
        if err:
            if not seen - {p}: status = err      # the first page itself failed
            print(slug, 'page', err, p, file=sys.stderr); continue
        final, text = res
        for u, t in links(final, text):
            isdoc = re.search(DOCEXT, u, re.I) or re.search(CMS, u, re.I)
            if isdoc and DOCKW.search(unquote(u) + ' ' + t) and not EXCL.search(unquote(u) + ' ' + t):
                docs.setdefault(u, (t, p))
            elif not isdoc and host(u) == h0 and u not in seen and d < maxdepth and FOLLOW.search(unquote(u) + ' ' + t) and not re.search(r'\.(jpg|png|gif|zip|mp4)$', u, re.I):
                queue.append((u, d + 1))
        time.sleep(0.2)
    return docs, len(seen), status

def safe(s):
    return re.sub(r'[^A-Za-z0-9 ._-]+', '', unquote(s)).strip().replace(' ', '_')[:90] or 'file'

def run(slug, listonly):
    code, seeds = TOWNS[slug]
    src = f'town_{slug}'
    lk = os.path.join(RAW, src, '_links.tsv')
    if REUSE and os.path.exists(lk):      # resume: reuse the saved candidate list instead of crawling again
        rows = list(csv.DictReader(open(lk), delimiter='\t'))
        docs = {r['url']: (r['link_text'], r['found_on']) for r in rows}; npages, status = 0, 'reused _links.tsv'
    else:
        docs, npages, status = crawl(slug, seeds)
    os.makedirs(os.path.join(RAW, src), exist_ok=True)
    with open(os.path.join(RAW, src, '_links.tsv'), 'w') as f:
        f.write('url\tlink_text\tfound_on\tyear_hint\n')
        for u, (t, p) in sorted(docs.items()):
            f.write(f'{u}\t{t}\t{p}\t{yearhint(u, t)}\n')
    print(f'{slug}: pages crawled {npages}, candidate documents {len(docs)}, status {status}', flush=True)
    if listonly or not docs: return
    jobs, used = [], {}
    man = {r['path']: r['url'] for r in csv.DictReader(open(MANIFEST))} if os.path.exists(MANIFEST) else {}
    for u, (t, p) in sorted(docs.items()):
        base = safe(os.path.basename(urlparse(u).path.rstrip('/')) or 'file')
        if not re.search(DOCEXT, base, re.I): base += '__' + safe(t)[:50] + '.pdf'
        rel = f'{yearhint(u, t)}/{base}'
        relpath = os.path.relpath(os.path.join(RAW, src, rel), ROOT)
        if (relpath in man and man[relpath] != u) or (rel in used and used[rel] != u):    # two different URLs would share a file name: keep both
            stem, ext = os.path.splitext(rel); rel = f'{stem}__{hashlib.sha1(u.encode()).hexdigest()[:8]}{ext}'
        used[rel] = u
        jobs.append((u, src, rel, f'link text: {t} | found on: {p}'))
    if BURST: jobs = [j for j in jobs if os.path.relpath(os.path.join(RAW, j[1], j[2]), ROOT) not in man]      # polite mode: do not count/pause for files already downloaded
    with ThreadPoolExecutor(WORKERS) as ex:
        cnt = [0]
        def one(j):
            if BURST and cnt[0] and cnt[0] % BURST == 0: time.sleep(PAUSE)     # sites that answer 429 after ~20 requests/minute: download BURST files, then wait PAUSE seconds
            cnt[0] += 1; time.sleep(DELAY); return fetch(*j, retries=2) if BURST else fetch(*j)
        res = list(ex.map(one, jobs))
    print(f'{slug}: downloaded ok {sum(1 for r in res if r)}, failed {sum(1 for r in res if not r)}', flush=True)

REUSE = '--reuse' in sys.argv
WORKERS = int(next((a.split('=')[1] for a in sys.argv if a.startswith('--workers=')), 3))   # polite mode for sites that answer 429 Too Many Requests
BURST = int(next((a.split('=')[1] for a in sys.argv if a.startswith('--burst=')), 0)); PAUSE = float(next((a.split('=')[1] for a in sys.argv if a.startswith('--pause=')), 70))
DELAY = float(next((a.split('=')[1] for a in sys.argv if a.startswith('--delay=')), 0))
if __name__ == '__main__':
    args = sys.argv[1:]
    lo = '--list' in args
    towns = [a for a in args if not a.startswith('--')] or list(TOWNS)
    for t in towns: run(t, lo)
