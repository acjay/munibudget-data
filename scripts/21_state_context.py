#!/usr/bin/env python3
"""state_context: statewide aggregates DERIVED by summing municipal/district tidy tables (not independently published figures).
Each row states how many municipalities contributed (n) so partial-coverage years (e.g. 2026 without Essex/Monmouth) are visible."""
import pandas as pd, numpy as np
OUT = 'data/tidy'; rows = []
r = pd.read_csv(f'{OUT}/ratables.csv', dtype={'muni_code': str}); l = pd.read_csv(f'{OUT}/tax_levies.csv', dtype={'muni_code': str})
for m in ('net_taxable', 'equalized_value'):
    g = r[r.property_class == m].groupby('year').agg(v=('assessed_value', 'sum'), n=('muni_code', 'nunique'))
    for y, x in g.iterrows(): rows.append((y, f'sum_of_municipalities:{m}_usd (n={int(x.n)})', x.v, 'derived: sum over ratables.csv'))
lv = l[~l.component.str.contains(':')].groupby(['year', 'component']).agg(v=('levy', 'sum'), n=('muni_code', 'nunique'))
for (y, c), x in lv.iterrows(): rows.append((y, f'sum_of_municipalities:levy_{c}_usd (n={int(x.n)})', x.v, 'derived: sum over tax_levies.csv'))
sa = pd.read_csv(f'{OUT}/muni_state_aid.csv', dtype={'muni_code': str}); g = sa.groupby(['year', 'aid_type']).agg(v=('amount', 'sum'), n=('muni_code', 'nunique'))
for (y, t), x in g.iterrows(): rows.append((y, f'sum_of_municipalities:state_aid_offset_{t}_usd (n={int(x.n)})', x.v, 'derived: sum over muni_state_aid.csv'))
d = pd.read_csv(f'{OUT}/demographics.csv', dtype={'muni_code': str}); p = d[d.measure.str.startswith('B01003_001')]
for per, x in p.groupby('acs_period'): rows.append((int(per[-4:]), f'sum_of_municipalities:acs_total_population_5yr {per} (n={x.muni_code.nunique()})', x.estimate.sum(), 'derived: sum over demographics.csv (ACS 5-year)'))
f = pd.read_csv(f'{OUT}/school_finance.csv', dtype={'district_code': str}); g = f[f.measure == 'state_aid_k12:Total K-12 Aid'].groupby('year').agg(v=('value', 'sum'), n=('district_code', 'nunique'))
for y, x in g.iterrows(): rows.append((y, f'sum_of_districts:state_aid_k12_total_usd (n={int(x.n)})', x.v, 'derived: sum over school_finance.csv (district details exclude debt service aid)'))
out = pd.DataFrame(rows, columns=['year', 'measure', 'value', 'source_note']); out['source_file'] = 'data/tidy (derived)'; out['source_locator'] = out.source_note
out.drop(columns='source_note').sort_values(['year', 'measure']).to_csv(f'{OUT}/state_context.csv', index=False); print(len(out))
