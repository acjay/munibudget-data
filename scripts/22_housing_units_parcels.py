#!/usr/bin/env python3
"""housing_units_parcels: parcel counts by property class (MOD-IV 2021-2026, DLGS lirateables 2016-2022) + ACS housing units by structure type.
dwelling_units for assessment classes is NOT available as a reliable figure: the MOD-IV NO-OF-DWELLINGS field is 01/02 per record (not a unit count), so it is left blank (see docs/gaps.md).
ACS rows use property_class = 'ACS:<table line>' and year = last year of the 5-year period; they count housing units, not parcels."""
import pandas as pd
T = 'data/tidy'
r = pd.read_csv(f'{T}/ratables.csv', dtype={'muni_code': str})
p = r[r.property_class.isin(['1', '2', '3A', '3B', '4A', '4B', '4C']) & r.parcel_count.notna()].copy()
p = p.assign(parcels=p.parcel_count, dwelling_units=pd.NA)[['muni_code', 'year', 'property_class', 'parcels', 'dwelling_units', 'source_file', 'source_locator']]
d = pd.read_csv(f'{T}/demographics.csv', dtype={'muni_code': str})
a = d[d.measure.str.startswith('B25024_')].copy(); a['year'] = a.acs_period.str[-4:].astype(int)
a['property_class'] = 'ACS:' + a.measure.str.replace(r'^B25024_\d+ Units in Structure: ', 'units_in_structure ', regex=True).str.rstrip(':')
a = a.assign(parcels=pd.NA, dwelling_units=a.estimate)[['muni_code', 'year', 'property_class', 'parcels', 'dwelling_units', 'source_file', 'source_locator']]
a['source_locator'] = a.source_locator.astype(str)
out = pd.concat([p, a]).sort_values(['muni_code', 'year', 'property_class']); out.to_csv(f'{T}/housing_units_parcels.csv', index=False)
print(len(p), len(a), out.year.min(), out.year.max())
