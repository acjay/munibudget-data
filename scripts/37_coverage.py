#!/usr/bin/env python3
"""Coverage matrix of collected town documents (generalised: pass 'tier2' to restrict to the Tier 2 slugs written by script 40; default = Tier 1 + everything), from data/raw/manifest.csv (link text / file names). Writes data/interim/tier1_coverage.md"""
import pandas as pd, re, collections, sys, os
T2 = sys.argv[1:] in (['tier2'], ['tier3'])
T3 = sys.argv[1:] == ['tier3']
T3SLUGS = 'westfield cranford summit bridgewater scotch_plains new_providence livingston south_orange glen_ridge chatham_borough chatham_township madison ridgewood princeton west_windsor'.split()
T2SLUGS = 'carteret cranbury dunellen east_brunswick helmetta jamesburg milltown new_brunswick north_brunswick perth_amboy plainsboro sayreville south_amboy south_brunswick south_river spotswood monroe middlesex old_bridge'.split()
m = pd.read_csv('data/raw/manifest.csv'); m = m[m.path.str.contains('/town_' if T2 else '/town_|/njdoe_acfr/|/njdoe_ufb/')]
if T2: m = m[m.path.str.contains('/town_(' + '|'.join(T3SLUGS if T3 else T2SLUGS) + ')/')]
def town(p): 
    x = re.search(r'/(town_\w+?)/', p) or re.search(r'/(njdoe_\w+?)/(\d{4})_(\w+)', p)
    return None if not x else (x.group(1) if x.group(1).startswith('town_') else f'school:{x.group(3)}:{x.group(1)}')
def kind(r):
    s = (r.path + ' ' + str(r.notes)).lower()
    for k, rx in (('UFB (user-friendly budget)', r'user.?friendly|\bufb\b|ufb\d'), ('annual debt statement', r'debt.?st|\bads\b|ads_'), ('annual financial statement', r'financial.?statement|\bafs\b|afs_|_fs_|fs_12'), ('audit / ACFR', r'audit|acfr|amr|management report'),
                  ('introduced budget', r'intro'), ('adopted budget', r'adopt|certified|budget')):
        if re.search(rx, s): return k
    return 'other'
def years(r):
    t = (r.path + ' ' + str(r.notes)).lower(); ys = set(int(y) for y in re.findall(r'(?<!\d)(20[012]\d)(?!\d)', t)); return ys
rows = collections.defaultdict(lambda: collections.defaultdict(set))
for _, r in m.iterrows():
    t = town(r.path)
    if t is None: continue
    ys = years(r)
    if ys: rows[t][kind(r)].update([min(ys)] if len(ys) > 4 else ys)
    else: rows[t][kind(r)]
def rng(s):
    s = sorted(s); out = []; i = 0
    while i < len(s):
        j = i
        while j + 1 < len(s) and s[j + 1] == s[j] + 1: j += 1
        out.append(str(s[i]) if i == j else f'{s[i]}-{s[j]}'); i = j + 1
    return ', '.join(out) or '(year not in name)'
lines = ['| Source folder | Document type | Years (from file names / link text; best effort) |', '|---|---|---|']
for t in sorted(rows):
    for k in sorted(rows[t]): lines.append(f'| {t} | {k} | {rng(rows[t][k])} |')
open(('data/interim/tier3_coverage.md' if T3 else 'data/interim/tier2_coverage.md') if T2 else 'data/interim/tier1_coverage.md', 'w').write('\n'.join(lines) + '\n'); print('\n'.join(lines))
