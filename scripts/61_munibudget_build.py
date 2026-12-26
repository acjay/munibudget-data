#!/usr/bin/env python3
"""Turn the raw parsed budget lines (script 60) into the munibudget budget sections: items 2 (revenues) and 3 (appropriations), with the checks.

usage: 61_munibudget_build.py <raw.json> <out.json> <source_file_relative_to_data/raw>

Every line keeps the printed label and FCOA code next to the site category. The category is assigned by a stated rule (category_rule);
nothing is estimated. Lines with no printed code keep fcoa = null.
"""
import sys, json, re
from collections import defaultdict

raw = json.load(open(sys.argv[1]))
Y = raw['year']
src = sys.argv[3]
R = raw['revenues_raw']
A = raw['appropriations_raw']
U = raw.get('utilities_raw', [])


def r2(x):
    return round(x + 1e-9, 2)


def clean_label(parent, label):
    generic = re.fullmatch(r'(Salaries\s*(&|and)\s*Wages|Other Expenses|Other Expenses \(Including Contingent\)|Salaries|Wages|Grant|Match)', label, re.I)
    if generic and parent:
        return f'{parent} - {label}'
    return label


# ---------------- revenues ----------------
REV_TOTAL_CODES = {'08-001', '09-001', '08-002', '11-001', '08-003', '10-001', '08-004', '13-099', '13-199', '13-299', '07-199'}
REV_SUMMARY_KEEP = {'07-190', '07-191', '07-192', '15-499'}
revs, rev_totals = [], {}

# A payment in lieu of taxes, which some budgets write as "P.I.L.O.T."
PILOT = re.compile(r'p\.?i\.?l\.?o\.?t|in[\s-]*lieu', re.I)
for r in R:
    code = r['fcoa']
    if r['summary_page']:
        if code in REV_SUMMARY_KEEP:
            pass
        else:
            if code: rev_totals[code] = (r['amount'], r['page'])
            continue
    elif code in REV_TOTAL_CODES or re.match(r'Total\b', r['label']) or re.match(r'Subtotal', r['label']):
        if code: rev_totals.setdefault(code, (r['amount'], r['page']))
        continue
    lab = re.sub(r'^\d+\.\s*', '', r['label'])
    lab = re.sub(r'^[a-z]\)\s*', '', lab)
    sec = r['section']
    note = None
    if code in ('08-101', '08-102') or sec == 'surplus':
        cat, rule = 'surplus', 'FCOA 08-101 surplus anticipated'
    elif code in ('07-190', '07-191'):
        cat, rule = 'propertyTax', 'FCOA %s amount to be raised by taxes (municipal purposes)' % code
    elif code == '07-192':
        cat, rule = 'propertyTax', 'FCOA 07-192 minimum library tax (counted in propertyTax; library part shown separately)'
    elif code == '15-499':
        cat, rule = 'otherRevenue', 'receipts from delinquent taxes (no site category of its own)'
    elif sec in ('A', 'G', 'D', 'E') and PILOT.search(lab):
        cat, rule = 'pilots', 'label names a payment in lieu of taxes'
    elif sec == 'A' or sec == 'C':
        cat, rule = 'localRevenues', 'budget Section %s (%s)' % (sec, 'local revenues' if sec == 'A' else 'dedicated Uniform Construction Code fees, mapped to local revenues as in the UFB mapping')
    elif sec == 'B':
        cat, rule = 'stateAid', 'budget Section B state aid without offsetting appropriations'
    elif sec == 'F':
        cat, rule = 'grants', 'budget Section F public and private revenues offset with appropriations'
    elif sec in ('D', 'E'):
        cat, rule = 'otherRevenue', 'budget Section %s special item of revenue' % sec
    elif sec == 'G':
        if PILOT.search(lab):
            cat, rule = 'pilots', 'label names a payment in lieu of taxes'
        else:
            cat, rule = 'otherRevenue', 'budget Section G other special item'
    else:
        cat, rule = 'otherRevenue', 'section not recognised'
    rec = {'category': cat, 'label_in_source': lab, 'fcoa': code, 'amount': r2(r['amount']), 'budget_section': sec if not r['summary_page'] else 'summary',
           'category_rule': rule, 'source_page': r['page'], 'source_sheet': r['sheet']}
    if cat == 'propertyTax':
        rec['part'] = 'library' if code == '07-192' else 'municipal_purposes'
    if cat == 'stateAid':
        rec['state_aid_type'] = ('energy_receipts_tax' if code == '09-202' else 'municipal_relief_fund' if re.search(r'relief', lab, re.I) else 'other_formula_or_named_aid')
    if cat == 'otherRevenue':
        rec['other_name'] = lab
    if code == '08-100' and not re.match(r'Total', lab):
        rec['note'] = 'printed with FCOA 08-100, which is the code of the total-surplus line; kept as printed'
    if re.search(r'service charge', lab, re.I) and sec == 'A':
        rec['note'] = 'label says municipal service charge; the budget does not say whether this is a payment in lieu of taxes'
    revs.append(rec)

