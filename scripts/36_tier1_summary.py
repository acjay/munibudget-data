#!/usr/bin/env python3
"""Tier 1 (or, with argument tier2, Tier 2) summary table for the report: equalized value per resident and class shares. Writes data/interim/tier1_summary.csv and prints markdown."""
import pandas as pd, sys
T2 = sys.argv[1:] == ['tier2']   # Tier 2 = the other Middlesex County municipalities (19)
T3 = sys.argv[1:] == ['tier3']   # Tier 3 = the 19 north-central peers (DLGS codes below)
T3CODES = ['2020','2003','2018','1806','2016','2011','2001','0712','0710','0711','0719','0713','0708','1404','1405','1417','0251','1114','1113']
T = 'data/tidy'; r = pd.read_csv(f'{T}/ratables.csv', dtype={'muni_code': str}); d = pd.read_csv(f'{T}/demographics.csv', dtype={'muni_code': str})
m = pd.read_csv(f'{T}/municipalities.csv', dtype=str); t1 = (m[m.county.str.lower().str.startswith('middlesex') & (m.tier != '1')] if T2 else m[m.muni_code.isin(T3CODES)] if T3 else m[m.tier == '1']).set_index('muni_code')
pop = d[d.measure.str.startswith('B01003_001') & (d.acs_period == '2020-2024')].set_index('muni_code').estimate
rows = []
for mc, x in t1.iterrows():
    for y in (2022, 2024, 2025):
        g = r[(r.muni_code == mc) & (r.year == y)]
        ev = g[g.property_class == 'equalized_value'].assessed_value.iloc[0]; nt = g[g.property_class == 'net_taxable'].assessed_value.iloc[0]
        c = g[g.property_class.isin(['1', '2', '3A', '3B', '4A', '4B', '4C']) & g.source_file.str.contains('modiv')].groupby('property_class').assessed_value.sum(); tot = c.sum()
        rows.append(dict(muni_code=mc, town=x['name'], year=y, equalized_value=ev, acs_pop_2020_2024=pop[mc], equalized_value_per_resident=ev / pop[mc], net_taxable=nt,
                         ratio=g[g.property_class == 'equalization_ratio'].assessed_value.iloc[0], share_class2_residential=c.get('2', 0) / tot, share_class4A_4B=(c.get('4A', 0) + c.get('4B', 0)) / tot, share_class4C=c.get('4C', 0) / tot,
                         share_class1_vacant=c.get('1', 0) / tot, share_class3A_3B_farm=(c.get('3A', 0) + c.get('3B', 0)) / tot, share_class4_total=(c.get('4A', 0) + c.get('4B', 0) + c.get('4C', 0)) / tot, taxable_class_total=tot))
o = pd.DataFrame(rows); o.to_csv('data/interim/tier2_summary.csv' if T2 else 'data/interim/tier3_summary.csv' if T3 else 'data/interim/tier1_summary.csv', index=False)
f = o.copy()
for c in [x for x in f.columns if x.startswith('share')]: f[c] = (f[c] * 100).round(1).astype(str) + '%'
for c in ['equalized_value', 'net_taxable', 'taxable_class_total']: f[c] = f[c].map('{:,.0f}'.format)
f['equalized_value_per_resident'] = f.equalized_value_per_resident.map('{:,.0f}'.format); f['acs_pop_2020_2024'] = f.acs_pop_2020_2024.map('{:,.0f}'.format)
print(f[f.year == 2024][['town', 'equalized_value', 'acs_pop_2020_2024', 'equalized_value_per_resident', 'share_class2_residential', 'share_class4A_4B', 'share_class4C', 'share_class1_vacant', 'share_class3A_3B_farm']].to_markdown(index=False))
print(o.pivot(index='town', columns='year', values='equalized_value_per_resident').round(0).to_markdown())
print(o.pivot(index='town', columns='year', values='ratio').to_markdown())
