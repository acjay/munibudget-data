#!/usr/bin/env python3
"""School district section (munibudget item 4) for the Tier 1 towns.
 (a) NJDOE school User Friendly Budget Summary PDF for 2025-26 (text layer): every revenue and appropriation line with its account code, 2025-26 'Proposed' (budget-year) amount.
 (b) NJDOE Taxpayers' Guide to Education Spending (TGES 2026 release = 2025-26 budget): per-pupil amounts for the TGES indicators 1, 2, 6, 8, 10, 13, 15 with 2023-24 actual, 2024-25 actual, 2025-26 budgeted.
 (c) UFB advertised enrollment table.
Check: general-fund + debt-service local tax levy equals the school levy on the Abstract of Ratables (munibudget item 1).
usage: 65_school_munibudget.py   -> data/interim/munibudget/school_<dlgs>.json"""
import os, re, json, subprocess, glob
import openpyxl

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
TOWNS = {'1210': ('3120_Metuchen', '3120', 'Metuchen Boro'), '1205': ('1290_Edison', '1290', 'Edison Twp'), '1225': ('5850_Woodbridge', '5850', 'Woodbridge Twp'),
         '1207': ('2150_Highland_Park', '2150', 'Highland Park Boro'), '1222': ('4910_South_Plainfield', '4910', 'South Plainfield Boro'), '1217': ('4130_Piscataway', '4130', 'Piscataway Twp')}
NUM = re.compile(r'(?<![\w\-])-?\d{1,3}(?:,\d{3})+(?![\w\-])|(?<![\w\-])-?\d+(?![\w\-])')
ACCT = re.compile(r'\b(\d{2}-(?:\d{3,4}|[0-9X]{3,4})(?:-[0-9Xx]{3})?(?:-[0-9Xx]{3})?|\d{2}-\d{3}|\d{2}-1XXX|\d{2}-32XX|\d{2}-121x)\b')


def parse_ufb(path):
    txt = subprocess.run(['pdftotext', '-layout', path, '-'], capture_output=True, text=True, timeout=120).stdout
    pages = txt.split('\f')
    rev, app, enroll, bal = [], [], [], []
    for pn, pg in enumerate(pages, 1):
        lines = pg.split('\n')
        kind = 'revenues' if 'Advertised Revenues' in pg else 'appropriations' if 'Advertised Appropriations' in pg else 'enrollment' if 'Advertised Enrollments' in pg else 'balances' if 'Recapitulation of Balances' in pg else None
        if kind is None:
            continue
        hdr = None
        for ln in lines:
            if '2023-24' in ln and '2025-26' in ln:
                hdr = [m.end() for m in re.finditer(r'20\d\d-\d\d', ln)]
                break
            if kind == 'enrollment' and re.search(r'\d\d-\d\d-20\d\d', ln):
                hdr = [m.end() for m in re.finditer(r'\d\d-\d\d-20\d\d', ln)]
                break
        if kind == 'enrollment':
            for ln in lines:
                m = re.match(r'\s*(On Roll Regular Full-Time|On Roll Special Ed Full-Time|On Roll Subtotal|In Private School Placements|Sent to Other Districts Special Ed|Received)\s+(.*)$', ln)
                if m:
                    vals = [float(x.replace(',', '')) for x in re.findall(r'\d[\d,]*\.\d', m.group(2))]
                    enroll.append({'category': m.group(1), 'values': vals, 'page': pn})
            continue
        if kind == 'balances' or not hdr or len(hdr) < 3:
            continue
        c2 = hdr[2]
        for ln in lines:
            nums = [(m.end(), m.group(0)) for m in NUM.finditer(ln)]
            ac = ACCT.search(ln)
            if not nums:
                continue
            # budget-year amount: the number whose right edge is nearest the 2025-26 header edge
            cand = [(abs(e - c2), t) for e, t in nums if e >= hdr[1] + 3]
            if not cand:
                continue
            cur = min(cand)[1]
            left = ln[:ac.start()] if ac else ln[:min(e for e, _ in nums) - len(nums[0][1])]
            desc = re.sub(r'\s{2,}', '|', left.strip()).split('|')[-1].strip()
            if desc.startswith('Generated'):
                continue
            rec = {'description': desc, 'account': ac.group(1) if ac else None, 'amount_2025_26': float(cur.replace(',', '')), 'page': pn}
            (rev if kind == 'revenues' else app).append(rec)
    return rev, app, enroll


