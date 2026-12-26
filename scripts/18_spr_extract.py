#!/usr/bin/env python3
"""Extract district-level School Performance Report measures for the file of one school year.
Usage: python3 -I scripts/18_spr_extract.py 2024-2025   -> data/interim/spr_<year>.csv
Sheets: EnrollmentTrendsbyGrade, ELA/MathParticipationPerformance, GraduationRateTrends, ChronicAbsenteeismTrends (district columns only; '*_State' columns skipped).
Rows are kept only when SchoolYear equals the file's own school year (trend sheets repeat earlier years in later files)."""
import openpyxl, csv, re, sys
folder = sys.argv[1]; yr = folder[:4] + '-' + folder[-2:]
F = f'data/raw/njdoe_spr/{folder}/Database_DistrictStateDetail.xlsx'
SHEETS = ['EnrollmentTrendsbyGrade', 'EnrollmentTrendsByGrade', 'ELAParticipationPerformance', 'ELALiteracyParticipationPerform', 'NJSLAELAPerformanceTrends', 'ELAPerformanceTrends',
          'MathParticipationPerformance', 'MathParticipationPerform', 'NJSLAMathPerformanceTrends', 'MathPerformanceTrends', 'GraduationRateTrends', 'GraduationRates', 'GraduatonRateTrendsProgress',
          'AccountabilityGraduationRates', 'ChronicAbsenteeismTrends', 'ChronicAbsenteeism']
wb = openpyxl.load_workbook(F, read_only=True, data_only=True)
out = open(f'data/interim/spr_{folder}.csv', 'w', newline=''); w = csv.writer(out)
w.writerow(['county_code', 'district_code4', 'district_name', 'school_year', 'sheet', 'measure', 'student_group', 'breakdown', 'value', 'value_text', 'source_locator'])
def canon(h):
    k = re.sub(r'[\s_]', '', h).lower()
    return {'countycode': 'CountyCode', 'countyname': 'CountyName', 'districtcode': 'DistrictCode', 'districtname': 'DistrictName', 'schoolyear': 'SchoolYear', 'studentgroup': 'StudentGroup', 'studentgroups': 'StudentGroup'}.get(k, h)
# Columns that say what a row's figures are for, beyond the student group: a grade or test, or a graduation rate's type and class. They label
# the row's figures (column 'breakdown') and are not figures themselves.
BREAKDOWN_COLUMNS = {'Grade': '{}', 'Grade_Subject': '{}', 'GraduationRateType': '{}', 'CohortYear': 'Cohort {}'}
def breakdown_of(row):
    return ', '.join(form.format(str(row[c]).strip()) for c, form in BREAKDOWN_COLUMNS.items() if row.get(c) not in (None, ''))
def parse(v):
    if v is None: return None, ''
    s = str(v).strip()
    m = re.fullmatch(r'(-?[\d,]*\.?\d+)%', s)
    if m: return float(m.group(1).replace(',', '')), s
    m = re.fullmatch(r'-?[\d,]*\.?\d+', s)
    if m: return float(s.replace(',', '')), s
    return None, s
avail = [s for s in SHEETS if s in wb.sheetnames]
print(folder, 'sheets found', avail, 'missing', [s for s in SHEETS if s not in wb.sheetnames], flush=True)
for sh in avail:
    ws = wb[sh]; hdr = None; n = 0
    for i, r in enumerate(ws.iter_rows(values_only=True), start=1):
        if hdr is None:
            if r and r[0] is not None and canon(str(r[0])) == 'CountyCode':
                hdr = [str(h) if h is not None else '' for h in r]
                # 2016-2017 only: the rate is in GradRatePerc, and GraduationRate says which type it is.
                if 'GradRatePerc' in hdr: hdr = ['GraduationRateType' if h == 'GraduationRate' else h for h in hdr]
            continue
        if not r or r[0] is None: continue
        d = {canon(h): v for h, v in zip(hdr, r)}; d.update(dict(zip(hdr, r)))
        sy = str(d.get('SchoolYear', '')).strip()
        if sy and sy != yr: continue
        grp = str(d.get('StudentGroup', '') or ''); breakdown = breakdown_of(d)
        for j, h in enumerate(hdr):
            if canon(h) in ('CountyCode', 'CountyName', 'DistrictCode', 'DistrictName', 'SchoolYear', 'StudentGroup') or h in BREAKDOWN_COLUMNS or h.endswith('_State') or not h: continue
            val, txt = parse(r[j])
            if val is None and not txt: continue
            w.writerow([d.get('CountyCode'), d.get('DistrictCode'), d.get('DistrictName', ''), yr, sh, h, grp, breakdown, '' if val is None else val, txt, f'{sh}|row {i}|{h}']); n += 1
    print(folder, sh, n, flush=True)
out.close()
