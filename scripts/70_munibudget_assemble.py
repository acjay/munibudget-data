#!/usr/bin/env python3
"""Assemble the munibudget data files (one JSON per covered town, covered_towns.py) from the interim files written by scripts 60-69.
Usage: python3 -I scripts/70_munibudget_assemble.py [town code ...]   (run from the repo root; every town if none is named)
Six towns start from a draft whose summary was written by hand (HAND_DRAFTED_CODES). The others get the same sections from the statewide tables (town_summary.py).
Writes data/munibudget/<Town>-latest-finances-munibudget.json. Existing summary fields are copied unchanged.
Nothing is estimated: a figure that is not in a source is listed in missing_from_this_draft with what was tried."""
import os, re, csv, json, subprocess, copy, datetime, sys
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from covered_towns import HAND_DRAFTED_CODES, read_covered_towns, towns_by_county
from population_history import read_population_history
from town_summary import debt_from_statement, summary_from_tables

ROOT = os.getcwd()
INT = os.path.join(ROOT, 'data', 'interim', 'munibudget')
OUT = os.path.join(ROOT, 'data', 'munibudget')
os.makedirs(OUT, exist_ok=True)
J = lambda n: json.load(open(os.path.join(INT, n)))
CHOSEN = 2025

# What each town's file says about itself.
ABOUT = 'The town\'s figures from the statewide tables, and from its own documents where they could be read. Years differ by measure; each section carries its own. Nothing is estimated: missing_from_this_draft lists what is not here.'

# The counties whose own budget is collected, with the file that has it (73_county_budget.py).
COUNTY_BUDGETS = {'Middlesex': 'data/counties/middlesex.json'}

TOWNS = {
    '1210': dict(name='Metuchen', file='Metuchen', budgets={2024: 'metuchen_2024', 2025: 'metuchen_2025', 2026: 'metuchen_2026'},
                 surplus=['metuchen_2025', 'metuchen_2024'], ads=['metuchen_2024'], ufb_folder='3120_Metuchen', tges='3120'),
    '1205': dict(name='Edison', file='Edison', budgets={2024: 'edison_2024', 2025: 'edison_2025', 2026: 'edison_2026'},
                 surplus=['edison_2025'], ads=['edison_2024', 'edison_2025'], ufb_folder='1290_Edison', tges='1290'),
    '1222': dict(name='South Plainfield', file='South-Plainfield', budgets={2024: 'southplainfield_2024', 2025: 'southplainfield_2025', 2026: 'southplainfield_2026'},
                 surplus=['southplainfield_2025'], ads=['southplainfield_2024'], ufb_folder='4910_South_Plainfield', tges='4910'),
    '1217': dict(name='Piscataway', file='Piscataway', budgets={2026: 'piscataway_2026'},
                 surplus=['piscataway_2025'], ads=['piscataway_2024', 'piscataway_2025'], ufb_folder='4130_Piscataway', tges='4130'),
    '1225': dict(name='Woodbridge', file='Woodbridge', budgets={}, surplus=['woodbridge_2025'], ads=['woodbridge_2025'], ufb_folder='5850_Woodbridge', tges='5850'),
    '1207': dict(name='Highland Park', file='Highland-Park', budgets={}, surplus=['highlandpark_2025'], ads=['highlandpark_2025'], ufb_folder='2150_Highland_Park', tges='2150'),
}
SCHOOL_DISTRICT = {'1210': '233120', '1205': '231290', '1225': '235850', '1207': '232150', '1222': '234910', '1217': '234130'}