# ---------------- appropriations ----------------
APP_TOTAL_CODES = {'34-199', '34-201', '34-209', '34-299', '34-300', '34-303', '34-305', '34-309', '34-399', '34-400', '34-499', '40-999', '42-999', '44-999', '45-999', '46-999', '22-999', '36-999', '48-999', '29-409', '29-410'}
apps, app_totals = [], {}


def classify_app(r, lab):
    code = r['fcoa'] or r.get('parent_fcoa') or ''
    par = (r['parent'] or '').upper()
    L = lab.upper()
    blk = r['block']
    pre = code[:2]
    if blk == 'grants' or code.startswith('41-') or (r['section'] or '').startswith('(A) Operations - Excluded') and re.search(r'GRANT|BODY ARMOR|BULLETPROOF|OPIOID|TONNAGE|DRIVE SOBER|DRUNK DRIVING|COPS IN SHOPS|CLICK IT|FIREFIGHTER|PEDESTRIAN|ENHANCEMENT|CLEAN COMMUNITIES', L) and not code.startswith('42'):
        return 'grantFundedPrograms', 'public and private programs offset by revenues (FCOA 40-999 block)'
    secu = (r['section'] or '').upper()
    if secu.startswith('(C)') and not code.startswith('45-'):
        return 'capital', 'listed under (C) Capital Improvements on the budget form'
    if secu.startswith('(D)'):
        return 'debtService', 'listed under (D) Municipal Debt Service on the budget form'
    if re.search(r'LIBRARY', L) or code == '29-390':
        return 'library', 'label or FCOA 29-390 is the free public library'
    if code.startswith('45-'):
        return 'debtService', 'FCOA 45 municipal debt service'
    if code.startswith('44-'):
        return 'capital', 'FCOA 44 capital improvements'
    if code == '50-899':
        return 'uncollectedTaxReserve', 'FCOA 50-899 reserve for uncollected taxes'
    if pre == '23':
        return 'insurance', 'FCOA 23 or insurance heading/label'
    if code.startswith('36-') or re.search(r'RETIREMENT|PENSION|SOCIAL SECURITY|PFRS|PERS\b', L):
        return 'pensions', 'FCOA 36 statutory pension and social-security contributions'
    if pre == '23' or re.search(r'INSURANCE', par + ' ' + L):
        return 'insurance', 'FCOA 23 or insurance heading/label'
    if re.search(r'POLICE', par + ' ' + L) and not re.search(r'COURT|DEFENDER|PROSECUTOR', par + ' ' + L):
        return 'police', 'heading names the police department (court and public defender share FCOA 25-240 but are general government)'
    if pre == '25' and re.match(r'(?:.*\| )?(?:PATROL SECTION|INVESTIGATION SECTION|TRAFFIC DIVISION|ADMINISTRATIVE SECTION)', L):
        return 'police', 'a section of the police department, budgeted under its own name (East Brunswick)'
    if re.search(r'COURT|PUBLIC DEFENDER|PROSECUTOR', par + ' ' + L):
        return 'generalGovernment', 'municipal court, public defender and prosecutor are general government (as in the UFB mapping)'
    if re.search(r'FIRE(?!WORKS)|FIRST AID|EMERGENCY MANAGEMENT|EMERGENCY MEDICAL|AMBULANCE|RESCUE|EMS\b|E\.M\.S|LOSAP|LENGTH OF SERVICE', par + ' ' + L) or code in ('25-265', '25-252', '25-260'):
        return 'fireAndEms', 'fire, fire safety, first aid, emergency management, length-of-service awards (LOSAP)'
    if pre in ('20', '21', '22'):
        return 'generalGovernment', 'FCOA %s0s general government, land use or construction code' % pre[:1]
    if pre == '25' and code == '25-240':
        return 'police', 'FCOA 25-240'
    if pre == '25' and code == '25-275':
        return 'generalGovernment', 'FCOA 25-275 prosecutor'
    if pre == '26' or pre == '32' or code in ('31-455', '31-456'):
        return 'publicWorks', 'FCOA 26 and 32 public works, sanitation and landfill; sewer system and sewerage authority charges'
    if code in ('31-430', '31-435', '31-440', '31-460', '31-445', '31-446', '31-447', '31-448', '31-449') or re.search(r'ELECTRIC|STREET LIGHT|TELEPHONE|NATURAL GAS|GASOLINE|DIESEL|FUEL', L):
        return 'utilities', 'electricity, street lighting, telephone, gas and fuel (FCOA 31 utilities and bulk purchases)'
    if pre == '28' or re.search(r'RECREATION|PARKS', par + ' ' + L):
        return 'parksAndRecreation', 'FCOA 28 recreation and parks (as printed, including items such as the cable channel and public events that carry code 28-370)'
    if re.search(r'SHARED|INTERLOCAL|CONTRACT|COUNTY OF|TOWNSHIP OF|WOODBRIDGE|911', par + ' ' + L) and (r['section'] or '').find('Excluded') >= 0 and not code:
        return 'other', 'shared service agreement; the counterpart function is not stated by the form'
    if pre == '27' or re.search(r'HEALTH', par + ' ' + L):
        return 'other', 'health and human services'
    if pre == '37':
        return 'other', 'judgments'
    if pre == '48':
        return 'debtService', 'FCOA 48 debt of a Type I school district, which the town itself pays'
    if pre == '46':
        return 'other', 'deferred charges'
    if pre == '30':
        return 'other', 'FCOA 30 unclassified'
    if code == '31-450':
        return 'other', 'senior citizen center (printed with FCOA 31-450)'
    if re.search(r'^PUBLIC WORKS|STORMWATER|WASTEWATER|^RECYCLING|^SEWER MAINTENANCE|^MCUA (?:OPERATING|SOLID WASTE)', L):
        return 'publicWorks', 'label names public works, stormwater, sewers, trash or recycling, which no code says'
    if L.startswith('UTILITIES'):
        return 'utilities', 'label names utilities, with no code'
    return 'other', 'no rule matched; named line kept'


