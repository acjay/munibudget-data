"""Shared download helpers. Every download is recorded in data/raw/manifest.csv.
Usage: from fetch_lib import fetch, scrape_links
"""
import csv, hashlib, os, re, sys, time, datetime, threading
import requests

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
RAW = os.path.join(ROOT, 'data', 'raw')
MANIFEST = os.path.join(RAW, 'manifest.csv')
UA = ('Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 '
      '(KHTML, like Gecko) Version/17.0 Safari/605.1.15')
_lock = threading.Lock()
S = requests.Session()
S.headers.update({'User-Agent': UA, 'Accept': '*/*'})
FIELDS = ['path', 'source', 'url', 'retrieved_at', 'sha256', 'notes', 'found_on']


def _manifest_rows():
    if not os.path.exists(MANIFEST):
        return {}
    with open(MANIFEST, newline='') as f:
        return {r['path']: r for r in csv.DictReader(f)}


def _append(row):
    m = re.search(r'found on: (\S+)$', row.get('notes', ''))
    row.setdefault('found_on', m.group(1) if m else '')
    with _lock:
        new = not os.path.exists(MANIFEST)
        os.makedirs(RAW, exist_ok=True)
        with open(MANIFEST, 'a', newline='') as f:
            w = csv.DictWriter(f, FIELDS)
            if new:
                w.writeheader()
            w.writerow(row)


def sha256(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


def fetch(url, source, rel, notes='', retries=5, timeout=120, max_mb=150):
    """Download url to data/raw/<source>/<rel>. Skips if already in manifest and on disk.
    Returns the relative path (to repo root) or None on failure (failure is logged to data/raw/failures.log)."""
    dest = os.path.join(RAW, source, rel)
    relpath = os.path.relpath(dest, ROOT)
    if os.path.exists(dest) and relpath in _manifest_rows():
        return relpath
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    err = None
    for i in range(retries):
        try:
            with S.get(url, stream=True, timeout=timeout, allow_redirects=True) as r:
                if r.status_code != 200:
                    err = f'HTTP {r.status_code}'
                    if r.status_code in (403, 404, 410):
                        break
                    time.sleep(20 * (i + 1) if r.status_code == 429 else 2 * (i + 1)); continue
                cl = r.headers.get('content-length')
                if cl and cl.isdigit() and int(cl) > max_mb * (1 << 20):
                    err = f'skipped: {int(cl) >> 20} MB exceeds max_mb={max_mb}'
                    break
                tmp = dest + '.part'
                with open(tmp, 'wb') as f:
                    for chunk in r.iter_content(1 << 20):
                        f.write(chunk)
                ct = r.headers.get('content-type', '')
                os.replace(tmp, dest)
            with open(dest, 'rb') as f:
                head = f.read(512).lower()
            if head.lstrip().startswith((b'<!doctype html', b'<html')) and not dest.endswith(('.html', '.htm', '.shtml')):
                os.rename(dest, dest + '.HTML_ERROR')
                err = 'got HTML instead of file'
                break
            _append(dict(path=relpath, source=source, url=url,
                         retrieved_at=datetime.date.today().isoformat(),
                         sha256=sha256(dest), notes=notes))
            return relpath
        except Exception as e:
            err = repr(e)
            time.sleep(2 * (i + 1))
    with _lock, open(os.path.join(RAW, 'failures.log'), 'a') as f:
        f.write(f'{datetime.date.today()}\t{url}\t{err}\n')
    print('FAIL', url, err, file=sys.stderr)
    return None


def scrape_links(page_url, pattern):
    r = S.get(page_url, timeout=60)
    r.raise_for_status()
    from urllib.parse import urljoin
    out = []
    for h in re.findall(r'href="([^"]+)"', r.text, flags=re.I):
        u = urljoin(page_url, h.replace(' ', '%20'))
        if re.search(pattern, u, flags=re.I) and u not in out:
            out.append(u)
    return out
