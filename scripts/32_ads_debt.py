#!/usr/bin/env python3
"""Annual Debt Statement (state form) summary figures for Tier 1 towns -> appended to data/tidy/debt.csv with basis='annual_debt_statement'.
Existing rows (UFB) get basis='ufb'. Idempotent; only ADS rows of the towns in TOWN are replaced, every other row is preserved.
Scanned ADS (pdftotext under 300 characters) are read from the assembled OCR text data/interim/ocr/<path relative to data/raw>.txt (script 44), including scanned files that the file-name rule misses
but script 44 listed as kind=ads. STRICT OCR rules: the Total row must show three exact dollars-and-cents amounts and gross - deduction = net to the cent, else no row; equalized basis and percentage are kept only if
net / basis agrees with the printed percentage (else both left blank, noted); locator ends '|OCR tesseract <version> 200dpi'. statutory_limit_pct = 3.5 (N.J.S.A. 40A:2-6 municipal net-debt limit, as printed on the form's heading when present; else blank)."""
import re, sys, glob, os, subprocess, pandas as pd
RAW = 'data/raw'; T = 'data/tidy/debt.csv'
TOWN = {'1210': 'town_metuchen', '1205': 'town_edison', '1217': 'town_piscataway', '1222': 'town_south_plainfield', '1207': 'town_highland_park'}
TOWN.update({'1201':'town_carteret','1202':'town_cranbury','1203':'town_dunellen','1204':'town_east_brunswick','1206':'town_helmetta','1208':'town_jamesburg','1212':'town_milltown','1214':'town_new_brunswick','1215':'town_north_brunswick','1216':'town_perth_amboy','1218':'town_plainsboro','1219':'town_sayreville','1220':'town_south_amboy','1221':'town_south_brunswick','1223':'town_south_river','1224':'town_spotswood'})  # Tier 2 (script 40)
TOWN.update({'2020':'town_westfield','2003':'town_cranford','2018':'town_summit','1806':'town_bridgewater','2016':'town_scotch_plains','2011':'town_new_providence','0710':'town_livingston','0719':'town_south_orange','0708':'town_glen_ridge','1404':'town_chatham_borough','1405':'town_chatham_township','1417':'town_madison','0251':'town_ridgewood','1114':'town_princeton','1113':'town_west_windsor'})   # Tier 3 (2026-12-23)
if sys.argv[1:]: TOWN = {k: v for k, v in TOWN.items() if k in sys.argv[1:]}          # usage: 32_ads_debt.py [muni_code ...] (default: all)
def n(s): return float(s.replace(',', ''))
OCR_DIR = 'data/interim/ocr'; M = r'(\d{1,3}(?:,\d{3})*\.\d\d)(?![\d,.])'
def ocr_tag(op):
    e = op + '.engine'          # written by script 44; files read before it existed used 4.1.1
    return f"|OCR tesseract {open(e).read().strip() if os.path.exists(e) else '4.1.1'} 200dpi"
PLAN_ADS = set()
if os.path.exists(f'{OCR_DIR}/plan.tsv'):
    for l in open(f'{OCR_DIR}/plan.tsv').read().splitlines()[1:]:
        c = l.split('\t')
        if len(c) == 3 and c[2] == 'ads': PLAN_ADS.add(c[0])
