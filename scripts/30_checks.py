#!/usr/bin/env python3
"""Consistency checks required by the brief. Writes docs/checks.md (machine-generated) and data/interim/check_*.csv."""
import pandas as pd, numpy as np, glob
T = 'data/tidy'; I = 'data/interim'; out = []
def P(s=''): print(s); out.append(s)
mun = pd.read_csv(f'{T}/municipalities.csv', dtype=str); codes = set(mun.muni_code)
r = pd.read_csv(f'{T}/ratables.csv', dtype={'muni_code': str}); l = pd.read_csv(f'{T}/tax_levies.csv', dtype={'muni_code': str})
P('# Automated checks (scripts/30_checks.py)\n')
# 1 ratables classes vs net taxable
nt = r[r.property_class == 'net_taxable'].groupby(['muni_code', 'year']).assessed_value.first().rename('net_taxable')
cl = r[r.property_class.isin(['1', '2', '3A', '3B', '4A', '4B', '4C'])]
res = []
for src, g in cl.groupby(cl.source_file.str.contains('modiv')):
    s = g.groupby(['muni_code', 'year']).assessed_value.sum().rename('class_sum').reset_index().merge(nt.reset_index(), on=['muni_code', 'year'])
    s['pct'] = (s.class_sum / s.net_taxable - 1) * 100; s['source'] = 'MOD-IV' if src else 'DLGS lirateables'; res.append(s)
c1 = pd.concat(res); c1['off'] = c1.pct.abs() > 1
c1[c1.off].sort_values('pct').to_csv(f'{I}/check_class_sum_offenders.csv', index=False)
P('## 1. Taxable class values sum to net taxable value (tolerance 1%)')
P(pd.DataFrame({'rows': c1.groupby(['source', 'year']).size(), 'beyond_1pct': c1.groupby(['source', 'year']).off.sum(), 'median_pct_diff': c1.groupby(['source', 'year']).pct.median().round(3)}).to_markdown()); 
P('\nTier 1 towns beyond 1%: ' + (', '.join(f'{a}/{b}/{s}: {p:.2f}%' for a, b, s, p in c1[c1.off & c1.muni_code.isin(mun[mun.tier == '1'].muni_code)][['muni_code', 'year', 'source', 'pct']].values) or 'none'))
# 2 rate x net taxable vs levy
tg = l[l.component == 'total_general'][['muni_code', 'year', 'rate', 'levy']].merge(nt.reset_index(), on=['muni_code', 'year'])
tg['calc'] = tg.rate / 100 * tg.net_taxable; tg['pct'] = (tg.calc / tg.levy - 1) * 100; tg['off'] = tg.pct.abs() > 1
tg[tg.off].to_csv(f'{I}/check_rate_levy_offenders.csv', index=False)
P('\n## 2. Published general rate x net taxable ~ published total levy (tolerance 1%)')
P(pd.DataFrame({'rows': tg.groupby('year').size(), 'beyond_1pct': tg.groupby('year').off.sum(), 'median_pct_diff': tg.groupby('year').pct.median().round(3)}).to_markdown())
P('\nTier 1 beyond 1%: ' + (', '.join(f'{a}/{b}: {p:.2f}%' for a, b, p in tg[tg.off & tg.muni_code.isin(mun[mun.tier == '1'].muni_code)][['muni_code', 'year', 'pct']].values) or 'none'))
# 3 components sum to total levy
comp = l[~l.component.str.contains(':') & ~l.component.isin(['total_general'])].groupby(['muni_code', 'year']).levy.sum().rename('sum').reset_index().merge(l[l.component == 'total_general'][['muni_code', 'year', 'levy']], on=['muni_code', 'year'])
comp['pct'] = (comp['sum'] / comp.levy - 1) * 100; bad = comp[comp.pct.abs() > 0.2]
P(f'\n## 3. Levy components sum to total levy (0.2%)\n{len(comp)} town-years checked, {len(bad)} beyond tolerance' + ('' if bad.empty else ': ' + ', '.join(f'{a}/{b} {p:.2f}%' for a, b, p in bad[['muni_code', 'year', 'pct']].values)))
# 3b: rates sum to general rate
l2 = l[~l.component.str.contains(':') & ~l.component.isin(['total_general'])].groupby(['muni_code', 'year']).rate.sum().rename('rsum').reset_index().merge(l[l.component == 'total_general'][['muni_code', 'year', 'rate']], on=['muni_code', 'year'])
l2['d'] = (l2.rsum - l2.rate).abs(); P(f'Component rates sum to published general rate within 0.005: {(l2.d <= 0.005).mean()*100:.1f}% of {len(l2)}; beyond 0.02: {(l2.d > 0.02).sum()} (published rates are rounded to 3 decimals and component rates are computed, so small gaps are expected)')
# 4 UFB: revenues = appropriations
rv = pd.read_csv(f'{T}/muni_revenues.csv', dtype={'muni_code': str}); ap = pd.read_csv(f'{T}/muni_appropriations.csv', dtype={'muni_code': str})
a = rv[(rv.basis == 'ufb_anticipated_budget') & (rv.category == 'total')].groupby(['muni_code', 'year']).amount.sum().rename('rev')
b = ap[(ap.basis == 'ufb_budget_by_service') & (ap.function == 'total')].groupby(['muni_code', 'year']).amount.sum().rename('app')
j = pd.concat([a, b], axis=1).dropna(); j['diff'] = j.rev - j.app; j['off'] = j['diff'].abs() > 1
j.reset_index()[j.reset_index().off].to_csv(f'{I}/check_ufb_rev_vs_app_offenders.csv', index=False)
P('\n## 4. UFB anticipated revenues total = appropriations by service total (tolerance $1)')
P(pd.DataFrame({'town_years': j.groupby('year').size(), 'unequal': j.groupby('year').off.sum()}).to_markdown())
tt = j.reset_index(); tt = tt[tt.muni_code.isin(mun[mun.tier == '1'].muni_code)]
P('\nTier 1 town-years unequal: ' + (', '.join(f'{a}/{b}: {d:,.2f}' for a, b, d in tt[tt.off][['muni_code', 'year', 'diff']].values) or 'none'))
# 5 spending outside the general budget (run scripts/35 first)
og = pd.read_csv(f'{I}/check_outside_general_budget.csv', dtype={'muni_code': str}); og['paid'] = og.other_fund_revenue + og.grant_revenue
near = (og.outside_general_budget - og.paid).abs() <= 0.05 * og.outside_general_budget.abs().clip(lower=1000)
P('\n## 5. Spending outside the general budget vs the revenue that pays for it\nSpending outside the general budget = by-service appropriations minus general-budget appropriations (scripts/35): grants, open space, trust funds and utilities together. The revenue is the other funds\' anticipated revenue plus the grants, which the form counts inside general-budget revenue.')
P(f'{len(og)} town-years. All together: ${og.outside_general_budget.sum()/1e9:.2f} billion of spending, ${og.other_fund_revenue.sum()/1e9:.2f} billion of other funds\' revenue and ${og.grant_revenue.sum()/1e9:.2f} billion of grants. Within 5% in {near.sum()} town-years ({near.mean()*100:.0f}%).')
P('Towns do not all fill in the form the same way: in the 2024 budget of Piscataway (1217), for example, the grants column is empty and the grants are in the general budget. So this spending cannot be split into grants and other funds, and must not be shown as grants.')
# 6 orphans
sd = pd.read_csv(f'{T}/school_districts.csv', dtype=str); dem = pd.read_csv(f'{T}/demographics.csv', dtype={'muni_code': str}, usecols=['muni_code'])
P('\n## 6. Join orphans')
for nm, df in (('ratables', r), ('tax_levies', l), ('muni_revenues', rv), ('muni_appropriations', ap), ('demographics', dem), ('avg_residential_bill', pd.read_csv(f'{T}/avg_residential_bill.csv', dtype={'muni_code': str}))):
    o = sorted(set(df.muni_code) - codes); P(f'- {nm}: {len(o)} muni_codes not in municipalities.csv {o[:6]}')