# The other towns' documents, by the names that scripts 60 to 68 were run with: the adopted budgets, the year-end
# surplus and the debt statements that could be read. A town with none has only what the statewide tables give.
OTHER_TOWN_DOCUMENTS = {
    '0251': dict(budgets={2025: 'ridgewood_2025'}, surplus=['ridgewood_2025'], ads=['ridgewood_2025']),
    '0708': dict(budgets={y: f'glenridge_{y}' for y in (2024, 2025, 2026)}, surplus=['glenridge_2025'], ads=['glenridge_2025']),
    '0710': dict(budgets={2025: 'livingston_2025', 2026: 'livingston_2026'}, surplus=['livingston_2025'], ads=['livingston_2025']),
    '0719': dict(budgets={y: f'southorange_{y}' for y in (2024, 2025, 2026)}, surplus=['southorange_2025'], ads=['southorange_2025']),
    '1113': dict(budgets={2025: 'westwindsor_2025'}, surplus=['westwindsor_2025'], ads=['westwindsor_2025']),
    '1114': dict(budgets={2025: 'princeton_2025', 2026: 'princeton_2026'}, surplus=['princeton_2025'], ads=['princeton_2025']),
    '1404': dict(budgets={2025: 'chathamborough_2025', 2026: 'chathamborough_2026'}, surplus=['chathamborough_2025'], ads=['chathamborough_2025']),
    '1405': dict(budgets={y: f'chathamtownship_{y}' for y in (2024, 2025, 2026)}, surplus=['chathamtownship_2025'], ads=['chathamtownship_2025']),
    '1417': dict(budgets={2025: 'madison_2025', 2026: 'madison_2026'}, surplus=['madison_2025'], ads=['madison_2025']),
    '1806': dict(budgets={2025: 'bridgewater_2025', 2026: 'bridgewater_2026'}, surplus=['bridgewater_2025'], ads=['bridgewater_2025']),
    '2001': dict(budgets={y: f'berkeleyheights_{y}' for y in (2024, 2025, 2026)}, surplus=['berkeleyheights_2025'], ads=['berkeleyheights_2025']),
    '2003': dict(budgets={2025: 'cranford_2025', 2026: 'cranford_2026'}, surplus=['cranford_2025'], ads=['cranford_2025']),
    '2011': dict(budgets={2025: 'newprovidence_2025', 2026: 'newprovidence_2026'}, surplus=['newprovidence_2025'], ads=['newprovidence_2025']),
    '2018': dict(budgets={2025: 'summit_2025'}, surplus=['summit_2025'], ads=['summit_2025']),
    '2020': dict(surplus=['westfield_2025'], ads=['westfield_2025']),
    '1201': dict(ads=['carteret_2025']),
    '1202': dict(budgets={2024: 'cranbury_2024', 2025: 'cranbury_2025'}, surplus=['cranbury_2025'], ads=['cranbury_2025']),
    '1203': dict(budgets={2025: 'dunellen_2025', 2026: 'dunellen_2026'}, surplus=['dunellen_2025'], ads=['dunellen_2024']),
    '1204': dict(budgets={y: f'eastbrunswick_{y}' for y in (2024, 2025, 2026)}, surplus=['eastbrunswick_2025'], ads=['eastbrunswick_2025']),
    '1206': dict(budgets={2025: 'helmetta_2025'}, surplus=['helmetta_2025'], ads=['helmetta_2024']),
    '1208': dict(budgets={y: f'jamesburg_{y}' for y in (2024, 2025, 2026)}, surplus=['jamesburg_2025'], ads=['jamesburg_2024']),
    '1209': dict(budgets={y: f'oldbridge_{y}' for y in (2025, 2026)}, ads=['oldbridge_2025']),
    '1211': dict(budgets={2025: 'middlesex_2025'}, surplus=['middlesex_2025'], ads=['middlesex_2025']),
    '1212': dict(budgets={2025: 'milltown_2025', 2026: 'milltown_2026'}, surplus=['milltown_2025'], ads=['milltown_2025']),
    '1213': dict(budgets={2025: 'monroe_2025'}, surplus=['monroe_2025'], ads=['monroe_2023']),
    '1214': dict(budgets={2025: 'newbrunswick_2025'}, surplus=['newbrunswick_2025'], ads=['newbrunswick_2024', 'newbrunswick_2025']),
    '1215': dict(budgets={2025: 'northbrunswick_2025', 2026: 'northbrunswick_2026'}, surplus=['northbrunswick_2025'], ads=['northbrunswick_2024', 'northbrunswick_2025']),
    '1216': dict(budgets={2025: 'perthamboy_2025'}, ads=['perthamboy_2025']),
    '1218': dict(budgets={2025: 'plainsboro_2025'}, surplus=['plainsboro_2025'], ads=['plainsboro_2025']),
    '1219': dict(budgets={2025: 'sayreville_2025'}, surplus=['sayreville_2025'], ads=['sayreville_2024', 'sayreville_2025']),
    '1220': dict(budgets={2025: 'southamboy_2025'}, surplus=['southamboy_2025'], ads=['southamboy_2024', 'southamboy_2025']),
    '1221': dict(budgets={2025: 'southbrunswick_2025', 2026: 'southbrunswick_2026'}, surplus=['southbrunswick_2025'], ads=['southbrunswick_2024', 'southbrunswick_2025']),
    '1223': dict(budgets={2025: 'southriver_2025'}, ads=['southriver_2025']),
    '1224': dict(ads=['spotswood_2024']),
}
COVERED_TOWNS = read_covered_towns(ROOT)
for code, town in COVERED_TOWNS.items():
    if code not in HAND_DRAFTED_CODES:
        TOWNS[code] = {'name': town.place, 'file': town.place.replace(' ', '-'), 'budgets': {}, 'surplus': [], 'ads': [], **OTHER_TOWN_DOCUMENTS.get(code, {})}

base_one = json.load(open(os.path.join(INT, 'base_Metuchen-latest-finances-draft.json')))
base_all = json.load(open(os.path.join(INT, 'base_NJ-municipalities-latest-finances-draft.json')))
by_code = {m['town']['dlgs_code']: m for m in base_all['municipalities']}

def chk(name, ok, detail, not_run=None):
    if not_run: return {'name': name, 'result': 'not run', 'detail': not_run}
    return {'name': name, 'result': 'passed' if ok else 'failed', 'detail': detail}

def fmt(x): return f'{x:,.2f}'

# ---------- utility budgets from the raw utility rows ----------
def utility_budgets(rows, year, source):
    out = {}
    for u in dict.fromkeys(r['utility'] for r in rows):
        rr = [r for r in rows if r['utility'] == u]
        i_rev = next((i for i, r in enumerate(rr) if r['fcoa'] == '08-599'), None)
        rev_rows = rr[:i_rev + 1] if i_rev is not None else rr
        app_rows = rr[i_rev + 1:] if i_rev is not None else []
        tot_rev = next((r for r in rev_rows if r['fcoa'] == '08-599'), None)
        tot_app = next((r for r in app_rows if r['fcoa'] == '55-599'), None)
        def line(r):
            lab = r['label'] or None
            d = {'label_in_source': lab, 'fcoa': r['fcoa'], 'amount': r['amount'], 'source_page': r['page'], 'source_sheet': r['sheet']}
            if lab is None:
                d['note'] = 'amount printed on an unlabelled line between the Rents (08-503) and Miscellaneous (08-505) captions; not attributed to either'
            return d
        rev = [line(r) for r in rev_rows if r['fcoa'] not in ('08-500', '08-599')]
        app = [line(r) for r in app_rows if r['fcoa'] != '55-599']
        sr, sa = sum(x['amount'] for x in rev), sum(x['amount'] for x in app)
        surplus = next((r['amount'] for r in rev_rows if r['fcoa'] == '08-501'), None)
        out[u] = {'year': year, 'source': source, 'revenue_lines': rev, 'appropriation_lines': app,
                  'total_revenues': {'value': tot_rev['amount'] if tot_rev else None, 'fcoa': '08-599', 'source_page': tot_rev['page'] if tot_rev else None},
                  'total_appropriations': {'value': tot_app['amount'] if tot_app else None, 'fcoa': '55-599', 'source_page': tot_app['page'] if tot_app else None},
                  'funding_source': {'operating_surplus_anticipated_08-501': surplus,
                                     'other_revenue': round(sr - (surplus or 0), 2),
                                     'note': 'funding source = the utility revenue lines above (operating surplus plus the remaining revenue lines)'},
                  'checks': [chk(f'{u} utility: revenue lines sum to total revenues (08-599)', tot_rev and abs(sr - tot_rev['amount']) < 0.01, f'lines {fmt(sr)} vs printed {fmt(tot_rev["amount"]) if tot_rev else None}'),
                             chk(f'{u} utility: appropriation lines sum to total appropriations (55-599)', tot_app and abs(sa - tot_app['amount']) < 0.01, f'lines {fmt(sa)} vs printed {fmt(tot_app["amount"]) if tot_app else None}'),
                             chk(f'{u} utility: total revenues equal total appropriations', tot_rev and tot_app and abs(tot_rev['amount'] - tot_app['amount']) < 0.01, f'{tot_rev and tot_rev["amount"]} vs {tot_app and tot_app["amount"]}')]}
    return out

