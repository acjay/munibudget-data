#!/usr/bin/env python3
"""Item 8 (debt): Annual Debt Statement summary table (gross debt, deduction, net debt by category) and the equalized valuation basis.
Usage: python3 -I scripts/68_ads_summary.py <out.json> <name>=<pdf path under data/raw> ...
Every figure is copied from the printed summary table; nothing is derived. Blank cells are null."""
import sys, re, json, subprocess, os
out = sys.argv[1]
LABELS = [('school_local', r'Total Bonds and Notes for Local\s+School\s+Purposes'),
          ('school_regional', r'Total Bonds and Notes for Regional\s+School Purposes'),
          ('utilities', r'Total Bonds and Notes for all Utilities'),
          ('municipal_county_general_obligations', r'Municipal/County General Obligations'),
          ('total', r'(?m)^\s*Total\s+\$')]
TOK = re.compile(r'\$\s*([\d,]+\.\d\d)|\$(?=\s|$)')
def money(s): return float(s.replace(',', ''))
res = {}
for spec in sys.argv[2:]:
    name, rel = spec.split('=', 1)
    pdf = os.path.join('data', 'raw', rel)
    pages = subprocess.run(['pdftotext', '-layout', pdf, '-'], capture_output=True, text=True).stdout.split('\f')
    rec = {'source_file': rel, 'found': False}
    for pi, p in enumerate(pages[:3]):
        if re.search(r'Muni Code:', p) and re.search(r'Gross Debt\s+Deduction\s+Net Debt', p):
            # layout used for budget year 2025 statements: one line per category with three $ cells ("-" = zero)
            rows = {}; lines_out = []
            T = r'\$\s*(-|[\d,]+\.\d\d)'
            for ln in p.splitlines():
                m = re.match(r'^\s*(?:\d+\s+)?(\S.*?\S)?\s*' + T + r'\s+' + T + r'\s+' + T + r'\s*$', ln)
                if not m: continue
                vals = [0.0 if g == '-' else money(g) for g in m.groups()[1:4]]
                label = (m.group(1) or '').strip()
                if not label and vals == [0.0, 0.0, 0.0]: continue
                key = ('total' if label == 'Total' else 'school_local' if 'Local School' in label else 'school_regional' if 'Regional School' in label else 'municipal_county_general_obligations' if label.startswith('Municipal/County') else 'utility: ' + label)
                rows[key] = {'gross_debt': vals[0], 'deduction': vals[1], 'net_debt': vals[2]}; lines_out.append(label)
            if rows:
                rec.update(found=True, source_page=pi + 1, rows=rows, layout='2025')
                mp = re.search(r'Net Debt expressed as a percentage[^\n]*?([\d.]+)%', p)
                if mp: rec['net_debt_pct_of_basis'] = float(mp.group(1))
                yrs = re.findall(r'(\d{4}) Property\s+\$\s*([\d,]+\.\d\d)', p)
                if yrs: rec['equalized_valuations_3yr'] = {y: money(v) for y, v in yrs}
                mm = re.search(r'Budget Year Ending:\s+(\w+)\s+(\d+)\s+(\d{4})', p)
                if mm: rec['statement_date'] = f'{mm.group(1)} {mm.group(2)}, {mm.group(3)}'
                t = rows.get('total')
                if t:
                    util = sum(r['gross_debt'] for k, r in rows.items() if k.startswith('utility'))
                    rec['checks'] = {'gross_minus_deduction_equals_net': abs(t['gross_debt'] - t['deduction'] - t['net_debt']) < 0.01,
                                     'categories_sum_to_total_gross': abs(sum(r['gross_debt'] for k, r in rows.items() if k != 'total') - t['gross_debt']) < 0.01}
                break
    for pi, p in enumerate(pages[:3]):
        if rec['found']: break
        m = re.search(r'Gross Debt\s+Deduction\s+Net Debt', p)
        if not m: continue
        block = p[m.end():]
        end = re.search(r'Equalized valuation basis', block)
        block = block[:end.start()] if end else block
        pos = []
        for k, pat in LABELS:
            mm = re.search(pat, block)
            if mm: pos.append((mm.start(), mm.end(), k))
        pos.sort()
        rows = {}
        for i, (s, e, k) in enumerate(pos):
            seg = block[e: pos[i + 1][0] if i + 1 < len(pos) else len(block)]
            if k == 'total': seg = '$' + seg if not seg.lstrip().startswith('$') else seg
            toks = [(money(t.group(1)) if t.group(1) else None) for t in TOK.finditer(seg)][:3]
            if len(toks) == 3:
                rows[k] = {'gross_debt': toks[0], 'deduction': toks[1], 'net_debt': toks[2]}
        rec.update(found=bool(rows), source_page=pi + 1, rows=rows)
        mv = re.search(r'Equalized Valuation Basis - Average of[^\n]*?\$([\d,]+\.\d\d)', p)
        if mv: rec['equalized_valuation_basis'] = money(mv.group(1))
        mp = re.search(r'Net Debt expressed as a percentage[^\n]*?([\d.]+)%', p)
        if mp: rec['net_debt_pct_of_basis'] = float(mp.group(1))
        mf = re.search(r'(?:FILED|Filed)\s+([\d/]+)', p)
        if mf: rec['filed'] = mf.group(1)
        md = re.search(r'Annual Debt Statement\s+\*?Official\*?\s+([^\n]*?)\s+Date Prepared', p, re.S) or re.search(r'\*Official\*\s+([^\n]+?)\s{2,}Date Prepared:\s+(\S+)', p)
        if md: rec['header'] = md.group(1).strip()
        if rows.get('total'):
            t = rows['total']
            rec['checks'] = {'gross_minus_deduction_equals_net': (None not in t.values() and abs(t['gross_debt'] - t['deduction'] - t['net_debt']) < 0.01),
                             'categories_sum_to_total_gross': abs(sum((r['gross_debt'] or 0) for k, r in rows.items() if k != 'total') - t['gross_debt']) < 0.01}
        break
    res[name] = rec
    print(name, json.dumps(rec)[:600])
json.dump(res, open(out, 'w'), indent=1)
