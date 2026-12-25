#!/usr/bin/env python3
"""Extract key FCOA-coded totals from Tier 1 adopted-budget PDFs (state-format Municipal Budget) -> data/tidy/budget_pdf_key_figures.csv
Uses pdftotext -layout. Only lines carrying a state FCOA code are read; the first number after the code is the budget-year anticipated/appropriated amount.
Scanned PDFs (pdftotext returns under 300 characters) are read from the assembled OCR text data/interim/ocr/<path relative to data/raw>.txt (script 44) with STRICT rules:
only a line carrying the exact FCOA code whose first following token is an amount of exact dollars-and-cents form (d,ddd,ddd.dd) is accepted; no repair of OCR spacing; every such row says
'OCR tesseract <version> 200dpi' in source_locator, and both total rows of a budget-year get 'FLAG OCR: revenue != appropriations' when 13-299 and 34-499 differ by more than $1.
usage: 31_budget_pdf_key_figures.py [muni_code ...]   (default: all Tier 1)"""
import sys, re, subprocess, glob, os, pandas as pd
TIER1 = {'1210', '1205', '1217', '1222', '1225', '1207'}
RAW = 'data/raw'; OUT = 'data/tidy/budget_pdf_key_figures.csv'
TOWN = {'1210': 'town_metuchen', '1205': 'town_edison', '1217': 'town_piscataway', '1222': 'town_south_plainfield', '1225': 'town_woodbridge', '1207': 'town_highland_park'}
TOWN.update({'1201':'town_carteret','1202':'town_cranbury','1203':'town_dunellen','1204':'town_east_brunswick','1206':'town_helmetta','1208':'town_jamesburg','1212':'town_milltown','1214':'town_new_brunswick','1215':'town_north_brunswick','1216':'town_perth_amboy','1218':'town_plainsboro','1219':'town_sayreville','1220':'town_south_amboy','1221':'town_south_brunswick','1223':'town_south_river','1224':'town_spotswood'})  # Tier 2 (script 40)
TOWN.update({'2020':'town_westfield','2003':'town_cranford','2018':'town_summit','1806':'town_bridgewater','2016':'town_scotch_plains','2011':'town_new_providence','0710':'town_livingston','0719':'town_south_orange','0708':'town_glen_ridge','1404':'town_chatham_borough','1405':'town_chatham_township','1417':'town_madison','0251':'town_ridgewood','1114':'town_princeton','1113':'town_west_windsor'})   # Tier 3 (2026-12-23)
CODES = {'08-101': 'surplus_anticipated', '13-099': 'total_miscellaneous_revenues', '07-190': 'local_tax_municipal_purposes', '07-192': 'minimum_library_tax',
         '07-199': 'amount_to_be_raised_by_taxes_municipal_budget', '13-299': 'total_general_revenues', '34-499': 'total_general_appropriations',
         '10-001': 'revenue_public_private_offset_by_appropriations', '40-999': 'appropriations_public_private_offset_by_revenues'}
OCR_DIR = 'data/interim/ocr'
def ocr_tag(op):
    e = op + '.engine'          # written by script 44; files read before it existed used 4.1.1
    return f"|OCR tesseract {open(e).read().strip() if os.path.exists(e) else '4.1.1'} 200dpi"
MONEY = re.compile(r'\d{1,3}(?:,\d{3})*\.\d\d(?![\d,.])')                 # exact dollars-and-cents form, nothing glued on
def ocr_first_amount(ln, code):
    """strict OCR rule: exact FCOA code on the line (not part of a longer number), first token after it (past table rules/$ signs) is an exact money amount"""
    m = re.search(r'(?<![\d-])' + re.escape(code) + r'(?!\d)', ln)
    if not m: return None
    t = re.sub(r'^[\s|\[\]{}$_:=~\\/!]*', '', ln[m.end():]); a = MONEY.match(t)
    return val(a.group(0)) if a else None
NUM = re.compile(r'\(?-?\d[\d,]*\.\d\d\)?')
def fix(t):
    t = re.sub(r'(\d) ,', r'\1,', t)                                   # "7 ,632,256.64"
    return re.sub(r'(?<![\d,.])(\d{1,2}) (?=\d{1,3}(?:,\d{3})*\.\d\d)', r'\1', t)    # "1 7,833,176.01" -> "17,833,176.01"
