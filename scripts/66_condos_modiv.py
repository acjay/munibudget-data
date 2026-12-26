#!/usr/bin/env python3
"""Item 7: condominium parcels (class 2) from MOD-IV, per covered town.
Usage: python3 -I scripts/66_condos_modiv.py <year> [a text file taken from that year's modiv-<year>.zip]
Fixed-width (1-based): COUNTY-DISTRICT 1-4, BLOCK 5-13, LOT 14-22, QUALIFIER 23-33, PROPERTY-LOCATION 59-83,
BUILDING-DESCRIPTION 84-98, PROPERTY-CLASS 56-58, NET-VALUE 439-447, NO-OF-DWELLINGS 351-352 (layout: MODIV Layout Descrip Re.pdf).
Method: a condo unit = class-2 record whose QUALIFIER is C and a unit number (the Taxation condo unit qualifier, e.g. C0001), or a town's own form of it (condominium_codes.py).
Buildings of 5+ units cannot be identified from MOD-IV alone (no building identifier); two proxies are reported:
 (a) complex proxy: units in a block/lot ("master lot") with >=5 condo units;
 (b) address proxy: units sharing the same street address text once any trailing unit designator is removed, with >=5 units.
Output: data/interim/munibudget/condos_<mc>.json"""
import os, sys, re, json, collections, io, zipfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from condominium_codes import is_condominium_code
from covered_towns import read_covered_towns

year = sys.argv[1]
path = sys.argv[2] if len(sys.argv) > 2 else f'data/raw/nj_taxation/modiv/modiv-{year}.zip'
TOWNS = {town.tax_code: town for town in read_covered_towns('.').values()}
d = {c: dict(c2=0, c2_val=0, condo=[], other_q=collections.Counter()) for c in TOWNS}


def tax_list_lines(path):
    """The lines of the MOD-IV tax lists of the towns' counties, from the state's zip or a text file taken from it."""
    if not path.endswith('.zip'):
        with open(path, encoding='latin-1') as file:
            yield from file
        return

    counties = {town.county for town in TOWNS.values()}
    with zipfile.ZipFile(path) as archive:
        for name in archive.namelist():
            if name.removesuffix('RE.txt') in counties:
                with archive.open(name) as file:
                    yield from io.TextIOWrapper(file, encoding='latin-1')


for ln in tax_list_lines(path):
    c = ln[0:4]
    if c not in d or ln[55:58].strip() != '2':
        continue
    t = d[c]; t['c2'] += 1
    try: v = int(ln[438:447])
    except ValueError: v = 0
    t['c2_val'] += v
    qu = ln[22:33].strip()
    if is_condominium_code(qu):
        t['condo'].append((ln[4:13].strip(), ln[13:22].strip(), qu, ln[58:83].strip(), ln[83:98].strip(), v))
    elif qu:
        t['other_q'][qu[:1]] += 1
def building_key(addr):
    a = re.sub(r'\s+', ' ', addr.upper()).strip()
    a = re.sub(r'\s+(UNIT|APT|#)\s*\S+$', '', a)
    a = re.sub(r'\s+[A-Z]?\d{1,4}[A-Z]?$', lambda m: '' if re.search(r'[A-Z]', a[:m.start()][-3:]) else m.group(0), a) if False else a
    return a
for c, t in d.items():
    mc = TOWNS[c].code
    rows = t['condo']
    n = len(rows); val = sum(r[5] for r in rows)
    lots = collections.Counter((r[0], r[1]) for r in rows)
    addr = collections.Counter((r[0], r[1], building_key(r[3])) for r in rows)
    cx5 = [k for k, v in lots.items() if v >= 5]
    ax5 = [k for k, v in addr.items() if v >= 5]
    lotset = set(cx5); aset = set(ax5)
    out = {
        'municipality': TOWNS[c].place, 'taxation_code': c, 'dlgs_code': mc, 'year': int(year),
        'source': {'file': f'data/raw/nj_taxation/modiv/modiv-{year}.zip', 'layout': 'data/raw/nj_taxation/modiv_layout/MODIV Layout Descrip Re.pdf',
                   'fields': 'COUNTY-DISTRICT 1-4, BLOCK 5-13, LOT 14-22, QUALIFIER 23-33, PROPERTY-CLASS 56-58, PROPERTY-LOCATION 59-83, BUILDING-DESCRIPTION 84-98, NET-VALUE 439-447'},
        'class2_parcels_all': t['c2'], 'class2_net_value_all': t['c2_val'],
        'condo_class2_parcels': n, 'condo_class2_net_value': val,
        'condo_share_of_class2_parcels': round(n / t['c2'], 4) if t['c2'] else None,
        'condo_share_of_class2_value': round(val / t['c2_val'], 4) if t['c2_val'] else None,
        'master_lots_with_condos': len(lots),
        'units_in_master_lots_with_5plus_condo_units': sum(v for k, v in lots.items() if k in lotset),
        'value_in_master_lots_with_5plus_condo_units': sum(r[5] for r in rows if (r[0], r[1]) in lotset),
        'units_sharing_a_street_address_with_5plus_units': sum(v for k, v in addr.items() if k in aset),
        'value_sharing_a_street_address_with_5plus_units': sum(r[5] for r in rows if (r[0], r[1], building_key(r[3])) in aset),
        'method': ('Condo unit = class-2 parcel whose qualifier is C followed by a unit number (e.g. C0001, C-012 or CA001). Net value = MOD-IV net (land + improvement) assessed value. '
                   'MOD-IV has no building identifier, so buildings of 5+ units cannot be counted directly. Two proxies: master lot with at least 5 condo units (an upper bound for building size: a complex of townhouse-style condos is counted although each building may hold fewer than 5 units), and units sharing the same property-location text with at least 5 units (a lower bound where addresses carry unit numbers).'),
        'qualifier_other_class2': dict(t['other_q']),
    }
    json.dump(out, open(f'data/interim/munibudget/condos_{mc}.json', 'w'), indent=1)
    print(TOWNS[c].place, year, 'class2', t['c2'], 'condo', n, 'value', val, 'lots', len(lots), '5+lot units', out['units_in_master_lots_with_5plus_condo_units'], '5+addr units', out['units_sharing_a_street_address_with_5plus_units'])
