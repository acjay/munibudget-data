# Gaps log

Rule followed: no number was invented or estimated. Where a figure is missing the cell is blank / the row is absent and the gap is listed here with what is missing, where I looked, and how to get it. IDs: G-n. `data/raw/failures.log` has every individual failed download (721 lines at 2026-12-23; mostly HTTP 404, plus a few HTTP 429 retries and HTML-instead-of-file cases).

## A. Access problems (documents exist but I could not obtain them)

**G-1 Highland Park municipal documents (Tier 1) — not downloaded.**
- Missing: adopted/introduced budgets 2022-2026 incl. User-Friendly Budget, audits 2011-2025, Annual Debt Statements 2019-2025, AFS 2012-2025.
- Looked: `www.hpboro.com` returns HTTP 403 to every scripted request (curl with browser User-Agent and Referer, from both this machine and the cloud workspace). Through the built-in browser I found the Finance > Financial Statements folders and harvested the 56 document links into `data/raw/town_highland_park/_links.tsv` (category, title, URL; pattern `https://www.hpboro.com/home/showpublisheddocument/<id>/<ts>`). The browser only offers a manual "Save as" dialog, which cannot be scripted for 56 files. I did not try other ways round the 403.
- To obtain: open `_links.tsv` and save the files by hand (or ask the borough clerk / CFO for the folder), put them under `data/raw/town_highland_park/`, then run `scripts/register_file.py` and `scripts/31_budget_pdf_key_figures.py 1207` and `scripts/32_ads_debt.py` (add `'1207': 'town_highland_park'` to its TOWN dict).
- Effect: Highland Park has statewide-data coverage only (Taxation, DLGS UFB, MOD-IV, ACS, school data) and 5 spot-checks instead of 8-9.

**G-2 MSRB EMMA bond documents (all six towns and six school districts) — not obtained.**
- Missing: official statements, continuing-disclosure filings, rating reports for the Tier 1 issuers.
- Looked: `emma.msrb.org` returned HTTP 403 Forbidden in the built-in browser. There was no click-through terms page to accept, so your permission to accept the terms had nothing to apply to. I did not work around the block.
- To obtain: download manually from emma.msrb.org (search by issuer name; EMMA allows free downloads after accepting its terms in your own browser), or ask each town's CFO / bond counsel. Edison's `Edison_Bond_Plan_of_Finance_Presentation_2_17_21.pdf` and Moody's 2019 report are on the town site and are in `data/raw/town_edison/`.

**G-3 South Plainfield 2016-2022 municipal documents — not on the live site.**
- The borough archive pages for 2021 and 2022 exist but list only 2023-2025 "Budget & Audit" links; older folders are empty. Collected: 2022-2026 documents. Missing: adopted budgets, AFS, audits, ADS before 2022.
- To obtain: OPRA request to the Borough Clerk for 2016-2021 adopted budgets, annual financial statements, annual debt statements and audits (these are also on file with DLGS; the state "Local Government Budget / AFS / ADS" repository is not scrapeable from here).

**G-4 Image-only (scanned) PDFs — no text layer; need OCR.**
- Woodbridge adopted budgets FY2022-FY2027 (ADID316, 320, 356, 362, 374, 380 and the introduced versions): `pdftotext` returns about 100 characters for 108 pages. Only FY2021 (ADID315) has text. So Woodbridge budget figures after FY2021 come from the UFB only; no PDF cross-check.
- Piscataway 2020, 2022, 2023 Annual Debt Statements; South Plainfield 2022 ADS.
- Piscataway files named `2019_municipal_budget_revised.pdf`, `2023_municipal_budget_adopted.pdf`, `2024_...`, `2025_...` are the state *Municipal User Friendly Budget* workbooks (header "Municipal User Friendly Budget", file name `1217_fba_YYYY.xlsm`), not the FCOA-coded adopted budget. So the FCOA budget extraction for Piscataway covers 2017, 2018, 2020, 2021, 2022 and 2026 only; 2019 and 2023-2025 adopted budgets were not found on the site.
- To obtain: OCR or request text versions from the CFO. Update 2026-12-23: tesseract 4.1.1 is installed and was run on the Tier 2 scanned files (G-25); the Tier 1 files listed here have not been OCRed yet (script 44 `SLUGS` would need the Tier 1 folders).