def rev_category(r, fund):
    a = r['account'] or ''
    d = r['description']
    if d.startswith('Total') and d != 'Total Tuition':
        return None
    if fund == 'general':
        if a == '10-1210':
            return 'local_tax_levy'
        if a == '10-1300':
            return 'tuition'
        if a in ('10-303', '10-307', '10-309', '10-310', '10-312', '10-317', '10-320') or d.startswith(('Budgeted Fund Balance', 'Withdrawal', 'Adjustment for Prior', 'Actual Revenues', 'Transfers')):
            return 'fund_balance_and_other_sources'
        if a.startswith('10-1'):
            return 'other_local'
        if a.startswith('10-3'):
            return 'state_aid'
        if a.startswith('10-4'):
            return 'federal'
        return 'other'
    return 'special_revenue_fund' if fund == 'special' else 'debt_service_fund_local_tax_levy' if a == '40-1210' else 'debt_service_fund'


def tges(year_dir, code, district_label):
    out = {}
    names = {'CSG1': 'budgetary_cost_per_pupil', 'CSG2': 'total_classroom_instruction', 'CSG6': 'total_support_services', 'CSG8': 'total_administration',
             'CSG10': 'total_operations_and_maintenance_of_plant', 'CSG13': 'extracurricular_costs', 'CSG15': 'total_equipment_cost'}
    for csg, nm in names.items():
        f = os.path.join(ROOT, 'data', 'raw', 'njdoe_tges', year_dir, csg + '.xlsx')
        wb = openpyxl.load_workbook(f, read_only=True, data_only=True)
        rows = list(wb[wb.sheetnames[0]].iter_rows(values_only=True))
        hdr = [re.sub(r'\s+', ' ', str(c)).strip() if c is not None else None for c in rows[2]]
        for i, r in enumerate(rows):
            if r and r[2] is not None and str(r[2]).strip() == code:
                rec = {'tges_group': r[0], 'file': f'njdoe_tges/{year_dir}/{csg}.xlsx', 'row': i + 1, 'per_pupil': {}}
                for j, h in enumerate(hdr):
                    if h and 'Per Pupil Amount' in h:
                        rec['per_pupil'][h.split(' ')[0]] = {'label': h, 'value': r[j]}
                    if h and '% of Budgetary Cost' in h and r[j] not in (None, 'N.A.'):
                        rec.setdefault('share_of_budgetary_cost', {})[h.split(' ')[0]] = r[j]
                out[nm] = rec
                break
    return out


res = {}
for mc, (folder, tcode, tname) in TOWNS.items():
    pdf = os.path.join(ROOT, 'data', 'raw', 'njdoe_ufb', folder, 'UFB_2025-26.pdf')
    rev, app, enroll = parse_ufb(pdf)
    fund = 'general'
    for r in rev:
        acc = r['account'] or ''
        if acc.startswith('20-'):
            fund = 'special'
        elif acc.startswith('40-'):
            fund = 'debt'
        r['fund'] = fund
        r['site_group'] = rev_category(r, fund)
        if r['description'] == 'Total Operating Budget':
            fund = 'special'
    gf = {}
    for r in rev:
        if r['fund'] == 'general' and r['site_group']:
            gf[r['site_group']] = gf.get(r['site_group'], 0) + r['amount_2025_26']
    printed_gf = [r['amount_2025_26'] for r in rev if r['description'] == 'Total Operating Budget']
    dl = [r['amount_2025_26'] for r in rev if r['account'] == '40-1210']
    lv = gf.get('local_tax_levy', 0) + (dl[0] if dl else 0)
    res[mc] = {'muni_code': mc, 'district': tname, 'school_year': '2025-26',
               'source_file': f'njdoe_ufb/{folder}/UFB_2025-26.pdf (NJDOE school User Friendly Budget Summary, text layer, generated October 2025)',
               'revenue_lines': rev, 'appropriation_lines': app, 'advertised_enrollment_rows': enroll,
               'local_levy_in_ufb': lv, 'local_levy_general_fund': gf.get('local_tax_levy'), 'local_levy_debt_service': dl[0] if dl else 0, 'general_fund_summary': {k: round(v, 2) for k, v in gf.items()}, 'general_fund_total_printed': printed_gf[0] if printed_gf else None, 'general_fund_lines_sum': round(sum(gf.values()), 2), 'tges_2025_26': tges('2026', tcode, tname)}
    print(mc, tname, 'rev lines', len(rev), 'app lines', len(app), 'local levy (10-1210 + 40-1210)', lv, '| enroll rows', len(enroll), '| tges', list(res[mc]['tges_2025_26'])[:3])
    json.dump(res[mc], open(os.path.join(ROOT, 'data', 'interim', 'munibudget', f'school_{mc}.json'), 'w'), indent=1)
