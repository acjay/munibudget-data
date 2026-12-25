#!/usr/bin/env python3
"""Derive tidy muni_revenues, muni_appropriations, debt, pilots, muni_staffing from data/interim/ufb_long.csv (DLGS User-Friendly Budget Database).
All amounts nominal dollars as published. Category mappings: docs/category-mapping.md. Non-numeric cells ('No data', etc.) are dropped and counted in data/interim/ufb_coverage.csv."""
import pandas as pd, numpy as np, re
OUT = 'data/tidy'; INT = 'data/interim'
muni_codes = set(pd.read_csv(f'{OUT}/municipalities.csv', dtype=str).muni_code)
d = pd.read_csv(f'{INT}/ufb_long.csv', dtype={'muni_code': str, 'section': str, 'subsection': str, 'column': str}, low_memory=False)
d['section'] = d.section.fillna(''); d['subsection'] = d.subsection.fillna('')
d['num'] = pd.to_numeric(d['value'], errors='coerce')
cov = d.assign(isnum=d.num.notna()).groupby(['year', 'muni_code']).agg(cells=('value', 'size'), numeric=('isnum', 'sum')).reset_index()
cov['no_data'] = cov.numeric == 0
cov.to_csv(f'{INT}/ufb_coverage.csv', index=False)
print('munis in UFB with no numeric data by year:', cov[cov.no_data].groupby('year').size().to_dict())
orph = set(d.muni_code) - muni_codes; print('UFB codes not in municipalities:', sorted(orph)[:10])
d = d[d.muni_code.isin(muni_codes)]
src = 'dlgs/budgets/UFB Database - FINAL.xlsm'
lead = lambda s: int(re.match(r'(\d{4})', s).group(1)) if re.match(r'(\d{4})', s) else None
REV = {'Surplus': 'surplus_used', 'Local Revenue': 'local_revenues', 'State Aid (without offsetting appropriations)': 'state_aid', 'Uniform Construction Code Fees': 'local_revenues',
       'Shared Services Agreements': 'other', 'Additional Revenue Offset by Appropriations': 'grants_offset_by_appropriations', 'Public and Private Revenue': 'grants_offset_by_appropriations',
       'Other Special Items': 'other', 'Receipts from Delinquent Taxes': 'other', 'Local Tax for Municipal Purposes': 'share_of_property_tax', 'Minimum Library Tax': 'share_of_property_tax',
       'Open Space Levy Tax': 'share_of_property_tax', 'Arts and Cultural Levy Tax': 'share_of_property_tax', 'Addition to Local District School Tax': 'share_of_property_tax',
       'Deficit General Budget': 'other', 'Total': 'total'}
def revcat(c):
    for k, v in REV.items():
        if c.startswith(k[:30]): return v
    return 'other'
APP = {'General Government': 'general_government', 'Land-Use Administration': 'general_government', 'Uniform Construction Code': 'general_government', 'Insurance': 'insurance',
       'Public Safety': 'public_safety', 'Public Works': 'streets_sanitation_buildings', 'Health and Human Services': 'health_human_services', 'Parks and Recreation': 'parks_recreation',
       'Education (including Library': 'library_education', 'Unclassified': 'other', 'Utilities and Bulk Purchases': 'utilities', 'Landfill / Solid Waste Dispo': 'streets_sanitation_buildings',
       'Contingency': 'other', 'Statutory Expenditures': 'pension_social_security', 'Judgements': 'other', 'Shared Services': 'shared_service_payments', 'Court and Public Defender': 'general_government',
       'Capital': 'capital_improvement', 'Debt - Type 1 School': 'debt_service', 'Debt': 'debt_service', 'Deferred Charges': 'other', 'Reserve for Uncollected Taxe': 'reserve_uncollected_taxes',
       'Surplus General Budget': 'other', 'TOTAL APPROPRIATION': 'total', 'Total General Budget': 'total'}
def appcat(c):
    for k, v in APP.items():
        if c.startswith(k): return v
    return 'other'
rev_rows, app_rows = [], []
def basis_of(sub):
    s = sub
    if 'Realized Revenues (Actual)' in s: return 'ufb_realized_actual', lead(s)
    if 'Anticipated Revenues' in s: return 'ufb_anticipated_budget', lead(s)
    if 'General Budget Revenues' in s: return 'ufb_general_budget', lead(s)
    if 'Total Modified Appropriations' in s: return 'ufb_modified_prior_year', lead(s)
    if 'Total Appropriations by Service Type' in s: return 'ufb_budget_by_service', int(re.search(r'\((\d{4})\)|^(\d{4})', s).group(1) or re.search(r'^(\d{4})', s).group(1)) if re.search(r'\((\d{4})\)|^(\d{4})', s) else None
    if 'General Budget Appropriations' in s: return 'ufb_general_budget', lead(s)
    return None, None
R = d[d.section.isin(['Revenues', 'Expenditures']) & d.num.notna()].copy()
for r in R.itertuples():
    b, yr = basis_of(r.subsection)
    if b is None: continue
    if r.section == 'Revenues':
        rev_rows.append((r.muni_code, yr, b, r.column, revcat(r.column), r.num, src, r.source_locator))
    else:
        app_rows.append((r.muni_code, yr, b, r.column, appcat(r.column), '', '', '', r.num, src, r.source_locator))
