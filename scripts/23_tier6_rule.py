#!/usr/bin/env python3
"""Tier 6 shore/tourist rule from the brief: ACS housing units 'for seasonal, recreational, or occasional use' (B25004_006) > 20% of all housing units (B25002_001).
Uses the latest ACS 5-year period (2020-2024). Writes data/tidy/tier6_candidates.csv (all towns with the share) and prints the list. The 'large beach-fee / tourist revenue' clause of the rule is NOT applied (needs budget review)."""
import pandas as pd
T = 'data/tidy'; d = pd.read_csv(f'{T}/demographics.csv', dtype={'muni_code': str}); m = pd.read_csv(f'{T}/municipalities.csv', dtype=str).set_index('muni_code')
x = d[d.acs_period == '2020-2024']
tot = x[x.measure.str.startswith('B25002_001')].set_index('muni_code').estimate; sea = x[x.measure.str.startswith('B25004_006')].set_index('muni_code').estimate
o = pd.DataFrame({'housing_units': tot, 'seasonal_units': sea}); o['seasonal_share'] = o.seasonal_units / o.housing_units
o['name'] = m.name; o['county'] = m.county; o['tier6_by_acs_rule'] = o.seasonal_share > 0.20
o.reset_index().to_csv(f'{T}/tier6_candidates.csv', index=False)
t6 = o[o.tier6_by_acs_rule].sort_values('seasonal_share', ascending=False); print(len(t6), 'towns above 20%;', 'no ACS value:', int(o.seasonal_share.isna().sum()))
print(t6[['name', 'county', 'seasonal_share']].assign(seasonal_share=lambda v: (v.seasonal_share * 100).round(1)).to_string())
