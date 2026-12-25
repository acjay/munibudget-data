#!/usr/bin/env python3
"""Item 8 (surplus): opening and closing current-fund surplus from the Annual Financial Statement (AFS) 'SURPLUS - CURRENT FUND' sheet.
Usage: python3 -I scripts/67_afs_surplus.py <name> <pdf under data/raw> <year>
Writes data/interim/munibudget/surplus_<name>.json. Nothing is estimated: a missing line is written as null."""
import sys, re, json, subprocess, os
name, rel, year = sys.argv[1], sys.argv[2], sys.argv[3]
pdf = os.path.join('data', 'raw', rel)
txt = subprocess.run(['pdftotext', '-layout', pdf, '-'], capture_output=True, text=True).stdout
pages = txt.split('\f')
NUM = r'\(?-?[\d,]+\.\d\d\)?'
def num(s):
    s = s.strip(); neg = s.startswith('(') or s.startswith('-')
    v = float(s.strip('()-').replace(',', '')); return -v if neg else v
res = dict(name=name, year=int(year), source_file=rel, found=False)
for i, p in enumerate(pages):
    if re.search(r'SURPLUS\s*-\s*CURRENT FUND', p) and re.search(r'Balance\s*-\s*January 1', p, re.I):
        res['found'] = True; res['source_page'] = i + 1
        def grab(pat):
            m = re.search(pat + r'[^\n]*?(' + NUM + r')\s*(?:xxxxxxxxx)?\s*$', p, re.I | re.M)
            if m: return num(m.group(1))
            m = re.search(pat + r'.*?(' + NUM + r')', p, re.I)
            return num(m.group(1)) if m else None
        res['opening_balance_jan1'] = grab(r'Balance\s*-\s*January 1')
        res['excess_from_operations'] = grab(r'Excess Resulting from \d{4} Operations')
        res['appropriated_in_budget_cash'] = grab(r'Amount Appropriated in the \d{4} Budget\s*-\s*Cash')
        res['closing_balance_dec31'] = grab(r'Balance\s*-\s*December 31')
        adj = []
        for m in re.finditer(r'^\s*([26])\.\s+(\S[^\n]*?)\s{2,}(' + NUM + r')\s*(?:xxxxxxxxx)?\s*$', p, re.M):
            if 'xxxxxxxxx' in m.group(2): continue
            adj.append({'row': int(m.group(1)), 'label': m.group(2).strip(), 'amount': num(m.group(3))})
        res['other_rows'] = adj
        res['line_text'] = [l.strip()[:150] for l in p.splitlines() if re.search(r'Balance\s*-\s*(January|December)|Excess Resulting|Appropriated in', l, re.I)]
        break
if res['found']:
    o, e, a, c = (res.get(k) for k in ('opening_balance_jan1', 'excess_from_operations', 'appropriated_in_budget_cash', 'closing_balance_dec31'))
    adjs = sum(x['amount'] for x in res['other_rows'])  # rows 2 and 6 are debits (reduce) in this form when shown in the debit column
    res['reconciliation'] = {'opening+excess-appropriated': round(o + e - a, 2), 'closing_printed': c, 'difference': round(o + e - a - c, 2), 'other_rows_total': round(adjs, 2),
                             'passes_after_other_rows': abs(o + e - a - adjs - c) < 0.01 if res['other_rows'] else abs(o + e - a - c) < 0.01}
json.dump(res, open(f'data/interim/munibudget/surplus_{name}.json', 'w'), indent=1)
print(json.dumps({k: v for k, v in res.items() if k != 'line_text'}), res.get('line_text'))