previous_app = None
for r in A:
    code = r['fcoa']
    if code in APP_TOTAL_CODES or re.match(r'\(?[A-Z]\)?\s*(Total|Subtotal|Reserve|\()', r['label']) and code not in ('50-899',) or re.match(r'Total\b', r['label']):
        if code: app_totals.setdefault(code, (r['amount'], r['page']))
        continue
    if code == '34-499' or (r['label'].startswith('9. Total')):
        app_totals['34-499'] = (r['amount'], r['page']); continue
    if code in ('34-201',) or (not code and re.match(r'^\([A-Z]-?\d?\)', r['label'])):
        continue
    if code in ('50-899', '29-405') and any(a['fcoa'] == code for a in apps):
        continue            # the closing summary page prints the reserve, and any transfer to the school board, a second time
    if re.search(r'\(Sheet \d+\)$', r['label'].strip()) and any(a['fcoa'] == code and a['amount'] == r2(r['amount']) for a in apps):
        continue            # the summary page repeats a line, naming the sheet it is from: "(F) Judgments (Sheet 28)" (Old Bridge)
    # Cranbury prints a department's name only on its salaries line ("POLICE S&W"), with a bare "OE" line below it.
    salaries = re.fullmatch(r'(?P<department>.+?) S\s?&\s?W', previous_app['label'].strip()) if previous_app else None
    if r['label'].strip() == 'OE' and not r['parent'] and salaries and r['fcoa'] and r['fcoa'] == previous_app['fcoa']:
        r = {**r, 'label': f'{salaries["department"]} OE'}
    previous_app = r
    lab = clean_label(r['parent'], r['label'])
    lab = re.sub(r'^\([A-Z]\)\s*', '', lab)
    cat, rule = classify_app(r, r['label'] if not r['parent'] else (r['label'] + ' | ' + r['parent']))
    sec = r['section'] or ''
    inside = True if ('within' in sec.lower() or 'statutory' in sec.lower()) else False if 'excluded' in sec.lower() else None
    if code == '37-480':
        inside = '40A:4-45.3cc' not in r['label']       # the form has judgments twice; the law named is the one that exempts them from the cap
    if code and re.match(r'48-9|29-40[5-9]', code):
        inside = False      # school lines of a town whose school district is part of the town government (Type I)
    rec = {'category': cat, 'label_in_source': lab, 'fcoa': code, 'amount': r2(r['amount']), 'inside_cap': inside, 'budget_section': sec[:60],
           'category_rule': rule, 'source_page': r['page'], 'source_sheet': r['sheet']}
    if r['suffix']:
        rec['expense_type'] = {'1': 'salaries_and_wages', '2': 'other_expenses'}[r['suffix']]
    if cat == 'other':
        rec['other_name'] = lab
    apps.append(rec)

# dedupe lines that the form prints twice (same page listing and closing summary page)
seen, apps2 = set(), []
for a in apps:
    k = (a['fcoa'], a['label_in_source'], a['amount'], a['source_page'])
    if k in seen: continue
    seen.add(k); apps2.append(a)
apps = apps2

