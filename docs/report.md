# NJ municipal finance data collection: statewide + Tier 1 + Tier 2 + Tier 3 report

Date: 2026-12-23 (first written 2026-12-22). Scope delivered: section A (statewide, all 564 municipalities), section B for Tier 1 (Metuchen, Edison, Woodbridge, Highland Park, South Plainfield, Piscataway) and, added after review, Tier 2 (rest of Middlesex County; section 10). On 2026-12-23, after the reviewer's go-ahead, OCR of the scanned Tier 2 budgets and debt statements was done (section 10.6) and Tier 3, the 19 north-central peers, was collected (section 11). **Tiers 4-6 have not been started, and no visualizations were built**, as the brief says. How every pull was done and how to repeat it: `docs/methodology.md`. Tidy tables are in `data/tidy/`, raw files and the manifest in `data/raw/`, details in `docs/sources.md`, `docs/gaps.md`, `docs/category-mapping.md`, `docs/checks.md`, `docs/spot-checks.md`.

## 1. Headlines

- **Statewide data are complete for 2016-2026 for the core property-tax series** (value by class, levies by component, equalization, average residential bill, budgets, debt, PILOT aggregates, staffing) for all 564 towns, with the gaps listed in `gaps.md` (2026 lacks Essex and Monmouth; ACS covers 2017-2024 only).
- **Tier 1 documents are in hand for five of six towns; Highland Park's own documents are not downloaded** because its website blocks scripted access (56 links harvested in `data/raw/town_highland_park/_links.tsv`; you can save them by hand). **EMMA bond documents could not be obtained for any town** (HTTP 403, no terms page to accept).
- **Checks.** The most important cross-checks agree to the dollar: the municipal local tax in the adopted-budget PDFs equals the municipal levy in the Taxation Abstract for every Tier 1 town-year checked (22 of 22 non-Woodbridge), budget totals in the PDFs equal the UFB database totals (one $2,000 difference, Edison 2026), and Tier 1 average tax bills and general rates equal the separate Taxation reports. Discrepancies that remain are listed, not hidden (section 6).
- **Added 2026-12-23.** OCR of the scanned Tier 2 documents added 36 budget-years and 11 debt statements (19 of 19 revenue totals equal the UFB figure; 29 of 29 sampled values equal the page images; section 10.6). Tier 3 (19 north-central towns) was collected: 1,697 town documents for 15 towns, 4 towns blocked or unidentified, 74 budget-years and 50 debt statements parsed, and the equalized-value comparison table (section 11).
- **Comparison traps are large in Tier 1 itself**: equalization ratios in 2024 run from 21% to 113% (so nominal rates are not comparable), Highland Park's ratio jump in 2023 is consistent with a revaluation, Woodbridge has up to ten fire districts (nine with a levy in 2025) and budgets on a July-June year, and PILOT billings are about 8% of Woodbridge's levy (section 4).

## 2. What was collected

### 2.1 Tidy tables (`data/tidy/`)

| Table | Rows | Years | Notes |
|---|---|---|---|
| municipalities | 564 | | DLGS code, Taxation C/D code, Census GEOID, county, land area, tier (Tier 1 only). `form` blank (gap G-12) |
| ratables | 100,061 | 2016-2026 | net taxable, equalized value, ratio, land, improvements; parcels and value by class 1, 2, 3A, 3B, 4A, 4B, 4C and exempt classes (DLGS lirateables 2016-2022; MOD-IV 2021-2026; 2021-22 are present from both sources, tell them apart by `source_file`) |
| tax_levies | 45,034 | 2016-2026 | county, county open space/library/health, local school, regional school, municipal, municipal open space, library, Type I, plus fire and special districts (published rates); `total_general` row = published general rate and total levy (for checks, not a component) |
| avg_residential_bill | 6,765 | 2016-2026 | 2026 has no tax bill; 2022 appears twice (DLGS and Taxation) |
| housing_units_parcels | 71,615 | 2016-2026 | parcels by class; ACS units in structure. Dwelling units by class blank (G-13) |
| muni_revenues / muni_appropriations | 275,213 / 458,625 | 2015-2026 | UFB bases; see `category-mapping.md` (never add across `basis`) |
| debt | 6,062 | 2016-2026 | UFB for all towns; Annual Debt Statement rows (`basis = annual_debt_statement`) for Metuchen 2019-2024, Edison 2018-2021 and 2023-2025, Piscataway 2018, 2019, 2021, 2024, 2025, South Plainfield 2023-2024; 42 Tier 2 rows (section 10.1) |
| pilots | 48,001 | 2015-2025 | UFB aggregates by exemption/abatement category + town total (`PY PILOT Billing`); `county_share` blank (G-14) |
| school_districts / school_finance / school_outcomes_<year> | 666 / 86,977 / 1,850,270 | FY2014-2027 / 2017-2025 | 530 districts matched to member municipalities |
| demographics | 113,364 | ACS 2017-2021 ... 2020-2024 | |
| service_providers | 39 | | only what sources state (G-19) |
| park_restrooms | 0 | | headers only (G-20) |
| state_context | 185 | 2016-2026 | statewide sums derived from the tidy tables, with the number of towns contributing (n=) |
| extras | | | muni_state_aid (DLGS aid calculators 2016-2023), muni_staffing, budget_pdf_key_figures (693 rows, Tier 1 and Tier 2), tier6_candidates |

### 2.2 Statewide sources and years
(Full list, URLs and quirks: `docs/sources.md`.) Division of Taxation: Abstract of Ratables 2023-2026, MOD-IV tax lists 2021-2026 (about 3.2 million parcels a year), average residential reports 2021-2026, county equalization tables 2018-2026 (PDF 2015-2017), general tax rate PDFs 2015-2025. DLGS: property tax tables 2016-2022 (abstract, taxes, lirateables), aid calculators 2016-2023, User-Friendly Budget database 2016-2026, municipal info crosswalk, regional school report. Census: ACS 5-year table files for 2021-2024 (periods 2017-2021 through 2020-2024), Gazetteer. NJDOE: School Performance Reports 2015-16 through 2024-25, Taxpayers' Guide 2016-2026, state aid FY17-FY27 (FY22-FY27 ingested). Rutgers NJ Data Book: no bulk files.

### 2.3 Tier 1 documents collected (best-effort years from file names and link text)

| Source folder | Document type | Years |
|---|---|---|
| school:Edison:njdoe_acfr | audit / ACFR | 2018-2025 |
| school:Edison:njdoe_ufb | UFB (user-friendly budget) | 2019-2026 |
| school:Highland_Park:njdoe_acfr | audit / ACFR | 2018-2025 |
| school:Highland_Park:njdoe_ufb | UFB (user-friendly budget) | 2019-2026 |
| school:Metuchen:njdoe_acfr | audit / ACFR | 2018-2025 |
| school:Metuchen:njdoe_ufb | UFB (user-friendly budget) | 2019-2026 |
| school:Piscataway:njdoe_acfr | audit / ACFR | 2018-2025 |
| school:Piscataway:njdoe_ufb | UFB (user-friendly budget) | 2019-2026 |
| school:South_Plainfield:njdoe_acfr | audit / ACFR | 2018-2025 |
| school:South_Plainfield:njdoe_ufb | UFB (user-friendly budget) | 2019-2026 |
| school:Woodbridge:njdoe_acfr | audit / ACFR | 2018-2025 |
| school:Woodbridge:njdoe_ufb | UFB (user-friendly budget) | 2019-2026 |
| town_edison | UFB (user-friendly budget) | 2015-2016, 2018-2022, 2025-2026 |
| town_edison | adopted budget | 2010-2016, 2018-2021, 2023-2026 |
| town_edison | annual debt statement | 2010-2015, 2018-2021, 2023-2025 |
| town_edison | annual financial statement | 2010-2011, 2013, 2015, 2017-2021, 2023-2025 |
| town_edison | audit / ACFR | 2010-2018, 2020-2023 |
| town_edison | introduced budget | 2010-2016, 2018-2020, 2023-2026 |
| town_metuchen | UFB (user-friendly budget) | 2020-2024 |
| town_metuchen | adopted budget | 2020-2026 |
| town_metuchen | annual debt statement | 2019-2024 |
| town_metuchen | annual financial statement | 2020-2025 |
| town_metuchen | audit / ACFR | 2020-2025 |
| town_metuchen | introduced budget | 2026 |
| town_piscataway | adopted budget | 2017-2026 |
| town_piscataway | annual debt statement | 2015-2025 |
| town_piscataway | annual financial statement | 2015-2025 |
| town_piscataway | audit / ACFR | 2015-2025 |
| town_south_plainfield | UFB (user-friendly budget) | 2023 |
| town_south_plainfield | annual debt statement | 2022-2025 |
| town_south_plainfield | annual financial statement | 2022-2026 |
| town_south_plainfield | audit / ACFR | 2022-2026 |
| town_woodbridge | UFB (user-friendly budget) | 2018 |
| town_woodbridge | adopted budget | 2008-2027 |
| town_woodbridge | audit / ACFR | 2012-2025 |
| town_woodbridge | introduced budget | 2016-2027 |