import re
mm = set(); [mm.update(re.sub(r'\([^)]*\)', '', y).strip() for y in re.split(r'[;|,]', str(x))) for x in sd.member_munis.dropna()]; mm.discard('')
P(f'- school_districts.member_munis: {len(mm - codes)} not in municipalities {sorted(mm - codes)[:6]}')
sf = pd.read_csv(f'{T}/school_finance.csv', dtype={'district_code': str}, usecols=['district_code']); so = pd.read_csv(f'{T}/school_outcomes_2024.csv', dtype={'district_code': str}, usecols=['district_code'])
P(f'- school_finance districts not in school_districts: {len(set(sf.district_code) - set(sd.district_code))}; school_outcomes_2024: {len(set(so.district_code) - set(sd.district_code))}')
P(f'- Tier 1 districts present: ' + ', '.join(f'{c}={c in set(sd.district_code)}' for c in ['233120', '231290', '235850', '232150', '234910', '234130']))
# 7 Tier 1 budget PDFs vs tidy tables
kf = pd.read_csv(f'{T}/budget_pdf_key_figures.csv', dtype={'muni_code': str}); kf = kf.drop_duplicates(['muni_code', 'year', 'measure'], keep='first')
w = kf.pivot_table(index=['muni_code', 'year'], columns='measure', values='amount', aggfunc='first').reset_index()
ufr = rv[(rv.basis == 'ufb_general_budget') & (rv.category == 'total')].groupby(['muni_code', 'year']).amount.sum().rename('ufb_gen_rev')
ufa = ap[(ap.basis == 'ufb_general_budget') & (ap.function == 'total')].groupby(['muni_code', 'year']).amount.sum().rename('ufb_gen_app')
lv = l.pivot_table(index=['muni_code', 'year'], columns='component', values='levy', aggfunc='sum')
w = w.merge(ufr.reset_index(), how='left').merge(ufa.reset_index(), how='left').merge(lv[['municipal', 'library']].reset_index(), how='left')
w['rev_eq_app_in_pdf'] = (w.total_general_revenues - w.total_general_appropriations).abs() < 1
w['pdf_rev_vs_ufb'] = w.total_general_revenues - w.ufb_gen_rev; w['pdf_app_vs_ufb'] = w.total_general_appropriations - w.ufb_gen_app
w['local_tax_vs_taxation_municipal'] = w.local_tax_municipal_purposes - w.municipal
w['raised_vs_taxation_municipal_plus_library'] = w.amount_to_be_raised_by_taxes_municipal_budget - (w.municipal.fillna(0) + w.library.fillna(0))
w['grant_rev_minus_grant_app'] = w.revenue_public_private_offset_by_appropriations - w.appropriations_public_private_offset_by_revenues
w.to_csv(f'{I}/check_tier1_budget_pdf_vs_tidy.csv', index=False)
P('\n## 7. Tier 1 adopted-budget PDFs vs tidy tables (data/interim/check_tier1_budget_pdf_vs_tidy.csv)')
cols = ['muni_code', 'year', 'rev_eq_app_in_pdf', 'pdf_rev_vs_ufb', 'local_tax_vs_taxation_municipal', 'raised_vs_taxation_municipal_plus_library', 'grant_rev_minus_grant_app']
P(w[cols].round(2).to_markdown(index=False))
open('docs/checks.md', 'w').write('\n'.join(out) + '\n')