def val(s):
    neg = s.startswith('(') or s.startswith('-'); v = float(re.sub(r'[^\d.]', '', s)); return -v if neg else v
rows = []; targets = sys.argv[1:] or list(TOWN)
for mc in targets:
    d = f'{RAW}/{TOWN[mc]}'
    for f in sorted(glob.glob(f'{d}/**/*.pdf', recursive=True)):
        b = os.path.basename(f).lower()
        if not re.search(r'adopt|municipal_budget|municipal-budget|certified|budget', b) or re.search(r'intro|ufb|friendly|swcd|audit|afs|amend|legal|notice|proposed|summary|solid', b): continue
        try: txt = subprocess.run(['pdftotext', '-layout', f, '-'], capture_output=True, text=True, timeout=120).stdout
        except Exception as e: print('ERR', f, e); continue
        is_ocr = False
        if len(txt.strip()) < 300:                      # no text layer: use the assembled OCR text (script 44), if it exists
            op = f'{OCR_DIR}/{os.path.relpath(f, RAW)}.txt'
            if not os.path.exists(op): continue
            txt = open(op, errors='replace').read(); is_ocr = True
        pages = txt.split('\f'); found = {}
        for pn, pg in enumerate(pages, 1):
            for ln in pg.split('\n'):
                for code, label in CODES.items():
                    if is_ocr:
                        a = ocr_first_amount(ln, code)
                        if a is not None:
                            fnd = found.setdefault(code, {'vals': [], 'page': pn, 'line': ln.strip()[:160]}); fnd['vals'].append(a)
                    elif code in ln and code not in found.get(code, {}).get('seen', ()):
                        after = fix(ln.split(code, 1)[1]); n = NUM.findall(after)
                        if n:
                            fnd = found.setdefault(code, {'vals': [], 'page': pn, 'line': ln.strip()[:160]}); fnd['vals'].append(val(n[0]))
        if not found: continue
        m = re.search(r'(?:for the )?fiscal year\s*(?:ending)?\D{0,12}(20\d\d)', txt[:20000], re.I) or re.search(r'(20\d\d)\s+MUNICIPAL BUDGET', txt[:20000], re.I)
        yr = int(m.group(1)) if m else int((re.findall(r'20\d\d', b) or [0])[0])
        ynote = ''
        if mc not in TIER1:      # Tier 2+: the text-derived year is unreliable (prior-year columns); prefer one unambiguous year in the file name / folder
            ys = set(re.findall(r'(?<!\d)(20[012]\d)(?!\d)', os.path.basename(f))) or set(re.findall(r'^(20[012]\d)$', os.path.basename(os.path.dirname(f))))
            if len(ys) == 1 and int(list(ys)[0]) != yr:
                ynote = f'|year from file name (text-derived year was {yr})'; yr = int(list(ys)[0])
        oflag = ''
        if is_ocr and '13-299' in found and '34-499' in found and abs(found['13-299']['vals'][0] - found['34-499']['vals'][0]) > 1: oflag = '|FLAG OCR: revenue != appropriations'
        for code, fnd in found.items():
            v = fnd['vals']
            flag = ''
            if code in ('13-299', '34-499') and (v[0] < 1e6 or (v[0] % 50000 == 0 and v[0] >= 1e6)): flag = '|FLAG suspect value (rounded or implausibly small); check the PDF before use'
            rows.append((mc, yr, CODES[code], v[0], len(set(v)), f'{TOWN[mc]}/{os.path.relpath(f, d)}', f'pdf page {fnd["page"]}|FCOA {code}|{fnd["line"]}{ynote}{flag}' + (oflag + ocr_tag(op) if is_ocr else '')))
        print(mc, yr, os.path.basename(f), 'OCR' if is_ocr else 'text', {c: found[c]['vals'][0] for c in found if c in ('13-299', '34-499')})
new = pd.DataFrame(rows, columns=['muni_code', 'year', 'measure', 'amount', 'n_distinct_values_in_doc', 'source_file', 'source_locator'])
if os.path.exists(OUT):
    old = pd.read_csv(OUT, dtype={'muni_code': str}); new = pd.concat([old[~old.muni_code.isin(targets)], new])
new.sort_values(['muni_code', 'year', 'source_file', 'measure']).to_csv(OUT, index=False); print(len(new))
