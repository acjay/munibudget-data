"""Add an already-downloaded file (e.g. finished with curl -C -) to the manifest. Usage: register_file.py <path-in-repo> <source> <url> [notes]"""
import os, sys, datetime
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fetch_lib import ROOT, _append, sha256
p, src, url = sys.argv[1:4]; notes = sys.argv[4] if len(sys.argv) > 4 else ''
if p.endswith('.part'):
    os.rename(os.path.join(ROOT, p), os.path.join(ROOT, p[:-5])); p = p[:-5]
_append(dict(path=p, source=src, url=url, retrieved_at=datetime.date.today().isoformat(), sha256=sha256(os.path.join(ROOT, p)), notes=notes))
print('registered', p)