def load_ufb_levy_columns(folder):
    pdf = os.path.join(ROOT, 'data', 'raw', 'njdoe_ufb', folder, 'UFB_2025-26.pdf')
    t = subprocess.run(['pdftotext', '-layout', pdf, '-'], capture_output=True, text=True).stdout
    res = {}
    for acct in ('10-1210', '40-1210'):
        for ln in t.splitlines():
            if acct in ln and 'Local Tax Levy' in ln:
                nums = [int(x.replace(',', '')) for x in re.findall(r'(?<![\d,])\d{1,3}(?:,\d{3})+(?![\d,])|(?<![\d,])\d+(?![\d,])', ln.split(acct, 1)[1])]
                res[acct] = nums[-3:]
                break
    return res

def woodbridge_surplus():
    rel = 'town_woodbridge/ADID370__Audit_Report_Fiscal_Year_2025.pdf'
    pages = subprocess.run(['pdftotext', '-layout', os.path.join(ROOT, 'data', 'raw', rel), '-'], capture_output=True, text=True).stdout.split('\f')
    for i, p in enumerate(pages):
        if 'FUND BALANCE, JULY 1' in p and 'CURRENT FUND' in p and 'Utilized as Anticipated Revenue' in p:
            g = lambda pat: int(re.search(pat + r'[^\n]*?\s([\d,]{5,})\s+\$?\s*[\d,]{5,}', p).group(1).replace(',', ''))
            r = dict(found=True, name='woodbridge_2025', source_file=rel, source_page=i + 1,
                     fiscal_year_note='Woodbridge Township reports on a fiscal year ending June 30 (audit headed "for the fiscal years ended June 30, 2025 and 2024"), not the calendar year',
                     opening_balance_jan1=g(r'FUND BALANCE, JULY 1'), statutory_excess_to_fund_balance=g(r'Statutory Excess to Fund Balance'),
                     appropriated_in_budget_cash=g(r'Utilized as Anticipated Revenue'), closing_balance_dec31=g(r'FUND BALANCE, JUNE 30'))
            r['reconciliation'] = {'opening+excess-utilized': r['opening_balance_jan1'] + r['statutory_excess_to_fund_balance'] - r['appropriated_in_budget_cash'],
                                   'closing_printed': r['closing_balance_dec31']}
            r['reconciliation']['passes_after_other_rows'] = r['reconciliation']['opening+excess-utilized'] == r['closing_balance_dec31']
            return r
    return {'found': False, 'source_file': rel}

def surplus_statement(name):
    """One town's surplus for one year: copied from its audit or a scanned statement (data/manual/surplus_statements.json),
    or read by script 67."""
    if name == 'woodbridge_2025':
        return woodbridge_surplus()

    copied = json.load(open(os.path.join(ROOT, 'data', 'manual', 'surplus_statements.json'))).get(name)
    if copied is None:
        return J(f'surplus_{name}.json')

    calculated = round(copied['opening_balance_jan1'] + copied['excess_from_operations'] - copied['appropriated_in_budget_cash'], 2)
    return {'found': True, 'name': name, **copied,
            'reconciliation': {'opening+excess-appropriated': calculated, 'closing_printed': copied['closing_balance_dec31'],
                               'passes_after_other_rows': calculated == copied['closing_balance_dec31']}}


# Towns whose budget year does not match the calendar year that the levy is for.
FISCAL_YEAR_TOWNS = {
    '1215': 'North Brunswick budgets by state fiscal year (July to June), so its 2025 budget is for July 2024 to June 2025, and the levy, for the calendar year, draws on two budgets',
}

# Why each town without a 2025 budget has none.
BUDGET_GAPS = {
    '0711': 'its website refuses scripts, so its documents were not collected',
    '0712': 'its website refuses scripts, so its documents were not collected',
    '0713': 'its website refuses scripts, so its documents were not collected',
    '2016': 'the documents collected do not include a budget',
    '2020': 'the budgets collected are as introduced, not as adopted',
    '1201': 'the adopted budgets collected are for 2019 and 2022, and scanned',
    '1224': 'the borough\'s website has only the budget as introduced in May 2025, not as adopted',
}


# Towns that share a school district and that its budget names in another way.
SCHOOL_BUDGET_NAMES = {'0719': 'So Orange Vil Twp'}