**G-5 Document years not found on the town sites.**
- Metuchen: nothing before 2019 on the site (budgets 2020-2026, ADS 2019-2024, AFS/audit 2020-2025); the 2021 AFS file is a 22 KB stub (probably a cover sheet). Note: 2016-2018 are covered only by statewide data.
- Woodbridge: no Annual Financial Statement or Annual Debt Statement posted in the Archive; audits FY2012-FY2025 and budgets FY2008-FY2027 only.
- Edison: audits missing for 2019 and 2024-2025 on the site (AFS 2024/2025 and `FINAL_Twp_of_Edison_FS_12-31-2024/2025.pdf` collected instead).
- Piscataway: 2016-2025 audits/AFS/ADS collected but several files returned 404 (see failures.log).

**G-6 School district documents.** 66 early-year ACFR / auditor-management-report / UFB downloads returned 404 (FY2015-FY2017 UFB pattern does not exist; some AMR years absent). Collected: ACFR 2018-2025 and UFB 2019-2026 for each of the six districts (see coverage table in the report).

## B. Statewide data not available or not ingested

**G-7 2026 Abstract of Ratables for Essex and Monmouth counties** was not published when collected: 2026 covers 489 of 564 towns (all counties except Essex, Monmouth). Tier 1 (Middlesex) is complete for 2026.

**G-8 Audubon Park (0402)** is missing from the 2024-2026 Taxation AvgResStat PDFs (no average residential rows for those years).

**G-9 ACS:** 2021-2024 ACS 5-year files ingested (periods 2017-2021 ... 2020-2024). 2025 5-year is not released (HTTP 401). Periods 2016-2020 and earlier use the older sequence-based format, not ingested. Population/income/housing for 2016 are therefore missing.

**G-10 NJDOE tables not ingested** (files are downloaded and in the manifest): state aid detail FY17-FY21 (the FY17-19 zips have no detail workbook and FY20/21 layouts differ; FY22-FY27 ingested); Taxpayers' Guide CSG2-CSG21 and the pre-2024 Vital Statistics / Total Spending tables (CSG1 cost per pupil for all editions is ingested); SPR sheets that are absent in some years (ELA/math 2019-2021 not published because of COVID testing waivers; graduation and chronic absenteeism only in some years). `school_outcomes_<year>.csv` is split by year because the combined table is 380 MB.

**G-11 Municipal state-aid split (CMPTRA / Energy Receipts / Transitional / other).** Not in UFB or in the aid calculator (`muni_state_aid.csv` has only municipal / school / county / library / total aid per year from the DLGS aid calculators 2016-2023). Source of the split: the state-format budget revenue sheets (FCOA 09-xxx), present in the Tier 1 PDFs but not parsed beyond totals. For all 564 towns it would need the DLGS "Municipal Revenue and Appropriation Summary" CSVs, which I did not locate. The 2027 levy-cap workbook is an empty template (zeros).

**G-12 Form of government** (`municipalities.form`) is blank for all 564 towns. Not in any file collected. Source: NJ DLGS / League of Municipalities list of forms of government (not located on the allowed hosts).

**G-13 Dwelling units by assessment class** (`housing_units_parcels.dwelling_units`) is blank. The MOD-IV NO-OF-DWELLINGS field (cols 351-352) holds 01/02 per record and is not a reliable unit count (e.g. a 200-unit 4C building is not 200). ACS B25024 units-in-structure (2017-2024) is provided instead under `property_class` = `ACS:...`. Apartment unit counts by municipality would need the DCA Certificate-of-Occupancy / Housing Unit Data or the MOD-IV "Property-use" detail with a unit field from the assessor.

