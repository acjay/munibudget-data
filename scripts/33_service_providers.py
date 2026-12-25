#!/usr/bin/env python3
"""service_providers for Tier 1 towns, ONLY from what the collected sources state. Blank/absent = not established (see docs/gaps.md).
Sources used: Taxation Abstract of Ratables special-district list (fire / garbage / business improvement districts), levy components (library, county library),
school_districts.csv, UFB shared-service lines (amounts only; counterparty not in UFB)."""
import pandas as pd, re
T = 'data/tidy'; tier = pd.read_csv(f'{T}/municipalities.csv', dtype=str); tier = tier[tier.tier == '1']
l = pd.read_csv(f'{T}/tax_levies.csv', dtype={'muni_code': str}); sd = pd.read_csv(f'{T}/school_districts.csv', dtype=str).fillna('')
rv = pd.read_csv(f'{T}/muni_revenues.csv', dtype={'muni_code': str}); ap = pd.read_csv(f'{T}/muni_appropriations.csv', dtype={'muni_code': str})
rows = []
for _, m in tier.iterrows():
    mc = m.muni_code; ll = l[l.muni_code == mc]; yrs = sorted(ll.year.unique()); last = max(yrs)
    s = sd[sd.member_munis.str.contains(mc)]
    for _, x in s.iterrows():
        rows.append((mc, 'public school (K-12)', 'local school district' if x.membership_basis.startswith('district name') else 'school district', x['name'], 'local_school levy (tax_levies)',
                     f'school_districts.csv {x.district_code}', f'grades {x.grades}; member municipalities per source: {x.member_munis}'))
    for comp, label in (('library', 'municipal library tax levied in municipal budget (named library not stated in source)'), ('county_library', 'county library levy')):
        c = ll[ll.component == comp]
        if len(c): rows.append((mc, 'library', 'tax-levy line only', '', f'{comp} levy; {int(c.year.min())}-{int(c.year.max())}', c.source_file.iloc[-1], label))
    sp = ll[ll.component.str.contains(':')].copy()
    def kind_num(c):
        lab = re.sub(r'\bSo1\b', 'S01', c.split(':', 1)[1]); k = 'fire district' if c.startswith('fire_district') else ('garbage/solid waste district' if re.search(r'garb|solid|sanit', lab, re.I) else ('business improvement district' if re.search(r'busin|improv', lab, re.I) else 'special district'))
        n = re.search(r'(\d+)', lab); return k, int(n.group(1)) if n else -1
    kn = [kind_num(c) for c in sp.component]; sp['kind'] = [k for k, _ in kn]; sp['num'] = [n for _, n in kn]
    for (kind, num), g in sp.groupby(['kind', 'num']):
        svc = {'fire district': 'fire protection', 'garbage/solid waste district': 'garbage / solid waste collection', 'business improvement district': 'business improvement (special assessment district)'}.get(kind, 'special district service')
        nm = {'fire district': f'Fire District {num}', 'garbage/solid waste district': f'Garbage District G{num:02d}', 'business improvement district': f'Business/Special Improvement District S{num:02d}'}.get(kind, f'District {num}')
        labs = sorted(set(g.component.str.split(':', n=1).str[1].str.strip()))
        rows.append((mc, svc, kind, nm, f'special-district levy ({int(g.year.min())}-{int(g.year.max())})', g.source_file.iloc[-1], f'labels as printed in Taxation special-district list: {" | ".join(labs)}; years present {sorted(g.year.unique().tolist())}'))
    if not len(ll[ll.component.str.startswith('fire_district')]): rows.append((mc, 'fire protection', 'not established', '', '', 'tax_levies.csv', 'no fire-district levy appears in the Taxation special-district list for this town 2016-2026; provider NOT established from collected sources'))
    sh = ap[(ap.muni_code == mc) & (ap.year == ap[ap.muni_code == mc].year.max()) & (ap.function == 'shared_service_payments') & (ap.basis == 'ufb_budget_by_service')]
    if len(sh) and sh.amount.sum() > 0: rows.append((mc, 'shared services (various)', 'inter-local agreement(s)', '', 'municipal budget', sh.source_file.iloc[0], f'UFB shared-service appropriations {int(sh.year.iloc[0])}: ${sh.amount.sum():,.0f}; counterparty and service not identified in UFB (see adopted budget shared-service sheet)'))
out = pd.DataFrame(rows, columns=['muni_code', 'service', 'provider_type', 'provider_name', 'funded_by', 'source_file', 'notes'])
out.to_csv(f'{T}/service_providers.csv', index=False); print(out.groupby('muni_code').size().to_dict()); print(out[['muni_code', 'service', 'provider_type', 'provider_name']].to_string())