Not collected: all Highland Park municipal documents (G-1); EMMA documents (G-2); South Plainfield before 2022 (G-3); fire-district, county and sewer/water utility budgets (G-16, G-17). Per town: **Metuchen** budgets 2020-2026, ADS 2019-2024, AFS and audits 2020-2025 (nothing earlier on its site); **Edison** budgets 2010-2026 (introduced and adopted, plus the solid-waste district's) and most years of ADS (2010-2025), AFS (2010-2025) and audits (2010-2023); **Piscataway** audits/AFS/ADS 2015-2025, adopted budgets 2017-2026 (2019 and 2023-2025 files are UFBs); **South Plainfield** 2022-2026; **Woodbridge** budgets FY2008-FY2027 (FY2022+ are scanned images), audits FY2012-FY2025; school ACFRs 2018-2025 and UFBs 2019-2026 for all six districts. What was done with them: FCOA-coded totals read from 23 budget PDFs and Annual Debt Statement summaries from 20 PDFs (`budget_pdf_key_figures.csv`, `debt.csv`); everything else is collected but not parsed (audits, AFS, school ACFRs/UFBs, capital budgets).

## 3. Gaps and what would fill them
`docs/gaps.md` has 21 numbered gaps with where I looked and how to obtain each. The ones that change what can be said:
1. **Highland Park documents** - save the 56 linked files by hand or ask the CFO. 2. **EMMA** - manual download or ask the CFO/bond counsel. 3. **South Plainfield 2016-2021** - OPRA request. 4. **Woodbridge FY2022-27 budgets, Piscataway ADS 2020/2022/2023** - OCR needed (image PDFs). 5. **State aid split (CMPTRA / Energy Receipts)** and police/fire/EMS split - in the budget PDFs, not yet parsed line by line. 6. **Apartment unit counts (class 4C)** - not in MOD-IV's dwelling field; needs another source. 7. **PILOT per-project detail and county share** - audit notes or OPRA. 8. **Who provides police, EMS, water, sewer, trash; park restrooms** - not established from any collected source (G-19, G-20). 9. **ANCHOR/Senior Freeze/Stay NJ, school funding formula inputs, SAT/AP, student-group enrollment** - not collected/ingested (G-21). 10. **Form of government** - blank for all towns.

## 4. What makes towns hard to compare (with Tier 1 evidence)

**Assessment levels differ enormously, so nominal rates mean nothing across towns.** County equalization ratios in 2024 (assessed/true value): Woodbridge 21.38%, South Plainfield 29.32%, Metuchen 35.54%, Edison 36.48%, Piscataway 95.31%, Highland Park 112.74%. The Taxation rate report for 2024 prints general (nominal) rates of 11.634 (Woodbridge), 6.982 (South Plainfield), 6.955 (Metuchen), 5.732 (Edison), 1.898 (Piscataway) and 2.562 (Highland Park) per $100, but effective rates (against true value) of 2.471, 2.038, 2.462, 2.086, 1.801 and 2.881. Compare effective rates or the tax bill on a typical home, never nominal rates. Equalization ratio series (percent):
| town                     |   2022 |   2024 |   2025 |
|:-------------------------|-------:|-------:|-------:|
| Edison Township          |  38.19 |  36.48 |  35.12 |
| Highland Park Borough    |  41.93 | 112.74 | 103.16 |
| Metuchen Borough         |  39.97 |  35.54 |  32.84 |
| Piscataway Township      |  92.75 |  95.31 |  97.99 |
| South Plainfield Borough |  31.36 |  29.32 |  27.77 |
| Woodbridge Township      |  24.72 |  21.38 |  18.67 |

**Revaluation years.** Highland Park's ratio went from 41.93% (2022) to 114.76% (2023), the pattern of a revaluation taking effect for 2023 (not confirmed from a Highland Park document). Four of the other five (Woodbridge, South Plainfield, Metuchen, Edison) drift slowly down to 21-36% in 2024 (Woodbridge from 29.9% in 2017 to 17.3% in 2026), so their assessed values and "average assessment" are far below market (Metuchen's average assessment is $189,842 in 2024 against an average sales price of $643,092 in the same Taxation file). Piscataway's ratio moved from 90.4% (2017) to 105.6% (2018) and back to 96.0% (2019), which may be a reassessment; not checked. Equalized value per resident moves with the county board's ratio estimates, so a revaluation year can look like a jump in value that is a change of measurement.

**Fire districts, garbage and improvement districts are levied separately from the general levy (the Abstract lists them in their own table with their own ratables and rates), and not every town has them.** 2025 levies from the Taxation special-district list: Woodbridge's nine fire districts with a levy $34.6 million (9.1% of its $380.5 million general levy); Piscataway's four, $4.7 million (2.3% of $203.7 million); Edison's garbage district G01, $10.6 million (2.5% of $428.6 million); Metuchen's business improvement district $0.35 million; Highland Park's $0.18 million. Edison, Metuchen, Highland Park and South Plainfield have no fire-district levy, but no collected source says who provides their fire service, so fire cost has to come from each town's own budget (the "Public Safety" line mixes police and fire).

**Shared services.** UFB shared-service appropriations in the 2025 budget year: Woodbridge $9.3 million, Piscataway $2.0 million, Metuchen $0.50 million, Highland Park $0.46 million, Edison and South Plainfield none reported (or blank in the UFB). Counterparties and services are not named in the UFB; they are on the shared-service sheets of the budget PDFs.

**School structure is the same for the six (single-municipality PK-12 local districts) but not for the state.** Local school tax is 52.5% to 61.6% of the 2025 general levy in Tier 1; 78 regional districts elsewhere split their levy by apportionment (`school_districts.member_munis` carries the shares), and 136 of the 666 districts have no matching municipality (mostly charters, vocational and special-services districts; not checked one by one).

**Utilities and self-liquidating debt.** Edison's 2025 Annual Debt Statement shows $307.7 million of gross debt but $198.6 million net, after $109.1 million of water, sewer and sanitation utility debt that is deducted. Metuchen's budget includes a separate pool utility ($0.6 million) inside the UFB anticipated and by-service totals. Compare net debt, and keep utility funds apart from the general budget.

**Different budget years.** Woodbridge budgets on a state fiscal year (July-June), while the property tax levy is by calendar year, so budget-to-levy comparisons do not line up for Woodbridge.

**PILOTs and long-term exemptions** (UFB, `PY PILOT Billing`, prior-year billings, `year` = UFB year - 1): Woodbridge $31.3 million for 2024 (on $384 million of exempt assessed value; 8.5% of the 2024 general levy), Piscataway $6.8 million for 2025, Edison $3.0 million, Highland Park $0.13 million; Metuchen reports small amounts in some years (up to $25,652 for 2022) and nothing for 2025; South Plainfield reports none. Several town-years are blank in the UFB (not zero), and Woodbridge's 2024 and 2025 figures are almost identical, so treat the series as indicative. Per the brief, schools get no PILOT revenue; the county share is not available (G-14).