def describe_other_district(section, district, school, code, checks, abstract_levy, town_school_levy):
    """Correct the parts of a `school_district` section that differ from the hand-drafted towns', and check its levy.

    A district that several towns share gets `town_share`, the town's part of the levy that the budget prints for each
    town. The section's amounts stay the whole district's. A district that stops at grade 8 gets a note that its
    spending includes tuition for older students.
    """
    levies = school['levies_by_town']
    # The budgets shorten some names ("N Brunswick Twp"), which only matters in a district with several towns.
    names = (COVERED_TOWNS[code].full_name, COVERED_TOWNS[code].place + ' ', SCHOOL_BUDGET_NAMES.get(code, '-'))
    [town_levy] = [levy for name, levy in levies.items() if len(levies) == 1 or name.startswith(names)]
    # Summit and Montclair raise part of the school tax in their own budgets, not the school district's. The Abstract lists
    # that part apart, as the local school levy.
    checks.append(chk('school: the town\'s levy printed in the school budget equals the Abstract school levy (item 1)', abs(town_levy - (abstract_levy - town_school_levy)) < 1,
                      f'school budget {fmt(town_levy)} vs Abstract tax-year 2025 {fmt(abstract_levy)}' + (f', without the {fmt(town_school_levy)} that the town raises in its own budget' if town_school_levy else '')))
    if town_school_levy:
        section['town_school_levy_note'] = f'The town also raised {fmt(town_school_levy)} in 2025 for schools in its own budget. It is not in the district\'s, so not in this section.'
    section.pop('regional_district')
    section['tges_note'] = section['tges_note'].replace('amounts per pupil for the K-12 group', 'amounts per pupil, compared within the group each entry names')
    if len(levies) > 1:
        total = sum(levies.values())
        section['town_share'] = {'value': round(town_levy / total, 6), 'source': school['source_file'].split(' (')[0],
                                 'note': 'the town\'s levy / the levies of every town in the district, as the budget prints them under Estimated Tax Rates ("Total School Levy"): '
                                         + ', '.join(f'{name} {fmt(levy)}' for name, levy in levies.items())}
        section['shared_district_note'] = 'Every amount in this section is the whole district\'s, not the town\'s.'
    if not district['grades'].endswith('12'):
        tuition = sum(line['amount_2025_26'] or 0 for line in section['spending_lines'] if (line['account'] or '').startswith('11-000-100'))
        section['older_students_note'] = f'The district teaches grades {district["grades"]}. It pays other districts tuition for its older students, which is in spending_lines (11-000-100-XXX, {fmt(tuition)}, with tuition for special education).'
        checks.append(chk('school: tuition for older students is in the spending lines', tuition > 0, fmt(tuition)))


def tidy_rows(fn, pred):
    return [r for r in csv.DictReader(open(os.path.join(ROOT, 'data', 'tidy', fn), newline='')) if pred(r)]

# How many municipalities each covered county has, for the names of the checks.
MUNICIPALITY_COUNTS = {
    county: len(tidy_rows('municipalities.csv', lambda r: r['county'] == county)) for county in towns_by_county(ROOT)
}

ads_all = J('ads_summary.json')
if os.path.exists(os.path.join(INT, 'ads_tier2.json')):
    ads_all |= J('ads_tier2.json') | json.load(open(os.path.join(ROOT, 'data', 'manual', 'debt_statements.json')))
generated = datetime.date.today().isoformat()
results = {}

def condominium_problem(condo):
    """Why a town's condominium counts cannot be used, or None if they can.

    A count of none may only mean that the town does not mark its units, or gives each one a lot of its own, so it is
    never shown as a fact.
    """
    units, lots = condo['condo_class2_parcels'], condo['master_lots_with_condos']
    # In Princeton and Madison, nearly every unit has a lot of its own, so the few that share one say little.
    has_lot_for_each_unit = lots > units / 2
    if condo['units_in_master_lots_with_5plus_condo_units'] > 0 and not has_lot_for_each_unit:
        return None

    if units > 2 and lots < units:
        return f'the tax list marks {units} condominium units, but gives most of them a lot of their own, so units in the same complex cannot be told'

    if units > 2:
        return f'the tax list marks {units} condominium units, but gives each a lot of its own, so units in the same complex cannot be told'

    return f'the tax list marks {condo["condo_class2_parcels"]} condominium units, so the town probably does not mark them'


