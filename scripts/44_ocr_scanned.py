#!/usr/bin/env python3
"""OCR scanned (no text layer) Tier 2 budget and Annual Debt Statement PDFs with tesseract 4 (eng), resumable at page level.
  python3 -I scripts/44_ocr_scanned.py plan            -> data/interim/ocr/plan.tsv (documents with no text layer: path, pages, kind)
  python3 -I scripts/44_ocr_scanned.py plan --all <slug> ... -> the same for the named towns only, with every kind of document (audits, AFS, introduced budgets: kind 'other'); other towns' rows in plan.tsv are kept
  python3 -I scripts/44_ocr_scanned.py run [seconds]   -> OCR pages until the time budget (default 160 s) is used; run again until it says DONE
  python3 -I scripts/44_ocr_scanned.py rotate [seconds] -> second pass (run after 'run' is DONE): pages whose text looks like garbage (under 3 common words) are re-read with tesseract orientation detection
                                                           (--psm 0); a sideways/upside-down page is rotated and OCRed again, and replaces the cached text only if it has more common words (old text kept as pNNNN.txt.orig).
                                                           Resumable (marker pNNNN.rot2); run again until it says DONE.
  python3 -I scripts/44_ocr_scanned.py assemble        -> data/interim/ocr/<slug>/<file>.txt (pages joined with form feeds, like pdftotext)
OCR_WORKERS=<n> sets the number of parallel workers (default 4). The tesseract version used is kept in _pages/<docid>/engine.txt and <assembled file>.engine; where there is none it was 4.1.1.
Raw PDFs are never changed. Page images are rendered at 200 dpi gray in the system temporary folder; text per page is cached in data/interim/ocr/_pages/<docid>/pNNNN.txt.
OCR text is NOT a source document: every figure taken from it is marked 'OCR' in source_locator and is checked against independent figures (see report)."""
import os, sys, re, glob, subprocess, hashlib, time, csv, tempfile
from concurrent.futures import ThreadPoolExecutor
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..')); os.chdir(ROOT)
OCR = 'data/interim/ocr'; PAGES = f'{OCR}/_pages'; PLAN = f'{OCR}/plan.tsv'
SLUGS = 'carteret cranbury dunellen east_brunswick helmetta jamesburg milltown new_brunswick north_brunswick perth_amboy plainsboro sayreville south_amboy south_brunswick south_river spotswood monroe middlesex'.split()
BUDGET = re.compile(r'budget', re.I); NOT_BUDGET = re.compile(r'intro|ufb|friendly|capital|swcd|summary|synopsis|notice|ordinance|hearing|memo|legal|amend|proposed|audit|afs', re.I)
ADS = re.compile(r'ads|debt', re.I)
TMP = tempfile.gettempdir()          # not a literal /tmp: on macOS leptonica (tesseract) cannot open files there
WORKERS = int(os.environ.get('OCR_WORKERS', 4))
def engine():
    return subprocess.run(['tesseract', '--version'], capture_output=True, text=True).stdout.split()[1]
def docid(p): return hashlib.sha1(p.encode()).hexdigest()[:12]
def npages(p):
    o = subprocess.run(['pdfinfo', p], capture_output=True, text=True).stdout; m = re.search(r'Pages:\s+(\d+)', o); return int(m.group(1)) if m else 0
def has_text(p):
    t = subprocess.run(['pdftotext', '-l', '4', '-layout', p, '-'], capture_output=True, text=True, timeout=60).stdout
    return len(t.strip()) >= 300