**G-14 PILOT detail.** `pilots.csv` has UFB aggregates only (prior-year totals by category + town total; `county_share` blank). Per-project amounts, county share and exemption terms need the municipal PILOT schedule (Annual Financial Statement "Long Term Tax Exemption" or the audit's PILOT note) or an OPRA request. I did not parse the Tier 1 audits for this.

**G-15 Grant-funded appropriations by function** are derived (by-service minus general-budget), not printed. Grant appropriations exceed grant revenues in 87% of town-years because they include the municipality's own matching funds; this was verified in documents for Metuchen 2024 and Edison 2026 only.

**G-16 Tier 1 line-item budget detail.** The adopted-budget PDFs are collected, but only the FCOA-coded totals were extracted (`budget_pdf_key_figures.csv`: surplus, miscellaneous revenue, local tax, library tax, amount to be raised, total revenues/appropriations, grant revenue/appropriation). The revenue/appropriation line items from the PDFs (the "adopted_budget" basis in the brief) were not extracted; the UFB gives the category-level view for all towns. Fire district, solid-waste-district and sewer/water utility budgets (Edison SWCD, Woodbridge fire districts, Piscataway fire districts F01-F04) are collected only as levy amounts (Taxation special-district list) — district budgets themselves are not collected; they are filed with the district, not the township.

**G-17 Middlesex County budget and levy split.** Not collected. The county tax levy apportioned to each town is in `tax_levies.csv` (components `county`, `county_open_space`, `county_library`, `county_health`). The county's own adopted budget (middlesexcountynj.gov) is not on the hosts reachable from here.

**G-18 Optional items (staffing, crime stats, library stats).** `muni_staffing.csv` from the UFB personnel block is provided for all towns; crime statistics (NJ State Police UCR) and library statistics (NJ State Library) were not collected.

**G-21 Not collected from the brief's statewide list (section A).**
- Property tax relief paid to residents (ANCHOR, Senior Freeze/PTR, Stay NJ; NJ Treasury): not collected - not attempted in this pass (no search for published totals was made). Statewide totals would go into `state_context`; by-town totals may not be published (then OPRA to the Division of Taxation).
- School funding formula inputs (adequacy budget, local fair share, actual local levy): not ingested. `school_finance` has the aid components (equalization, adequacy aid, special education, etc.) and total K-12 aid FY22-FY27, but not "Adequacy Budget" and "Local Fair Share", which should be in the state aid workbooks inside the same zips (FY22-FY27 downloaded; I did not check which sheet carries them, and layouts differ by year). Not done.
- School Performance: SAT/ACT participation and scores, AP/IB participation, student/teacher ratio (available in `school_finance` from TGES vital statistics 2024-2026 as `tges_vital:Student/ Teacher Ratio` only) and enrollment by student group (economically disadvantaged, English learners, special education) are not in `school_outcomes` (the SPR sheets are downloaded; only enrollment by grade, ELA/math participation and performance, graduation, chronic absenteeism were extracted).
- TGES staffing ratios, salaries and the peer group (CSG2-CSG21) not ingested (G-10).
- Parcel-level MOD-IV from NJGIN: not used; the Division of Taxation's statewide MOD-IV tax lists (2021-2026) were used instead and aggregated by class (parcel-level rows are not kept). Apartment unit counts: see G-13.
- Tier 6 second clause (beach-fee revenue): not applied (tiers.md).

## C. Items the brief asks for that are blank on purpose

**G-19 `service_providers.csv`** lists only what the collected sources state: school district, municipal library tax line, fire / garbage / business-improvement districts from the Taxation special-district list, and UFB shared-service amounts. Police, EMS/first aid, water, sewer, trash/recycling (except Edison's garbage district), fire service where there is no fire-district levy (Edison, Metuchen, Highland Park, South Plainfield) are **not established** — no collected source says who provides them. To obtain: each town's Municipal Data Sheet / budget shared-service sheets, town websites, or a call to the clerk.

**G-20 `park_restrooms.csv`** has headers only. No park lists, restroom status or hours were collected for any Tier 1 town (the brief asks for these exactly as the source states them). Source: each town's Parks & Recreation page / park maps; then verify on site.

## D. Source-data oddities (kept as published; flagged)

- **Camden code 0429** appears in DLGS abstracts 2016-2021, MOD-IV 2021 and the UFB but not in the DLGS/Taxation crosswalk; excluded from `municipalities.csv` (18 warnings in `data/interim/tax_tables_warnings.txt`). Not investigated.
- **Sussex mislabels:** Taxation 2023-2025 Sussex workbooks label codes 1922-1924 as Stillwater/Sussex; 2020-22 and 2026 label them Vernon/Walpack/Wantage. Handled by manual override (script 10). Taxation also labels "Boontown Twp", Robbinsville as "Washington Twp", Orange as "Orange City Twp".
- **Equalization ratio units (DLGS 2016-2022 abstracts):** the same column stores the ratio as a fraction in some cells (e.g. 0.4460) and as a percent in others (44.60); 2016 has 219 fraction cells, 2018 has 22, 2021 has 47. Normalised to percent by multiplying values below 2 by 100 (no real ratio is below 2%); the `source_locator` says so. The 2016 maximum (450.54, code 2021 range) was not checked.
- **Published general rate in the DLGS abstract vs levy:** for 2021 Burlington (40 towns) and Somerset (21 towns) and 2022 Sussex (24 towns), the abstract's "General Tax Rate per $100" is 7-30% lower than total levy / net taxable (check 2 in `docs/checks.md`, `data/interim/check_rate_levy_offenders.csv`; plus 2 towns in 2016). For one case I traced (Washington Twp, Burlington 2021) the Taxation "General Tax Rates" PDF prints 1.296, which agrees with levy / net taxable (1.295), not with the abstract's 0.905. So `tax_levies.levy` is trusted; the `total_general` rate row from the DLGS abstract is wrong for those county-years and should not be used there (the Taxation rate PDFs, in the manifest, can replace it). Tier 1 is not affected.
- **Two town code systems:** DLGS `muni_code` (Metuchen 1210) vs Taxation C/D code (Metuchen 1209); about 100 towns differ. `municipalities.csv` carries both (`muni_code`, `tax_cd_code`). Tidy tables use the DLGS code throughout.
- **2016 level of detail:** two 2016 DLGS abstract rows have a total levy that does not equal the sum of components (0510: 23,650,782 vs 23,432,163; 0247: 41,260,581 vs 41,360,581).
- **UFB data-entry errors:** Metuchen 2024 "3-year average valuation" is 6,889,634 (obviously wrong; the Annual Debt Statement gives 3,140,379,774); Edison UFB 2024 and 2025 debt rows are mostly blank; Edison 2026 UFB net debt (325 M, 1.467%) disagrees with the Annual Debt Statement for 2025 (198.6 M, 0.895%) — the ADS-based rows (`debt.csv`, basis `annual_debt_statement`) should be preferred where present. Metuchen has no UFB debt row for 2021. UFB revenue total vs by-service appropriation total differs in about 27% of town-years (1,622 of 5,947) (`data/interim/check_ufb_rev_vs_app_offenders.csv`); in Tier 1 these are 16 of at most 66 town-years (largest: Edison 2024 -43.5 M, Piscataway 2021 +97.8 M). The adopted-budget PDFs for Tier 1 agree with each other (revenue = appropriations) wherever they were extractable, so the discrepancies are in the UFB database entries, not the budgets; not resolved.
- **Budget page summaries can differ from the detail:** Metuchen 2025 page 8 "Total General Appropriations" is 26,577,234.56 while the detailed sheets (FCOA 34-499) say 26,578,725.97 (difference 1,491.41).
- **Piscataway municipal purpose tax, calendar 2023:** Taxation Abstract 2023 gives 49,543,426.98; the 2024 UFB property-tax breakdown (Piscataway site) prints 49,968,695.31 (difference 425,268.33, 0.86%). The library line matches exactly (3,544,944.00). Unresolved; not corrected either way.
- **Woodbridge** budgets on a state fiscal year (July-June) while the Taxation levy is calendar-year; budget-to-levy checks are not comparable for Woodbridge.
- **Class-sum check offenders:** Greenwich Township, Gloucester County (code 0807) differs by up to -9% between class values and net taxable in 2016-2023; 9 other towns exceed 1% in at least one year (`data/interim/check_class_sum_offenders.csv`; none are Tier 1). Probably partial exemptions or Class 2 qualified-farm adjustments; not investigated.
- **Rutgers NJ Data Book** has no bulk data files; landing page snapshot only.

## E. Tier 2 gaps (added 2026-12-22; how each pull was done is in `methodology.md`)

**G-22 Old Bridge (1209) town documents - blocked.** `oldbridge.com` returns a "Client Challenge" page and `oldbridgenj.gov` redirects to a lander page for scripted requests. Nothing was fetched and the challenge was not worked around. To obtain: save the finance pages' files by hand, or ask the CFO; OPRA for older years.

**G-23 Monroe (1213) - only part.** The site's HTML pages return an Incapsula bot-challenge page, so its budget and debt-statement pages could not be read. 11 audit and AFS PDFs were fetched from URLs returned by a web search (these served normally). Missing: adopted budgets, ADS, UFB, other years. To obtain: manual save or ask the CFO.

**G-24 Sites where no (or almost no) documents could be discovered.** South Amboy (1220: 1 file), South River (1223: 0; crawl of 82 pages), Spotswood (1224: 0; Wix), Perth Amboy (1216: 0; 3 candidates not downloaded), Helmetta (1206: 1 file; the crawl did not finish), Middlesex Borough (1211: 1 file; official site address not identified). Probable cause for several is JavaScript-rendered navigation, not confirmed. To obtain: open the finance/budget page in a browser, save the files (about 30-45 minutes per town), then run `scripts/register_file.py`; or give the built-in browser a go-ahead to read the rendered page lists.

**G-25 Scanned PDFs (Tier 2).** Most budget and ADS PDFs for Carteret, Plainsboro, New Brunswick, Sayreville, Dunellen and Milltown have no text layer (sampled: Plainsboro 20 of 20, New Brunswick 14 of 16, Sayreville 15 of 20, Dunellen 26 of 40, Milltown 5 of 6), so FCOA totals could be read for only 9 of 19 towns (46 budget-years) and ADS summaries for 8 towns (42 rows). **Update 2026-12-23:** tesseract 4.1.1 was found installed; 75 of 78 scanned Tier 2 budget and ADS documents (4,171 pages; 3 Milltown files are corrupt PDFs) were OCRed, which added 107 rows for 36 budget-years and 11 ADS rows under strict rules (`docs/ocr-results.md`). Still blank after OCR: Carteret 2019 and East Brunswick 2016-2020 (no 13-299 or 34-499 total read), most Dunellen files (including authority and sewer budgets), Jamesburg 2018 (52 of 56 pages unreadable), and 34-499 for almost all OCR years (the code line is rarely readable).

**G-26 Third-party share links.** Carteret's 2016-2018 adopted budgets are Dropbox links that return a web page to scripts (`*.HTML_ERROR` kept, listed in `failures.log`). To obtain: manual download.

**G-27 Unresolved Tier 2 discrepancies** (listed in report section 10.2): PDF "amount to be raised" vs Taxation levy for North Brunswick 2025 and 2026 and South Brunswick 2025 (two different 2025 files); PDF revenue vs UFB general budget for East Brunswick 2021, 2022, 2025, Jamesburg 2022-2024 and 2026, Sayreville 2021 (+$4.5M); New Brunswick 2015-2016 values are unreliable (scanned). Not corrected either way.

**G-28 Budget summaries with round figures.** North Brunswick 2018-2020, 2022, 2023, 2027 and New Brunswick 2015: the file is a rounded summary or the parse picked up another line; values are flagged `FLAG` in `budget_pdf_key_figures.source_locator` and excluded from the checks.

**G-29 Tier 2 items not started:** fire-district, county and utility budgets; PILOT lists from audits; police/EMS/water/sewer/trash providers (`service_providers.csv` holds Tier 1 only); park restrooms; EMMA documents (blocked as in G-2); 5-per-town spot-checks against the originals (checks against Taxation and UFB tables were done for the nine towns with parsed budgets).

**Highland Park (G-1) - decision recorded 2026-12-22.** The request to download the 56 files with Playwright was declined: the 403 is the site's bot protection, and driving an automated browser past it is a workaround that is not done here (see `methodology.md` section 4). Options: a person saves the files from `_links.tsv` in their own browser; ask the borough clerk/CFO; or OPRA.

## F. Tier 3 gaps (added 2026-12-23; how each pull was done is in `methodology.md` 2.4)

**G-30 Millburn (0712), Maplewood (0711), Montclair (0713) - town sites blocked.** `www.millburn.org` answers a scripted request with a 3 KB bot-challenge page; `www.maplewoodnj.gov` and `www.montclairnjusa.org` answer HTTP 403 on the home page. Nothing was fetched from them and the blocks were not worked around (same rule as Old Bridge, G-22). Their statewide data (taxes, UFB incl. debt rows, ratables, staffing) and school-district files are collected like any other town. To obtain the town documents: save the budget, audit, AFS and ADS PDFs by hand from a normal browser (the pages are public), or file an OPRA request.

**G-31 Berkeley Heights (2001) - official site not identified.** `berkeleyheights.org` is a parked "for sale" page, `berkeleyheightsnj.com` redirects to a parked lander, and `berkeleyheightsnj.gov`, `berkeleyheightstwp.com`, `bhtwp.com` and several other guesses do not resolve or time out; `www.berkeleyheights.org` and `www.berkeleyheightsnj.org` fail the TLS handshake (TLS checking was not disabled). No town documents. A web search returned only school-district files and third-party copies. To obtain: give the township's real web address, or save the documents by hand.

**G-32 Scotch Plains (2016) - budgets are in Google Drive folders.** The finance pages (`/government/budgets-financial-documents`, `/how-do-i/view/budget-and-audit-reports`) link to one Google Drive folder per year (2019-2026). The crawler only follows the town's own host, and listing Drive folders is not a plain document download, so only 3 files were fetched. To obtain: download the year folders by hand (or the user may allow a Drive-folder pull).

**G-33 Chatham Township (1405) - finance documents are not listed on its pages.** The finance "Documents & Files" page loads its list with JavaScript, so the crawler found 308 candidate documents, all resolutions and meeting items and no budgets (306 downloaded into `data/raw/town_chatham_township/`, 2 failed). Three budget files returned by a web search were fetched (adopted 2023 budget; 2021 and 2022 user-friendly budgets; `search_found/`, script 51). A 2023 meeting minute states the audit was not on the website. Missing: budgets 2016-2020 and 2024-2026, AFS, ADS, audits.

**G-34 Chatham Borough (1404) - rate limit.** The site answers HTTP 429 (Too Many Requests) after roughly 20 quick requests in a row. The 170 documents were fetched in bursts of 12-15 with a 45-60 s pause (`--burst`, `--pause` in script 40), 3 of them returned a web page instead of a file (`*.HTML_ERROR`). No block was worked around: only the request rate was slowed.

**G-35 Bridgewater (1806) - 2020-2026 only.** The "Municipal Finance" folder lists year folders 2020-2026; nothing before 2020 was found on the site. One link ("Download selected") returned a web page. Budgets 2016-2019 are missing from the town source.

**G-36 Tier 3 scanned PDFs (not OCRed yet).** Of 564 budget and ADS PDFs sampled by file name, 189 have no text layer (pdftotext under 300 characters on pages 1-4): Madison 73 of 160, Summit 29 of 78, Cranford 23 of 48, New Providence 21 of 59, Ridgewood 15 of 24, South Orange 7 of 43, Glen Ridge 7 of 22, Westfield 6 of 33, Livingston 5 of 38, Chatham Borough 3 of 18; Bridgewater, Princeton and West Windsor have none. Their key figures are blank until they are OCRed (Tier 2 OCR: `docs/ocr-results.md`). Madison's counts include many pre-2016 files that are out of the project's year range.

**G-37 Very large files skipped (limit 150 MB):** Summit `Archive.aspx?ADID=662` (174 MB) and Princeton's Fourth Round Housing Plan (220 MB, not a finance document). Everything else was downloaded.

**G-38 Shared-district comparability (Tier 3).** Regional or shared districts serve two towns: West Windsor-Plainsboro (Plainsboro is Tier 2), Bridgewater-Raritan (also Raritan Borough, 1816), Scotch Plains-Fanwood (also Fanwood, 2005), South Orange-Maplewood (both are Tier 3), School District of the Chathams (both Chathams). School figures per resident need the member share in `school_districts.member_munis`. Princeton is one municipality (code 1114, merged 2013) with one school district.

**G-39 Tier 3 items not started:** fire-district, county and utility budgets; PILOT lists from audits; service providers (`service_providers.csv` holds Tier 1 only); park restrooms; EMMA documents (blocked as in G-2); 5-per-town spot-checks of parsed figures.

**G-41 Unresolved Tier 3 discrepancies** (report section 11.2). PDF "amount to be raised by taxes" is above Taxation municipal + library for Summit 2020, 2022, 2023, 2024 (+$2.5M to +$3.8M; cause not found). PDF total revenues vs UFB general-budget revenue: Chatham Borough 2020 (PDF $15,278,963 vs UFB $5,195,701.63) and 2024 (+$5,600), New Providence 2017 (-$6,979,031) and 2023 (UFB is within $100 of PDF total minus 07-199), Ridgewood 2017 (+$20,000), Summit 2023. Summit 2023 PDF total revenues ($125,512,668.04) differs from its own total appropriations ($55,063,137.04), so that read is unreliable and was not used. After subtracting FCOA 40-999, PDF appropriations still differ from the UFB in 14 budget-years (Glen Ridge 2016, South Orange 2016, Chatham Borough 2020 and 2024, Bridgewater 2024 and 2025, Cranford 2024-2026, New Providence 2022 and 2024-2026, Summit 2020). Not corrected either way.

**G-42 Tier 3 parse limits.** FCOA values flagged and excluded: Ridgewood 2018 ($157 and $10) and West Windsor 2019 ($145.48; the amounts are printed with spaces inside the digits and the parser does not repair them). Annual Debt Statements: 30 scanned files were skipped (no OCR text) and 31 files did not parse (West Windsor 9, Madison 6, Livingston 6, New Providence 4, South Orange 3, Summit 2, Cranford 1); the layouts were not examined. Westfield, Glen Ridge, Ridgewood, Scotch Plains and Chatham Township have no ADS rows; Westfield and Glen Ridge have no ADS files on their sites (per the coverage table). Only adopted-budget files are parsed (introduced and proposed versions are excluded by file name), so a year with only an introduced budget has no FCOA rows.

**G-40 OCR follow-ups (Tier 2).** (a) Three Milltown "Municipal Budget Presentation" PDFs (2024, 2025, 2026) are not valid PDFs (0 pages): re-download needed. (b) Sayreville `2021/2021-ADS.pdf` prints budget year 2022; the row uses 2022 and carries `FLAG OCR year 2022 differs from folder/file-name year`. (c) Milltown's 2023 ADS PDF is stamped DRAFT; the 2025 ADS has a blank Total row. (d) Check 7 differences for New Brunswick 2019 (07-199 38,151,550.90 vs Taxation municipal + library 36,658,269.40) and North Brunswick 2021 (35,673,537.76 vs 35,711,286.17) are not OCR errors (the digits match the page images); the OCR task suggested a school levy in New Brunswick's budget (07-191) and a State fiscal-year budget in North Brunswick as possible causes, which were not checked here. (e) OCR of Tier 1 scanned files (G-4) and Tier 3 (G-36) not done.
