#!/usr/bin/env python3
"""Grant-funded appropriations are not a column in the UFB; they are the difference between 'Total Appropriations by Service Type (Current Year)' (includes grant-funded)
and 'General Budget Appropriations' (excludes programs offset by revenues). Verified in Tier 1 budget PDFs: the gap equals FCOA 40-999 (see docs/spot-checks.md).
Adds rows basis='ufb_derived_grant_funded', is_grant_offset=True to muni_appropriations.csv (idempotent) and writes the grant check to data/interim/check_grants.csv."""
import pandas as pd
T = 'data/tidy'; ap = pd.read_csv(f'{T}/muni_appropriations.csv', dtype={'muni_code': str}); ap = ap[ap.basis != 'ufb_derived_grant_funded']
ap['is_grant_offset'] = ap.is_grant_offset.fillna(False)
a = ap[ap.basis == 'ufb_budget_by_service'].groupby(['muni_code', 'year', 'function']).amount.sum(); b = ap[ap.basis == 'ufb_general_budget'].groupby(['muni_code', 'year', 'function']).amount.sum()
d = (a - b).dropna().rename('amount').reset_index(); d = d[d.amount.abs() >= 0.005]
new = d.assign(basis='ufb_derived_grant_funded', line_label=d.function.str.replace('_', ' ') + ' (by-service minus general-budget)', object='', caps='', is_grant_offset=True,
               source_file='derived from muni_appropriations.csv bases ufb_budget_by_service and ufb_general_budget', source_locator='difference per function')
pd.concat([ap, new[ap.columns]]).to_csv(f'{T}/muni_appropriations.csv', index=False)
rv = pd.read_csv(f'{T}/muni_revenues.csv', dtype={'muni_code': str})
g1 = rv[(rv.basis == 'ufb_anticipated_budget') & (rv.category == 'grants_offset_by_appropriations')].groupby(['muni_code', 'year']).amount.sum().rename('grant_revenue')
g2 = new[new.function != 'total'].groupby(['muni_code', 'year']).amount.sum().rename('grant_funded_appropriations_derived')
g3 = new[new.function == 'total'].groupby(['muni_code', 'year']).amount.sum().rename('grant_total_row')
c = pd.concat([g1, g2, g3], axis=1).dropna(subset=['grant_revenue', 'grant_funded_appropriations_derived']); c['diff'] = c.grant_revenue - c.grant_funded_appropriations_derived
c.reset_index().to_csv('data/interim/check_grants.csv', index=False)
n = len(c); eq = (c['diff'].abs() <= 1).sum(); near = (c['diff'].abs() <= 0.05 * c.grant_revenue.abs().clip(lower=1)).sum()
print(f'{len(new)} derived rows; grant revenue vs derived grant-funded appropriations: {n} town-years, equal within $1: {eq}, within 5%: {near}')
print(c.groupby(level=1)['diff'].apply(lambda x: (x.abs() <= 1).mean()).round(2).to_dict())