def plan():
    args = sys.argv[2:]; every = '--all' in args; slugs = [a for a in args if a != '--all'] or SLUGS
    os.makedirs(OCR, exist_ok=True); rows = []; seen = set()
    if os.path.exists(PLAN):          # keep the rows of towns not planned in this call
        rows = [(r['path'], int(r['pages']), r['kind']) for r in csv.DictReader(open(PLAN), delimiter='\t') if r['path'].split('/')[2][5:] not in slugs]
    for s in slugs:
        for p in sorted(glob.glob(f'data/raw/town_{s}/**/*.pdf', recursive=True)):
            b = os.path.basename(p)
            kind = 'ads' if ADS.search(b) and not BUDGET.search(b) else ('budget' if BUDGET.search(b) and not NOT_BUDGET.search(b) else None)
            if kind is None and every: kind = 'other'
            if kind is None: continue
            y = re.findall(r'(?<!\d)(20[012]\d)(?!\d)', os.path.basename(os.path.dirname(p)) + ' ' + b)
            if y and max(map(int, y)) < 2016: continue          # project years are 2016-2026; older documents are not OCRed
            h = hashlib.sha256(open(p, 'rb').read()).hexdigest()
            if h in seen: continue                                 # identical bytes already queued (same file linked twice)
            seen.add(h)
            try:
                if has_text(p): continue
            except Exception: continue
            rows.append((p, npages(p), kind))
    with open(PLAN, 'w') as f:
        f.write('path\tpages\tkind\n'); [f.write('\t'.join(map(str, r)) + '\n') for r in rows]
    print(len(rows), 'scanned documents,', sum(r[1] for r in rows), 'pages'); 
    for k in ('budget', 'ads'): print(k, sum(1 for r in rows if r[2] == k), sum(r[1] for r in rows if r[2] == k))
def ocr_page(job):
    p, n, did = job; out = f'{PAGES}/{did}/p{n:04d}.txt'
    if os.path.exists(out): return 0
    os.makedirs(os.path.dirname(out), exist_ok=True); tmp = f'{TMP}/ocr_{did}_{n}'
    subprocess.run(['pdftoppm', '-r', '200', '-gray', '-f', str(n), '-l', str(n), p, tmp], capture_output=True, timeout=120)
    img = sorted(glob.glob(tmp + '-*.pgm'))
    if not img: open(out, 'w').write(''); return 1
    r = subprocess.run(['tesseract', img[0], '-', '--psm', '6', '-c', 'preserve_interword_spaces=1'], capture_output=True, text=True, timeout=180, env={**os.environ, 'OMP_THREAD_LIMIT': '1'})
    for i in img: os.remove(i)
    if r.returncode: raise RuntimeError(f'tesseract failed on {p} page {n}: {r.stderr[:300]}')          # never cache a failure as an empty page
    open(out + '.tmp', 'w').write(r.stdout); os.replace(out + '.tmp', out)
    return 1
def jobs():
    for r in csv.DictReader(open(PLAN), delimiter='\t'):
        did = docid(r['path'])
        for n in range(1, int(r['pages']) + 1):
            if not os.path.exists(f'{PAGES}/{did}/p{n:04d}.txt'): yield (r['path'], n, did)
def run(budget):
    t0 = time.time(); todo = list(jobs()); print(len(todo), 'pages left'); done = 0; v = engine()
    for did in {j[2] for j in todo}:
        os.makedirs(f'{PAGES}/{did}', exist_ok=True)
        if not glob.glob(f'{PAGES}/{did}/p*.txt'): open(f'{PAGES}/{did}/engine.txt', 'w').write(v)
    it = iter(todo)
    with ThreadPoolExecutor(WORKERS) as ex:
        while time.time() - t0 < budget:
            batch = [j for _, j in zip(range(WORKERS * 4), it)]
            if not batch: break
            done += sum(ex.map(ocr_page, batch))
    left = len(todo) - done; print('OCR pages this run:', done, '| left:', left, '| DONE' if left <= 0 else '| run again')