rows = []
for mc, d in TOWN.items():
    for f in sorted(glob.glob(f'{RAW}/{d}/**/*', recursive=True)):
        b = os.path.basename(f).lower()
        if not os.path.isfile(f) or 'afs' in b or not (re.search(r'ads_|annual[-_ ]?debt|debt_statement|debt\.pdf|^ads', b) or f in PLAN_ADS): continue
        txt = subprocess.run(['pdftotext', '-layout', f, '-'], capture_output=True, text=True, timeout=120).stdout; is_ocr = False
        if f.lower().endswith('.pdf') and len(txt.strip()) < 300:       # no text layer: assembled OCR text, if it exists
            op = f'{OCR_DIR}/{os.path.relpath(f, RAW)}.txt'
            if not os.path.exists(op): print('SKIP scanned, no OCR text', f); continue
            txt = open(op, errors='replace').read(); is_ocr = True
        if 'Annual Debt Statement' not in txt[:3000]: print('SKIP not state ADS form' + (' (OCR text)' if is_ocr else ''), f); continue
        y = re.search(r'Budget Year Ending[:\s]+\w+\s+\d+\s*(?:\([^)]*\))?\s+(20\d\d)', txt); tot = re.search(r'^\s*(?:\d\s+)?Total\s+\$\s*([\d,\.]+)\s+\$\s*([\d,\.]+)\s+\$\s*([\d,\.]+)', txt, re.M)
        eq = re.search(r'Equalized Valuation Basis.*?\$\s*([\d,\.]+)', txt); pc = re.search(r'equalized valuation basis is:\s*%?\s*([\d\.]+)\s*%', txt)
        extra = ''
        if not is_ocr:                                                  # text layers can hold a scanner's own OCR: the same arithmetic must hold
            if tot and abs(n(tot.group(1)) - n(tot.group(2)) - n(tot.group(3))) > 0.005:
                tl = re.sub(r'(?<=\d) ,(?=\d{3})', ',', tot.group(0) + txt[tot.end():].split('\n', 1)[0])      # "$17 ,936,462.20"; kept only if it then adds up
                t2 = re.search(r'Total\s+\$\s*' + M + r'\s+\$\s*' + M + r'\s+\$\s*' + M, tl)
                if not t2 or abs(n(t2.group(1)) - n(t2.group(2)) - n(t2.group(3))) > 0.005: print('TEXT REJECT gross-deduction!=net', f, tot.groups()); continue
                tot = t2; extra = '|space before a comma removed in the Total row; gross - deduction = net checked'
            if not eq:                                                  # 2025 form: the amount is on the line below the label
                eq = re.search(r'Equalized Valuation Basis - Average[^$\n]*\n[^$\n]*\$\s*([\d,\.]+)', txt)
                if eq and not (tot and pc and abs(n(tot.group(3)) / n(eq.group(1)) - float(pc.group(1)) / 100) <= 0.0006): eq = None
        if is_ocr:
            if not y: y = re.search(r'Budget Year\s*Ending[^\n]*?(20\d\d)\s*\(\s*year\s*\)', txt[:6000], re.I)     # OCR only: other form layouts ('30-Jun-2016 ... 2016 (year)')
            tot = re.search(r'^\s*(?:\d\s+)?Total[\s:.|]+\$?\s*' + M + r'\s+\$?\s*' + M + r'\s+\$?\s*' + M, txt, re.M)
            eq = re.search(r'Equalized Valuation Basis.*?\$\s*' + M, txt)
            if tot and abs(n(tot.group(1)) - n(tot.group(2)) - n(tot.group(3))) > 0.005: print('OCR REJECT gross-deduction!=net', f, tot.groups()); continue
            if tot and eq and pc and abs(n(tot.group(3)) / n(eq.group(1)) - float(pc.group(1)) / 100) > 0.0006:
                print('OCR basis/percent inconsistent, both blanked', f); eq = pc = None; extra = '|equalized basis and percentage not used: net/basis disagrees with printed percentage'
            elif not (eq and pc): eq = pc = None; extra = '|equalized basis/percentage not read in exact form'
            if y and not (os.path.basename(os.path.dirname(f)) == y.group(1) or y.group(1) in b): extra += f'|FLAG OCR year {y.group(1)} differs from folder/file-name year'
        if not (y and tot): print('PARSE FAIL', f, bool(y), bool(tot)); continue
        loc = f'{os.path.relpath(f, RAW)}|Summary page 1'
        rows.append(dict(muni_code=mc, entity='municipality', year=int(y.group(1)), gross_debt=n(tot.group(1)), net_debt=n(tot.group(3)), statutory_limit_pct=3.5 if re.search(r'3\s*1/2|3\.5', txt[:12000]) else None,
                         annual_debt_service=None, net_debt_pct_of_3yr_avg_equalized_valuation=(float(pc.group(1)) / 100 if pc else None), three_yr_avg_equalized_valuation=n(eq.group(1)) if eq else None,
                         basis='annual_debt_statement', source_file=os.path.relpath(f, RAW), source_locator=loc + '|Total row (gross, deduction, net); line 4 equalized valuation basis; line 5 percentage' + extra + (ocr_tag(op) if is_ocr else '')))
        print(mc, rows[-1]['year'], rows[-1]['gross_debt'], rows[-1]['net_debt'], rows[-1]['three_yr_avg_equalized_valuation'], rows[-1]['net_debt_pct_of_3yr_avg_equalized_valuation'])
old = pd.read_csv(T, dtype={'muni_code': str}, float_precision='round_trip')
if 'basis' not in old: old.insert(2, 'basis', 'ufb')
old = old[~((old.basis == 'annual_debt_statement') & old.muni_code.isin(TOWN))]     # only the towns this script handles are replaced
new = pd.DataFrame(rows)
# the same ADS file can be linked from two pages (two URLs, identical bytes): keep one row per town-year-figures; the first file name sorts first
n0 = len(new); new = new.sort_values('source_file').drop_duplicates(['muni_code', 'entity', 'year', 'gross_debt', 'net_debt'], keep='first')
pd.concat([old, new]).to_csv(T, index=False); print(len(new), 'ADS rows (', n0 - len(new), 'duplicate files dropped)')