# ---------------- checks ----------------
sumcat_r = defaultdict(float)
for x in revs: sumcat_r[x['category']] += x['amount']
sumcat_a = defaultdict(float)
for x in apps: sumcat_a[x['category']] += x['amount']
tr = rev_totals.get('13-299', (None,))[0]
ta = app_totals.get('34-499', (None,))[0]
rsum = r2(sum(x['amount'] for x in revs))
asum = r2(sum(x['amount'] for x in apps))
checks = []


def chk(name, ok, detail):
    checks.append({'name': name, 'result': 'passed' if ok else 'failed', 'detail': detail})


chk('revenue lines sum to total revenues (13-299)', tr is not None and abs(rsum - tr) < 0.02, 'lines %.2f vs printed total %s' % (rsum, tr))
chk('appropriation lines sum to total appropriations (34-499)', ta is not None and abs(asum - ta) < 0.02, 'lines %.2f vs printed total %s' % (asum, ta))
chk('total revenues equal total appropriations', tr is not None and ta is not None and abs(tr - ta) < 0.02, 'revenues %s, appropriations %s' % (tr, ta))
g_rev = r2(sumcat_r['grants']); g_app = r2(sumcat_a['grantFundedPrograms'])
t10 = rev_totals.get('10-001', (None,))[0]; t40 = app_totals.get('40-999', (None,))[0]
mf = r2(sum(x['amount'] for x in apps if x['category'] == 'grantFundedPrograms' and (x['fcoa'] == '41-899' or re.search(r'MATCH', x['label_in_source'], re.I))))
chk('grantFundedPrograms equals grants', abs(g_rev - g_app) < 0.02, ('difference %.2f is the local matching-funds line(s) (labelled match / 41-899, %.2f); ' % (g_app - g_rev, mf) if abs(g_rev - g_app) >= 0.02 and abs(g_app - g_rev - mf) < 0.02 else ('difference %.2f; lines labelled as matching funds total %.2f; the rest is not explained by the form; ' % (g_app - g_rev, mf) if abs(g_rev - g_app) >= 0.02 else '')) + 'revenue grants %.2f, grant-funded appropriations %.2f, printed 10-001 %s, printed 40-999 %s' % (g_rev, g_app, t10, t40))
tx = rev_totals.get('07-199', (None,))[0]
if tx is None:
    for r in R:
        if r['fcoa'] == '07-199': tx = r['amount']
ptax = r2(sumcat_r['propertyTax'])
chk('property tax lines (07-190, 07-191, 07-192) equal 07-199', tx is not None and abs(ptax - tx) < 0.02, 'lines %.2f vs printed 07-199 %s' % (ptax, tx))
# subtotal checks on the form's own totals
for code, cats in (('34-209', None), ('34-300', None), ('42-999', None), ('44-999', None), ('45-999', None), ('46-999', None), ('34-199', None)):
    pass
within = r2(sum(x['amount'] for x in apps if x['inside_cap'] is True))
t199 = app_totals.get('34-199', (None,))[0]
t209 = app_totals.get('34-209', (None,))[0]
exc = r2(sum(x['amount'] for x in apps if x['inside_cap'] is False))
t309 = app_totals.get('34-399', app_totals.get('34-309', (None,)))[0]
chk('lines excluded from the cap (before the uncollected-tax reserve) sum to printed 34-399 (34-309)', t309 is not None and abs(exc - t309) < 0.02, 'lines %.2f vs printed 34-399 %s' % (exc, t309))
chk('lines inside the cap sum to printed 34-299 (operations 34-199 plus deferred/statutory 34-209)', app_totals.get('34-299') is not None and abs(within - app_totals['34-299'][0]) < 0.02,
    'lines %.2f vs printed 34-299 %s (34-199 %s, 34-209 %s)' % (within, app_totals.get('34-299', (None,))[0], t199, t209))

out = {'year': Y, 'source_pdf': src, 'revenue_lines': revs, 'appropriation_lines': apps,
       'printed_totals': {'revenues': {k: v[0] for k, v in rev_totals.items()}, 'appropriations': {k: v[0] for k, v in app_totals.items()}},
       'revenue_by_category': {k: r2(v) for k, v in sumcat_r.items()}, 'appropriation_by_category': {k: r2(v) for k, v in sumcat_a.items()},
       'utility_budget_lines': U, 'checks': checks}
json.dump(out, open(sys.argv[2], 'w'), indent=1)
print('rev lines', len(revs), r2(rsum), 'printed', tr, '| app lines', len(apps), asum, 'printed', ta)
for c in checks: print(c['result'], c['name'], '-', c['detail'])
print('rev by cat', out['revenue_by_category'])
print('app by cat', out['appropriation_by_category'])