rev = pd.DataFrame(rev_rows, columns=['muni_code', 'year', 'basis', 'line_label', 'category', 'amount', 'source_file', 'source_locator'])
app = pd.DataFrame(app_rows, columns=['muni_code', 'year', 'basis', 'line_label', 'function', 'object', 'caps', 'is_grant_offset', 'amount', 'source_file', 'source_locator'])
rev.sort_values(['muni_code', 'year', 'basis']).to_csv(f'{OUT}/muni_revenues.csv', index=False); app.sort_values(['muni_code', 'year', 'basis']).to_csv(f'{OUT}/muni_appropriations.csv', index=False)
print('revenues', len(rev), 'appropriations', len(app), rev.groupby(['basis']).year.agg(['min', 'max']).to_dict('index'))
# ---------- debt ----------
dd = d[(d.section == 'Debt') & d.num.notna()].copy(); rows = []
piv = {}
for r in dd.itertuples():
    piv.setdefault((r.muni_code, r.year), {})[(r.subsection, r.column)] = (r.num, r.source_locator)
def g(m, sub, col):
    for (s, c), v in m.items():
        if s == sub and c.startswith(col): return v
    return (np.nan, '')
for (mc, y), m in sorted(piv.items()):
    gd, gl = g(m, 'Gross Debt', 'Gross Debt'); nd, nl = g(m, 'Net Debt', 'Net Debt'); pct, pl = g(m, 'Net Debt', 'Net Debt as %'); ds, dl = g(m, 'Debt Service', 'CY Budget Debt Pmt')
    tp, _ = g(m, 'Debt Service', 'Total Principal'); ti, _ = g(m, 'Debt Service', 'Total Interest'); avg, _ = g(m, 'Net Debt', '3 Yr. Average')
    rows.append((mc, 'municipality', y, gd, nd, np.nan, ds, pct, avg, tp, ti, src, f'{gl}; {nl}; {pl}; {dl}'))
debt = pd.DataFrame(rows, columns=['muni_code', 'entity', 'year', 'gross_debt', 'net_debt', 'statutory_limit_pct', 'annual_debt_service', 'net_debt_pct_of_3yr_avg_equalized_valuation', 'three_yr_avg_equalized_valuation', 'total_principal_outstanding_service', 'total_interest_service', 'source_file', 'source_locator'])
debt.to_csv(f'{OUT}/debt.csv', index=False); print('debt', len(debt))
# ---------- pilots / long-term exemptions ----------
pr = d[d.section.str.startswith("Prior Budget Year") & d.num.notna()].copy()
pr['measure'] = pr.subsection.map(lambda s: 'parcels' if s.startswith('Number of Parcels') else 'pilot_billing' if s.startswith('PILOT Billing') else 'assessed_value' if s.startswith('Assessed Value') else 'taxes_if_billed_full' if s.startswith('Taxes if Billing') else None)
pr = pr.dropna(subset=['measure'])
pv = pr.pivot_table(index=['muni_code', 'year', 'column'], columns='measure', values='num', aggfunc='first').reset_index()
loc = pr.groupby(['muni_code', 'year', 'column']).source_locator.first().reset_index()
pv = pv.merge(loc, on=['muni_code', 'year', 'column'])
pil = pd.DataFrame({'muni_code': pv.muni_code, 'year': pv.year - 1, 'project_or_property': pv['column'] + ' (exemption/abatement category; aggregate, not per-project)', 'amount': pv.get('pilot_billing'), 'county_share': np.nan,
                    'parcels': pv.get('parcels'), 'assessed_value': pv.get('assessed_value'), 'taxes_if_billed_at_full_rate': pv.get('taxes_if_billed_full'), 'ufb_year': pv.year, 'source_file': src, 'source_locator': pv.source_locator})
tot = d[(d.section.str.startswith('Long-Term')) & d.num.notna()]
tp = tot.pivot_table(index=['muni_code', 'year'], columns='column', values='num', aggfunc='first').reset_index()
tl = tot.groupby(['muni_code', 'year']).source_locator.first().reset_index(); tp = tp.merge(tl, on=['muni_code', 'year'])
rows = []
for r in tp.itertuples(index=False):
    r = r._asdict() if hasattr(r, '_asdict') else r
pil_tot = pd.DataFrame({'muni_code': tp.muni_code, 'year': tp.year - 1, 'project_or_property': 'TOTAL: all long-term exemptions/PILOTs (town-level)', 'amount': tp.get('PY PILOT Billing'), 'county_share': np.nan,
                        'parcels': np.nan, 'assessed_value': tp.get('PY Exempt AV'), 'taxes_if_billed_at_full_rate': tp.get('PY Taxes if Billed at Full Rate'), 'ufb_year': tp.year, 'source_file': src, 'source_locator': tp.source_locator})
pil = pd.concat([pil_tot, pil], ignore_index=True).sort_values(['muni_code', 'year', 'project_or_property'])
pil.to_csv(f'{OUT}/pilots.csv', index=False); print('pilots', len(pil), list(tp.columns)[:12])
# ---------- staffing (optional) ----------
st = d[(d.section == 'Employees and Personnel Costs') & d.num.notna() & (d['column'].str.startswith(('TOTAL FT', 'TOTAL PT', 'Total Full', 'Total Part', 'Total Personnel', 'Total Base', 'Total Overtime', 'Total Pension', 'Total Health', 'Total Employment',
      'Pol. Off. # of Full', 'Pol. Off. Total', 'FF # of Full', 'FF Total')))]
stf = pd.DataFrame({'muni_code': st.muni_code, 'year': st.year, 'measure': st.subsection + ' | ' + st['column'], 'value': st.num, 'source_file': src, 'source_locator': st.source_locator})
stf.to_csv(f'{OUT}/muni_staffing.csv', index=False); print('staffing', len(stf))
