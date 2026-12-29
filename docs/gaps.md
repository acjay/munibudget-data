# Gaps log

This log is for whoever works on the data. What a reader of the site should know is in each town's `data_notes` (`README.md`).

Rule followed: no number was invented or estimated. Where a figure is missing the cell is blank / the row is absent and the gap is listed here with what is missing, where I looked, and how to get it. IDs: G-n. `data/raw/failures.log` has every individual failed download (721 lines at 2026-12-23; mostly HTTP 404, plus a few HTTP 429 retries and HTML-instead-of-file cases).

## A. Access problems (documents exist but I could not obtain them)

**G-1 Highland Park municipal documents (Tier 1) — obtained 2026-12-24, partly parsed.**
- Update 2026-12-29: its adopted budgets for 2024 to 2026 have been read line by line from the scans, and its 2025 debt and surplus were read earlier, so its file is complete.
- Update 2026-12-24: a person saved all 56 linked files from the town's site. They are in `data/raw/town_highland_park/<year>/`, each with a manifest row (URL from `_links.tsv`, matched by title). The 25 scanned files from 2016 on were OCRed (`docs/ocr-results.md` section 7), and the budget and debt figures that could be read exactly are in `budget_pdf_key_figures` and `debt`.
- Still missing: adopted-budget totals for 2024 and total appropriations for 2024-2026 (printed on the pages, but the OCR did not read the code and amount exactly; the UFB database has them); the 2022 debt statement row (a stray space in one amount; the UFB 2023 row has the same figures). The audits, Annual Financial Statements and introduced budgets have text but no extraction rules yet. The 2012 and 2013 Annual Financial Statements exist online only as their first 1 or 2 pages; both are before the project's years (2016-2026), so nothing more is needed.
- Source error found: the UFB database gives the 2024 three-year average valuation as 4,767,832.59 (net debt 342.7%); the 2023 Annual Debt Statement prints 1,629,279,179.33 (1.003%). Use the debt statement.
- Not applied, found while testing the changed script 32 on every town: it would add the equalized valuation that is missing from the 2025 debt statements of about ten other towns, and it rejects the South Orange 2017 row, whose gross minus deduction does not equal its net. Run `scripts/32_ads_debt.py` without arguments to apply, then review.
- The points below describe the position before 2026-12-24.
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
- Woodbridge adopted budgets FY2022-FY2027 (ADID316, 320, 356, 362, 374, 380 and the introduced versions): `pdftotext` returns about 100 characters for 108 pages. Only FY2021 (ADID315) has text. So Woodbridge budget figures after FY2021 came from the UFB only. Update 2026-12-29: the adopted budgets of FY2024 to FY2026 have been read line by line from the scans. FY2022, FY2023 and FY2027 have not.
- Piscataway 2020, 2022, 2023 Annual Debt Statements; South Plainfield 2022 ADS.
- Piscataway files named `2019_municipal_budget_revised.pdf`, `2023_municipal_budget_adopted.pdf`, `2024_...`, `2025_...` are the state *Municipal User Friendly Budget* workbooks (header "Municipal User Friendly Budget", file name `1217_fba_YYYY.xlsm`), not the FCOA-coded adopted budget. So the FCOA budget extraction for Piscataway covers 2017, 2018, 2020, 2021, 2022 and 2026 only; 2019 and 2023-2025 adopted budgets were not found on the site.
- To obtain: OCR or request text versions from the CFO. Update 2026-12-23: tesseract 4.1.1 is installed and was run on the Tier 2 scanned files (G-25); the Tier 1 files listed here have not been OCRed yet (script 44 `SLUGS` would need the Tier 1 folders).

**G-5 Document years not found on the town sites.**
- Metuchen: nothing before 2019 on the site (budgets 2020-2026, ADS 2019-2024, AFS/audit 2020-2025); the 2021 AFS file is a 22 KB stub (probably a cover sheet). Note: 2016-2018 are covered only by statewide data.
- Woodbridge: no Annual Financial Statement or Annual Debt Statement posted in the Archive (its debt comes from the summary in the FY2025 audit, as of June 30, 2025); audits FY2012-FY2025 and budgets FY2008-FY2027 only.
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