COMMON = re.compile(r'\b(the|of|and|total|budget|for|to|tax|taxes|municipal|appropriations|revenues|debt|bonds)\b', re.I)
def rot_page(job):
    p, n, did = job; out = f'{PAGES}/{did}/p{n:04d}.txt'; mark = out[:-4] + '.rot2'
    if os.path.exists(mark): return 0
    old = open(out).read(); tmp = f'{TMP}/rot_{did}_{n}'; new = None
    subprocess.run(['pdftoppm', '-r', '200', '-gray', '-f', str(n), '-l', str(n), p, tmp], capture_output=True, timeout=120)
    img = sorted(glob.glob(tmp + '-*.pgm'))
    if img:
        try:
            o = subprocess.run(['tesseract', img[0], '-', '--psm', '0'], capture_output=True, text=True, timeout=120, env={**os.environ, 'OMP_THREAD_LIMIT': '1'})
            m = re.search(r'Rotate:\s+(\d+)', o.stdout + o.stderr); ang = int(m.group(1)) if m else 0
            if ang in (90, 180, 270):
                from PIL import Image
                Image.open(img[0]).rotate(-ang, expand=True).save(img[0] + '.rot.pgm')
                r = subprocess.run(['tesseract', img[0] + '.rot.pgm', '-', '--psm', '6', '-c', 'preserve_interword_spaces=1'], capture_output=True, text=True, timeout=180, env={**os.environ, 'OMP_THREAD_LIMIT': '1'})
                if r.returncode: raise RuntimeError(r.stderr[:300])
                new = r.stdout
        except Exception as e: print('rotate ERR', p, n, e); return 0     # no marker: retried on the next run
        for i in set(glob.glob(tmp + '-*.pgm')): os.remove(i)
    if new is not None and len(COMMON.findall(new)) > len(COMMON.findall(old)):
        open(out + '.orig', 'w').write(old); open(out + '.tmp', 'w').write(new); os.replace(out + '.tmp', out); open(mark, 'w').write('rotated'); return 1
    open(mark, 'w').write('kept'); return 0
def rotate(budget):
    t0 = time.time(); todo = []
    for r in csv.DictReader(open(PLAN), delimiter='\t'):
        did = docid(r['path'])
        for n in range(1, int(r['pages']) + 1):
            f = f'{PAGES}/{did}/p{n:04d}'
            if os.path.exists(f + '.txt') and not os.path.exists(f + '.rot2') and len(COMMON.findall(open(f + '.txt').read())) < 3: todo.append((r['path'], n, did))
    print(len(todo), 'garbage-looking pages to check'); done = fixed = 0; it = iter(todo)
    with ThreadPoolExecutor(WORKERS) as ex:
        while time.time() - t0 < budget:
            batch = [j for _, j in zip(range(WORKERS * 2), it)]
            if not batch: break
            res = list(ex.map(rot_page, batch)); done += len(batch); fixed += sum(res)
    left = len(todo) - done; print('checked this run:', done, '| rotated and replaced:', fixed, '| left:', left, '| DONE' if left <= 0 else '| run again')
def assemble():
    n = 0
    for r in csv.DictReader(open(PLAN), delimiter='\t'):
        did = docid(r['path']); pg = [f'{PAGES}/{did}/p{i:04d}.txt' for i in range(1, int(r['pages']) + 1)]
        if not all(os.path.exists(x) for x in pg): continue
        out = f"{OCR}/{os.path.relpath(r['path'], 'data/raw')}.txt"; os.makedirs(os.path.dirname(out), exist_ok=True)
        open(out, 'w').write('\f'.join(open(x).read().replace('\f', '') for x in pg)); n += 1
        if os.path.exists(f'{PAGES}/{did}/engine.txt'): open(out + '.engine', 'w').write(open(f'{PAGES}/{did}/engine.txt').read())     # (tesseract ends each page with a form feed: stripped so that page N of the text is page N of the PDF)
    print(n, 'documents assembled')
if __name__ == '__main__':
    c = sys.argv[1] if len(sys.argv) > 1 else 'plan'
    {'plan': plan, 'run': lambda: run(float(sys.argv[2]) if len(sys.argv) > 2 else 160), 'rotate': lambda: rotate(float(sys.argv[2]) if len(sys.argv) > 2 else 150), 'assemble': assemble}[c]()
