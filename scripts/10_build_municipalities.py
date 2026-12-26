#!/usr/bin/env python3
"""Build data/tidy/municipalities.csv: muni_code (DLGS 4-digit), tax_cd_code (Taxation C/D), census_geoid, name, county, form, land_area_sq_mi, latitude, longitude, tier.
Sources: DLGS Muniinfo Crosswalk (names/codes), Taxation 2024 Abstract of Ratables (C/D codes), Census 2024 Gazetteer county subdivisions (GEOID, ALAND_SQMI).
Join keys: county + normalized name. Unmatched rows are printed and written to data/interim/municipalities_unmatched.csv."""
import pandas as pd, glob, re, os, warnings, sys
warnings.filterwarnings('ignore')
RAW = 'data/raw'
COUNTY_FIPS = {'Atlantic':'001','Bergen':'003','Burlington':'005','Camden':'007','Cape May':'009','Cumberland':'011','Essex':'013','Gloucester':'015','Hudson':'017','Hunterdon':'019','Mercer':'021','Middlesex':'023','Monmouth':'025','Morris':'027','Ocean':'029','Passaic':'031','Salem':'033','Somerset':'035','Sussex':'037','Union':'039','Warren':'041'}
TIER1 = {'1210':1,'1205':1,'1225':1,'1207':1,'1222':1,'1217':1}   # DLGS codes (brief)
SUF = {'boro':'borough','twp':'township'}
def norm(s):
    s = str(s).lower().strip().replace('.', '').replace('-', ' ')
    s = re.sub(r'\s+', ' ', s)
    s = re.sub(r'\bst\b', 'saint', s); s = re.sub(r'\bmt\b', 'mount', s)
    w = s.split(' ')
    w = [SUF.get(x, x) for x in w]
    s = ' '.join(w)
    s = re.sub(r'\b(city|borough|township|town|village)\s+\1$', r'\1', s)   # 'OCEAN CITY CITY'
    return s
def stem(s):
    return re.sub(r'\s+(city|borough|township|town|village)$', '', norm(s))
cw = pd.read_excel(f'{RAW}/dlgs/budgets/Muniinfo_sheets_2026.xlsx', sheet_name='Crosswalk', header=None, dtype=str).iloc[2:]
cw = cw.rename(columns={2:'muni_code', 3:'name', 4:'county'})[['muni_code','name','county']].dropna().copy()
cw['county'] = cw.county.str.strip(); cw['name'] = cw.name.str.strip()
rows = []
for f in sorted(glob.glob(f'{RAW}/nj_taxation/abstract_of_ratables/*2024.xlsx')):
    d = pd.read_excel(f, header=None, dtype=str)
    cty = os.path.basename(f)[:-9]
    for i, r in d.iloc[5:].iterrows():
        try: rows.append((cty, '%04d' % int(float(r[0])), str(r[1]).strip(), os.path.basename(f), f'row {i+1}'))
        except (ValueError, TypeError): pass