**G-14 PILOT detail.** `pilots.csv` has UFB aggregates only (prior-year totals by category + town total; `county_share` blank). Per-project amounts, county share and exemption terms need the municipal PILOT schedule (Annual Financial Statement "Long Term Tax Exemption" or the audit's PILOT note) or an OPRA request. I did not parse the Tier 1 audits for this. A town's own User-Friendly Budget form lists each project's payment. Collecting those is deferred: [issue 118](https://github.com/acjay/munibudget-data/issues/118).

**G-15 Grant-funded appropriations by function** are not in the User-Friendly Budget database, so they are blank. The database gives only the total for all operating funds and the general budget; the difference holds utilities, open space and trust funds as well as grants (G-45). For a town whose budget document has been read, the printed total is FCOA 40-999.

**G-16 Tier 1 line-item budget detail.** The adopted-budget PDFs are collected, but only the FCOA-coded totals were extracted (`budget_pdf_key_figures.csv`: surplus, miscellaneous revenue, local tax, library tax, amount to be raised, total revenues/appropriations, grant revenue/appropriation). The revenue/appropriation line items from the PDFs (the "adopted_budget" basis in the brief) were not extracted; the UFB gives the category-level view for all towns. Fire district, solid-waste-district and sewer/water utility budgets (Edison SWCD, Woodbridge fire districts, Piscataway fire districts F01-F04) are collected only as levy amounts (Taxation special-district list) — district budgets themselves are not collected; they are filed with the district, not the township.

**G-17 Middlesex County budget and levy split.** Closed on 2026-12-26. The county's site refuses scripts (HTTP 403), so a person saved its budgets and debt statements. Its 2024 to 2026 adopted budgets, line by line, and its 2024 and 2025 debt are in `data/counties/middlesex.json`. The budgets of 2013 to 2023, the debt statements of 2012 to 2023 and the audits of 2017 to 2024 were saved too, and stay in `munibudget-staging` under `saved/13/` until something uses them. Not covered: the county's open space tax and trust funds, which are outside the budget. The levy apportioned to each town is in `tax_levies.csv` (components `county`, `county_open_space`, `county_library`, `county_health`).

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

**G-22 Old Bridge (1209) town documents - blocked.** `oldbridge.com` returns a "Client Challenge" page and `oldbridgenj.gov` redirects to a lander page for scripted requests. Nothing was fetched and the challenge was not worked around. To obtain: save the finance pages' files by hand, or ask the CFO; OPRA for older years. **Update 2026-12-26:** a person saved the 2025 and 2026 adopted budgets and the 2025 debt statement, which were read in. Other years and the financial statements are still missing.

**G-23 Monroe (1213) - only part.** The site's HTML pages return an Incapsula bot-challenge page, so its budget and debt-statement pages could not be read. 11 audit and AFS PDFs were fetched from URLs returned by a web search (these served normally). Missing: adopted budgets, ADS, UFB, other years. To obtain: manual save or ask the CFO.

**G-24 Sites where no (or almost no) documents could be discovered.** South Amboy (1220: 1 file), South River (1223: 0; crawl of 82 pages), Spotswood (1224: 0; Wix), Perth Amboy (1216: 0; 3 candidates not downloaded), Helmetta (1206: 1 file; the crawl did not finish), Middlesex Borough (1211: 1 file; official site address not identified). Probable cause for several is JavaScript-rendered navigation, not confirmed. To obtain: open the finance/budget page in a browser, save the files (about 30-45 minutes per town), then run `scripts/register_file.py`; or give the built-in browser a go-ahead to read the rendered page lists. **Update 2026-12-26:** the 2025 budgets and debt statements of Middlesex Borough, South Amboy and South River were found on the towns' own sites and read in, with Perth Amboy's 2025 budget and the 2024 debt statements of Helmetta and Spotswood. Other years are on the same sites, not collected. A person saved Perth Amboy's 2025 debt statement, which matches the summary in the city's appendix of financial information for lenders. Spotswood posts its 2025 budget only as introduced in May 2025, which was not used, because it is not the adopted one. Still wanted: [issue 12](https://github.com/acjay/munibudget-data/issues/12).

**G-25 Scanned PDFs (Tier 2).** Most budget and ADS PDFs for Carteret, Plainsboro, New Brunswick, Sayreville, Dunellen and Milltown have no text layer (sampled: Plainsboro 20 of 20, New Brunswick 14 of 16, Sayreville 15 of 20, Dunellen 26 of 40, Milltown 5 of 6), so FCOA totals could be read for only 9 of 19 towns (46 budget-years) and ADS summaries for 8 towns (42 rows). **Update 2026-12-23:** tesseract 4.1.1 was found installed; 75 of 78 scanned Tier 2 budget and ADS documents (4,171 pages; 3 Milltown files are corrupt PDFs) were OCRed, which added 107 rows for 36 budget-years and 11 ADS rows under strict rules (`docs/ocr-results.md`). Still blank after OCR: Carteret 2019 and East Brunswick 2016-2020 (no 13-299 or 34-499 total read), most Dunellen files (including authority and sewer budgets), Jamesburg 2018 (52 of 56 pages unreadable), and 34-499 for almost all OCR years (the code line is rarely readable). **Update 2026-12-26:** the 2025 budgets of Milltown, New Brunswick and Plainsboro were read line by line with script 59, and the lines add up to the printed totals (`docs/methodology.md` 2.6), and so were South Amboy's and South River's. Milltown's, South River's and New Brunswick's water and sewer budgets, which are on separate pages, did not add up, so they are left out.

**G-26 Third-party share links.** Carteret's 2016-2018 adopted budgets are Dropbox links that return a web page to scripts (`*.HTML_ERROR` kept, listed in `failures.log`). To obtain: manual download.

**G-27 Unresolved Tier 2 discrepancies** (listed in report section 10.2): PDF "amount to be raised" vs Taxation levy for North Brunswick 2025 and 2026 and South Brunswick 2025 (two different 2025 files); PDF revenue vs UFB general budget for East Brunswick 2021, 2022, 2025, Jamesburg 2022-2024 and 2026, Sayreville 2021 (+$4.5M); New Brunswick 2015-2016 values are unreliable (scanned). Not corrected either way.

**G-28 Budget summaries with round figures.** North Brunswick 2018-2020, 2022, 2023, 2027 and New Brunswick 2015: the file is a rounded summary or the parse picked up another line; values are flagged `FLAG` in `budget_pdf_key_figures.source_locator` and excluded from the checks.

**G-29 Tier 2 items not started:** fire-district, county and utility budgets; PILOT lists from audits; police/EMS/water/sewer/trash providers (`service_providers.csv` holds Tier 1 only); park restrooms; EMMA documents (blocked as in G-2); 5-per-town spot-checks against the originals (checks against Taxation and UFB tables were done for the nine towns with parsed budgets).

**Highland Park (G-1) - decision recorded 2026-12-22.** The request to download the 56 files with Playwright was declined: the 403 is the site's bot protection, and driving an automated browser past it is a workaround that is not done here (see `methodology.md` section 4). Options: a person saves the files from `_links.tsv` in their own browser; ask the borough clerk/CFO; or OPRA.

## F. Tier 3 gaps (added 2026-12-23; how each pull was done is in `methodology.md` 2.4)

**G-30 Millburn (0712), Maplewood (0711), Montclair (0713) - town sites blocked.** `www.millburn.org` answers a scripted request with a 3 KB bot-challenge page; `www.maplewoodnj.gov` and `www.montclairnjusa.org` answer HTTP 403 on the home page. Nothing was fetched from them and the blocks were not worked around (same rule as Old Bridge, G-22). Their statewide data (taxes, UFB incl. debt rows, ratables, staffing) and school-district files are collected like any other town. To obtain the town documents: save the budget, audit, AFS and ADS PDFs by hand from a normal browser (the pages are public), or file an OPRA request.

**G-31 Berkeley Heights (2001) - most documents not collected.** Its website is `www.berkeleyheights.gov`, which the first collection did not find. The adopted budgets for 2024 to 2026, and the 2025 debt statement and audit, were fetched on 2026-12-26 from its archive (linked from `/182/Finance`). Earlier years are listed there too, and were not collected.

**G-32 Scotch Plains (2016) - budgets are in Google Drive folders.** The finance pages (`/government/budgets-financial-documents`, `/how-do-i/view/budget-and-audit-reports`) link to one Google Drive folder per year (2019-2026). The crawler only follows the town's own host, and listing Drive folders is not a plain document download, so only 3 files were fetched. To obtain: download the year folders by hand (or the user may allow a Drive-folder pull).

**G-33 Chatham Township (1405) - most finance documents not collected.** Its finance "Documents & Files" page loads its list with JavaScript, so the first collection found only resolutions, meeting items and three older budgets. The site's own public index of files (`/wp-json/wp/v2/media?search=budget`) lists the rest. The adopted budgets for 2024 to 2026, and the 2025 debt statement and Annual Financial Statement, were fetched on 2026-12-26. Budgets, statements and audits of other years are listed there too, and were not collected.

**G-34 Chatham Borough (1404) - rate limit.** The site answers HTTP 429 (Too Many Requests) after roughly 20 quick requests in a row. The 170 documents were fetched in bursts of 12-15 with a 45-60 s pause (`--burst`, `--pause` in script 40), 3 of them returned a web page instead of a file (`*.HTML_ERROR`). No block was worked around: only the request rate was slowed.

**G-35 Bridgewater (1806) - 2020-2026 only.** The "Municipal Finance" folder lists year folders 2020-2026; nothing before 2020 was found on the site. One link ("Download selected") returned a web page. Budgets 2016-2019 are missing from the town source.

**G-36 Tier 3 scanned PDFs (not OCRed yet).** Of 564 budget and ADS PDFs sampled by file name, 189 have no text layer (pdftotext under 300 characters on pages 1-4): Madison 73 of 160, Summit 29 of 78, Cranford 23 of 48, New Providence 21 of 59, Ridgewood 15 of 24, South Orange 7 of 43, Glen Ridge 7 of 22, Westfield 6 of 33, Livingston 5 of 38, Chatham Borough 3 of 18; Bridgewater, Princeton and West Windsor have none. Their key figures are blank until they are OCRed (Tier 2 OCR: `docs/ocr-results.md`). Madison's counts include many pre-2016 files that are out of the project's year range.

**G-37 Very large files skipped (limit 150 MB):** Summit `Archive.aspx?ADID=662` (174 MB) and Princeton's Fourth Round Housing Plan (220 MB, not a finance document). Everything else was downloaded.

**G-38 Shared-district comparability (Tier 3).** Regional or shared districts serve two towns: West Windsor-Plainsboro (Plainsboro is Tier 2), Bridgewater-Raritan (also Raritan Borough, 1816), Scotch Plains-Fanwood (also Fanwood, 2005), South Orange-Maplewood (both are Tier 3), School District of the Chathams (both Chathams). School figures per resident need the member share in `school_districts.member_munis`. Princeton is one municipality (code 1114, merged 2013) with one school district.

**G-39 Tier 3 items not started:** fire-district, county and utility budgets; PILOT lists from audits; service providers (`service_providers.csv` holds Tier 1 only); park restrooms; EMMA documents (blocked as in G-2); 5-per-town spot-checks of parsed figures.

**G-41 Unresolved Tier 3 discrepancies** (report section 11.2). PDF "amount to be raised by taxes" is above Taxation municipal + library for Summit 2020, 2022, 2023, 2024 (+$2.5M to +$3.8M; cause not found). PDF total revenues vs UFB general-budget revenue: Chatham Borough 2020 (PDF $15,278,963 vs UFB $5,195,701.63) and 2024 (+$5,600), New Providence 2017 (-$6,979,031) and 2023 (UFB is within $100 of PDF total minus 07-199), Ridgewood 2017 (+$20,000), Summit 2023. Summit 2023 PDF total revenues ($125,512,668.04) differs from its own total appropriations ($55,063,137.04), so that read is unreliable and was not used. After subtracting FCOA 40-999, PDF appropriations still differ from the UFB in 14 budget-years (Glen Ridge 2016, South Orange 2016, Chatham Borough 2020 and 2024, Bridgewater 2024 and 2025, Cranford 2024-2026, New Providence 2022 and 2024-2026, Summit 2020). Not corrected either way.

**G-42 Tier 3 parse limits.** FCOA values flagged and excluded: Ridgewood 2018 ($157 and $10) and West Windsor 2019 ($145.48; the amounts are printed with spaces inside the digits and the parser does not repair them). Annual Debt Statements: 30 scanned files were skipped (no OCR text) and 31 files did not parse (West Windsor 9, Madison 6, Livingston 6, New Providence 4, South Orange 3, Summit 2, Cranford 1); the layouts were not examined. Westfield, Glen Ridge, Ridgewood, Scotch Plains and Chatham Township have no ADS rows; Westfield and Glen Ridge have no ADS files on their sites (per the coverage table). Only adopted-budget files are parsed (introduced and proposed versions are excluded by file name), so a year with only an introduced budget has no FCOA rows.

**G-40 OCR follow-ups (Tier 2).** (a) Three Milltown "Municipal Budget Presentation" PDFs (2024, 2025, 2026) are not valid PDFs (0 pages): re-download needed. (b) Sayreville `2021/2021-ADS.pdf` prints budget year 2022; the row uses 2022 and carries `FLAG OCR year 2022 differs from folder/file-name year`. (c) Milltown's 2023 ADS PDF is stamped DRAFT; the 2025 ADS has a blank Total row. (d) Check 7 differences for New Brunswick 2019 (07-199 38,151,550.90 vs Taxation municipal + library 36,658,269.40) and North Brunswick 2021 (35,673,537.76 vs 35,711,286.17) are not OCR errors (the digits match the page images); the OCR task suggested a school levy in New Brunswick's budget (07-191) and a State fiscal-year budget in North Brunswick as possible causes, which were not checked here. (e) OCR of Tier 1 scanned files (G-4) and Tier 3 (G-36) not done.

## G. Found while moving the files to R2 (2026-12-26)

**G-43 Bot checks on the Metuchen (1210), Bridgewater (1806) and Chatham Borough (1404) sites.** The files are held; what is missing is confirmation that the sites still publish the same ones. Fetching each cited file again from its original address gave some files as before, but others came back as a web page. The page opened for Metuchen is a bot check ("Please wait while your request is being verified"); the other two sites' addresses have the same form, and their pages were not opened. The files concerned keep `origin: staged` in their source records, and Chatham Borough was not asked for the rest of its files. To obtain: a person opens the addresses in a browser and compares the files, or the towns allow the project's requests. New years' documents from these three towns may need a person to save them.

**G-44 Fixed 2026-12-26: school outcomes 2017-2024 did not all say which students they describe.** The columns that name a row's student group, grade or graduation cohort had been stored as figures of their own. They are now labels on the figures they belong to: `student_group`, and a new column `breakdown` for the grade or test ("Grade 3") and the graduation rate's type and class ("4-Year Rate, Cohort 2016"). About 631,000 figures gained a label, none changed, and the 136,804 rows that held only a label are gone. Enrollment rows for 2018 on have neither label, because the measure itself names the grade. `19_school_tables.py` now stops if two rows of a year share all their labels.

**G-45 Fixed 2026-12-26: spending outside the general budget was labelled as grants.** 30,555 rows of `muni_appropriations`, calculated as the total by service minus the general budget, had the `basis` `ufb_derived_grant_funded` and `is_grant_offset` true. The state's form (sheet UFB-3) shows that the total also holds open space, trust funds and every utility. Statewide the rows come to $25.3 billion, of which about $3.4 billion is grants. They now have the `basis` `ufb_outside_general_budget`, with the same amounts, and the column `is_grant_offset` is gone: it was false on the by-service totals too, which include grants.

**G-46 Fixed 2026-12-26: town names.** The state's list had 14 slips, such as "Jersey City City", now corrected in `NAME_FIXES` in `scripts/10_build_municipalities.py`. The Census and the Division of Taxation agree with 13 of them. The other is Essex Fells (0706): the state and the Division of Taxation list it as a township, but the Census and [the borough's own website](https://www.essexfellsboro.com/) call it a borough.

**G-47 The other 19 Middlesex County towns' files (Tier 2, 2026-12-26): what each lacks.** Their files in `data/munibudget/` have the same sections as Tier 1's, with `null` where nothing could be read.

- _2025 budget by line_: missing for Carteret (G-24). Spotswood's is as introduced on May 28, 2025, because the adopted one is not online. Its property tax is the final levy to the cent (`docs/methodology.md` 2.8).
- _Debt statement_: not found for Cranbury, Monroe and Plainsboro, so their debt comes from the summary in their audits. Monroe's is for 2023, Dunellen's, Helmetta's, Jamesburg's and Spotswood's for 2024, and the others' for 2025. Those of Carteret, Middlesex, Milltown, South Amboy, South River and Spotswood are scans, read by eye into `data/manual/debt_statements.json`.
- _Surplus at the start and end of 2025_: missing for Carteret, Old Bridge, Perth Amboy, South River and Spotswood, whose 2025 financial statements and audits were not collected. Where the statement is a scan, the figures were copied from the audit, or from the scan by eye, into `data/manual/surplus_statements.json`. North Brunswick's are for its fiscal year, July 2024 to June 2025.
- _Condominiums_: `null` for Cranbury, North Brunswick, Plainsboro and South Brunswick. Their tax lists do not mark the units, or give each a lot of its own, so a count of none would be wrong.
- _Levy check_: North Brunswick's budget year runs from July to June, so its budget cannot be compared with the calendar-year levy.

**G-48 New Brunswick (1214): two school levies for 2025.** The district's 2025-26 budget prints $38,182,400, and the Abstract of Ratables $38,632,385. The file has both, and the levy section uses the Abstract's. The $449,985 between them is exactly what the city's own budget adds: it raises $1,192,552 for the school district's debt (07-191; New Brunswick has a Type I district, whose debt the city pays) and transfers $742,567 of its appropriations to the school board (29-405). No document found says that the Abstract is worked out this way, so this is the likely cause, not a confirmed one.

**G-49 Spotswood and Helmetta share a school district, but `school_districts.member_munis` lists only Spotswood.** The town files split the levy as the district's budget prints it. The table is still to be corrected.

**G-50 School costs per student in Perth Amboy (1216) and Jamesburg (1208).** The budget's comparable costs divided by its students come to 11.6% and 10.9% less than the state's own cost per student. For the other districts the difference is under 8%. The lines add up to the printed totals. The state may count fewer students, for example without preschool, but this was not checked.

**G-51 Wrong entries in the state's User-Friendly Budget database.** In the workbook itself, five towns have another town's entry, line for line: Helmetta (Cranbury's $14.1 million, where its own adopted budget is $2.7 million), Ventnor (Port Republic's), Lodi (Maywood's) and Deal (Loch Arbour's) for 2025, and Chatham Borough (Chester Borough's) for 2020. Milltown's 2025 entry has 2024's property tax. Jamesburg's 2024 spending is $7.7 million more than its budget. `muni_revenues` and `muni_appropriations` keep them as published. Do not use a town's entry without comparing its property tax with `tax_levies`. `docs/budget-database-comparison.md` has the checks.

**G-52 Cranbury's (1202) 2025 audit prints two figures for net debt.** Its debt summary says $19,260,376, and its borrowing power table $19,612,376. The state's User-Friendly Budget database has the second. The town's file uses the first, because the debt's parts add up to it and the printed percent (0.743%) matches it. To settle it: Cranbury's 2025 Annual Debt Statement.

**G-53 The 19 Tier 3 towns' files (2026-12-26): what each lacks.** All have their own debt figure and surplus for the end of 2025, and their own 2025 budget.

- _2025 budget by line_: Westfield's is as introduced, because its website does not have the adopted one. Its property tax is the final levy to the cent, and its total equals the state database's (`docs/methodology.md` 2.8). A person saved the documents of Maplewood, Millburn, Montclair and Scotch Plains, under `saved/36/` in staging (G-30 and G-32).
- _Montclair's 2025 grants_: its adopted budget prints a total of $108,016,334.49 of revenue, but its revenue lines add up to $779,474.31 less, so two checks are marked as failed. The difference is exactly five grants that its spending pages list and its revenue pages leave out: USDA composting ($240,650.00), MCIA ($20,325.26), Safe and Secure 2025 ($27,591.67), FEMA Assistance to Firefighters ($160,789.09) and part of NJDOT's Glen Ridge Avenue cycle track ($330,118.29). The lines are kept as printed. One more line, `Partners For Health` ($7,500.00), is printed over another label, so the file has only part of its name (`Health Grant`).
- _Scotch Plains' 2025 budget_: no PDF of it as adopted was saved. The file uses the workbook that makes the state's form, whose certification has only the date of introduction. It is taken as the adopted budget because its property tax is the final levy to the cent, and its 2026 budget repeats that figure for 2025. The PDF of the introduced budget has $300.00 more, and so does the state's database.
- _Maplewood's 2026 budget_: saved, but not used, because it does not say when it was adopted.
- _2026 budgets not used_: Ridgewood's and West Windsor's were read from scans that do not add up to their printed totals, and Summit's file is not a valid PDF.
- _2026 tax levy_: missing for the Essex County towns (Glen Ridge, Livingston, Maplewood, Millburn, Montclair and South Orange), as in G-7.
- _County budgets_: only Middlesex County's was collected, so the files have each town's share of its county's levy but not what the county spends it on.
- _Condominiums_: `null` for Berkeley Heights, Chatham Township, Madison, Princeton, Ridgewood and West Windsor. Their tax lists do not mark the units, or give most of them a lot of their own, so the count of units in large complexes would be far too low.

**G-54 Special districts without a name.** The Abstract of Ratables names the 2025 special districts of Cranford, New Providence, Summit and Westfield only by the town ("SUMMIT, CITY"). It does not say what they are for. They are probably business improvement districts, like the ones it calls "Special Imp District" in Maplewood and Montclair, but this was not checked.

**G-55 School tax that a town raises in its own budget.** Summit ($4,247,030) and Montclair ($7,744,101) have a "local school" levy for 2025 on top of the school district's, which the school district's budget does not include. The levy section has both, and `school_district.town_school_levy_note` gives the amount. In Summit it helps to pay for school debt: the city's budget has the same $4,247,030 on its own line, and $4,847,658 of payments on school bonds. Montclair's budget has the same $7,744,101 on its own line.

**G-56 Keansburg's (1321) point is in the water.** Its latitude and longitude in `municipalities.csv`, from the Census Gazetteer, are in Raritan Bay: 15.4 of the borough's 16.4 square miles are water. So the point is outside its shape in `data/boundaries/municipalities.geojson`, which stops at the shore. Every other municipality's point is inside its shape, and none lacks a shape.

**G-57 Years missing from `population_history`.** Every census from 1900 is there, except years before a town existed under its own government, and Princeton before 2020. Princeton Borough and Princeton Township merged in 2013, and were counted separately until then. The state's workbook has a row named "Princeton" for 2010, but its count (12,307) is the borough's alone. A `note` marks a count taken under an older name, or the first one after a town was split. Smaller changes to borders, such as the parts of North Brunswick that joined New Brunswick in 1929, have no note.

**G-58 Berkeley Heights's 2024 levy is $50,000 more than its budget says.** The adopted budget raises $14,944,244.07 for municipal purposes, and the state's budget database agrees with its total. The Abstract of Ratables has $14,994,244.07. The library's share is the same in both. The documents do not say why, so both figures are kept, and one check in the town's file is marked as failed. 2025 and 2026 match.

**G-59 Which Chester has the water district.** The state's lists of special tax districts put a small water district (levy $12,000 to $13,000) in "Chester Twp" for 2016 to 2019, in "Chester" for 2020 to 2022, and in "1406 Chester" from 2023. The code 1406 is Chester Borough's; the township's is 1407. The property value is about $62 million throughout, so it is one district. `tax_levies.csv` has it under the township in every year. A document from either town would settle it.

**G-60 Special tax districts with odd figures, as the state published them.**
- **Warren County, 2022:** the state's list has the number of properties where the property value belongs, and the property value where the budget belongs. `tax_levies.csv` has the value in its place and no levy. The county's lists from 2024 have rates only. For Allamuchy's (2101) district "G01 - Flat Fee", the list for 2025 has a fee of $223.69 where the rate belongs. `tax_levies.csv` keeps it there, and the town's file gives it as `flat_fee`.
- **Hopewell Township (1106), 2023:** the levies of its three fire districts are the same as in 2020, to the dollar, but the rates are higher, so the levies are probably left from the older list.
- **A tenfold slip in 2017:** Gloucester Township's Fire District 1 (0.85) and Pennington's (0.42) have rates ten times what their levies need.
- **Fees that are not rates:** Allamuchy's G01 charges each property a flat fee. The table has $223.69 as its 2025 rate, and no rate in other years, where the list has words after the number. Stillwater's water district in 2016 has $300.84 for each of 365 units.
- **Levies that do not match their rates:** in Bound Brook, Carteret and Somerville, the levy is more than the rate raises in most years, maybe because part of it is a fixed charge. The lists do not say.

**G-61 The 11 South Jersey towns' files (2026-12-26): what each lacks.** All have their own debt figure and surplus for the end of 2025, and all but Collingswood their own 2025 budget.

- **Voorhees (0434):** its website refuses scripts (HTTP 403 with a bot check), so a person saved its documents. No debt statement was among them, so its debt was copied from the summary of it in its 2025 audit. Its older budgets and audits, from 2008, are in staging under `saved/54/`, and were not read.
- **Voorhees' grants:** in 2024, 2025 and 2026, its budgets spend more on programs paid for by grants than they list in grants, so one check for each year is marked as failed. The whole difference ($309,195.00 in 2025) is in one line: the Safe and Secure Communities Program, for which each budget lists a grant of $67,725.00 and spends more. The rest is probably the township's own share of the program, but the budgets do not say so.
- **Collingswood (0412):** the borough's website has the 2025 budget only as introduced in February 2025, so it was not used. The 2026 adopted budget was. The scan of the 2024 one was read too badly to use: its lines add up to $39.9 million, and its printed total is $21.5 million. Its surplus was copied from its 2025 audit, because the file that it calls an Annual Financial Statement is one page of its debt statement.
- **Haddon Heights (0418):** the 2026 adopted budget on its website is an Excel workbook that is named as a PDF. It was not read.
- **Washington Township in Gloucester County (0818):** no debt statement is on its website. Its debt was copied from its 2025 audit, which prints two percentages for the same net debt: 0.680% and 0.676%. The second is what its figures give, so the file has that one. The audit also says that the township should file a revised debt statement.
- **Cherry Hill (0409):** its budget year runs from July to June, so its budgets are not compared with the calendar year's levy.
- **Collingswood's special districts:** the Abstract calls them only "SPECIAL TAX" S01 to S03. Its 2025 audit shows what they are: its Special Improvement District's tax, $330,227.51, is the sum of the three.

**G-62 Grants in Moorestown (0322) and Collingswood (0412).** Moorestown's 2025 budget spends $122,050.28 on programs paid for by grants, but lists $116,071.28 of grants. It has no line of local matching money that would explain the $5,979.00 between them. Collingswood's 2026 budget has the same kind of difference, of $2,000.00 ($120,781.40 and $118,781.40). All are kept as printed, and one check in each town's file is marked as failed.

**G-63 Regional school districts in South Jersey.** Evesham, Medford and Mount Laurel share the Lenape Regional district for grades 9 to 12, Voorhees shares the Eastern Camden County Regional district for 9 to 12, and Harrison shares Clearview Regional for 7 to 12. Their files have a section for each district, `school_district` and `regional_school_district`. Costs per student are not combined: each is for its own grades, so neither is the cost of a whole education, and they do not compare with a district that teaches every grade.

**G-64 Towns that `school_districts.csv` does not place.** The table comes from reports on districts that run schools. So it leaves out the districts that run none and send all their students elsewhere, such as Longport's (2780), and it does not name every town of a district that another one was merged into: Teterboro is taxed by Hasbrouck Heights's district, for example, and Mantoloking by Point Pleasant Beach's. Each district's User Friendly Budget prints the levy of every town that it taxes, which settles it. `65_school_munibudget.py` uses that for the covered towns.

**G-65 The 101 towns added on 2026-12-27: what each lacks.** The documents of 14 of the largest have been read (G-67). The others' own budgets, debt statements and audits have not been read yet, so they have no budget by line and no surplus, and their debt is the state's User-Friendly Budget database's. Also:

- **Monmouth County's 2026 levy:** the state had not published its 2026 Abstract of Ratables, like Essex County's, so its 19 towns stop at 2025.
- **Audubon Park (0402):** a mutual housing corporation owns the borough's homes, and they are taxed together as apartments. No home is taxed on its own, so there is no average tax bill, assessment or sale price.
- **Too few people for some figures:** the Census gives no median household income for Rockleigh, Tavistock and Walpack, and no median family income for Cape May Point, Tavistock, Teterboro and Walpack. Tavistock's and Walpack's income per person is not published either.

**G-66 School levies that differ between the district's budget and the Abstract, for 2025.** Aid from the state explains the difference in most cities (`docs/methodology.md`, 2.4b). In these towns, and in New Brunswick, it does not. For these four, one check in the town's file is marked as failed, and both figures are kept:

| Town | School district's budget | Abstract of Ratables |
| --- | ---: | ---: |
| Asbury Park (1303) | $32,676,977 | $32,564,722 |
| East Newark (0902) | $1,565,847 | $1,547,705 |
| Jersey City (0906) | $488,977,070 | $490,803,695, without what the city raises in its own budget |
| Walpack (1923) | $28,840 | $0 |

**G-67 The largest towns' own documents: what is missing or does not agree.** Read on 2026-12-27.

- **Newark (0714) and Hamilton (1103):** their websites refuse scripts, so a person saved their files ([issue 62](https://github.com/acjay/munibudget-data/issues/62)).
  - Newark's 2025 budget spends $200,000.00 more on grant programs than it lists in grants and matching funds. The form does not say what pays for it.
  - Newark's 2026 workbook, dated June 8, 2026, has no certification filled in, and appears to be the introduced budget. The city has not posted the adopted one. The introduced one is not used, because Essex County's 2026 levies are not published here yet to compare its property tax with.
  - Hamilton's 2025 Annual Debt Statement gives a net debt of $85,461,571.03, and its audit $139,514,568.03. The statement leaves out a note of $55,000,000.00 for the municipal building, which the audit lists on two pages, so the audit's figures are used.
- **Bayonne (0901):** its adopted budgets for 2024 to 2026 are scans whose printed lines touch the digits, so software misread amounts on nearly every page. The 2025 budget was therefore copied by eye (`data/manual/copied_budgets/bayonne_2025.csv`), and adds up to every total that it prints. Those of 2024 and 2026 are not used. It budgets $1,798,189.69 more for grant programs than the grants it lists as revenue: $1,682,165.94 is labelled as matching funds, and the other $116,023.75 is what its two programs for older residents cost beyond their grants. Many of its payments in lieu of taxes are listed by the name of a building or company alone, so they are counted under local revenue, not under PILOTs. Its debt and surplus are from its 2025 audit, which prints the debt tables of 2024 and 2025 under each other's headings. The figures used are those that its text and two other pages give for the end of 2025.
- **Years without an adopted budget:** Camden's and Lakewood's for 2024 and Paterson's for 2026 were not found on their websites. Elizabeth's for 2024 is [on its website](https://www.elizabethnj.org/299/Financials), as a scan with no text, and has not been read.
- **Paterson (1608) and Trenton (1111):** the latest debt and surplus found are for the end of 2024.
- **Passaic (1607):** the audit gives net debt as a percentage of the town's property value, but not that value, so it is blank.
- **Toms River's 2024 budget (1507)** prints $1 for one appropriation, which script 60 does not take for an amount. Its lines are $1 short of the printed total.
- **Grants that differ from the spending they pay for.** Each is as printed. These are the parts that lines labelled as matching funds, or as the town's own share, do not explain:

| Town | Year | Spending above the grants listed as revenue |
| --- | --- | ---: |
| Elizabeth (2004) | 2025 | $444,669.20 |
| Elizabeth (2004) | 2026 | $25,000.00 |
| Jersey City (0906) | 2025 | $1,039,609.66 |
| Middletown (1331) | 2024 | $7,858.63 |
| Toms River (1507) | 2024 to 2026 | $29,995.00 |

**G-68 The first batch of 30 towns: what is missing or does not agree.** Read on 2026-12-27.

- **Websites that began to show a bot check:** Bernardsville (1803), Spring Lake (1348), Belmar (1306) and Teterboro (0262). A person saved the rest of their documents ([issue 68](https://github.com/acjay/munibudget-data/issues/68)).
- **Budgets not found on the town's website:** Pleasantville's (0119) and Bridgeton's (0601) for 2025, and Woodbine's (0516) for 2024 and 2025. Bridgeton's for 2024 and Woodbine's for 2026 are as introduced.
- **Debt or surplus not found:** both for Bridgeton, Woodbine and Stockton (1023), and the debt statements of Haworth (0226) and Tavistock (0433). Tavistock's audit says that it has no long-term debt, but gives no table of it.
- **Cape May (0502):** its 2026 budget is a scan with dozens of misread amounts, so it is not used.
- **Teterboro's debt:** it has none, so its statement leaves the percentage of property value blank. It is recorded as zero.
- **Berkeley's 2024 budget (1505):** the state's User-Friendly Budget database has $5,248,912 less revenue than the adopted budget. The document is used, as it adds up and its property tax matches the published levy.
- **Wildwood's debt (0514):** its audit rounds the parts to the dollar, so they add up to $1 more than the printed total.
- **Not published yet:** the 2026 levies of the towns in Essex and Monmouth Counties, so those budgets have no levy to compare with.
- **Grants that differ from the spending they pay for.** Each is as printed. These are the parts that lines labelled as matching funds, or as the town's own share, do not explain. A negative figure means that the grants listed as revenue are larger:

| Town | Year | Spending above the grants listed as revenue |
| --- | --- | ---: |
| Belmar (1306) | 2024 | $78,646.70 |
| Berkeley (1505) | 2024 | −$1,399,847.36 |
| Commercial (0602) | 2025 | $37,750.00 |
| Lower (0505) | 2024 | $8,165.00 |
| Lower (0505) | 2025 and 2026 | $8,164.00 |
| Pleasantville (0119) | 2024 | $7,500.00 |
| Teterboro (0262) | 2024 | −$7,117.46 |

**G-69 The second batch of 30 towns: what is missing or does not agree.** Read on 2026-12-27.

- **Websites that began to show a bot check:** Cresskill (0208) and Little Ferry (0230). A person saved the rest of their documents. Little Ferry's 2024 budget is a scan that software misread, so it was copied by eye (`data/manual/copied_budgets/`), and it adds up to its printed totals ([issue 72](https://github.com/acjay/munibudget-data/issues/72)).
- **Budgets not found on the town's website:** Rocky Hill's (1817) for 2025, and Englewood's (0215) for 2026. Rocky Hill's 2024 document has no usable budget lines. As introduced only: Andover Borough's (1901) for 2025 and 2026, Prospect Park's (1610) for 2025 and Ramsey's (0248) for 2024.
- **Debt or surplus not found:** both for Rocky Hill, the debt statements of Fort Lee (0219) and Northvale (0240), and the surplus of Glen Rock (0222). The latest found is for 2024 for the debt of Andover Borough, Englewood, Paramus (0246) and Prospect Park, and for the surplus of Paramus and Prospect Park.
- **Scans that are not used:** Absecon's (0101) 2026 budget, and Glen Rock's for 2024 and 2026, have too many misread amounts. Glen Rock's 2025 budget was copied by eye.
- **Linwood's (0114) audit and its filed statements differ:** the audit says that its own table of debt, used here, does not agree with the Annual Debt Statement that was filed. Its 2025 closing surplus is $1,120,421.11, and the Annual Financial Statement, used here, has $1,121,781.11.
- **Prospect Park's 2024 debt:** its audit gives net debt as 1.923% of property value, and its Annual Debt Statement, used here, as 1.885%.
- **Cliffside Park's 2025 levy:** the published municipal and library levies add up to $1 less than the budget's property tax.
- **Grants that differ from the spending they pay for,** as in G-68:

| Town | Year | Spending above the grants listed as revenue |
| --- | --- | ---: |
| Northfield (0118) | 2026 | −$30.00 |
| River Vale (0253) | 2025 | $100.00 |
| Prospect Park (1610) | 2025 | −$2,500.00 |

**G-70 The third batch of 30 towns: what is missing or does not agree.** Read on 2026-12-27.

- **Websites that began to show a bot check:** Rutherford (0256) and North Hanover (0326). A person saved their documents ([issue 74](https://github.com/acjay/munibudget-data/issues/74)).
- **Budgets not found on the town's website:** Pemberton Borough's (0328) for 2024 and 2026, and the 2026 ones of Tenafly (0261), Laurel Springs (0420), Somerdale (0431) and Winslow (0436). As introduced only: Chesilhurst's (0410), Gibbsboro's (0413) and Downe's (0604) for 2026.
- **Debt or surplus not found:** both for Pemberton Borough and Chesilhurst, and the debt of Rochelle Park (0254) and Gibbsboro. The latest found for Winslow and Downe is for 2024.
- **Bloomfield's (0702) 2024 budget** is not used. Its revenue sheet is split over two pages, with the names on one and the amounts on the other, so the script loses 11 lines.
- **Palmyra's (0327) 2025 surplus:** its audit, used here, has $6,015,507.97 at the end of the year, and its Annual Financial Statement has $6,541,008.17.
- **Westwood's (0267) 2025 debt:** its Annual Debt Statement, used here, has net debt of $13,733,624, and its audit has $13,460,277.
- **Rochelle Park's state aid for schools in 2025:** the Abstract gives $102,627,882, which is more than the town's whole levy of $28,262,253, and between $102,337 for 2024 and $102,456 for 2026. It is left out as a misprint. The school district's budget has $102,832 more than the Abstract's school levy.
- **Berlin Borough's (0405) school levies for 2025:** the two districts' budgets have $28,551 and $16,925 more than the Abstract's levies. Together that is the Abstract's $45,476 of state aid for schools, which does not say how it is divided. Haledon's (1603) are alike, with $19,288 and $15,595 of $34,883. Resolved on 2026-12-28.
- **Chesilhurst's schools:** its district's budget for 2025-26 counts 171 students as its own, after none in the years before. It still pays for no teaching but preschool, and its tuition for other districts grew. The town's file says that the district runs no schools.
- **Grants that differ from the spending they pay for,** as in G-68:

| Town | Year | Spending above the grants listed as revenue |
| --- | --- | ---: |
| Tenafly (0261) | 2025 | $1,127.00 |
| Pemberton Borough (0328) | 2025 | $75,235.50 |
| Berlin Borough (0405) | 2024 | $0.76 |
| Gibbsboro (0413) | 2024 | $98,993.88 |
| Gibbsboro (0413) | 2025 | $165,129.00 |
| Laurel Springs (0420) | 2025 | $131,162.00 |

**G-71 The fourth batch of 30 towns: what is missing or does not agree.** Read on 2026-12-27.

- **Websites that began to show a bot check:** a person saved the documents of Secaucus (0909), Alexandria (1001) and Lambertville (1017). Only Alexandria's adopted 2026 budget is missing. It is not online: the township has posted only the introduced one ([issue 77](https://github.com/acjay/munibudget-data/issues/77)).
- **Budgets not found on the town's website:** Verona's (0720) for 2024, and East Amwell's (1008) for 2026 as adopted.
- **Kearny's (0907) budgets for 2024 and 2026** were found as introduced only. The one for 2024 is used, because its property tax is the final levy. The one for 2026 is not: its tax is $44,550,000, and the final levy is $48,550,000.
- **Debt or surplus only for 2024:** the debt of Kearny, the surplus of East Amwell, and both for Englishtown (1312).
- **Englishtown's debt at the end of 2024:** the audit prints a property value of $3,534,516,266.33, about ten times what its percentage, 0.735%, was worked out from. The value is left out.
- **Verona's surplus at the end of 2025:** its audit, used here, has $6,998,218.96, and its Annual Financial Statement has $6,969,291.25.
- **Verona's 2025 water and sewer budget** lists $400,000 of surplus, but its totals only count $375,000. The line is kept as printed.
- **Lebanon Township's (1019) surplus** is in whole dollars, as its audit prints it.
- **School levies for 2025 that differ from the Abstract's,** for no reason found: the school budgets have more for Englishtown ($3,210 in the Manalapan-Englishtown district and $9,266 in the Freehold Regional one) and Farmingdale (1314; $16,544 in its own district and $4,105 in the regional one).
- **Grants that differ from the spending they pay for,** as in G-68. Union City's (0910) 2026 budget is left out of the table: it has $724,659.10 of its own money next to grants, but spends only $4,742.50 more than the grants it lists.

| Town | Year | Spending above the grants listed as revenue |
| --- | --- | ---: |
| Clayton (0801) | 2024 | $1,500.00 |
| East Greenwich (0803) | 2024 | $1,000.00 |
| Westville (0821) | 2024 | $1,875.00 |
| East Amwell (1008) | 2024 and 2025 | $1,590.00 |
| Lawrence (1107) | 2024 to 2026 | $36,000.00 |
| Englishtown (1312) | 2024 | $444.00 |
| Howell (1319) | 2025 | $24,103.00 |
| Howell (1319) | 2026 | $5,000.00 |

**G-72 The fifth batch of 30 towns: what is missing or does not agree.** Read on 2026-12-27.

- **A website that refuses scripts:** a person saved Chester Borough's (1406) 2025 budget and audit. Its budgets for 2024 and 2026 have not been collected ([issue 80](https://github.com/acjay/munibudget-data/issues/80)).
- **Debt or surplus not found:** both for West Long Branch (1353) and Boonton Township (1402), and the debt of Roxbury (1436).
- **Debt or surplus only for 2024:** both for Hazlet (1339) and Beachwood (1504), the debt of Shrewsbury Borough (1345), and the surplus of Roxbury.
- **Riverdale's (1433) budgets for 2024 and 2026** are scans that the script could not read well enough to add up, so they are left out. The one for 2025 has its text.
- **Butler's (1403) budget for 2024** was found only as the short, user-friendly one, which has no lines.
- **Little Egg Harbor's (1516) budget for 2026** was found as introduced only. It is used, because its property tax is the final levy.
- **Shrewsbury Township's (1346) budgets for 2024 and 2025** put a deferred charge ($91,150.17 and $69,299.00) outside the cap, where the script counts such charges as inside. The totals match.
- **Utility budgets whose two sides differ as printed:** Florham Park's (1411) 2025 water budget has $3,850,500 of revenue and $3,850,560 of spending, and Beachwood's 2024 one has $2,302,600 and $2,302,510.
- **Florham Park's 2026 library tax** is $1,965,571.95 in its budget and $1,968,516.11 in the Abstract.
- **Plumsted's (1523) general tax rate** in the Abstract is a little higher than its levies divided by its taxable value, in 2024, 2025 and 2026: 3.150 against 3.148 in 2025. No reason was found.
- **Surplus at the end of 2025 that differs between two documents.** The audit's is used, because it is the later one and an accountant has checked it:

| Town | Audit | Annual Financial Statement |
| --- | ---: | ---: |
| Aberdeen (1330) | $1,797,544.65 | $1,797,551.06 |
| Shrewsbury Borough (1345) | $3,007,599.80 | $3,006,116.49 |
| Boonton Town (1401) | $5,413,253 | $5,460,406 |
| Butler (1403) | $1,427,895.20 | $1,426,775.20 |
| Florham Park (1411) | $5,819,196.71 | $5,727,994.02 |
| Kinnelon (1415) | $6,296,115 | $6,272,066 |
| Morris Township (1422) | $12,821,414.36 | $12,813,081.04 |
| Long Hill (1430) | $2,504,520.87 | $2,511,747.86 |
| Ocean Township (1520) | $2,061,154.45 | $2,022,354.72 |
| Point Pleasant (1524) | $5,036,818 | $3,346,879.63 |

- **Manchester's (1518) surplus at the end of 2025,** from its Annual Financial Statement, is $2,897,584.38. Its audit has $2,897,884.38.
- **Grants that differ from the spending they pay for,** as in G-68. Until December 27, this table gave the whole difference for seven towns, without taking off their matching funds. Aberdeen (2024) and Beachwood (2025) are not in it, because their lines of matching funds come to more than the difference:

| Town | Year | Spending above the grants listed as revenue |
| --- | --- | ---: |
| Hazlet (1339) | 2025 | $8,601.00 |
| Red Bank (1340) | 2024 | $175.00 |
| Red Bank (1340) | 2025 | $30,000.00 |
| Montville (1421) | 2024 | $10,476.25 |
| Montville (1421) | 2025 | $10,476.25 |
| Montville (1421) | 2026 | $10,037.00 |
| Jackson (1511) | 2024 | $25,026.00 |
| Jackson (1511) | 2025 | $25,025.70 |
| Jackson (1511) | 2026 | $12,000.00 |
| Manchester (1518) | 2025 | $440,001.00 |
| Plumsted (1523) | 2024 | $744.17 |
| Plumsted (1523) | 2025 | $2,140.00 |
| Plumsted (1523) | 2026 | $2,140.00 |

**G-73 The files a person saved for nine towns: what does not agree.** Read on 2026-12-27.

- **Secaucus' (0909) budgets for 2024 and 2025 are scans that software misread,** so they were copied by eye (`data/manual/copied_budgets/`). Every section adds up to its printed total.
- **Secaucus' 2024 audit prints its net debt twice:** $57,056,687.76 in two tables, used here, and $57,876,087.76 in the line that divides it by the property value. Only the first gives the 0.881% that the line prints.
- **Secaucus' 2026 property tax:** its adopted budget prints $56,818,198.50 for municipal purposes, and the state's list $56,818,195.50. Both are kept as printed.

**G-74 Grants in three Middlesex County towns.** Their budgets differ from the spending they pay for, as in G-68. This was found on 2026-12-27, when the notes for readers were written (`data_notes` in each town's file):

| Town | Year | Spending above the grants listed as revenue |
| --- | --- | ---: |
| Jamesburg (1208) | 2024 | −$1,924.00 |
| Jamesburg (1208) | 2025 and 2026 | $1,876.00 |
| Old Bridge (1209) | 2025 | $410,127.00 |
| Old Bridge (1209) | 2026 | $457,042.00 |
| Monroe (1213) | 2025 | $8,757.00 |

**G-75 Island Heights' 2026 water and sewer budget.** The file (`2026_Adopted_Budget.pdf`) has the budget's last sheet twice, on pages 51 and 54. Only page 54 lists a deficit of $7,189.68 from earlier years, and only its total ($1,099,189.68) equals the lines, so page 51 is left out. The revenues come to $1,099,000.00, which is $189.68 less than the spending. That is kept as printed.

**G-76 The sixth batch of 30 towns: what is missing or does not agree.** Read on 2026-12-27.

- **Websites that scripts cannot read:** Watchung's (1821) refuses scripts, and Tuckerton's (1532) has an expired security certificate. A person saved their documents ([issue 84](https://github.com/acjay/munibudget-data/issues/84)).
- **Budgets not found:** Mannington's (1705) for 2026, and Branchville's (1903) for 2024 and 2026.
- **Budgets found as introduced only:** Byram's (1904) for 2025, Raritan Borough's (1816) for 2026, and Stanhope's (1919) for 2024 and 2026. They are used, because their property tax is the final levy.
- **Debt or surplus only for 2024:** both for Woodstown (1715), and the debt of Wantage (1924).
- **Net debt at the end of 2025 that differs between two documents.** The Annual Debt Statement's is used:

| Town | Annual Debt Statement | Audit |
| --- | ---: | ---: |
| Pompton Lakes (1609) | $12,772,117.38 | $12,714,117.38 |
| Manville (1811) | $1,216,971.39 | $1,742,295.25 |
| Newton (1915) | $14,814,609.00 | $15,799,530.00 |
| Ogdensburg (1916) | $2,285,460.81 | $1,966,248.39 |
| Sussex Borough (1921) | $1,123,125.00 | $862,616.00 |

- **Vernon's (1922) net debt** is the audit's, $30,669,477.60. Its Annual Debt Statement gives $30,382,369.00, but does not take off the school debt as the form asks.
- **Bloomingdale's (1601) surplus at the end of 2025** is the audit's, $147,898.57. Its Annual Financial Statement gives $152,397.51.
- **Sussex Borough's 2024 levies** in the Abstract add up to $4,400,084.84, and its printed total is $4,400,082.77.
- **Hardyston's (1911) population in 2000** is misprinted as 3,171 in the state's report of population trends. The Census Bureau's own report (PHC-3-32) says 6,171, which is used.
- **Grants that differ from the spending they pay for,** as in G-68. The form does not say what pays for the difference:

| Town | Year | Spending above the grants listed as revenue |
| --- | --- | ---: |
| Mannington (1705) | 2024 and 2025 | $480.17 |
| Pilesgrove (1709) | 2024 to 2026 | $765.50 |
| Woodstown (1715) | 2024 | $378.00 |
| Woodstown (1715) | 2025 | $500.00 |
| Newton (1915) | 2024 and 2025 | $400.00 |

**G-77 The seventh batch of 30 towns: what is missing or does not agree.** Read on 2026-12-27.

- **A website that shows a bot check:** Park Ridge's (0247). A person saved its budgets, debt statement and audit on 2026-12-28, so nothing is missing now.
- **Budgets not found for 2025:** Elmwood Park's (0211), Delanco's (0309), Medford Lakes' (0321), Clementon's (0411), Hi-Nella's (0419) and National Park's (0812). Each has a budget for another year. Teaneck's (0260) and Winfield's (2021) were not found for 2026.
- **Budgets found as introduced only.** They are used, because their property tax is the final levy:
  - for 2024: Weymouth's (0123), Burlington Township's (0306) and Allamuchy's (2101);
  - for 2025: Folsom's (0110), Mullica's (0117), Weymouth's, Norwood's (0241), Teaneck's, Burlington Township's, Delran's (0310), North Caldwell's (0715), Roseland's (0718) and South Harrison's (0816);
  - for 2026: Egg Harbor Township's (0108), Elmwood Park's, Clementon's, Hi-Nella's and Pohatcong's (2120).
- **Debt and surplus not found:** both for Emerson (0214), Hi-Nella, National Park and Winfield, and the surplus of Norwood.
- **Debt or surplus only for 2024:** both for Elmwood Park, Millville (0610) and Phillipsburg (2119), the debt of Norwood and the surplus of Pohatcong.
- **Net debt that differs between two documents.** The Annual Debt Statement's is used:

| Town | End of | Annual Debt Statement | Audit |
| --- | --- | ---: | ---: |
| Teaneck (0260) | 2025 | $79,216,811.68 | $78,522,445.03 |
| Delran (0310) | 2025 | $16,891,081.55 | $17,001,097.58 |
| Phillipsburg (2119) | 2024 | $24,205,390.70 | $24,015,701.45 |

- **Phillipsburg's audit** takes its figure from a revised debt statement, which was not found.
- **Surplus at the end of 2025 that differs between two documents.** The audit's is used: for Delanco, $3,772,418.90, where its Annual Financial Statement gives $3,827,831.30, and for Delran, $11,118,602.64, where it gives $11,121,905.64.
- **Phillipsburg's 2025-26 school budget** prints a levy of $13,626,989, and the Abstract $13,626,898. Two digits are swapped in one of them. Both are kept as printed.
- **Grants that differ from the spending they pay for,** as in G-68. Washington Township's is one body armor grant, with $2,376.57 as revenue and $2,736.57 as spending:

| Town | Year | Spending above the grants listed as revenue |
| --- | --- | ---: |
| Burlington Township (0306) | 2025 | $5,422.00 |
| Cinnaminson (0308) | 2024 and 2025 | $5,733.00 |
| Delanco (0309) | 2026 | $7,500.00 |
| North Caldwell (0715) | 2024 | $2,085.64 |
| North Caldwell (0715) | 2025 | $1,930.32 |
| North Caldwell (0715) | 2026 | $2,225.00 |
| National Park (0812) | 2024 | $1,125.00 |
| South Harrison (0816) | 2024 | $275.00 |
| Washington Township, Warren County (2122) | 2026 | $360.00 |

**G-78 The eighth batch of 30 towns: what is missing or does not agree.** Read on 2026-12-28.

- **Websites that refuse scripts, or began to show a bot check:** Franklin Lakes' (0220), Flemington's (1009), Hampton's (1013), Kingwood's (1016), Robbinsville's (1112), Harding's (1413), Bernards' (1802) and Alpha's (2102). Franklin Lakes has no budget, debt or surplus here until a person saves the files ([issue 92](https://github.com/acjay/munibudget-data/issues/92)). A person saved Kingwood's and Harding's on 2026-12-28.
- **Kingwood's surplus is for the end of 2024.** Its website has no 2025 audit or Annual Financial Statement.
- **Budgets not found for 2025:** Flemington's, Hampton's, Robbinsville's, Haledon's (1603), Lafayette's (1913), Alpha's and Hardwick's (2109). Each has a budget for another year.
- **Budgets found as introduced only.** They are used, because their property tax is the final levy:
  - for 2024: Woolwich's (0824), Bernards' and Stillwater's (1920);
  - for 2025: Woolwich's, Highlands' (1317), Keansburg's (1321), Dover's (1409), Wharton's (1439), Elsinboro's (1703), Bernards', Stillwater's, Harmony's (2110) and Independence's (2112);
  - for 2026: Woolwich's, Morris Plains' (1423), Wharton's and Elsinboro's.
- **Debt and surplus not found:** both for Hampton, Alpha and Hardwick, the surplus of Flemington, Wayne (1614) and Bernards, and the debt of Independence.
- **Debt or surplus only for 2024:** both for Haledon, the debt of Flemington and the surplus of Independence.
- **Net debt at the end of 2025 that differs between two documents.** The Annual Debt Statement's is used:

| Town | Annual Debt Statement | Audit |
| --- | ---: | ---: |
| Atlantic City (0102) | $221,825,000.00 | $214,140,000.00 |
| Highlands (1317) | $21,129,877.05 | $21,125,632.55 |
| Keansburg (1321) | $15,917,108.67 | $15,870,858.67 |
| Dover (1409) | $28,008,535.99 | $27,066,822.00 |

- **Surplus at the end of 2025 that differs between two documents.** The audit's is used: for Atlantic City, $71,034,204.04, where its Annual Financial Statement gives $78,561,226.22, and for Totowa (1612), $5,726,201, where it gives $5,710,201.
- **Barnegat's (1533) 2025 audit** prints the year before's property value and percentage beside its debt. The value is left blank here, and the percentage is worked out from the legal limit on debt that the audit prints.
- **Whole budgets copied by eye,** because the scans read too poorly: Longport's (0115) for 2025, Morris Plains' for 2024 and Springfield's (2017) for 2026. Springfield's swimming pool budget was not copied.
- **Grants that differ from the spending they pay for,** as in G-68:

| Town | Year | Spending above the grants listed as revenue |
| --- | --- | ---: |
| Dover (1409) | 2025 | −$0.50 |
| Elsinboro (1703) | 2024 | −$2,712.54 |
| Elsinboro (1703) | 2026 | −$3,539.08 |

**G-79 The ninth batch of 30 towns: what is missing or does not agree.** Read on 2026-12-28.

- **Documents in a library that refuses scripts:** Hamilton Township's in Atlantic County (0112) and Bordentown City's (0303). Neither has a budget, debt or surplus here until a person saves the files ([issue 94](https://github.com/acjay/munibudget-data/issues/94)).
- **New Milford's (0238) website** began to refuse scripts after its files had been downloaded. Nothing is missing here because of it, but later files have to be saved by hand.
- **Budgets not found for 2024:** Hackensack's (0223), Wyckoff's (0270) and Asbury Park's (1303). North Wildwood's (0507) file has only every other page of the budget, so it is not used.
- **Budgets found as introduced only.** They are used, because their property tax is the final levy: Allenhurst's (1301) for 2025 and East Newark's (0902) for 2026.
- **Hammonton's (0113) budgets for 2025 and 2026** have the word "Introduction" at the foot of their pages, but the town names them as adopted, and their property tax is the final levy. They are labelled as adopted.
- **Debt and surplus not found:** Wrightstown's (0340).
- **Washington Township in Burlington County (0336)** raises no municipal property tax, so its budgets print no total for it.
- **Net debt at the end of 2025 that differs between two documents.** The Annual Debt Statement's is used:

| Town | Annual Debt Statement | Audit |
| --- | ---: | ---: |
| Buena Vista Township (0105) | $6,997,784.11 | $7,002,784.11 |
| Hackensack City (0223) | $135,627,209.51 | $137,212,050.00 |
| Hillsdale Borough (0227) | $9,377,219.55 | $9,508,238.00 |
| New Milford Borough (0238) | $17,975,074.51 | $17,985,025.00 |
| Upper Saddle River Borough (0263) | $30,132,339.03 | $28,859,017.03 |

- **Surplus at the end of 2025 that differs between two documents.** The audit's is used:

| Town | Audit | Annual Financial Statement |
| --- | ---: | ---: |
| East Rutherford Borough (0212) | $5,007,886.30 | $5,007,961.30 |
| Hillsdale Borough (0227) | $4,090,952.00 | $4,151,725.24 |
| New Milford Borough (0238) | $4,027,813.00 | $4,039,442.61 |
| Sea Isle City (0509) | $9,358,284.31 | $9,358,184.31 |
| Allenhurst Borough (1301) | $1,524,132.71 | $1,526,532.71 |
| Mountain Lakes Borough (1425) | $3,853,176.85 | $3,852,801.85 |

- **Wood-Ridge's (0269) 2025 audit** prints its net debt as 3.185% of property value, which does not match its own figures. The percentage here, 2.726%, is worked out from the legal limit on debt that the audit prints.
- **School levies for 2025 that are higher in the district's budget than in the Abstract:** by $112,255 in Asbury Park and $18,142 in East Newark. Each town's own budget pays its district exactly that amount, to replace the old tax on business personal property (30-428). Resolved on 2026-12-28.
- **Whole budgets copied by eye,** because the scans read too poorly: Bergenfield's (0203) and Waldwick's (0264) for 2025 and 2026, Oradell's (0244) for 2024 to 2026, Wood-Ridge's for 2024 and 2025, and Wrightstown's for 2025.
- **Hillsdale's (0227) 2026 budget** has lines inside the spending cap that come to $0.02 more than their printed total.
- **Grants that differ from the spending they pay for,** as in G-68:

| Town | Year | Spending above the grants listed as revenue | Why |
| --- | --- | ---: | --- |
| Buena Vista (0105) | 2024, 2025, 2026 | $2,897.00 | A fire district payment is listed with the grants |
| Oakland (0242) | 2026 | $1,904.16 | Not explained |
| Wrightstown (0340) | 2024 | −$10,962.01 | Not explained |
| Wrightstown (0340) | 2025 | $9,260.00 | The school district's share of a state payment is listed with the grants |
| Wrightstown (0340) | 2026 | $9,106.00 | As in 2025 |
| Chester Township (1407) | 2024, 2025 | $2,456.75 | Not explained |

**G-81 The tenth batch of 30 towns: what is missing or does not agree.** Read on 2026-12-28.

- **Documents in a library that refuses scripts:** Ewing's (1102), Raritan Township's (1021), Lumberton's (0317), Swedesboro's (0817) and Glen Gardner's (1012). None has a budget, debt or surplus here until a person saves the files, which are on the file submission page.
- **No 2025 budget found:** Bordentown Township's (0304) and Brooklawn's (0407) websites have only the 2026 budget, as introduced. Fairfield's in Essex County (0707) has only 2024's. Those are used instead.
- **Other budgets not found:** Hightstown's (1104) for 2024, and Allentown's (1302) and Holmdel's (1318) for 2026.
- **Budgets found as introduced only.** They are used, because their property tax is the final levy: Bordentown Township's, Brooklawn's, Glassboro's (0806) and Hightstown's for 2026, and Riverside's (0330) for 2024.
- **Debt and surplus not found:** Bordentown Township's, Brooklawn's, Newfield's (0813) and Atlantic Highlands's (1304).
- **Debt and surplus for the end of 2024, not 2025:** Bellmawr's (0404), Fairfield's, Wenonah's (0819) and Bethlehem's (1002). Eatontown's (1311) surplus is for 2024 too.
- **Hainesport's (0316) file named as its 2025 Annual Debt Statement** is a supplement from January 2025. Its debt here is from its 2025 audit.
- **Glassboro's net debt at the end of 2025** is $30,534,600.00 in its Annual Debt Statement, which is used, and $30,609,400.00 in its audit.
- **Bellmawr's net debt at the end of 2024** is $12,119,604.67 in its audit's table, which is used, and $12,122,914.30 in the sentence about it.
- **Fairfield's school levy for 2025** is $15,285,929 in the school district's budget and $14,926,728 in the Abstract. Not explained.
- **Grants that differ from the spending they pay for,** as in G-68. None of these is explained by the form:

| Town | Year | Spending above the grants and matching money listed |
| --- | --- | ---: |
| Tabernacle (0335) | 2025 | −$129,577.00 |
| Glassboro (0806) | 2024 | $1,875.00 |
| Mantua (0810) | 2024 | $1,250.00 |
| Newfield (0813) | 2024, 2025 | $500.00 |
| Wenonah (0819) | 2024 | $1,000.00 |
| Wenonah (0819) | 2025 | $2,000.00 |
| Lebanon Borough (1018) | 2025 | $18,400.00 |
| Lebanon Borough (1018) | 2026 | $10,000.00 |
| Hopewell Township (1106) | 2024, 2025 | $5,321.00 |
| Hopewell Township (1106) | 2026 | $18,321.00 |
| Eatontown (1311) | 2024 | $5,977.50 |
| Eatontown (1311) | 2025 | $3,700.00 |
| Holmdel (1318) | 2025 | $5,000.00 |

**G-80 The counties' own budgets and debt.** Written on 2026-12-28.

Every county has a file with its taxes, property, population and Census tables. Eleven have the county's own 2025 budget too: Bergen, Burlington, Camden, Cumberland, Essex, Gloucester, Hudson, Middlesex, Ocean, Salem and Union. Thirteen have the county's debt: those eleven except Camden, and Hunterdon, Monmouth and Sussex ([issue 97](https://github.com/acjay/munibudget-data/issues/97)). The other files have a note for readers that says what is missing.

- **No 2025 budget for ten counties.** The websites of Atlantic, Mercer, Morris, Passaic, Somerset and Warren refuse scripts. No adopted 2025 budget was found for Cape May, Hunterdon and Sussex. Monmouth's site links to its introduced budget, whose property tax of $368,672,000 is $1,000,000 less than the final levy, so it is not used (`docs/methodology.md`, 2.8). All ten are on the file submission page.
- **Union's 2026 budget** has text that cannot be read without its fonts, so its file has only 2024 and 2025.
- **No debt for eight counties.** Atlantic, Camden, Mercer, Morris, Passaic, Somerset and Warren counties' websites refuse scripts. Cape May's has no debt statement or recent audit. All are on the file submission page.
- **Essex County's debt is for the end of 2023,** the latest statement on its website. Its file says so.
- **Salem County's debt may be revised.** Its 2025 audit says that a revised Annual Debt Statement should be filed.
- **Hunterdon's debt statement for 2024** has text that cannot be read without its fonts, so its file has only 2025's.
- **Services without a line of their own.** Bergen, Essex, Hudson, Union and others do not show every service: Bergen and Union have no line for roads and bridges, for example. `services` leaves these out rather than divide a line.
- **Services that cover more in some counties.** In Ocean County, the sheriff's lines include the 911 center.

- **Websites that refuse scripts:** Atlantic, Mercer, Morris, Passaic, Somerset and Warren counties' answered with HTTP 403. A person has to save their documents.
- **Addresses that no longer work:** Sussex County's 2025 budget and Union County's 2025 Annual Debt Statement answered with HTTP 404. Union's debt is from its audit instead.
- **Not found yet:** Hunterdon County's 2025 budget, and Cape May County's, whose website lists 2026 and then nothing between 2018 and 2025.

**G-82 The eleventh batch of 30 towns: what is missing or does not agree.** Read on 2026-12-28.

- **Documents that a person needs to save:** the websites of Oceanport (1338), Jefferson (1414), Mine Hill (1420), Parsippany-Troy Hills (1429), Elmer (1702), Bound Brook (1804) and Andover Township (1902) refuse scripts, or do not link to the files. None of the seven has a budget, debt or surplus here yet. The files are on the file submission page.
- **Budgets not found:** East Hanover's (1410) for 2025, Wall's (1352) for 2024, and Rockaway Borough's (1434) and Roselle's (2014) for 2026. Interlaken's (1320) file for 2024 lacks the pages of appropriations, so it is not used.
- **A budget not read:** Garwood's (2006) for 2024 is a poor scan, which would have to be corrected nearly line by line. Its budgets for 2025 and 2026 are read.
- **Grants that differ from the spending they fund:** Neptune City (1335) budgets $120,000 for the Safe and Secure Communities Program in 2024 and in 2025, against a grant of $45,150. With its $5,000 of matching funds, that is the whole difference of $79,850.
- **Budgets found as introduced only.** They are used, because their property tax is the final levy: Mount Arlington's (1426) for 2026 and Lacey's (1512) for 2024.
- **Debt and surplus not found:** Mount Arlington's debt, and Hopatcong's (1912) surplus.
- **Debt and surplus for the end of 2024, not 2025:** Morristown's (1424), Rockaway Borough's and Roselle's. Hopatcong's debt is for 2024 too.
- **Mount Olive (1427) spent $4,719,556 more than it took in during 2025,** so its 2026 budget has $4,724,292 for the "Cash Deficit of Preceding Year". Its file has a note about it.
- **Linden's landfill in 2024:** the form leaves the landfill utility's revenues blank, against $93,500 of spending, which the general budget pays. The town's file has no revenue for it.
- **Morristown's 2025 budget** prints a total inside the spending cap that is 2 cents less than its lines add up to.
- **Wanaque's 2025 budget (1613)** prints a total of $8,386.20 for shared service agreements, but no line for it. The total is used as the line. Its audit prints a total for gross debt that is $6 more than its lines.
- **Fredon's audit (1907)** prints a net debt of 0.146% of property value, but its own figures give 0.104%.
- **Rockaway Borough's audit** prints its net debt as .0637% of property value, with the decimal point misplaced. The percent here is calculated from its own figures.
