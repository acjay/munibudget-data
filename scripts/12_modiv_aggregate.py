#!/usr/bin/env python3
"""Aggregate statewide MOD-IV tax-list files by (Taxation C/D code, property class).
Usage: unzip -p data/raw/nj_taxation/modiv/modiv-YYYY.zip '*.txt' | python3 -I scripts/12_modiv_aggregate.py YYYY
Layout: 'MODIV Layout Descrip Re.pdf' (zip 2021): COUNTY-DISTRICT 1-4, PROPERTY-CLASS 56-58,
NO-OF-DWELLINGS 351-352, LAND-VALUE 421-429, IMPROVEMENT-VALUE 430-438, NET-VALUE 439-447 (1-based).
Output: data/interim/modiv_class_<year>.csv  (muni_tax_code, property_class, parcels, land, improvement, net_value, dwellings_field_sum, records_with_dwellings)"""
import sys, csv, collections, os
year = sys.argv[1]
agg = collections.defaultdict(lambda: [0, 0, 0, 0, 0, 0]); bad = 0; n = 0
for ln in sys.stdin.buffer:
    ln = ln.decode('latin-1')
    if len(ln.rstrip('\r\n')) < 600: bad += 1; continue
    n += 1
    cd = ln[0:4]; cl = ln[55:58].strip()
    a = agg[(cd, cl)]
    a[0] += 1
    try: a[1] += int(ln[420:429]); a[2] += int(ln[429:438]); a[3] += int(ln[438:447])
    except ValueError: bad += 1
    d = ln[350:352].strip()
    if d.isdigit(): a[4] += int(d); a[5] += 1
out = os.path.join('data', 'interim', f'modiv_class_{year}.csv')
with open(out, 'w', newline='') as f:
    w = csv.writer(f); w.writerow(['muni_tax_code', 'property_class', 'parcels', 'land', 'improvement', 'net_value', 'dwellings_field_sum', 'records_with_dwellings'])
    for (cd, cl), a in sorted(agg.items()): w.writerow([cd, cl] + a)
print(year, 'records', n, 'bad/short', bad, 'groups', len(agg))
