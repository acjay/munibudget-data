"""Validate finished MOD-IV zips (.part -> .zip) and add them to the manifest."""
import os, sys, zipfile, datetime
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fetch_lib import ROOT, RAW, _append, sha256, _manifest_rows
d = os.path.join(RAW, 'nj_taxation', 'modiv')
have = _manifest_rows()
for y in range(2021, 2027):
    part, final = f'{d}/modiv-{y}.zip.part', f'{d}/modiv-{y}.zip'
    if os.path.exists(part) and not os.path.exists(final):
        # Python's zipfile cannot decompress these (Deflate64), so validate by size against the server and by reading the central directory.
        import requests
        want = int(requests.head(f'https://www.nj.gov/treasury/taxation/pdf/lpt/modiv-{y}.zip', allow_redirects=True, headers={'User-Agent': 'Mozilla/5.0'}).headers['content-length'])
        assert os.path.getsize(part) == want, (part, os.path.getsize(part), want)
        zipfile.ZipFile(part).namelist()
        os.rename(part, final)
    if os.path.exists(final):
        rel = os.path.relpath(final, ROOT)
        if rel not in have:
            _append(dict(path=rel, source='nj_taxation', url=f'https://www.nj.gov/treasury/taxation/pdf/lpt/modiv-{y}.zip',
                         retrieved_at=datetime.date.today().isoformat(), sha256=sha256(final), notes='Statewide MOD-IV tax list, one tax year'))
            print('registered', rel)