tx = pd.DataFrame(rows, columns=['ctyfile','tax_cd_code','tx_name','tx_file','tx_loc'])
tx['county'] = tx.tax_cd_code.str[:2].map({'%02d' % (int(v)//1*0 + (i*2+1)) if False else None: None}) if False else None
# county from code prefix: DLGS/Taxation prefix 01..21 = counties alphabetically
pref = {'%02d' % (i+1): c for i, c in enumerate(COUNTY_FIPS)}
tx['county'] = tx.tax_cd_code.str[:2].map(pref)
cw['key'] = cw.county + '|' + cw.name.map(norm); tx['key'] = tx.county + '|' + tx.tx_name.map(norm)
m = cw.merge(tx[['key','tax_cd_code','tx_name','tx_file','tx_loc']], on='key', how='left')
un = m[m.tax_cd_code.isna()]
if len(un):   # fallback: stem match within county
    tx2 = tx.assign(skey=tx.county + '|' + tx.tx_name.map(stem)); cw2 = cw.assign(skey=cw.county + '|' + cw.name.map(stem))
    fb = cw2.merge(tx2[['skey','tax_cd_code','tx_name','tx_file','tx_loc']], on='skey', how='left')
    fb = fb[fb.muni_code.isin(un.muni_code)].drop_duplicates('muni_code', keep=False)
    for c in ['tax_cd_code','tx_name','tx_file','tx_loc']:
        m.loc[m.muni_code.isin(fb.muni_code), c] = m.muni_code.map(fb.set_index('muni_code')[c])
import difflib
def fuzzy_fill(m, other, okey, ocols, mkey_col, label, cutoff=0.75):
    # for rows of m still missing ocols[0], pick best fuzzy match of normalized name within same county; printed for review
    used = set(m[ocols[0]].dropna())
    for idx in m[m[ocols[0]].isna()].index:
        cty = m.at[idx, 'county']; nm = norm(m.at[idx, 'name'])
        cand = other[(other.county == cty) & (~other[ocols[0]].isin(used))]
        names = {norm(n): i for i, n in zip(cand.index, cand[okey])}
        hit = difflib.get_close_matches(nm, list(names), n=1, cutoff=cutoff)
        if hit:
            r = cand.loc[names[hit[0]]]
            for c in ocols: m.at[idx, c] = r[c]
            used.add(r[ocols[0]]); print(f'FUZZY[{label}] {cty}: {m.at[idx,"name"]!r} -> {r[okey]!r}')
    return m
m = m.drop_duplicates('muni_code', keep='first').reset_index(drop=True)
m = fuzzy_fill(m, tx, 'tx_name', ['tax_cd_code','tx_name','tx_file','tx_loc'], 'name', 'taxation')
g = pd.read_csv(f'{RAW}/census_gazetteer/2024_gaz_cousubs_34.txt', sep='\t', dtype=str)
g.columns = [c.strip() for c in g.columns]
g = g[g.NAME != 'County subdivisions not defined'].copy()
cf = {v: k for k, v in COUNTY_FIPS.items()}
g['county'] = g.GEOID.str[2:5].map(cf); g['key'] = g.county + '|' + g.NAME.map(norm); g['skey'] = g.county + '|' + g.NAME.map(stem)
m['skey'] = m.county + '|' + m.name.map(stem)
m = m.merge(g[['key','GEOID','ALAND_SQMI']], on='key', how='left')
miss = m.GEOID.isna()
gs = g.drop_duplicates('skey', keep=False).set_index('skey')
for idx in m[miss].index:
    k = m.at[idx, 'skey']
    if k in gs.index: m.at[idx, 'GEOID'] = gs.at[k, 'GEOID']; m.at[idx, 'ALAND_SQMI'] = gs.at[k, 'ALAND_SQMI']
m = m.drop_duplicates('muni_code', keep='first').reset_index(drop=True)
m = m.rename(columns={'GEOID':'GEOID'})
g2 = g.rename(columns={'NAME':'gname'})[['county','gname','GEOID','ALAND_SQMI']]
m = fuzzy_fill(m, g2, 'gname', ['GEOID','ALAND_SQMI'], 'name', 'census', cutoff=0.7)
# Documented manual overrides (verified by hand; see docs/sources.md "code quirks")
OVR = {  # muni_code: (tax_cd_code, GEOID or None, reason)
 '1922': ('1922', None, 'Taxation 2023-25 Sussex files mislabel 1922-1924 as Stillwater/Sussex; 2020-22 and 2026 files and DLGS 22abstract label them Vernon/Walpack/Wantage'),
 '1923': ('1923', None, 'same'), '1924': ('1924', None, 'same'),
 '1112': ('1112', None, 'Robbinsville Township was Washington Township (Mercer) until 2007; Taxation still labels it Washington Twp'),
 '1402': ('1402', None, 'Taxation labels Boonton Township as Boontown Twp (typo)'),
 '0717': ('0717', '3401313045', 'Taxation label Orange City Twp; Census name City of Orange township'),
}
for k, (tc, geo, why) in OVR.items():
    i = m.index[m.muni_code == k][0]
    m.at[i, 'tax_cd_code'] = tc
    if geo: m.at[i, 'GEOID'] = geo; m.at[i, 'ALAND_SQMI'] = g[g.GEOID == geo].ALAND_SQMI.iloc[0]
    print('OVERRIDE', k, m.at[i, 'name'], '->', tc, '|', why)
# Slips in the DLGS list's names: a doubled "City", a misspelling, or the wrong type of municipality. Each correction agrees with both the
# Census Gazetteer and the Division of Taxation, except Essex Fells: Taxation lists it as a township too, but the Census and the borough's own
# website call it a borough. Applied after the joins above, which match on the names as listed.
NAME_FIXES = {  # muni_code: (as listed, corrected)
 '0113': ('Hammonton Township', 'Hammonton Town'), '0115': ('Longport City', 'Longport Borough'), '0117': ('Mullica City', 'Mullica Township'),
 '0319': ('Maple Shade Borough', 'Maple Shade Township'), '0414': ('Gloucester City City', 'Gloucester City'), '0419': ('Hi-nella Borough', 'Hi-Nella Borough'),
 '0425': ('Mount Ephrain Borough', 'Mount Ephraim Borough'), '0508': ('Ocean City City', 'Ocean City'), '0605': ('Fairfield Borough', 'Fairfield Township'),
 '0707': ('Fairfield Borough', 'Fairfield Township'), '0711': ('Maplewood Township.', 'Maplewood Township'), '0906': ('Jersey City City', 'Jersey City'),
 '0910': ('Union City City', 'Union City'), '0706': ('Essex Fells Township', 'Essex Fells Borough')}
for k, (listed, corrected) in NAME_FIXES.items():
    i = m.index[m.muni_code == k][0]
    if m.at[i, 'name'] != listed: sys.exit(f'{k} is no longer listed as {listed!r}: remove its correction from NAME_FIXES')
    m.at[i, 'name'] = corrected
# The Gazetteer's internal point for each town, in degrees: a representative point inside its boundary. Looked up by GEOID, as published.
points = g.set_index('GEOID')[['INTPTLAT', 'INTPTLONG']].apply(lambda column: column.str.strip())
out = pd.DataFrame({'muni_code': m.muni_code, 'tax_cd_code': m.tax_cd_code, 'census_geoid': m.GEOID, 'name': m.name, 'county': m.county,
                    'form': '', 'land_area_sq_mi': m.ALAND_SQMI, 'latitude': m.GEOID.map(points.INTPTLAT), 'longitude': m.GEOID.map(points.INTPTLONG), 'tier': m.muni_code.map(TIER1).fillna('').astype(str).str.replace('.0','',regex=False),
                    'source_file': 'dlgs/budgets/Muniinfo_sheets_2026.xlsx; nj_taxation/abstract_of_ratables/*2024.xlsx; census_gazetteer/2024_gaz_cousubs_34.txt',
                    'source_locator': 'Crosswalk sheet (code,name,county); Abstract col A/B by county+name; Gazetteer GEOID/ALAND_SQMI/INTPTLAT/INTPTLONG by county FIPS+name'})
out = out.sort_values('muni_code'); os.makedirs('data/tidy', exist_ok=True)
out.to_csv('data/tidy/municipalities.csv', index=False)
bad = out[out.tax_cd_code.isna() | out.census_geoid.isna()]
os.makedirs('data/interim', exist_ok=True); bad.to_csv('data/interim/municipalities_unmatched.csv', index=False)
print(len(out), 'municipalities;', out.tax_cd_code.isna().sum(), 'without tax code;', out.census_geoid.isna().sum(), 'without GEOID;', out.muni_code.duplicated().sum(), 'dup muni_code;', out.tax_cd_code.duplicated().sum()-out.tax_cd_code.isna().sum(), 'dup tax')
print(bad[['muni_code','name','county','tax_cd_code','census_geoid']].to_string())
print(out[out.tier=='1'][['muni_code','tax_cd_code','census_geoid','name','county','land_area_sq_mi']].to_string())