**Property mix** differs sharply too (class 4C apartments are 21% of Highland Park's taxable value and 2-8% elsewhere in Tier 1; commercial and industrial 4A/4B range from 7% to 35%): see section 5.

## 5. Tier 1 comparison: equalized value per resident and class shares (2024)

Equalized value is the Taxation Abstract "Net Valuation for County" (the county board's estimate of true value including personal property); population is ACS 5-year 2020-2024 B01003 (mid-period around 2022, so the per-resident figure mixes years; the table below it shows other years with the same population). Shares are of the sum of taxable class values (classes 1, 2, 3A, 3B, 4A, 4B, 4C) in the MOD-IV 2024 tax list.

| town                     |   equalized_value |   acs_pop_2020_2024 |   equalized_value_per_resident | share_class2_residential   | share_class4A_4B   | share_class4C   | share_class1_vacant   | share_class3A_3B_farm   |
|:-------------------------|------------------:|--------------------:|-------------------------------:|:---------------------------|:-------------------|:----------------|:----------------------|:------------------------|
| Edison Township          |    20,401,267,422 |             108,164 |                        188,614 | 62.9%                      | 29.0%              | 6.6%            | 1.4%                  | 0.0%                    |
| Highland Park Borough    |     1,908,401,108 |              15,121 |                        126,209 | 71.3%                      | 7.2%               | 21.0%           | 0.5%                  | 0.0%                    |
| Metuchen Borough         |     3,098,179,456 |              15,144 |                        204,581 | 79.6%                      | 14.1%              | 5.6%            | 0.7%                  | 0.0%                    |
| Piscataway Township      |    10,906,627,250 |              61,297 |                        177,931 | 59.2%                      | 31.8%              | 7.7%            | 1.3%                  | 0.0%                    |
| South Plainfield Borough |     5,162,641,799 |              24,473 |                        210,953 | 62.4%                      | 34.7%              | 2.1%            | 0.8%                  | 0.0%                    |
| Woodbridge Township      |    14,871,588,803 |             104,355 |                        142,510 | 66.5%                      | 25.9%              | 6.4%            | 1.1%                  | 0.0%                    |

Equalized value per resident (same 2020-2024 population) by year:

| town                     |   2022 |   2024 |   2025 |
|:-------------------------|-------:|-------:|-------:|
| Edison Township          | 178430 | 188614 | 197576 |
| Highland Park Borough    |  93948 | 126209 | 137843 |
| Metuchen Borough         | 182175 | 204581 | 221509 |
| Piscataway Township      | 152035 | 177931 | 194561 |
| South Plainfield Borough | 191292 | 210953 | 226145 |
| Woodbridge Township      | 124621 | 142510 | 163202 |

What the data show and no more: South Plainfield, Metuchen and Edison have the highest equalized value per resident and Highland Park the lowest ($126,209 in 2024, up 34% from $93,948 in 2022). Class 4A/4B (commercial and industrial) is about 35% of South Plainfield's taxable value, 32% of Piscataway's, 29% of Edison's, 26% of Woodbridge's, 14% of Metuchen's and 7% of Highland Park's. Apartments (4C) are 21% of Highland Park's taxable value and 2-8% elsewhere. Residential class 2 is 80% of Metuchen's taxable value and 59-71% elsewhere. Because every class pays the same rate in the same town, those shares are also each class's share of the town's levy. No interpretation of why is attempted here.

## 6. Checks run (`docs/checks.md` has the full output)

| Check | Result |
|---|---|
| Taxable classes sum to net taxable (1%) | 564 towns x 7 years (lirateables 2016-2022) and x 6 years (MOD-IV 2021-2026): 1-8 towns a year beyond 1%; median difference about -0.07% (2016) to 0.00% (2025). Tier 1: none beyond 1% (2024 differences are 0.00% to 0.23%; the Abstract is higher in four towns, possibly because of Class II railroad property, not verified). Offenders are 10 towns, e.g. Greenwich Township, Gloucester County (up to -9%) |
| Published general rate x net taxable = published total levy (1%) | 6,129 town-years: 87 beyond 1%, all in 2021 Burlington/Somerset (61), 2022 Sussex (24) and 2016 (2): source rate column inconsistent (traced one case to the Taxation rate PDF, which agrees with the levy). Tier 1: none |
| Levy components sum to total levy (0.2%) and rates sum to the general rate | Components: 2 of 6,129 beyond (two 2016 towns). Component rates within 0.005 of the published rate in 98.5% of town-years (they are computed from levy/net taxable; the published rate is rounded) |
| Budget revenues = appropriations | In the Tier 1 adopted-budget PDFs: equal in all 23 extractable budgets. In the UFB database: anticipated revenues = by-service appropriations in 73% of 5,947 town-years; 16 Tier 1 town-years differ. In the Tier 1 budgets read, revenue = appropriations, so the differences are in the UFB database, not in those budgets; unresolved (gaps section D) |
| Amount to be raised by taxation = municipal levy | PDF "Amount to be raised by taxes" equals Taxation municipal + library levy exactly in 22 of 22 Tier 1 budget-years (Woodbridge excluded: fiscal year) |
| Spending outside the general budget = the revenue that pays for it | Holds statewide ($25.3 billion of spending; $22.5 billion of other funds' revenue plus $3.4 billion of grants), but only roughly town by town, as towns fill in the form differently (`checks.md`, check 5). An earlier version of this report called this spending grant-funded, which was wrong: most of it is utilities, open space and trust funds |
| Codes join without orphans | municipalities vs ratables, levies, revenues, appropriations, demographics, avg bills: 0 orphans; school member municipalities: 0 orphans; school finance and outcomes districts all in `school_districts`; all six Tier 1 district codes present. The Camden code 0429 appears in some DLGS files but not in the crosswalk (excluded; G-D) |
| Spot-checks | 51 figures across the six towns (8-11 per town, 5 for Highland Park); see below |

## 7. Spot-checks against the original documents (at least 5 per Tier 1 town)

Each "original" value was re-read from the downloaded source document with a separate parser. A DIFF is shown as found. Reading the results: the equalization ratio, average tax bill and general rate match exactly for all six towns; the budget totals and the "amount to be raised by taxes" match the tidy tables; net taxable differs from the equalization table by 0.00-0.23% in four towns (possibly Class II railroad property, not verified; the MOD-IV class sum equals the equalization table exactly in all six); the UFB general-budget appropriations differ from the PDF by exactly the grant-offset programs (FCOA 40-999); one Piscataway levy difference (425,268.33, 0.86%) is unresolved; Edison's 2026 UFB revenue differs from the PDF by $2,000, unresolved.



### Metuchen (muni_code 1210) — 9 checks

| Figure | Tidy value | Original document value | Original: file / location | Result |
|---|---|---|---|---|
| Equalization ratio 2024 (%) | 35.54 | 35.54 | nj_taxation/county_equalization/2024Middlesex.xlsx, row "METUCHEN BORO", col 1B | MATCH |
| Net taxable value 2024 ($) | 1,096,817,600 | 1,096,817,600 | same file, col 1A real property excl. Class II RR; the Abstract figure is slightly higher in some towns, possibly from Class II railroad property (not verified); the MOD-IV class sum below equals this file | MATCH |
| Average residential tax bill 2024 ($) | 13,204 (AvgResStat PDF) | 13,204 | nj_taxation/avg_residential/AvgTax2024.pdf (separate Taxation report) | MATCH |
| General tax rate 2024 (per $100) | 6.955 | 6.955 | nj_taxation/general_tax_rates/2024taxrates.pdf | MATCH |
| Sum of taxable classes 2024 (MOD-IV) vs net taxable (Abstract) | 1,096,817,600 | 1,096,817,600 | MOD-IV 2024 tax list vs Abstract of Ratables 2024 (two different Taxation files) | +0.000% |
| Total general revenues 2026 ($) | no UFB row | 31,139,702.52 | town_metuchen/2026/1786-2026-adopted-budget__pdf_2026_Adopted_Budget__pdf_1.20_MB.pdf, FCOA 13-299: "Total Revenues                                                                                                " | n/a |
| Total general appropriations 2026 ($) | no UFB row | 31,139,702.52 | town_metuchen/2026/1786-2026-adopted-budget__pdf_2026_Adopted_Budget__pdf_1.20_MB.pdf, FCOA 34-499 | n/a |
| Amount to be raised by taxes, municipal budget 2026 ($) | 19,661,931.19 (Taxation municipal + library levy) | 19,661,931.19 | town_metuchen/2026/1786-2026-adopted-budget__pdf_2026_Adopted_Budget__pdf_1.20_MB.pdf, FCOA 07-199 | MATCH |
| Net debt % of equalized valuation basis, ADS 2024 | 1.386% (net 43,527,495 / basis 3,140,379,774) | 1.386% printed on form | town_metuchen/2024/1315-2024-annual-debt-statement__pdf_2024_Annual_Debt_Statement__pdf_121_KB.pdf | MATCH |

### Edison (muni_code 1205) — 9 checks

| Figure | Tidy value | Original document value | Original: file / location | Result |
|---|---|---|---|---|
| Equalization ratio 2024 (%) | 36.48 | 36.48 | nj_taxation/county_equalization/2024Middlesex.xlsx, row "EDISON TWP", col 1B | MATCH |
| Net taxable value 2024 ($) | 7,423,717,100 | 7,418,032,100 | same file, col 1A real property excl. Class II RR; the Abstract figure is slightly higher in some towns, possibly from Class II railroad property (not verified); the MOD-IV class sum below equals this file | DIFF +0.077% |
| Average residential tax bill 2024 ($) | 10,513 (AvgResStat PDF) | 10,513 | nj_taxation/avg_residential/AvgTax2024.pdf (separate Taxation report) | MATCH |
| General tax rate 2024 (per $100) | 5.732 | 5.732 | nj_taxation/general_tax_rates/2024taxrates.pdf | MATCH |
| Sum of taxable classes 2024 (MOD-IV) vs net taxable (Abstract) | 7,418,032,100 | 7,423,717,100 | MOD-IV 2024 tax list vs Abstract of Ratables 2024 (two different Taxation files) | -0.077% |
| Total general revenues 2026 ($) | 181,849,486.98 (UFB general budget) | 181,851,486.98 | town_edison/1205_certifiedadoptbudget_2026.pdf, FCOA 13-299: "Total Revenues                                                                                                " | DIFF |
| Total general appropriations 2026 ($) | 179,654,566.14 (UFB general budget) | 181,851,486.98 | town_edison/1205_certifiedadoptbudget_2026.pdf, FCOA 34-499 | DIFF, explained: gap 2,196,920.84 = FCOA 40-999 Public & Private Programs Offset by Revenues (excluded from UFB general-budget appropriations basis) |
| Amount to be raised by taxes, municipal budget 2026 ($) | 126,057,828.31 (Taxation municipal + library levy) | 126,057,828.31 | town_edison/1205_certifiedadoptbudget_2026.pdf, FCOA 07-199 | MATCH |
| Net debt % of equalized valuation basis, ADS 2025 | 0.895% (net 198,585,707 / basis 22,178,071,337) | 0.895% printed on form | town_edison/1205_ads_2025_filed.pdf | MATCH |

### Piscataway (muni_code 1217) — 11 checks

| Figure | Tidy value | Original document value | Original: file / location | Result |
|---|---|---|---|---|
| Equalization ratio 2024 (%) | 95.31 | 95.31 | nj_taxation/county_equalization/2024Middlesex.xlsx, row "PISCATAWAY TWP", col 1B | MATCH |
| Net taxable value 2024 ($) | 10,354,933,184 | 10,331,102,900 | same file, col 1A real property excl. Class II RR; the Abstract figure is slightly higher in some towns, possibly from Class II railroad property (not verified); the MOD-IV class sum below equals this file | DIFF +0.231% |
| Average residential tax bill 2024 ($) | 8,520 (AvgResStat PDF) | 8,520 | nj_taxation/avg_residential/AvgTax2024.pdf (separate Taxation report) | MATCH |
| General tax rate 2024 (per $100) | 1.898 | 1.898 | nj_taxation/general_tax_rates/2024taxrates.pdf | MATCH |
| Sum of taxable classes 2024 (MOD-IV) vs net taxable (Abstract) | 10,331,102,900 | 10,354,933,184 | MOD-IV 2024 tax list vs Abstract of Ratables 2024 (two different Taxation files) | -0.230% |
| Total general revenues 2026 ($) | 98,666,033.38 (UFB general budget) | 98,666,033.61 | town_piscataway/2026_municipal_budget_certified.pdf, FCOA 13-299: "Total Revenues                                                                                                " | MATCH |
| Total general appropriations 2026 ($) | 98,168,491.58 (UFB general budget) | 98,666,033.61 | town_piscataway/2026_municipal_budget_certified.pdf, FCOA 34-499 | DIFF, explained: gap 497,542.03 = FCOA 40-999 Public & Private Programs Offset by Revenues (excluded from UFB general-budget appropriations basis) |
| Amount to be raised by taxes, municipal budget 2026 ($) | 57,043,330.91 (Taxation municipal + library levy) | 57,043,330.91 | town_piscataway/2026_municipal_budget_certified.pdf, FCOA 07-199 | MATCH |
| Municipal Purpose Tax levy, calendar 2023 ($) | 49,543,426.98 (Taxation Abstract 2023) | 49,968,695.31 | town_piscataway/2024_municipal_budget_adopted.pdf (really the 2024 User Friendly Budget, property-tax breakdown) | DIFF - unresolved: UFB figure is 425268.33 higher |
| Municipal Library levy, calendar 2023 ($) | 3,544,944.00 (Taxation Abstract 2023) | 3,544,944.00 | town_piscataway/2024_municipal_budget_adopted.pdf (really the 2024 User Friendly Budget, property-tax breakdown) | MATCH |
| Net debt % of equalized valuation basis, ADS 2025 | 1.316% (net 158,474,000 / basis 12,038,383,979) | 1.316% printed on form | town_piscataway/2025_annual_debt_statement.pdf | MATCH |

### South Plainfield (muni_code 1222) — 9 checks

| Figure | Tidy value | Original document value | Original: file / location | Result |
|---|---|---|---|---|
| Equalization ratio 2024 (%) | 29.32 | 29.32 | nj_taxation/county_equalization/2024Middlesex.xlsx, row "SOUTH PLAINFIELD BORO", col 1B | MATCH |
| Net taxable value 2024 ($) | 1,507,000,092 | 1,505,339,192 | same file, col 1A real property excl. Class II RR; the Abstract figure is slightly higher in some towns, possibly from Class II railroad property (not verified); the MOD-IV class sum below equals this file | DIFF +0.110% |
| Average residential tax bill 2024 ($) | 8,707 (AvgResStat PDF) | 8,707 | nj_taxation/avg_residential/AvgTax2024.pdf (separate Taxation report) | MATCH |
| General tax rate 2024 (per $100) | 6.982 | 6.982 | nj_taxation/general_tax_rates/2024taxrates.pdf | MATCH |
| Sum of taxable classes 2024 (MOD-IV) vs net taxable (Abstract) | 1,505,339,192 | 1,507,000,092 | MOD-IV 2024 tax list vs Abstract of Ratables 2024 (two different Taxation files) | -0.110% |
| Total general revenues 2026 ($) | 44,773,847.10 (UFB general budget) | 44,773,847.10 | town_south_plainfield/2026/2026_Municipal_Budget.pdf, FCOA 13-299: "Total Revenues                                                                                                " | MATCH |
| Total general appropriations 2026 ($) | 44,564,069.82 (UFB general budget) | 44,773,847.10 | town_south_plainfield/2026/2026_Municipal_Budget.pdf, FCOA 34-499 | DIFF, explained: gap 209,777.28 = FCOA 40-999 Public & Private Programs Offset by Revenues (excluded from UFB general-budget appropriations basis) |
| Amount to be raised by taxes, municipal budget 2026 ($) | 33,151,364.82 (Taxation municipal + library levy) | 33,151,364.82 | town_south_plainfield/2026/2026_Municipal_Budget.pdf, FCOA 07-199 | MATCH |
| Net debt % of equalized valuation basis, ADS 2024 | 0.669% (net 33,235,660 / basis 4,965,900,388) | 0.669% printed on form | town_south_plainfield/2025/2024_Annual_Debt_Statement.pdf | MATCH |

### Woodbridge (muni_code 1225) — 8 checks

| Figure | Tidy value | Original document value | Original: file / location | Result |
|---|---|---|---|---|
| Equalization ratio 2024 (%) | 21.38 | 21.38 | nj_taxation/county_equalization/2024Middlesex.xlsx, row "WOODBRIDGE TWP", col 1B | MATCH |
| Net taxable value 2024 ($) | 3,159,336,800 | 3,159,336,800 | same file, col 1A real property excl. Class II RR; the Abstract figure is slightly higher in some towns, possibly from Class II railroad property (not verified); the MOD-IV class sum below equals this file | MATCH |
| Average residential tax bill 2024 ($) | 9,242 (AvgResStat PDF) | 9,242 | nj_taxation/avg_residential/AvgTax2024.pdf (separate Taxation report) | MATCH |
| General tax rate 2024 (per $100) | 11.634 | 11.634 | nj_taxation/general_tax_rates/2024taxrates.pdf | MATCH |
| Sum of taxable classes 2024 (MOD-IV) vs net taxable (Abstract) | 3,159,336,800 | 3,159,336,800 | MOD-IV 2024 tax list vs Abstract of Ratables 2024 (two different Taxation files) | +0.000% |
| Total general revenues 2021 ($) | 234,678,609.59 (UFB general budget) | 234,678,609.59 | town_woodbridge/ADID315__Fiscal_Year_2021_Adopted_Budget_PDF.pdf, FCOA 13-299: "7. Total General Revenues                                                                                     " | MATCH |
| Total general appropriations 2021 ($) | 229,773,072.62 (UFB general budget) | 234,678,609.59 | town_woodbridge/ADID315__Fiscal_Year_2021_Adopted_Budget_PDF.pdf, FCOA 34-499 | DIFF, explained: gap 4,905,536.97 = FCOA 40-999 Public & Private Programs Offset by Revenues (excluded from UFB general-budget appropriations basis) |
| Amount to be raised by taxes, municipal budget FY2021 ($) | not comparable: budget is state fiscal year (Jul-Jun), Taxation levy is calendar year | 102,820,058.23 | town_woodbridge/ADID315__Fiscal_Year_2021_Adopted_Budget_PDF.pdf, FCOA 07-199 | n/a |

### Highland Park (muni_code 1207) — 5 checks

| Figure | Tidy value | Original document value | Original: file / location | Result |
|---|---|---|---|---|
| Equalization ratio 2024 (%) | 112.74 | 112.74 | nj_taxation/county_equalization/2024Middlesex.xlsx, row "HIGHLAND PARK BORO", col 1B | MATCH |
| Net taxable value 2024 ($) | 2,146,292,700 | 2,146,292,600 | same file, col 1A real property excl. Class II RR; the Abstract figure is slightly higher in some towns, possibly from Class II railroad property (not verified); the MOD-IV class sum below equals this file | DIFF +0.000% |
| Average residential tax bill 2024 ($) | 12,310 (AvgResStat PDF) | 12,310 | nj_taxation/avg_residential/AvgTax2024.pdf (separate Taxation report) | MATCH |
| General tax rate 2024 (per $100) | 2.562 | 2.562 | nj_taxation/general_tax_rates/2024taxrates.pdf | MATCH |
| Sum of taxable classes 2024 (MOD-IV) vs net taxable (Abstract) | 2,146,292,600 | 2,146,292,700 | MOD-IV 2024 tax list vs Abstract of Ratables 2024 (two different Taxation files) | -0.000% |

Notes: Metuchen 2026 and similar "no UFB row" cases are years for which the UFB database has no row for the town yet. "DIFF" rows are listed, not hidden; where a cause was verified in the documents it is stated in the Result column.


### Summary

| Town | checks | exact matches |
|---|---|---|
| Metuchen | 9 | 6 |
| Edison | 9 | 5 |
| Piscataway | 11 | 7 |
| South Plainfield | 9 | 6 |
| Woodbridge | 8 | 5 |
| Highland Park | 5 | 3 |


## 8. Time estimates for Tiers 2-4 (and 5-6)

These are estimates from how long Tier 1 took and what blocked it, not measurements. Counts: Tier 2 = 19 towns, Tier 3 = 19, Tier 4 = 11, Tier 5 = 472, Tier 6 = 37 by the ACS rule (`docs/tiers.md`). **Statewide data already cover all tiers** (every number in this report exists for all 564 towns), so the estimates below are only for per-town documents. (Tier 2 was done after this table was written; what blocked it in practice is in section 10: seven of 19 sites could not be read by script, and most budget PDFs are scanned.)

| Source (per-town) | Effort per town once the script exists | Tier 2 (19) | Tier 3 (19) | Tier 4 (11) | Main risk |
|---|---|---|---|---|---|
| Town website: budgets, AFS, audits, ADS (scripted, plus link-structure discovery) | 20-40 min | 6-13 h | 6-13 h | 4-7 h | one in six sites blocks scripts or has gaps (Highland Park, South Plainfield); OPRA responses take at least 7 business days |
| Parse FCOA totals and ADS (already scripted) | 5 min | 1.5 h | 1.5 h | 1 h | scanned PDFs (Woodbridge) need OCR: measured 2026-12-23 on Tier 2, 4,171 pages in 48 min on 4 cores (about 1.2 min per 100 pages) plus a 13-min rotation pass |
| School district ACFR and UFB (NJDOE URL pattern, scripted) | 2-3 min | <1 h | <1 h | <1 h | 66 early-year files returned 404 across the six districts |
| EMMA official statements (manual; blocked to scripts) | 30-45 min per issuer, two issuers (town, district) per town | 19-29 h | 19-29 h | 11-17 h | 403 for scripts; only worth doing for towns with recent issues |
| Fire/special district budgets | 15 min per district | 1-2 h | 1-2 h | 0.5 h | not posted by many districts; OPRA |
| County budget and levy table | 1-2 h once per county | 1-2 h (Middlesex, 1 county) | 6-12 h (about 6 counties) | 3-6 h (3 counties) | county sites not reachable from the allowed hosts |
| PILOT/exemption list from audit notes | 30-45 min | 10-14 h | 10-14 h | 5-8 h | exemption notes vary; OPRA for lists |
| service_providers + park restrooms (web research, then verification) | 45-90 min | 14-29 h | 14-29 h | 8-17 h | needs phone/clerk confirmation for restrooms |
| Spot-checking and report | 30 min | 10 h | 10 h | 5.5 h | |
| **Totals (rough, working time)** | | **about 65-100 h** | **about 70-110 h** | **about 40-60 h** | |

Tier 5 (472 towns) is not realistic town by town (roughly 2-4 hours per town even without EMMA and service research, so about 1,000-1,900 h); the statewide tables already provide the comparable core, and per-town documents should be pulled only for towns chosen from the results (for example PILOT-heavy or high-debt towns). Tier 6 (37 shore towns) needs the second clause of the shore rule (beach-fee revenue) applied first, then roughly the Tier 3 per-town effort, plus seasonal-population caveats for any per-resident measure (ACS counts residents, not visitors).

## 9. For the reviewer
- Check `docs/gaps.md` G-1 to G-3: three things need you (Highland Park file saves, EMMA downloads, a South Plainfield OPRA request).
- Decide whether the unresolved discrepancies in section 7 and `gaps.md` section D need chasing before Tier 3 (the Tier 2 ones are in section 10.2 and `gaps.md` G-27).
- Decide whether the police/fire/EMS and CMPTRA/Energy Receipts splits (G-11, category mapping) should come from parsing the budget PDFs' line items for Tier 1 now.
- Not built, by instruction: visualizations. Tier 3 not started (Tier 2 is in section 10).

## 10. Tier 2 (rest of Middlesex County, 19 towns) - added 2026-12-22

Requested after the Tier 1 review. Statewide tidy tables already cover all 19 towns; this section adds the per-town documents. How each pull was done is in `docs/methodology.md` (new). No visualizations were built.

### 10.1 What was collected
899 town documents for 15 of the 19 towns (about 3.3 GB, all in `data/raw/town_<slug>/`, candidate lists in `_links.tsv`), plus 424 school ACFR/auditor-report/UFB files for 18 districts (206 requests returned 404: early-year UFBs and some auditor reports are not on the state server). Document type and years per town are in `data/interim/tier2_coverage.md`. In short:

| Town (DLGS code) | Documents | Document types and years (best effort from file names) | Extracted from PDFs |
|---|---|---|---|
| Carteret (1201) | 67 | budgets 2019, 2022 as PDF; 2016-2018 budgets are Dropbox share links that return a web page (not downloaded); other finance files 2018-2026 | none: the 2019 budget is scanned; OCR (10.6) found no readable total line |
| Cranbury (1202) | 12 | introduced budget 2026, adopted 2022-2025, audits 2021-2025, AFS 2025, UFB 2025 | FCOA totals 2023-2025 |
| Dunellen (1203) | 115 | adopted budgets 2008-2026, audits 2010-2026, AFS 2012-2025, ADS 2020-2025, UFB 2016-2018 and 2023-2026 | FCOA 2020, 2023, 2025, 2026; ADS 2020-2024 |
| East Brunswick (1204) | 64 | adopted budgets 2011-2026, audits 2012-2025, AFS 2016-2025, ADS 2017-2025, UFB 2015-2026 | FCOA 2021-2026; ADS 2018-2023 and 2025 |
| Helmetta (1206) | 1 | AFS 2025 only (site crawl did not complete) | not parsed |
| Jamesburg (1208) | 139 | adopted budgets 2014-2026, audits 2013-2020 and 2024-2025, AFS 2014-2025, ADS 2018-2025, UFB 2015-2022 and 2026 | FCOA 2020-2026; ADS 2018-2021, 2023-2024 |
| Old Bridge (1209) | 0 | site returns a bot-challenge page; nothing fetched | - |
| Middlesex Borough (1211) | 1 | 2024 introduced budget found by search (the borough site address was not identified) | not parsed |
| Milltown (1212) | 31 | adopted budgets 2024-2026, ADS 2020-2025, AFS 2019-2025, audits 2023-2025 | FCOA 2026; ADS 2020-2022 |
| Monroe (1213) | 11 | audits 2019-2025, AFS 2018, 2020, 2022, 2025 (URLs returned by a search; the site's HTML pages are behind a bot challenge, so no budgets or ADS were found) | not parsed |
| New Brunswick (1214) | 87 | budgets 2008-2026, ADS 2008-2025, AFS 2008-2025, audits 2008-2025 | FCOA 2015-2016 only (most PDFs are scanned); ADS 2019-2025 |
| North Brunswick (1215) | 94 | budgets 2001-2027, ADS 2013-2026, AFS 2008-2026, audits 2008-2025 | FCOA 2015-2027 (years 2018-2020, 2022-2023, 2027 flagged: round-number summaries); ADS 2019-2022, 2024-2026 |
| Perth Amboy (1216) | 0 | crawl of 120 pages found only 3 candidates (budget-hearing memos, not downloaded); the finance office page lists no documents in its HTML (probably JavaScript-rendered, not confirmed in a browser) | - |
| Plainsboro (1218) | 66 | budgets 2008-2026, UFB 2015-2026, AFS 2010-2025, audits 2010-2026 | none: budget PDFs are image-only |
| Sayreville (1219) | 118 | budgets 2008-2026, ADS 2008-2025, AFS 2009-2025, audits 2008-2025, UFB 2015-2026 | FCOA 2020, 2021, 2025 (others scanned); ADS 2024-2025 |
| South Amboy (1220) | 1 | 2024 audit found by search; a crawl of the site's finance page found no document links (likely JavaScript-rendered, not confirmed) | not parsed |
| South Brunswick (1221) | 92 | budgets 2014-2026, ADS 2014-2026, AFS 2014-2026, audits 2017-2026 | FCOA 2014, 2016, 2017, 2021-2026; ADS 2018, 2020, 2022, 2023, 2025 |
| South River (1223) | 0 | crawl of 82 pages found no budget or audit documents (the CivicPlus document center was not reached by link following) | - |
| Spotswood (1224) | 0 | Wix site; crawl of 8 pages found 1 candidate (not downloaded); finance page not readable without JavaScript (not confirmed in a browser) | - |

Parsed from the PDFs: FCOA totals for 9 of 19 towns (46 budget-years, `budget_pdf_key_figures.csv`) and 42 Annual Debt Statement summary rows (`debt.csv`, `basis = annual_debt_statement`). The main reason a town has no FCOA rows is a scanned PDF with no text layer (sampled: Plainsboro 20 of 20, New Brunswick 14 of 16, Sayreville 15 of 20, Dunellen 26 of 40); OCR was run on 2026-12-23 and added 36 budget-years and 11 ADS rows (10.6); the table above shows the pre-OCR extraction.

### 10.2 Checks on Tier 2 documents
Same checks as Tier 1 (`docs/checks.md` section 7 now lists all towns). Of 48 Tier 2 budget-years, 36 are comparable (calendar years 2016-2026, no flagged value):

| Check | Result |
|---|---|
| Revenue = appropriations inside the PDF (FCOA 13-299 vs 34-499) | 34 of 36 equal; not equal: New Brunswick 2016 (a scanned file; the parse is not reliable) and South Brunswick 2024 |
| PDF "amount to be raised by taxes" = Taxation municipal + library levy | 30 of 33 equal to the dollar; the three that differ are North Brunswick 2025 (-$1,140,919) and 2026 (-$1,128,072) and South Brunswick 2025 (+$1,198,988; two different 2025 files exist: certified and a blank template). Not resolved |
| PDF local tax = Taxation municipal levy | 31 of 36 equal; differences: New Brunswick 2016 (-$30.9M, same unreliable file), North Brunswick 2016 (-$0.51M), 2025 (-$0.88M), 2026 (-$0.92M), South Brunswick 2025 (+$1.20M) |
| PDF total revenue = UFB general-budget revenue | 21 of 29 equal. Differences: East Brunswick 2021 (+$86k), 2022 (-$383k), 2025 (-$387k); Jamesburg 2022, 2023, 2024, 2026 (-$57k, +$214k, +$639k, -$59k); Sayreville 2021 (+$4.5M). Not resolved; the UFB database is the likelier source of error, as in Tier 1, but that was not confirmed in the documents |
| Flagged values | 7 budget-years (New Brunswick 2015; North Brunswick 2018, 2019, 2020, 2022, 2023, 2027) have values that are round or tiny (for example exactly $50,000,000); excluded from the checks and flagged in `source_locator` |

Spot-checks against original documents were not done at the "5 per town" level for Tier 2 (the brief asks for it for Tier 1); the checks above compare the PDF figures with the Taxation and UFB tables for every parsed budget-year. A 5-per-town spot-check of the nine towns with parsed data is a next step.

### 10.3 Tier 2 comparison (2024; same method as section 5)
Equalized value is the Taxation "Net Valuation for County"; population is ACS 5-year 2020-2024; shares are MOD-IV 2024 taxable class values.

| town                     |   equalized_value |   acs_pop_2020_2024 |   equalized_value_per_resident |   ratio_2024_pct | share_class2_residential   | share_class4A_4B   | share_class4C   |
|:-------------------------|------------------:|--------------------:|-------------------------------:|-----------------:|:---------------------------|:-------------------|:----------------|
| Carteret Borough         |     3,850,780,696 |              25,496 |                        151,035 |            68.28 | 48.8%                      | 43.8%              | 4.9%            |
| Cranbury Township        |     2,390,205,071 |               4,012 |                        595,764 |            82.85 | 37.5%                      | 59.4%              | 0.0%            |
| Dunellen Borough         |       926,734,369 |               7,911 |                        117,145 |           102.05 | 90.1%                      | 8.0%               | 1.3%            |
| East Brunswick Township  |     9,487,445,885 |              49,945 |                        189,958 |            20.35 | 79.3%                      | 18.2%              | 1.6%            |
| Helmetta Borough         |       290,148,017 |               2,459 |                        117,994 |            65.28 | 96.7%                      | 2.2%               | 0.4%            |
| Jamesburg Borough        |       578,091,271 |               5,770 |                        100,189 |            41.9  | 83.4%                      | 12.7%              | 3.1%            |
| Old Bridge Township      |    10,984,449,878 |              68,406 |                        160,577 |            33.49 | 80.0%                      | 10.7%              | 6.8%            |
| Middlesex Borough        |     2,335,338,110 |              14,645 |                        159,463 |            99.39 | 76.9%                      | 19.3%              | 2.5%            |
| Milltown Borough         |     1,200,338,359 |               7,059 |                        170,044 |            37.18 | 87.9%                      | 10.3%              | 0.4%            |
| Monroe Township          |    14,157,775,474 |              49,032 |                        288,746 |            60.95 | 82.4%                      | 14.4%              | 0.7%            |
| New Brunswick City       |     4,410,250,132 |              56,345 |                         78,272 |            82.68 | 42.8%                      | 37.8%              | 18.2%           |
| North Brunswick Township |     6,378,516,107 |              44,375 |                        143,741 |            40.44 | 62.6%                      | 27.4%              | 8.8%            |
| Perth Amboy City         |     4,537,312,649 |              55,855 |                         81,234 |            78.29 | 54.8%                      | 30.6%              | 10.7%           |
| Plainsboro Township      |     4,982,150,277 |              24,167 |                        206,155 |            89.99 | 56.0%                      | 28.7%              | 14.0%           |
| Sayreville Borough       |     6,686,045,308 |              45,838 |                        145,863 |            35.85 | 74.5%                      | 15.4%              | 8.0%            |
| South Amboy City         |     1,303,796,269 |               9,989 |                        130,523 |            68.99 | 84.4%                      | 11.3%              | 1.3%            |
| South Brunswick Township |    11,540,402,481 |              47,137 |                        244,827 |            36.72 | 61.6%                      | 34.2%              | 2.2%            |
| South River Borough      |     2,019,915,151 |              16,124 |                        125,274 |            75.5  | 83.2%                      | 12.3%              | 3.7%            |
| Spotswood Borough        |     1,118,275,801 |               8,171 |                        136,859 |            67.53 | 87.5%                      | 10.2%              | 0.9%            |

County equalization ratio (percent), same towns:

| town                     |   2022 |   2024 |   2025 |
|:-------------------------|-------:|-------:|-------:|
| Carteret Borough         |  80.61 |  68.28 | 113.16 |
| Cranbury Township        |  96.15 |  82.85 |  79.5  |
| Dunellen Borough         | 103.82 | 102.05 |  98.83 |
| East Brunswick Township  |  23.24 |  20.35 |  18.83 |
| Helmetta Borough         |  76.72 |  65.28 |  58.29 |
| Jamesburg Borough        |  49.66 |  41.9  |  37.9  |
| Middlesex Borough        |  25.8  |  99.39 | 102.58 |
| Milltown Borough         |  43.31 |  37.18 |  36.09 |
| Monroe Township          |  76.97 |  60.95 |  56.85 |
| New Brunswick City       |  91.06 |  82.68 |  78.68 |
| North Brunswick Township |  45.06 |  40.44 |  36.02 |
| Old Bridge Township      |  39.43 |  33.49 |  30.17 |
| Perth Amboy City         |  90.27 |  78.29 |  73.32 |
| Plainsboro Township      |  97.13 |  89.99 |  83    |
| Sayreville Borough       |  42.02 |  35.85 |  33.84 |
| South Amboy City         |  83.87 |  68.99 |  64.05 |
| South Brunswick Township |  40.82 |  36.72 |  34.8  |
| South River Borough      |  89.7  |  75.5  |  67.56 |
| Spotswood Borough        |  81.05 |  67.53 |  60.5  |

What the data show and no more: equalized value per resident runs from $78,272 (New Brunswick) and $81,234 (Perth Amboy) to $595,764 (Cranbury), $288,746 (Monroe) and $244,827 (South Brunswick); Cranbury's value per resident is about three times Tier 1's highest. Commercial and industrial (4A+4B) is 59% of Cranbury's taxable value, 44% of Carteret's, 38% of New Brunswick's and 34% of South Brunswick's, but only 2% of Helmetta's. Apartments (4C) are 18% of New Brunswick, 14% of Plainsboro, 11% of Perth Amboy. The ratio series has jumps that look like revaluations: Middlesex Borough 25.8% (2022) to 99.4% (2024), Carteret 68.3% (2024) to 113.2% (2025), and Old Bridge, East Brunswick, Sayreville and Monroe drift down steadily. These are not confirmed from town documents. Because ratios range from about 20% (East Brunswick, 2024) to over 100%, nominal rates cannot be compared across these towns either.

### 10.4 Comparison traps found in Tier 2
- **Two towns pair a revaluation with a jump in measured value**: Middlesex Borough and Carteret (above); equalized value per resident for those towns moves with the county ratio estimate.
- **Regional school structure**: Plainsboro belongs to the West Windsor-Plainsboro Regional district (shares 0.371 / 0.629 by property value, `school_districts.member_munis`; its share of the 2025-26 school levy is 0.419, which is the one to use for costs), whose other member is in Mercer County; no district in the list names Helmetta as a member, because its district was merged into Spotswood's on July 1, 2009 (Spotswood's 2025 audit, note 1). Per-resident school costs for these towns need the apportionment, not the district total.
- **Municipal budget documents come in three shapes**: the state-format certified budget (FCOA lines, extractable), the User-Friendly Budget workbook saved as PDF, and a budget summary with round figures (North Brunswick). The parser flags round figures.
- **Third-party hosting**: Carteret's 2016-2018 budgets are Dropbox share links, which return a web page to scripts.
- **Seven of 19 sites could not be read by script or only partly** (Old Bridge, Monroe's pages, South Amboy, South River, Spotswood, Perth Amboy, Helmetta), so per-town coverage is uneven and should be reported next to any town-level result.

### 10.5 Gaps and time for the rest
`docs/gaps.md` G-22 to G-28 list what is missing. To complete Tier 2 to Tier 1 level:
- **OCR of scanned budgets and debt statements**: done 2026-12-23 (10.6). What remains: re-OCR the few pages that carry the totals at better quality (a 300-dpi trial gave no gain), a person's confirmation of 34-499 on the page images where only 13-299 was read, and three corrupt Milltown presentation PDFs.
- **Challenge, JavaScript-rendered or unreadable sites** (7 towns): a person with a browser saves the finance pages' files (about 30-45 minutes per town), or the built-in browser can read the rendered page lists if you want me to try, with the files saved by hand.
- **Blocks**: Old Bridge and Monroe's HTML pages return bot-challenge pages, which were not worked around.
- **EMMA**: blocked, same as Tier 1 (19 towns + 18 districts, about 15-25 hours by hand).
- **Fire-district, county budgets, PILOT lists, service providers**: not started for Tier 2, estimates as in section 8.

Decision resolved 2026-12-23: the reviewer asked for the Tier 2 OCR, then Tier 3. Both were done in the same session (10.6 and 11).

### 10.6 OCR of the scanned Tier 2 documents (2026-12-23)
Requested after the first Tier 2 report ("Let's do the OCR on Tier 2"). The OCR and the parsing ran in a subagent while Tier 3 was collected; its full account is `docs/ocr-results.md`, the method is `methodology.md` 2.5.
- **Done:** 75 of 78 scanned budget and Annual Debt Statement documents (4,171 pages) for 11 towns were OCRed with tesseract 4.1.1 (it was found installed; earlier notes saying it was not were wrong and are corrected). 665 sideways pages were re-read after rotation. Three Milltown "Municipal Budget Presentation" files are corrupt PDFs with no pages.
- **Rows added** (strict rule: exact FCOA code and exact dollars-and-cents amount, nothing repaired; each row marked `OCR tesseract 4.1.1 200dpi` in `source_locator`): 107 budget rows in 36 budget-years (Plainsboro 8, Sayreville 7, Dunellen 4, Jamesburg 4, New Brunswick 4, East Brunswick 2, Milltown 2, North Brunswick 2, South Brunswick 2, Cranbury 1) and 11 ADS rows (Sayreville 5, Milltown 2, New Brunswick 2, East Brunswick 1, North Brunswick 1). Carteret gave nothing. All 693 earlier budget rows and 6,062 earlier debt rows are unchanged (compared with backups in `data/interim/ocr_backup/`).
- **Checks.** Total revenues (13-299) equal the UFB general-budget revenue to the cent in 19 of 19 testable OCR budget-years, which independently confirms those OCR digits. 29 of 29 figures sampled against page images across 8 towns (budgets) and 3 towns (ADS) match. Total appropriations (34-499) were read in only 2 of the 36 years, so revenue = appropriations could be tested once (New Brunswick 2019, equal). The amount to be raised by taxes (07-199) equals the Taxation municipal + library levy in 5 of 7 testable years; the 2 that differ are New Brunswick 2019 (+$1,493,281.50) and North Brunswick 2021 (-$37,748.41), where the OCR digits equal the printed page, so it is not an OCR error; the cause was not established (candidates in G-40).
- **Not recovered:** Carteret 2019, East Brunswick 2016-2020, most Dunellen files, Jamesburg 2018 (52 of 56 pages unreadable), and the Milltown 2025 ADS (blank Total row). Several OCR ADS rows are missing the equalized basis because it could not be read exactly.
- **Not done:** OCR for Tier 1's scanned files (Woodbridge FY2022-27 budgets; Piscataway and South Plainfield ADS, G-4) and for Tier 3 (189 scanned documents, G-36). Time if repeated: about 1.2 minutes of compute per 100 pages.

## 11. Tier 3 (north-central peers, 19 towns) - added 2026-12-23

Requested on 2026-12-23 ("proceed to Tier 3 in this session"). Statewide tidy tables already cover all 19 towns for 2015-2026 (revenues, appropriations, levies, debt, ratables, staffing; at least 9 years each), so this section adds the per-town documents and the comparison table. How each pull was done and repeated: `docs/methodology.md` 2.4. No visualizations were built.

### 11.1 What was collected
1,697 town documents for 15 of the 19 towns (about 7.2 GB in `data/raw/town_<slug>/`, candidate lists in `_links.tsv`) and 272 NJDOE school PDFs (ACFR, auditor management report, UFB) for 17 districts. Four towns have no town documents.

| Town (DLGS code) | Files | Document types and years (best effort from file names) | Extracted from PDFs |
|---|---|---|---|
| Westfield (2020) | 61 | adopted or state-filed budgets 2017-2026, UFB 2017-2026, audits 2017-2025, introduced 2022, 2024-2026; no AFS or ADS found | FCOA 2020, 2024 (other years not parsed; some of its files are scanned, G-36) |
| Cranford (2003) | 117 | UFB 2016-2026, ADS 2015-2025, AFS 2015 and 2017-2025, audits 2014-2025, adopted budgets 2023-2026 | FCOA 2024-2026; ADS 2020, 2021, 2023-2025 |
| Summit (2018) | 149 | adopted budgets to 2027, UFB 2016-2026, ADS 2011-2025, AFS 2011-2025, audits 2011-2025 | FCOA 2020, 2022-2024; ADS 2018, 2020-2024 |
| Bridgewater (1806) | 37 | year folders 2020-2026 only: budgets, UFB, AFS, ADS 2022-2025, audits 2020-2025 | FCOA 2021-2025; ADS 2022-2025 |
| Scotch Plains (2016) | 3 | budgets are in Google Drive folders (not followed) | none |
| New Providence (2011) | 117 | adopted budgets 2001-2026, UFB 2015-2026, ADS 2008-2025, AFS 2010-2025, audits 2009-2025 | FCOA 8 budget-years (2017, 2020-2026); ADS 2019-2025 |
| Livingston (0710) | 79 | adopted budgets 2008-2026, UFB 2008-2025, ADS 2008-2025, audits 2008-2024, AFS 2022-2025 | FCOA 2016-2026 (13-299 in 7 of 11); ADS 2018-2024 |
| South Orange (0719) | 77 | adopted budgets 2011-2026, ADS 2013-2025, AFS 2013-2025, audits 2011-2020 and 2023 | FCOA 2016, 2021-2026; ADS 2018-2020, 2022-2025 |
| Glen Ridge (0708) | 133 | adopted budgets 2010-2026, UFB 2016-2026, audits 2010-2026, AFS 2025-2026 | FCOA 7 budget-years (2016, 2020, 2022-2026); no ADS |
| Chatham Borough (1404) | 170 | adopted budgets 2012-2026, introduced 2020-2026, UFB 2022-2026, AFS 2020 and 2022-2025, ADS 2020-2021 and 2023, audits 2020, 2022, 2024-2025 | FCOA 2020, 2022-2026; ADS 2020 |
| Chatham Township (1405) | 309 | 306 resolutions and meeting items (no budgets listed on the pages); 3 budget files from web search (adopted 2023, UFB 2021 and 2022) | FCOA 2023, 2026 (2026 from the budget-adoption resolution) |
| Madison (1417) | 238 | audits 2006-2025, AFS 2015-2019 and 2022-2025, ADS 2015-2017, 2020 and 2023-2025, adopted budgets, UFB 2015, 2017-2023 and 2025 | FCOA 10 budget-years (2016, 2018-2026); ADS 2018-2025 |
| Ridgewood (0251) | 79 | adopted budgets 2008-2026, UFB 2016-2026, AFS 2016-2017 and 2019-2024, audits 2010-2026, introduced 2018-2026 | FCOA 2017 (2018 flagged); no ADS |
| Princeton (1114) | 37 | adopted budgets, UFB, AFS, ADS, audits 2021-2026 | FCOA 2021-2026; ADS 2021-2025 |
| West Windsor (1113) | 91 | adopted budgets 2017-2026, UFB 2017-2026, ADS 2017-2025, AFS 2017-2025, audits 2017-2025 | FCOA 2019 only and it is flagged; the 2023-2025 ADS did not parse |
| Millburn (0712), Maplewood (0711), Montclair (0713) | 0 | town sites blocked (challenge page or HTTP 403); not worked around | - |
| Berkeley Heights (2001) | 0 | official site not identified (G-31) | - |

Parsed from the PDFs: FCOA rows for 14 of the 19 towns (92 budget-years, 74 of them in 2016-2026; two flagged as implausible: Ridgewood 2018 shows $157 and $10, West Windsor 2019 shows $145.48 because the amounts are printed with spaces inside the digits) and 50 Annual Debt Statement summary rows (`debt.csv`). Scanned PDFs are the main reason a town has few years: 189 of 564 budget and ADS PDFs sampled have no text layer (G-36); Tier 3 was not OCRed. 30 scanned ADS files were skipped for that reason, and 31 ADS files did not parse (West Windsor 9, Madison 6, Livingston 6, New Providence 4, South Orange 3, Summit 2, Cranford 1); their layouts were not examined.

### 11.2 Checks on Tier 3 documents
Same checks as Tier 1 and 2 (`docs/checks.md` section 7 lists all towns). Of 74 budget-years in 2016-2026, 72 are comparable (2 flagged values excluded):

| Check | Result |
|---|---|
| Revenue = appropriations inside the PDF (FCOA 13-299 vs 34-499) | 65 of 66 testable equal (6 years lack one or both totals); not equal: Summit 2023 (13-299 reads $125,512,668.04, 34-499 $55,063,137.04; the UFB agrees with 34-499, so the 13-299 line read is unreliable) |
| PDF "amount to be raised by taxes" = Taxation municipal + library levy | 58 of 62 testable equal to the dollar; not equal: Summit 2020 (+$2,479,745), 2022 (+$3,462,650), 2023 (+$3,460,732), 2024 (+$3,841,332), not explained (the PDF line is higher than municipal + library each year). Glen Ridge, Livingston and South Orange 2026 are untestable: the Essex 2026 Taxation tables are not available |
| PDF local tax for municipal purposes = Taxation municipal levy | 69 of 69 testable equal |
| PDF total revenue = UFB general-budget revenue | 61 of 67 equal. Differences: Ridgewood 2017 (+$20,000), Chatham Borough 2020 (+$10,083,261; UFB reads $5.2M against $15.3M in the PDF) and 2024 (+$5,600), New Providence 2017 (-$6,979,031) and 2023 (+$16,673,980: the UFB figure of $9,318,654.90 is within $100 of the PDF total minus the amount to be raised by taxes, so that UFB year may exclude the levy; not confirmed), Summit 2023 (+$70,449,531, see above). Not resolved |
| PDF total appropriations = UFB general-budget appropriations | only 6 of 65 equal as printed; **51 of 65 equal after subtracting FCOA 40-999** (public and private programs), which the UFB general budget leaves out. The 14 still different are Glen Ridge 2016, South Orange 2016, Chatham Borough 2020 and 2024, Bridgewater 2024 and 2025, Cranford 2024-2026, New Providence 2022 and 2024-2026, Summit 2020; amounts from $2,800 to $1.5M, and $9.9M for Chatham Borough 2020; not resolved |
| Flagged values | 2 budget-years (Ridgewood 2018: $157 and $10; West Windsor 2019: $145.48, where the amount is printed with spaces inside the digits): excluded and flagged in `source_locator` |

The same appropriations comparison applied to all Tier 1 and 2 budget-years in 2016-2026 (flagged years not excluded) gives only 25 of 56 equal after subtracting 40-999, so the UFB appropriations column does not match the PDF reliably; use the PDF total revenue and the levy checks for validation. As a light spot-check, 10 randomly chosen Tier 3 values (total revenues and amount to be raised, 7 towns) were looked up in the text of the page named in their locator: all 10 appear there to the cent. A full 5-per-town spot-check against original documents was not done for Tier 3. The unresolved differences are listed in `gaps.md` G-41 and the parser limits in G-42.

### 11.3 Tier 3 comparison (2024; same method as section 5)
Equalized value per resident = equalized value (Taxation) divided by ACS 5-year population 2020-2024. Shares are of taxable value by property class from the MOD-IV files (class 2 residential; 4A commercial and 4B industrial; 4C apartments; 1 vacant). Sorted by equalized value per resident. Ratio = assessed / true value; nominal rate x ratio approximates the effective rate.

| Town (DLGS code)                 | Equalized value 2024   |   ACS pop 2020-24 | Equalized value per resident   | Class 2 (residential)   | 4A+4B   | 4C (apartments)   | Class 1 vacant   | Ratio 2024   |
|:---------------------------------|:-----------------------|------------------:|:-------------------------------|:------------------------|:--------|:------------------|:-----------------|:-------------|
| Millburn Township (0712)         | $11,892,859,962        |            22,145 | $537,045                       | 81.0%                   | 17.0%   | 1.7%              | 0.3%             | 83.6%        |
| Summit City (2018)               | $9,404,642,412         |            22,705 | $414,210                       | 81.7%                   | 15.3%   | 2.7%              | 0.3%             | 35.8%        |
| Chatham Township (1405)          | $4,551,490,534         |            11,102 | $409,970                       | 94.5%                   | 3.4%    | 1.5%              | 0.3%             | 76.1%        |
| Chatham Borough (1404)           | $3,160,800,519         |             9,407 | $336,005                       | 86.9%                   | 9.7%    | 3.0%              | 0.3%             | 98.0%        |
| Livingston Township (0710)       | $10,401,815,276        |            31,488 | $330,342                       | 84.7%                   | 12.9%   | 1.5%              | 0.9%             | 83.4%        |
| Princeton (1114)                 | $10,142,543,351        |            30,756 | $329,774                       | 84.8%                   | 10.2%   | 3.2%              | 1.3%             | 70.5%        |
| Westfield Town (2020)            | $10,012,478,367        |            31,111 | $321,831                       | 89.4%                   | 8.7%    | 1.7%              | 0.3%             | 85.4%        |
| Ridgewood Village (0251)         | $8,404,797,126         |            26,308 | $319,477                       | 89.1%                   | 8.0%    | 2.7%              | 0.2%             | 70.7%        |
| Madison Borough (1417)           | $5,126,529,971         |            16,447 | $311,700                       | 82.0%                   | 14.6%   | 2.8%              | 0.6%             | 71.6%        |
| Glen Ridge Borough (0708)        | $2,462,678,293         |             7,943 | $310,044                       | 89.4%                   | 9.1%    | 1.4%              | 0.1%             | 70.0%        |
| Berkeley Heights Township (2001) | $4,026,633,659         |            13,426 | $299,913                       | 77.0%                   | 21.4%   | 0.3%              | 1.3%             | 46.2%        |
| West Windsor Township (1113)     | $8,523,129,452         |            30,479 | $279,639                       | 68.5%                   | 21.7%   | 6.6%              | 3.0%             | 72.9%        |
| Montclair Township (0713)        | $10,770,938,777        |            40,341 | $266,997                       | 85.2%                   | 9.9%    | 4.6%              | 0.4%             | 66.7%        |
| New Providence Borough (2011)    | $3,571,206,835         |            13,727 | $260,159                       | 78.1%                   | 17.2%   | 4.1%              | 0.6%             | 41.6%        |
| Bridgewater Township (1806)      | $11,251,705,397        |            46,268 | $243,185                       | 75.1%                   | 23.0%   | 1.0%              | 0.9%             | 100.6%       |
| Cranford Township (2003)         | $5,389,195,495         |            24,074 | $223,860                       | 83.8%                   | 14.0%   | 1.4%              | 0.8%             | 31.4%        |
| South Orange Village (0719)      | $4,125,406,941         |            18,474 | $223,309                       | 89.9%                   | 5.6%    | 3.6%              | 1.0%             | 103.6%       |
| Scotch Plains Township (2016)    | $5,516,856,087         |            24,843 | $222,069                       | 91.4%                   | 5.4%    | 2.5%              | 0.7%             | 18.7%        |
| Maplewood Township (0711)        | $5,341,335,291         |            25,613 | $208,540                       | 89.4%                   | 8.7%    | 1.7%              | 0.2%             | 116.4%       |

Equalization ratio, Tier 3 (sorted by 2024):

|                           | 2022   | 2024   | 2025   |
|:--------------------------|:-------|:-------|:-------|
| Maplewood Township        | 84.7%  | 116.4% | 101.6% |
| South Orange Village      | 83.9%  | 103.6% | 95.7%  |
| Bridgewater Township      | 98.0%  | 100.6% | 97.1%  |
| Chatham Borough           | 77.8%  | 98.0%  | 90.0%  |
| Westfield Town            | 97.8%  | 85.4%  | 79.1%  |
| Millburn Township         | 94.7%  | 83.6%  | 78.0%  |
| Livingston Township       | 97.1%  | 83.4%  | 74.5%  |
| Chatham Township          | 87.8%  | 76.1%  | 72.2%  |
| West Windsor Township     | 86.3%  | 72.9%  | 65.8%  |
| Madison Borough           | 82.6%  | 71.6%  | 68.3%  |
| Ridgewood Village         | 84.4%  | 70.7%  | 67.4%  |
| Princeton                 | 80.9%  | 70.5%  | 66.5%  |
| Glen Ridge Borough        | 84.1%  | 70.0%  | 64.4%  |
| Montclair Township        | 82.5%  | 66.7%  | 61.5%  |
| Berkeley Heights Township | 52.0%  | 46.2%  | 41.7%  |
| New Providence Borough    | 47.1%  | 41.6%  | 39.2%  |
| Summit City               | 42.0%  | 35.8%  | 33.1%  |
| Cranford Township         | 34.4%  | 31.4%  | 29.1%  |
| Scotch Plains Township    | 21.5%  | 18.7%  | 17.3%  |

Equalized value per resident runs from $208,540 (Maplewood) to $537,045 (Millburn); the median is $310,044. For comparison, Tier 2 ran from $78,272 (New Brunswick) to $595,764 (Cranbury).

### 11.4 Comparison traps found in Tier 3
- **Equalization ratios differ by a factor of six** (Scotch Plains 18.7% to Maplewood 116.4% in 2024), so nominal tax rates cannot be compared across these towns; use rate x ratio or levy per equalized value.
- **Revaluation jumps:** Maplewood (84.7% in 2022, 116.4% in 2024), South Orange (83.9% to 103.6%) and Chatham Borough (77.8% to 98.0%) moved by more than 20% in two years, so assessed values are not comparable across those years.
- **Shared school districts:** West Windsor-Plainsboro (shares 0.371 Plainsboro / 0.629 West Windsor), Bridgewater-Raritan (Bridgewater 0.873, Raritan Borough 0.127), Scotch Plains-Fanwood (0.774 / 0.226), South Orange-Maplewood (South Orange 0.419, Maplewood 0.581) and the Chathams (Borough 0.414, Township 0.586); per-resident school costs need those shares (G-38).
- **Princeton** is one municipality since 2013 (code 1114); older Princeton Borough and Township codes do not apply to 2016-2026.
- **Document shapes:** Chatham Township and Scotch Plains publish budgets outside the pages the crawler can read (JavaScript list; Google Drive folders); Bridgewater's site holds only 2020 onward; the UFB database and the PDFs differ for some years (11.2), so one source should not be used alone for a single town-year.
- **Uneven coverage:** four towns have no town documents and five have 2 or fewer usable parsed budget-years (Scotch Plains 0, West Windsor 0 usable, Westfield 2, Ridgewood 1 usable, Chatham Township 2); any town-level result should be reported next to the coverage.

### 11.5 Gaps and time for the rest
`docs/gaps.md` G-30 to G-42 list what is missing. To bring Tier 3 to Tier 1 level:
- **OCR of the 189 scanned budget and ADS PDFs** (Madison 73, Summit 29, Cranford 23, New Providence 21, Ridgewood 15, and others): about 1.2 min of compute per 100 pages measured on Tier 2; page counts for Tier 3 were not measured; plus checking.
- **Blocked or unidentified sites** (Millburn, Maplewood, Montclair, Berkeley Heights): a person with a browser saves the finance pages' files (30-45 minutes per town), or an OPRA request.
- **Scotch Plains Drive folders and Chatham Township budgets**: manual download, or a decision to allow a Drive-folder pull.
- **ADS layouts that did not parse** (31 files): needs a look at the forms; could add up to about 30 ADS rows.
- **EMMA**: blocked, as for Tier 1 and 2.
- **Fire-district, county budgets, PILOT lists, service providers, 5-per-town spot-checks**: not started for Tier 3.

Next decision for the reviewer: OCR for Tier 3 (and Tier 1's scanned files) before Tier 4, or move to Tier 4 and accept uneven coverage. Tier 4 has not been started.
