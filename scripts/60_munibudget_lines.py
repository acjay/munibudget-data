#!/usr/bin/env python3
"""Parse FCOA budget lines (revenues and appropriations) from a text-layer New Jersey adopted municipal budget PDF
-> JSON with source label, FCOA code, amount, inside/outside cap, site category and page/sheet locator.

usage: 60_munibudget_lines.py <pdf, or .txt from 59_read_scanned_budget.py> <budget_year> <out.json>

Method: pdftotext -layout, one text page per PDF page. On each CURRENT FUND - ANTICIPATED REVENUES / APPROPRIATIONS page the header line
that carries both the budget year and the prior year gives the right edge of the budget-year column; an amount belongs to that column
only if its right edge is between 8 characters left of the column head and 85% of the way to the next column head (so blank cells are never filled from a neighbouring column).
Nothing is estimated; a row without a printed code keeps fcoa = null.
"""
import sys, re, json, subprocess

pdf, Y, out = sys.argv[1], int(sys.argv[2]), sys.argv[3]
# A scan is read by 59_read_scanned_budget.py first, which leaves its text in a .txt file.
is_scan = pdf.endswith('.txt')
if is_scan:
    txt = open(pdf).read()
else:
    txt = subprocess.run(['pdftotext', '-layout', pdf, '-'], capture_output=True, text=True, timeout=170).stdout
pages = txt.split('\f')

AMT = re.compile(r'(?<![\w.,:/\-])\(?\$?\s?\d{1,3}(?:,\d{3})*\.\d\d(?![\d])\)?')
DASH = re.compile(r'(?<=\s)-(?=\s|$)')
CODE = re.compile(r'(?<![\d-])(\d{2}-\d{3})(?!\d)(?:\s+([12])(?=\s))?')

# A code as Cranford prints it: "20.100- 2" for "20-100 2". It is rewritten, at the same width, before the line is read.
DOTTED_CODE = re.compile(r'(?<![\d.,])(?P<group>\d{2})\.(?P<account>\d{3})-(?=\s)')


def val(s):
    neg = s.startswith('(')
    v = float(re.sub(r'[^\d.]', '', s))
    return -v if neg else v


def fix(t):
    t = re.sub(r'(\d) ,', r'\1,', t)

    return DOTTED_CODE.sub(lambda code: f'{code["group"]}-{code["account"]} ', t)


# A line that names only the kind of expense, under a department's heading.
EXPENSE_KIND = re.compile(r'(?:Salaries\s*(?:&|and)\s*Wages|Other Expenses?)', re.I)

# What a scan's leftover marks read as at the end of a label: one or two small letters, a lone S, or punctuation.
LABEL_MARKS = re.compile(r'(?:\s+(?:[a-z]{1,2}|S|[^\w\s)&]+))+$')


# The number before a scan's first line, whose full stop is not always read, as in "1 Surplus Anticipated".
SURPLUS_NUMBER = re.compile(r'^\d\.?\s+(?=Surplus Anticipated)')

# Where a scan ran two words together, as in "TotalSection" or "ofHealth". A name such as "McGinnis" is left whole.
JOINED_WORDS = re.compile(r'(?<=[a-z])(?<!\bMc)(?=[A-Z])')


def tidy_label(text):
    """A scanned label without the marks around it, and with joined words separated."""
    text = JOINED_WORDS.sub(' ', SURPLUS_NUMBER.sub('', text))
    return re.sub(r'^[-“”"\s]+', '', LABEL_MARKS.sub('', text)).rstrip(' .“”"')


def header_cols(lines):
    """right edges of the budget-year and prior-year column heads on the page"""
    for ln in lines:
        a = [m for m in re.finditer(r'(?<!\d)%d(?!\d)' % Y, ln)]
        b = [m for m in re.finditer(r'(?<!\d)%d(?!\d)' % (Y - 1), ln)]
        if a and b and 'CURRENT FUND' not in ln:
            c0 = a[0].end()
            nb = [m.end() for m in b if m.end() > c0]
            if nb:
                return c0, nb[0]
    return None


