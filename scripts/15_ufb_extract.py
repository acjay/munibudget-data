#!/usr/bin/env python3
"""Extract every column of every yearly Summary sheet in the DLGS User-Friendly Budget database into a long interim table.
Header rows (3: section, 4: sub-section, 5: column) are forward-filled across merged cells.
Output: data/interim/ufb_long.csv (muni_code, year, section, subsection, column, value, source_locator) and data/interim/ufb_columns_<year>.csv"""
import openpyxl, csv, re, sys
F = 'data/raw/dlgs/budgets/UFB%20Database%20-%20FINAL.xlsm'
wb = openpyxl.load_workbook(F, read_only=True, data_only=True)
out = open('data/interim/ufb_long.csv', 'w', newline=''); w = csv.writer(out); w.writerow(['muni_code', 'year', 'col_index', 'section', 'subsection', 'column', 'value', 'source_locator'])
for y in range(2016, 2027):
    ws = wb[f'{y} Summary']; rows = ws.iter_rows(min_row=1, values_only=True)
    allr = list(rows)
    r3, r4, r5 = allr[2], allr[3], allr[4]
    n = max(len(r3), len(r4), len(r5))
    sec = []; sub = []; cs = cu = ''
    for j in range(n):
        v3 = r3[j] if j < len(r3) else None; v4 = r4[j] if j < len(r4) else None
        if v3 not in (None, ''): cs = re.sub(r'\s+', ' ', str(v3)).strip(); cu = ''   # new section resets sub-section
        if v4 not in (None, ''): cu = re.sub(r'\s+', ' ', str(v4)).strip()
        sec.append(cs); sub.append(cu)
    names = [re.sub(r'\s+', ' ', str(r5[j])).strip() if j < len(r5) and r5[j] is not None else '' for j in range(n)]
    with open(f'data/interim/ufb_columns_{y}.csv', 'w', newline='') as fc:
        cw = csv.writer(fc); cw.writerow(['col_index', 'section', 'subsection', 'column'])
        for j in range(n): cw.writerow([j, sec[j], sub[j], names[j]])
    cnt = 0
    for i, r in enumerate(allr[5:], start=6):
        code = r[0] if r and r[0] is not None else ''
        code = str(code).strip()
        if not re.fullmatch(r'\d{4}', code): continue
        for j in range(5, min(len(r), n)):
            v = r[j]
            if v is None or v == '' or not names[j]: continue
            w.writerow([code, y, j, sec[j], sub[j], names[j], v, f'UFB Database - FINAL.xlsm|{y} Summary|row {i}|col {openpyxl.utils.get_column_letter(j+1)}'])
            cnt += 1
    print(y, 'rows', len(allr) - 5, 'cells', cnt, flush=True)
out.close()