for mc, T in TOWNS.items():
    if sys.argv[1:] and mc not in sys.argv[1:]:
        continue

    has_draft = mc in HAND_DRAFTED_CODES
    nm = T['name']
    base = {**copy.deepcopy(base_one), '_about': ABOUT} if mc == '1210' else None
    if not has_draft:
        population = J(f'acs_{mc}.json')['tables']['B01003']['rows'][0]['estimate']
        base = {'_about': ABOUT,
                'prepared': generated, **summary_from_tables(Path(ROOT), COVERED_TOWNS[mc], J(f'levy_{mc}.json'), population)}
    if base is None:
        e = by_code[mc]; base = {'_about': ABOUT, 'prepared': base_all['prepared']}
        for k, v in e.items(): base[k] = copy.deepcopy(v)

        # The group a town was added in, which means nothing to a reader.
        base['town'].pop('tier')

    if mc == '1210':
        base['missing_from_earlier_summary_draft'] = base.pop('missing_from_this_draft')  # renamed only: the value is unchanged
    doc = base
    checks, missing = [], []
    county_name = COVERED_TOWNS[mc].county
    levy, acs, county, condo, school = J(f'levy_{mc}.json'), J(f'acs_{mc}.json'), J(f'county_{mc}.json'), J(f'condos_{mc}.json'), J(f'school_{mc}.json')
    budgets = {y: J(f'{n}_lines.json') for y, n in T['budgets'].items()}

    if has_draft: doc['munibudget_data_request'] = {
        'request_file': '2134dce0-munibudget-data-request.md (attached to the chat)',
        'prepared_on': generated,
        'chosen_year': CHOSEN,
        'why_this_year': ('2025 is the one year in which all of these exist: the Division of Taxation Abstract of Ratables levy split (tax year 2025), ACS 2020-2024 (latest 5-year file), '
                          'the MOD-IV 2025 tax list, the school district User Friendly Budget 2025-26 and the 2025 Annual Financial Statement or audit; adopted line-level municipal budgets for 2024, 2025 and 2026 exist for Metuchen, Edison and South Plainfield. '
                          'Where a figure exists for 2026 or 2024 it is given in the section\'s other_years block.'),
        'year_conventions': {'budget_year': 'municipal budgets are calendar-year budgets (Woodbridge reports on a June 30 fiscal year; its budgets were not readable)',
                             'school_year': 'school figures are the 2025-26 school year budget; the tax-year 2025 Abstract school levy mixes the 2024-25 and 2025-26 school-year levies, see school_district checks',
                             'acs': 'ACS 5-year 2020-2024',
                             'debt': 'Annual Debt Statement for budget year N is as of December 31 of year N'},
        'towns_complete_for_this_stage': nm in ('Metuchen', 'Edison', 'South Plainfield'),
    }
    doc['site_opening'] = {'year': CHOSEN, 'town': doc['town']['name'] if 'name' in doc['town'] else nm + ' (see town)', 'county': doc['town'].get('county'),
                           'population': next(({'value': r['estimate'], 'margin_of_error': r['margin_of_error'], 'table': 'B01003', 'row': r['row'], 'year': 'ACS 5-year 2020-2024', 'source': acs['source_file_pattern'].split(' (')[0]} for r in acs['tables']['B01003']['rows'] if r['row'] == 'Total'), None),
                           'budget_total_revenues': ({'value': budgets[CHOSEN]['printed_totals']['revenues']['13-299'], 'year': CHOSEN, 'fcoa': '13-299', 'source': budgets[CHOSEN]['source_pdf']} if CHOSEN in budgets else None)}

    # The years with a levy. Essex County's Abstract for 2026 was not published when it was collected (G-7).
    levy_years = [y for y in ('2024', '2025', '2026') if y in levy]

    # ---------------- item 1: levy split ----------------
    lv = {'year': CHOSEN, 'source': 'NJ Division of Taxation, Abstract of Ratables, ' + county_name + ' County files (nj_taxation/abstract_of_ratables/' + county_name + '<year>.xlsx); special districts from tidy tax_levies.csv built from the same file',
          'figures': levy[str(CHOSEN)]['figures'], 'special_and_fire_districts': levy[str(CHOSEN)]['special_and_fire_districts'], 'checks': levy[str(CHOSEN)]['checks'],
          'other_years': {y: {'year': int(y), 'figures': levy[y]['figures'], 'special_and_fire_districts': levy[y]['special_and_fire_districts'], 'checks': levy[y]['checks']} for y in levy_years if y != str(CHOSEN)}}
    doc['levy_split'] = lv
    for y in levy_years:
        for c in levy[y]['checks']:
            checks.append({**c, 'name': f'levy split {y}: ' + c['name']})
        # municipal + library = budget amount to be raised by taxes
        fg = levy[y]['figures']
        mp, ml, mo = fg['municipal_purpose']['value'], fg['municipal_library']['value'], fg['municipal_open_space']['value']
        yi = int(y)
        if mc in FISCAL_YEAR_TOWNS:
            checks.append(chk(f'levy {y}: municipal purpose + municipal library = budget 07-199', None, None, not_run=FISCAL_YEAR_TOWNS[mc]))
        elif yi in budgets:
            t = budgets[yi]['printed_totals']['revenues'].get('07-199')
            # A town with a Type I school district raises part of the school tax in its own budget, and the levy counts
            # that part as school tax.
            school_part = sum(line['amount'] for line in budgets[yi]['revenue_lines'] if line['fcoa'] == '07-191')
            t = round(t - school_part, 2)
            ok1, ok2 = abs(mp + ml - t) < 0.01, abs(mp + ml + mo - t) < 0.01
            checks.append(chk(f'levy {y}: municipal purpose + municipal library = budget amount to be raised by taxes (07-199)', ok1 or ok2,
                              f'municipal {fmt(mp)} + library {fmt(ml)}' + (f' + open space {fmt(mo)}' if not ok1 and ok2 else '') + f' = {fmt(mp + ml + (mo if not ok1 and ok2 else 0))} vs 07-199 {fmt(t)}' + (f', without the {fmt(school_part)} for school purposes (07-191)' if school_part else '')))
        else:
            checks.append(chk(f'levy {y}: municipal purpose + municipal library = budget 07-199', None, None, not_run=f'no line-level adopted budget for {y} for {nm}'))

    # ---------------- items 2 & 3 ----------------
    def budget_block(y):
        b = budgets[y]
        return {'year': y, 'source': b['source_pdf'], 'lines': b['revenue_lines'], 'by_category': b['revenue_by_category'], 'printed_totals': b['printed_totals']['revenues']}
    def approp_block(y):
        b = budgets[y]
        return {'year': y, 'source': b['source_pdf'], 'lines': b['appropriation_lines'], 'by_category': b['appropriation_by_category'], 'printed_totals': b['printed_totals']['appropriations'],
                'utility_budgets': utility_budgets(b['utility_budget_lines'], y, b['source_pdf'])}
    na = ('No line-level (FCOA) municipal budget for 2025 was readable for ' + nm + '.')
    if CHOSEN in budgets:
        rev = budget_block(CHOSEN); app = approp_block(CHOSEN)
    else:
        rev = {'year': CHOSEN, 'lines': None, 'not_available': na}; app = dict(rev)
    rev['other_years'] = {str(y): budget_block(y) for y in budgets if y != CHOSEN}
    app['other_years'] = {str(y): approp_block(y) for y in budgets if y != CHOSEN}
    if mc in FISCAL_YEAR_TOWNS:
        rev['fiscal_year_note'] = app['fiscal_year_note'] = FISCAL_YEAR_TOWNS[mc]
    doc['budget_revenues'] = rev; doc['budget_appropriations'] = app
    for y, b in budgets.items():
        for c in b['checks']:
            checks.append({**c, 'name': f'budget {y}: ' + c['name']})
        for u, ub in approp_block(y)['utility_budgets'].items():
            for c in ub['checks']:
                checks.append({**c, 'name': f'budget {y}: ' + c['name']})

    # ---------------- item 4: school ----------------
    school_folder = school['source_file'].split('/')[1]
    ufb = load_ufb_levy_columns(school_folder)
    tot_cols = [sum(ufb.get(a, [0, 0, 0])[i] for a in ('10-1210', '40-1210')) for i in range(3)]
    ab = {y: sum(levy[y]['figures'][k]['value'] for k in ('school_district', 'school_regional_consolidated_joint', 'school_local') if k in levy[y]['figures']) for y in levy_years}
    rev_groups = school['general_fund_summary']
    enrol = {r['category']: {'2023-24': r['values'][0], '2024-25': r['values'][1], '2025-26_estimate': r['values'][2], 'page': r['page']} for r in school['advertised_enrollment_rows']}
    sd = next(r for r in tidy_rows('school_districts.csv', lambda r: r['district_code'][2:] == school_folder.split('_')[0]))
    reg_note = (f'{sd["name"]} (district code {sd["district_code"]}) serves grades {sd["grades"]} and its member municipality is only {sd["member_munis"]} '
                f'(NJDOE school performance report district file); it does not send students to a regional district for any regular grades. Students placed out of district for special education are in the enrollment rows (Sent to Other Districts Special Ed, In Private School Placements).')
    doc['school_district'] = {
        'year': '2025-26 school year', 'source': school['source_file'], 'district': sd['name'], 'district_code': sd['district_code'], 'grades': sd['grades'],
        'regional_district': {'sends_students_to_regional_district': False, 'note': reg_note},
        'revenues_general_fund': {'local_tax_levy_base_budget_10-1210': school['local_levy_general_fund'], 'local_tax_levy_debt_service_40-1210': school['local_levy_debt_service'],
                                  'local_levy_total': school['local_levy_in_ufb'], 'state_aid': rev_groups.get('state_aid'), 'federal': rev_groups.get('federal'),
                                  'tuition': rev_groups.get('tuition', 0), 'other_local': rev_groups.get('other_local'), 'fund_balance_and_other_sources': rev_groups.get('fund_balance_and_other_sources'),
                                  'general_fund_total_printed': school['general_fund_total_printed'], 'note': 'general-fund revenues (10-xxx); the local levy total adds the debt service fund levy (40-1210)'},
        'revenue_lines': school['revenue_lines'],
        'spending_lines': school['appropriation_lines'],
        'enrollment': enrol,
        'enrollment_note': 'UFB enrollment table: 2023-24 and 2024-25 actual, 2025-26 estimate as printed',
        'cost_per_pupil_tges': school['tges_2025_26'],
        'tges_note': 'NJDOE Taxpayers\' Guide to Education Spending 2026 release: amounts per pupil for the K-12 group; 2023-24 and 2024-25 actual, 2025-26 budgeted',
        'local_levy_by_school_year': {'2023-24': tot_cols[0], '2024-25': tot_cols[1], '2025-26': tot_cols[2]},
        'abstract_school_levy_by_tax_year': ab,
    }
    sc = doc['school_district']
    if not has_draft:
        describe_other_district(sc, sd, school, mc, checks, ab['2025'], levy['2025']['figures']['school_local']['value'])
    avg = (tot_cols[1] + tot_cols[2]) / 2
    rel = ('equal to the average of the 2024-25 and 2025-26 school-year levies' if abs(avg - ab['2025']) <= 1 else
           'equal to the 2025-26 levy' if tot_cols[2] == ab['2025'] else 'equal to the 2024-25 levy' if tot_cols[1] == ab['2025'] else None)
    if has_draft: checks.append(chk('school: local levy in the school budget equals the Abstract school levy (item 1)', rel is not None,
                      f'Abstract tax-year 2025 school levy {fmt(ab["2025"])}; school-year levies 2024-25 {fmt(tot_cols[1])}, 2025-26 {fmt(tot_cols[2])}; average {fmt(avg)}' + (f'; Abstract is {rel}' if rel else f'; no direct equality: difference from average {fmt(ab["2025"] - avg)}, from 2025-26 {fmt(ab["2025"] - tot_cols[2])}')))
    checks.append(chk('school: general-fund revenue lines sum to the printed Total Operating Budget', abs(school['general_fund_total_printed'] - school['general_fund_lines_sum']) < 1, f'lines {fmt(school["general_fund_lines_sum"])} vs printed {fmt(school["general_fund_total_printed"])}'))

    # ---------------- item 5: county ----------------
    doc['county_share'] = {'year': CHOSEN, 'source': f'Abstract of Ratables, {county_name} County files (county columns and printed county total row)', 'county': county_name,
                           **county[str(CHOSEN)], 'other_years': {y: county[y] for y in levy_years if y != str(CHOSEN)},
                           # Most counties' own budgets are not collected.
                           **({'county_budget': COUNTY_BUDGETS[county_name]} if county_name in COUNTY_BUDGETS else {}),
                           'not_collected': 'a separately printed apportionment ratio; see missing_from_this_draft'}
    for y in levy_years:
        for k, v in county[y]['checks']['sum_of_municipality_rows_equals_printed_county_total'].items():
            checks.append(chk(f'county {y}: sum of the {MUNICIPALITY_COUNTS[county_name]} municipalities equals the printed county total ({k})', v['passed'], f'sum {fmt(v["sum_of_municipality_rows"])} vs printed {fmt(v["printed_total"])}'))

    # ---------------- item 6: ACS ----------------
    def rows_of(t): return [{'table': r['table'], 'row': r['row'], 'estimate': r['estimate'], 'margin_of_error': r['margin_of_error'], **{k: r[k] for k in ('margin_of_error_code', 'estimate_code', 'is_capped', 'capped_note') if k in r}} for r in acs['tables'][t]['rows']]
    doc['census_acs'] = {'year': 'ACS 5-year 2020-2024', 'source': acs['source_file_pattern'], 'geo_id': acs['geo_id'], 'name': acs['name'],
                         'tables': {t: {'title': acs['tables'][t]['title'], 'universe': acs['tables'][t]['universe'], 'rows': rows_of(t)} for t in acs['tables']},
                         'site_grouping': {'definition': '1-4 units in structure = homes; 5 or more units = apartments; mobile home, boat, RV, van = other (margin of error: square root of the sum of squared margins)',
                                           'B25033_population_by_tenure': acs['site_grouping_B25033_population'], 'B25032_housing_units_by_tenure': acs['site_grouping_B25032_housing_units']}}
    checks.append({**acs['check_population'], 'name': 'ACS: ' + acs['check_population']['name']})
    checks.append({**acs['check_tenure_totals'], 'name': 'ACS: ' + acs['check_tenure_totals']['name']})
    checks.append({**acs['check_table_totals'], 'name': 'ACS: ' + acs['check_table_totals']['name']})

    doc['population_history'] = read_population_history(Path(ROOT) / 'data' / 'raw', read_covered_towns(ROOT)[mc])

    # ---------------- item 7: condos ----------------
    ra = tidy_rows('ratables.csv', lambda r: r['muni_code'] == mc and r['year'] == str(CHOSEN) and r['property_class'] == '2')
    doc['condominiums'] = {'year': CHOSEN, 'source': condo['source']['file'], 'fields_used': condo['source']['fields'],
                           **{k: condo[k] for k in ('condo_class2_parcels', 'condo_class2_net_value', 'class2_parcels_all', 'class2_net_value_all', 'condo_share_of_class2_parcels', 'condo_share_of_class2_value', 'master_lots_with_condos',
                                                    'units_in_master_lots_with_5plus_condo_units', 'value_in_master_lots_with_5plus_condo_units', 'units_sharing_a_street_address_with_5plus_units', 'value_sharing_a_street_address_with_5plus_units')},
                           'method': condo['method'], 'value_basis': 'MOD-IV net value (land + improvement) of each condo parcel; the same basis as the class totals in ratables.csv'}
    condo_problem = None if has_draft else condominium_problem(condo)
    if condo_problem:
        doc['condominiums'] = None
    elif ra:
        checks.append(chk('condos: class-2 parcel count and net value match the tidy MOD-IV class total', int(float(ra[0]['parcel_count'])) == condo['class2_parcels_all'] and abs(float(ra[0]['assessed_value']) - condo['class2_net_value_all']) < 1,
                          f'extract {condo["class2_parcels_all"]} parcels / {fmt(condo["class2_net_value_all"])} vs tidy {ra[0]["parcel_count"]} / {fmt(float(ra[0]["assessed_value"]))}'))

    # ---------------- item 8: debt, surplus, PILOTs ----------------
    ads = {k: ads_all[k] for k in T['ads']}
    ufb_debt = tidy_rows('debt.csv', lambda r: r['muni_code'] == mc and r['basis'] == 'ufb' and r['year'] in ('2024', '2025', '2026'))
    app_cat_year = {y: b['appropriation_by_category'].get('debtService') for y, b in budgets.items()}
    doc['debt_detail'] = {'year': CHOSEN, 'source': 'Annual Debt Statements (NJ DCA form) filed by the municipality; where none was collected, only the UFB-basis rows are given',
                          'annual_debt_statements': {k: {**v, 'statement_as_of': v['statement_date'] if v.get('printed_in') else f'December 31, {k.rsplit("_", 1)[1]}'} for k, v in ads.items()},
                          'debt_service_in_budget_appropriations': {'definition': 'sum of lines categorised debtService in the adopted budget (item 3)', 'by_year': app_cat_year},
                          'ufb_basis_rows': [{k: r[k] for k in ('year', 'gross_debt', 'net_debt', 'annual_debt_service', 'total_principal_outstanding_service', 'total_interest_service', 'source_file', 'source_locator')} for r in ufb_debt],
                          'ufb_basis_note': 'Rows from the Division of Local Government Services UFB database (tidy debt.csv, basis ufb). Never added to the ADS rows: the two bases differ for some towns (e.g. Edison).'}
    for k, v in ads.items():
        for ck, cv in (v.get('checks') or {}).items():
            checks.append(chk(f'ADS {k}: {ck.replace("_", " ")}', cv, str(v['rows'].get('total'))))
    # The other drafts of towns with a statement have this section already.
    if not has_draft or (ads and 'debt' not in doc):
        latest = max(ads, key=lambda name: name.rsplit('_', 1)[1], default=None)
        doc['debt'] = debt_from_statement(int(latest.rsplit('_', 1)[1]), ads[latest]) if latest else None
        if latest:
            printed = doc['debt']['net_debt_pct_of_basis']['value']
            computed = 100 * doc['debt']['net_debt']['value'] / doc['debt']['equalized_valuation_basis_3yr_avg']['value']
            # The form prints three decimals; some audits round to two.
            tolerance = 0.005 if ads[latest].get('printed_in') == 'audit' else 0.001
            checks.append(chk(f'ADS {latest}: net debt / valuation basis equals the printed percent', abs(printed - computed) < tolerance, f'{computed:.4f} vs {printed}'))
    surplus = []
    for k in T['surplus']:
        surplus.append(surplus_statement(k))
    doc['surplus_detail'] = {'year': CHOSEN, 'source': 'Annual Financial Statement (current fund surplus sheet) or audit', 'statements': surplus}
    for s in surplus:
        if s.get('found'):
            checks.append(chk(f'surplus {s["name"]}: opening + excess - appropriated {"(+/- other rows) " if s.get("other_rows") else ""}= closing', s['reconciliation']['passes_after_other_rows'], json.dumps(s['reconciliation'])))
            sy = int(s['name'].rsplit('_', 1)[1])
            if sy in budgets:
                bs = sum(l['amount'] for l in budgets[sy]['revenue_lines'] if l['fcoa'] == '08-101')
                checks.append(chk(f'surplus {s["name"]}: amount appropriated in the AFS equals the budget surplus anticipated (08-101)', abs(bs - s['appropriated_in_budget_cash']) < 0.01, f'AFS {fmt(s["appropriated_in_budget_cash"])} vs budget {fmt(bs)}'))
    pil = tidy_rows('pilots.csv', lambda r: r['muni_code'] == mc and r['year'] in ('2024', '2025') and r['project_or_property'].startswith('TOTAL'))
    budget_pilots = {str(y): [{k: l[k] for k in ('label_in_source', 'fcoa', 'amount', 'source_page', 'source_sheet')} for l in b['revenue_lines'] if l['category'] == 'pilots'] for y, b in budgets.items()}
    doc['pilots_by_agreement'] = {'year': CHOSEN, 'by_agreement': None,
                                  'not_available': 'No per-agreement PILOT list (project, parcel, amount) was collected. Given instead: PILOT revenue lines in the adopted budget and the aggregate long-term exemption/PILOT total from the UFB database.',
                                  'budget_pilot_revenue_lines': budget_pilots,
                                  'ufb_aggregate_long_term_exemptions_and_pilots': [{k: r[k] for k in ('year', 'amount', 'assessed_value', 'taxes_if_billed_at_full_rate', 'source_file', 'source_locator')} for r in pil],
                                  'ufb_aggregate_note': 'year = calendar year of the UFB prior-year block (UFB year minus 1); aggregate by category, not per project'}

    # ---------------- missing ----------------
    if not has_draft:
        if condo_problem:
            missing.append({'item': 'item 7: condominiums', 'tried': condo_problem, 'next': 'the municipal tax map, or the associations\' filings'})
        if '2026' not in levy_years:
            missing.append({'item': 'item 1: 2026 tax levy', 'tried': f'the state had not published the 2026 Abstract of Ratables for {county_name} County', 'next': 'check the Division of Taxation\'s site again'})
        if county_name not in COUNTY_BUDGETS:
            missing.append({'item': 'item 5: the county\'s own budget', 'tried': f'the budget of {county_name} County was not collected', 'next': 'the county\'s website'})
        if CHOSEN not in budgets:
            missing.append({'item': 'items 2 and 3: 2025 municipal budget by line', 'tried': BUDGET_GAPS.get(mc, 'the town\'s own documents have not been read yet'), 'next': 'see docs/gaps.md'})
        doc['condominiums'] = doc.pop('condominiums')
    elif CHOSEN not in budgets:
        if mc == '1217':
            missing.append({'item': 'items 2 and 3: 2025 adopted budget by line (FCOA)', 'tried': 'Piscataway\'s files named 2023-2025 adopted budget are the UFB workbook or a 20-page UFB summary with no FCOA lines; only the 2026 certified budget has line detail, so 2026 is given in other_years',
                            'next': 'ask the Piscataway clerk for the 2025 adopted budget in state format, or accept 2026 as the only line-level year'})
        elif mc == '1225':
            missing.append({'item': 'items 2 and 3: municipal budget by line (2024, 2025, 2026)', 'tried': 'FY2025 and FY2026 adopted budgets downloaded from the township site are scanned images (about 100 characters of text per file); they have not been read with OCR',
                            'next': 'OCR the Woodbridge budgets (needs your decision, see earlier question about OCR of scanned files)'})
        else:
            missing.append({'item': 'items 2 and 3: municipal budget by line', 'tried': 'hpboro.com returned 403 for every request and no budget or audit file from the town was downloaded; the Playwright route was declined; only DLGS/Taxation statewide files exist for Highland Park',
                            'next': 'you download the adopted budgets from the town site in your own browser, or approve another route'})
    missing.append({'item': 'item 5: a printed apportionment ratio for the county levy', 'tried': 'the Abstract of Ratables gives each town\'s levy but not the ratio; the share here is computed from it',
                    'next': 'the county board of taxation\'s equalization table may print it'})
    missing.append({'item': 'item 7: condominium parcels in buildings of 5 or more units', 'tried': 'MOD-IV has a qualifier (condo unit) and a master lot but no building identifier; two proxies are given (units in master lots with 5+ units: upper bound; units sharing the same street address text with 5+ units: lower bound)',
                    'next': 'a building count needs the municipal tax map or the condominium association filings'})
    missing.append({'item': 'item 8: PILOTs by agreement', 'tried': 'tidy pilots.csv holds the UFB aggregate by category only; adopted budget PILOT revenue lines are given; no per-agreement list was found in the files collected', 'next': 'DLGS PILOT filings or the town\'s PILOT list'})
    if not T['ads'] or CHOSEN not in {int(k.rsplit('_', 1)[1]) for k in T['ads']}:
        missing.append({'item': 'item 8: Annual Debt Statement for December 31, 2025', 'tried': ('no 2025 statement collected; ' + ('the most recent collected is ' + ', '.join(T['ads']) if T['ads'] else 'no statement was collected') + '; UFB-basis debt rows for 2024-2026 are given separately'),
                        'next': 'download the 2025 ADS from the municipality or DLGS'})
    if not surplus or not surplus[0].get('found'):
        missing.append({'item': 'item 8: opening and closing surplus (AFS/audit)', 'tried': 'AFS sheet not found' if has_draft else 'no 2025 Annual Financial Statement or audit was collected', 'next': 'download from the town site'})
    elif mc == '1225':
        missing.append({'item': 'Woodbridge surplus on a calendar-year basis', 'tried': 'the audit reports fiscal years ended June 30; the opening and closing balances given are July 1, 2024 and June 30, 2025 (fields named opening_balance_jan1 and closing_balance_dec31 hold those dates)', 'next': 'none needed unless the site wants a calendar year'})
    missing.append({'item': '2026 MOD-IV condominium counts and ACS vintages other than 2020-2024', 'tried': 'only the 2025 MOD-IV list was read for condominiums; ACS 2020-2024 is the latest 5-year file', 'next': 'run script 66 on modiv-2026.zip if the site wants 2026'})

    doc['checks'] = checks
    if not has_draft:
        # The numbers are those of the request that the hand-drafted files answered, and mean nothing to a reader of these.
        if condo_problem:
            missing = [entry for entry in missing if 'condominium parcels in buildings' not in entry['item']]
        for entry in missing:
            entry['item'] = re.sub(r'^items? \d+(?: and \d+)?: ', '', entry['item'])
    doc['missing_from_this_draft'] = missing
    fn = os.path.join(OUT, f'{T["file"]}-latest-finances-munibudget.json')
    json.dump(doc, open(fn, 'w'), indent=1, ensure_ascii=False)
    n_fail = sum(1 for c in checks if c['result'] == 'failed')
    print(nm, 'bytes', os.path.getsize(fn), 'checks', len(checks), 'failed', n_fail, 'not run', sum(1 for c in checks if c['result'] == 'not run'), 'missing', len(missing))
    results[nm] = [c for c in checks if c['result'] == 'failed']
json.dump(results, open(os.path.join(INT, 'assemble_failed_checks.json'), 'w'), indent=1)