items_rev, items_app, items_util, tots = [], [], [], {}
for pn, pg in enumerate(pages, 1):
    lines = pg.split('\n')
    head = '\n'.join(lines[:12])
    is_rev = 'CURRENT FUND - ANTICIPATED REVENUES' in head
    is_app = 'CURRENT FUND - APPROPRIATIONS' in head
    if is_scan:
        # A scan's titles can have a space in a word, or a dash missing.
        titles = [re.sub(r'[^A-Z]', '', line) for line in lines[:12]]
        is_rev = any('CURRENTFUNDANTICIPATEDREVENUES' in title for title in titles)
        is_app = any('CURRENTFUNDAPPROPRIATIONS' in title for title in titles)
    um = re.search(r'DEDICATED\s+(.+?)\s+UTILITY BUDGET', head)
    # A scan's utility pages are left out: their lines were not read well enough to add up to the printed totals.
    is_util = bool(um) and not is_scan
    sheet = None
    for ln in lines:
        m = re.search(r'\bSheet\s+(\d+[a-z]?)\b', ln)
        if m and len(ln.strip()) < 40:
            sheet = m.group(1)
    if not (is_rev or is_app or is_util):
        continue
    cols = header_cols(lines)
    if not cols:
        continue
    c0, c1 = cols
    lo, hi = c0 - 8, c0 + (c1 - c0) * 0.85
    summary_page = 'Summary of Revenues' in pg
    sec = None
    block = None
    section_hdr = None
    parent = None
    parent_fcoa = None
    for ln in lines:
        if not ln.strip() or 'Docusign' in ln:
            continue
        s = fix(ln)
        m = re.search(r'Section ([A-G]):', s)
        if m and is_rev:
            sec = m.group(1)
        if 'Surplus Anticipated' in s and is_rev and not summary_page and sec is None:
            sec = 'surplus'
        m = re.search(r'\(([A-Z])\)\s+([A-Za-z ,&\-]+?(?:within|Excluded from)\s*"?CAPS"?[^"]*|[A-Za-z ,&\-]+?)(?:\s{2,}|$)', s.strip())
        # A scan's reading can lose either parenthesis.
        if is_app and re.match(r'\s*(?:\(?[A-Z]\)|\([A-Z]\s)' if is_scan else r'\s*\([A-Z]\)', s):
            section_hdr = re.sub(r'\s{2,}.*', '', s.strip())
            if is_scan:
                # A scan's gaps between words vary, so cut at the column heads instead.
                section_hdr = re.sub(r'\s+', ' ', re.sub(r'(?:for \d{4}|\d\d-\d{3}|XXXX).*', '', s)).strip()
        if is_app and 'Public and Private Programs Offset by Revenues' in s:
            block = 'grants'
        # amounts
        am = [(m.end(), val(m.group(0))) for m in AMT.finditer(s)]
        cm = CODE.search(s)
        # budget-year amount = amount whose right edge is nearest c0 within tol
        cur = None
        best = None
        for e, v in am:
            if lo <= e <= hi:
                d = abs(e - c0)
                if best is None or d < best:
                    best, cur = d, v
        # dash in the budget-year column means zero (kept only for totals)
        left_end = cm.start() if cm else (am[0][0] - len(AMT.search(s).group(0)) if am else len(s))
        if cm:
            label = s[:cm.start()].strip()
        elif am:
            first = AMT.search(s)
            label = s[:first.start()].strip()
        else:
            label = s.strip()
        if is_scan and not am and not cm:
            # Marks far to the right of a heading are not part of it.
            label = re.split(r'\s{4,}', label)[0]
        label = re.sub(r'\s{2,}', ' ', label)
        suf = cm.group(2) if cm and cm.group(2) else None
        m2 = re.search(r'\s([12])$', label)
        if m2 and not cm:
            suf = m2.group(1); label = label[:m2.start()].strip()
        label = label.lstrip('/ ').strip()
        if is_scan:
            label = tidy_label(label)
        # context heading (no amounts and no code)
        if not am and not cm:
            t = re.sub(r'[\s\-]+$', '', label)
            META = r'FCOA|Appropriated|Appropriation|Expended|Emergency\s*$|Reserved|Paid or|CAPS|GENERAL APPROPRIATIONS|GENERAL REVENUES|Sheet|CURRENT FUND|ANTICIPATED|Anticipated|Realized|XXXX|^\d+\.|Modified|Charged|continued|Continued'
            if is_scan and (len(t) < 4 or EXPENSE_KIND.fullmatch(t)):
                continue

            if t and sum(ch.isalpha() for ch in t) >= 3 and len(t) < 150 and not re.search(META, t) and not re.match(r'^\(?[A-Z]\)', t):
                parent = t
                parent_fcoa = None
            continue

        # Some budgets print a department's code on its heading, and none on the salaries and expenses below it.
        # A line with a code but no "1" or "2" (salaries or other expenses) and no amount is such a heading.
        if is_app and cm and not am and not suf and label and not (is_scan and EXPENSE_KIND.fullmatch(label)):
            parent, parent_fcoa = label, cm.group(1)
            continue

        if cur is None:
            continue
        rec = {'page': pn, 'sheet': sheet, 'label': label, 'fcoa': cm.group(1) if cm else None,
               'suffix': suf, 'amount': cur, 'parent': parent, 'parent_fcoa': parent_fcoa,
               'section': sec if is_rev else section_hdr, 'block': block}
        if is_util:
            rec['utility'] = um.group(1).strip()
            items_util.append(rec)
        elif is_rev:
            rec['summary_page'] = summary_page
            items_rev.append(rec)
        else:
            items_app.append(rec)
json.dump({'pdf': pdf, 'year': Y, 'revenues_raw': items_rev, 'appropriations_raw': items_app, 'utilities_raw': items_util}, open(out, 'w'), indent=1)
print(len(items_rev), len(items_app), len(items_util))
