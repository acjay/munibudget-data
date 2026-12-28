# Methodology: how each data pull was done, and how to repeat it

Purpose: someone who has not seen this project can re-run every pull and get the same files, using what turned out to be the best method for each source. Source URLs and years are in `sources.md`; what was missing is in `gaps.md`; run order is in `../README.md`. Last updated 2026-12-23 (statewide, Tier 1, Tier 2, Tier 3, OCR).

## 0. Rules that apply to every pull

1. **Raw bytes are kept unchanged** in `data/raw/<source>/...`; each file gets one row in `data/raw/manifest.csv` (`path, source, url, retrieved_at, sha256, notes`). Every download goes through `scripts/fetch_lib.py: fetch()`, which skips a file already in the manifest (so every script can be re-run), retries 5xx/timeouts and backs off 20 s x attempt on HTTP 429 (rate limit), never retries 403/404/410, renames an HTML page returned in place of a file to `*.HTML_ERROR`, skips files over 150 MB (`max_mb`), and logs failures to `data/raw/failures.log`.
2. **Nothing is invented or estimated.** A missing value stays blank and goes into `gaps.md` with where it was looked for and how to obtain it.
3. **Every tidy row carries `source_file` and `source_locator`** (sheet/row/column, PDF page and FCOA code, or the parser note).
4. **Town identifiers** are the DLGS 4-digit code (tidy tables) plus the Taxation C/D code and Census GEOID (in `municipalities.csv`). Taxation files (Abstract, MOD-IV, average residential, equalization) use the Taxation code; the join is in `municipalities.csv`.
5. **Blocks are respected.** A 403, a bot-challenge page ("Client Challenge", Incapsula, Cloudflare "Just a moment") or a click-through that cannot be shown means: stop, log it in `gaps.md`, ask a person to fetch the file. All requests use one fixed browser-like User-Agent (set in `fetch_lib.py`); we do not rotate user agents, drive a headless browser (Playwright, Selenium) around a block, or enumerate URLs to get past one.
6. **Environment limits that shaped the method.** The device shell allows 180 s per call and kills background jobs when the call ends, so long jobs are written to be resumable (manifest skip; `--reuse`) and run as several parallel processes per call. The shell reaches only allowlisted hosts (`nj.gov`, `census.gov`, town sites that were tested one by one). Deleting files in the repo folder needs permission, so scratch files go to `data/interim/` (git-ignored). Use `python3 -I` for anything that reads downloaded files.

## 1. Statewide sources

| Source | Method that worked (best practice found) | Script | How to verify a re-run | Failure modes seen |
|---|---|---|---|---|
| Abstract of Ratables (Taxation) | Plain GET of the county workbooks (`<County><YYYY>.xlsx`; the folder name is spelled `absractratables`). Read with fixed column positions after checking the header text in each file. | `01_download_statewide.py`, `13_tax_tables.py` | class values sum to net taxable within 1%; rate x net taxable is within 1% of levy; levy components sum to the total | Sussex code labels wrong in 2023-25; Atlantic header one row lower; 2026 missing Essex and Monmouth when collected |
| DLGS property tax tables 2016-2022 | GET `<YY>abstract.xls`, `<YY>taxes.xls`, `<YY>lirateables.xls`; match columns on header text (positions move by year). Normalise the equalization ratio to percent (values under 2 are fractions). | `01`, `13`, `14` | same checks; 2021 Burlington/Somerset and 2022 Sussex published rate is wrong in the source, use levy/net taxable or the Taxation rate PDF | mixed fraction/percent ratio cells; Camden 0429 not in the crosswalk |
| DLGS aid calculators | GET `<YYYY>aidcalculator.xls`. The workbook is protected with Excel's default read-only key: remove it **in memory** with `msoffcrypto-tool` (default key), never alter the stored file. Skip text cells such as "TBD". | `20_state_aid_calculators.py` | totals per town equal the aid columns printed on the sheet | `TBD` strings break float conversion |
| MOD-IV tax lists 2021-2026 | GET the zip (260-290 MB). Python `zipfile` cannot read Deflate64, so stream with `unzip -p` and aggregate by property class with the fixed-width layout (701 characters per record). Do not keep parcel rows. | `02_modiv_resume.sh`, `03_register_modiv.py`, `12_modiv_aggregate.py` | the class sum equals the equalization table's real-property value exactly in the Tier 1 spot-checks | zips are over 90 MB (not committed; manifest has URL and sha256); NO-OF-DWELLINGS is not a unit count |
| Average residential reports | GET `<YYYY>AvgResStat.pdf`, `AvgTax<YYYY>.pdf`; `pdftotext -layout` and parse the town rows. | `01`, `14` | average tax bill equals the separate Taxation report for all six Tier 1 towns | Audubon Park missing 2024-26; 2026 has no bill |
| County equalization tables, general tax rates | GET xlsx (2018-2026) and PDFs (2015-2017; rates 2015-2025). Used as an independent source in the spot-checks. | `01`, `34_spot_checks.py` | n/a (they are the check) | |
| User-Friendly Budget database (DLGS) | One workbook, one "Summary" sheet per year (~420 columns, 3-row merged header): forward-fill the header, keep the three bases (realized/actual, anticipated, general budget) and two appropriation bases apart in `basis`; never add across bases. Spending outside the general budget (grants, open space, trust funds and utilities together) is derived as by-service minus general budget. | `15_ufb_extract.py`, `16_ufb_tidy.py`, `35_outside_general_budget.py` (run after 16) | PDF totals (FCOA 13-299, 34-499) agree with the UFB general budget; spending outside the general budget is compared with the revenue that pays for it (`checks.md`, check 5) | revenue vs by-service totals differ in 27% of town-years (source data); entry errors listed in `gaps.md` D |
| DLGS support files (crosswalk, regional school report) | GET and read as is. | `01`, `10_build_municipalities.py` | codes join without orphans | |
| Census Gazetteer, ACS 5-year | GET Gazetteer text file; ACS **table-based** summary files (`acsdt5y<YYYY>-<table>.dat`), no API key. Negative annotation codes become blank. Older periods use the sequence-based format and are not ingested. | `04_download_spr_acs.py`, `10`, `17_demographics.py`, `22_housing_units_parcels.py` | totals reproduce published values for Tier 1 towns | 2025 5-year not released |
| NJDOE SPR, TGES, state aid | GET the district/school detail workbooks, TGES zips and state aid zips; match sheet names by alias because they change by era; keep only the district's own school-year rows; split outputs by year (the combined table was 380 MB). | `04`, `18_spr_extract.py`, `19_school_tables.py` | every district code is present in `school_districts`; Tier 1 codes present | layouts differ by year; ELA/math 2019-2021 not published |
| Derived tables | statewide sums with the number of contributing towns; Tier 6 shore rule (ACS seasonal share over 20%) | `21_state_context.py`, `23_tier6_rule.py` | `n=` column shows coverage | beach-fee clause not applied |

## 2. Town and school documents

### 2.1 Tier 1 (script 05, 06; Highland Park by hand)
Each town got a config of seed pages, a regex for pages to follow and a regex for document links (`05_tier1_municipal_docs.py`). School ACFRs, auditor management reports and User-Friendly Budgets come from the NJDOE URL patterns in `sources.md` (`06_tier1_school_docs.py`); the file code is the last four digits of the NJDOE district code.

### 2.2 Tier 2 (scripts 40, 41, 43)
Best practice that emerged, in order:
1. **Find the right host first.** Test `https://www.<name>.org|com|gov|net` with a normal GET from the shell; where the guess fails, use a web search for the town's finance page. Record the host in the `TOWNS` dict of `40_tier2_town_docs.py`.
2. **Discover, then download.** `python3 -I scripts/40_tier2_town_docs.py --list <town>` crawls from the seed pages, follows same-host links whose URL or text looks financial (depth <= 3, <= 120 pages) and writes every candidate to `data/raw/town_<slug>/_links.tsv` (`url, link_text, found_on, year_hint`) without downloading. Review it, then download with `--reuse <town>`, which reads that list instead of crawling again, so a run cut off by the 3-minute limit simply resumes. Run towns as parallel processes (`timeout 168 python3 -I ... <town> &`) and repeat until `downloaded ok` equals the candidate count.
3. **Candidate filter.** Document extensions (pdf, xls, xlsx, xlsm, doc, docx) or CMS download patterns (CivicPlus `DocumentCenter/View`, `ArchiveCenter/ViewFile`, `Archive.aspx?ADID=`, Revize `cms*files`, `showpublisheddocument`, WordPress `wp-content/uploads`), and URL or link text matching budget, audit, AFS, annual financial statement, debt statement, UFB/user-friendly, ACFR, synopsis, adopted/introduced/certified; minutes, agendas, ordinances, bids and flyers are excluded.
4. **Sites that cannot be crawled** (`41_tier2_known_urls.py`): where the home page is a bot-challenge page (Old Bridge, Monroe), the navigation is JavaScript-rendered (South Amboy, South River, Spotswood, Perth Amboy) or the crawl hung (Helmetta), only document URLs that a web search returned are fetched (a normal GET that returned the file), with no enumeration. The remaining coverage is a gap (`gaps.md`). A person with a browser can fill these gaps by opening the finance page and saving the files, then running `scripts/register_file.py`.
5. **Schools** (`43_tier2_school_docs.py`): district list from `school_districts.member_munis`; same state URL patterns as Tier 1; early-year UFB (before 2018-19) and some auditor management reports are not on the state server (404, logged).

### 2.3 Parsing the documents
- **Adopted-budget PDFs** (`31_budget_pdf_key_figures.py`): `pdftotext -layout`; read only lines that carry a state FCOA code (08-101, 13-099, 07-190, 07-192, 07-199, 13-299, 34-499, 10-001, 40-999) and take the first amount after the code. For Tier 2, the budget year is taken from the file name or its folder when it holds exactly one year (the text year picks up prior-year columns), and an amount of 13-299/34-499 that is a multiple of $50,000 or under $1 million is flagged `FLAG suspect value` in `source_locator` (round numbers are budget summaries, not the state form). Image-only PDFs are read from OCR text under the strict rules in 2.5; where no total can be read exactly, the figure stays blank (listed in `gaps.md` and `docs/ocr-results.md`).
- **Annual Debt Statements** (`32_ads_debt.py`): parse the state form's summary (gross debt, deductions, net debt, equalized valuation basis, percent); a file is used only if "Annual Debt Statement" is in the first 3,000 characters; each row keeps the file and the "Summary page" locator. Rows carry `basis = annual_debt_statement`; UFB rows carry `basis = ufb`.
- **Coverage tables** (`37_coverage.py`, `tier2` or `tier3` argument): document type and years are inferred from file names and link text, best effort, and are not a substitute for opening the file.

### 2.4 Tier 3 (scripts 40, 43 with `tier3`, 51; summaries by 36 and 37 with `tier3`)
Same discover-then-download method as 2.2, with these additions found in practice:
1. **Host check.** Guessed hosts were tested with a normal GET; 13 of the 19 towns answered at the first or second guess (Madison is `rosenet.org`, New Providence `newprov.us`, West Windsor `westwindsortwp.gov`, Bridgewater `bridgewaternj.gov`). A host that answers with a bot-challenge page, HTTP 403, a parked-domain page, or a TLS or DNS error is recorded in `gaps.md` section F and not pursued (Millburn, Maplewood, Montclair, Berkeley Heights).
2. **Seed pages.** The crawl is breadth-first and capped at 120 pages, so on large sites it can run out before reaching the finance pages. For Bridgewater, Scotch Plains, Summit and both Chathams the seeds are the finance or budget pages (and Bridgewater's year folders 2016-2026), taken from the home-page links. A low candidate count (fewer than about 20) is the sign to check this.
3. **Rate limits are not blocks.** A server that answers HTTP 429 (Chatham Borough) is asked more slowly: `--workers=1 --delay=1 --burst=12 --pause=60` downloads 12 files, waits 60 s, and repeats; the run is resumable (`--reuse` skips files already in the manifest). Do not use this for 403 or a challenge page.
4. **Pages that list documents with JavaScript** (Chatham Township) give only the documents the server sends in the HTML; budgets found by web search are fetched by `51_tier3_known_urls.py`, one URL each, no guessing.
5. **External file hosts** (Scotch Plains: Google Drive folders) are not followed; logged as a gap.
6. **Schools:** `python3 -I scripts/43_tier2_school_docs.py tier3` selects the districts whose `member_munis` contains a Tier 3 DLGS code (17 districts, 595 files queued, 272 downloaded; the rest are 404 for years the state does not publish).
7. **Statewide data** (taxes, ratables, UFB, DLGS budget and AFS workbooks, debt, staffing) already cover all 564 towns, so Tier 3 needed no new statewide pull; `python3 -I scripts/36_tier1_summary.py tier3` and `python3 -I scripts/37_coverage.py tier3` make the Tier 3 tables.
8. **Run order that worked** (each call has a 3-minute limit): `--list` for all towns in parallel with `timeout 165`, review `_links.tsv` counts, then `--reuse` rounds until the counts stop changing; check `data/raw/failures.log`.

### 2.4a South Jersey towns (2026-12-26)

Each town's finance page was read once, and only the documents that its file uses were downloaded: adopted budgets for 2024 to 2026, and the 2025 debt and financial statements (or audit). They were never in the staging bucket. `scripts/reorganize_staging.py` stores such files straight from their publisher, if the hash is the one in the manifest. Moorestown's and Haddonfield's document lists are drawn by JavaScript, so they were read with a browser. Whether a budget is the adopted one was taken from the clerk's certification, and from its property tax matching the levy in the Abstract of Ratables.

Each school district's 2025-26 budget is at `https://www.nj.gov/education/budget/ufb/2526/reports/<county>/UFB26_<district code>.pdf`.

### 2.4b The largest, smallest, richest, poorest and shore towns (2026-12-27)

These 101 towns were chosen to test the unusual cases, and because people compare them. Each list has 20 towns, some of them covered already:

- **Largest and smallest:** by the Census Bureau's estimate for 2025.
- **Highest and lowest household income:** by the median in the American Community Survey for 2020 to 2024. The Census prints ten towns' medians only as "$250,000 or more". A town too small to have a median is left out.
- **Shore towns:** every town with an ocean beach, and the towns in shore counties where over a fifth of the homes are for seasonal use, except Woodbine, which is inland.

Their files were first made from the statewide sources only. What those needed for these towns:

- **State aid in the levy.** The Abstract lists aid that pays part of the county's levy (column 22) and of the schools' (column 65), mostly in cities. The parts of the levy add up to its total only after the county's is taken off, and the school district's own budget has its levy before the schools' is.
- **Districts that run no schools.** Eleven towns' districts pay others to teach their students. They have a budget, a levy and the tuition they pay, so they do have a cost for each student they send. What is missing is the state's own figure: its Taxpayers' Guide to Education Spending does not list these districts, so `cost_per_pupil_tges` is absent. They have no grades of their own either.
- **Merged districts.** The budget of a district that another was merged into names every town that it taxes, which `school_district_towns.py` uses.
- **Names.** Two of the towns are called Washington Township, so their names have the county. `covered_towns.py` makes the shortest name that no other covered town has.

**The largest towns' own documents** were read next, for those whose websites allow it: budgets for 2024 to 2026, and the latest debt and surplus. Where a town posts no debt statement, its audit's note on debt has the same summary, which was copied by eye. What these budgets needed:

- **A line's category comes from its own name and code.** The heading above it is used only if the line says no more than the kind of expense ("Other Expenses"), or if its name and code fit no rule. A heading can be for a department whose lines have ended: insurance and tax appeals are often listed below the library's heading.
- **Split sheets.** Some budgets print one sheet of the form on two pages, its top and its bottom. Script 60 joins them.

### 2.5 OCR of scanned PDFs (script 44; first used on Tier 2, 2026-12-23)
For one town, every kind of document: `python3 -I scripts/44_ocr_scanned.py plan --all <slug>` (other towns' rows in the plan are kept), then the same `run`, `rotate` and `assemble`. `OCR_WORKERS` sets the number of parallel workers. On macOS, tesseract cannot open images under a literal `/tmp`; the script uses the system temporary folder and stops on a failed page instead of saving it as empty. The version used is recorded beside the text and named in `source_locator`.
Earlier notes said tesseract was not installed; on 2026-12-23 `/usr/bin/tesseract` 4.1.1 (languages `eng`, `osd`) was found on the device (check with `which tesseract; tesseract --list-langs`).
1. **Select.** `python3 -I scripts/44_ocr_scanned.py plan` lists budget and ADS PDFs (by file name) with under 300 characters of `pdftotext` text on pages 1-4, 2016 and later, one copy per file hash -> `data/interim/ocr/plan.tsv`. The `SLUGS` list in the script holds the Tier 2 town folders; add the Tier 3 slugs before running it for Tier 3.
2. **OCR.** `run 160` (repeat, one call at a time, until it prints DONE): `pdftoppm -r 200 -gray` for one page, `tesseract --psm 6 -c preserve_interword_spaces=1`, 4 parallel workers, page text cached in `data/interim/ocr/_pages/<docid>/pNNNN.txt` so a cut-off call resumes. Measured: 4,171 pages in 48 min on 4 cores (about 1.2 min per 100 pages).
3. **Rotation pass.** `rotate 150` (repeat until DONE): pages whose text has fewer than 3 common words are checked with tesseract orientation detection (`--psm 0`); 665 of 802 such pages were sideways and were re-read rotated (about 13 min).
4. **Assemble.** `assemble` writes `data/interim/ocr/<path under data/raw>.txt`, pages joined by form feeds, so page numbers in locators match the PDF.
5. **Extract with strict rules** (scripts 31 and 32 read the assembled text only when `pdftotext` finds no text): the exact FCOA code must be on the line (not part of a longer number) and the first amount after it must be in the exact form `d,ddd,ddd.dd`; no digit is repaired or guessed. ADS: three exact amounts and gross - deduction = net to the cent, else no row; the equalized basis and percentage are kept only when net / basis agrees with the printed percentage. Every OCR row ends `|OCR tesseract 4.1.1 200dpi` in `source_locator`.
6. **Verify** (not optional): compare OCR totals with the independent figures (UFB general-budget revenue, Taxation levy) and look at page images for a sample (`pdftoppm -r 100 -png`). Tier 2 result: 19 of 19 OCR revenue totals equal the UFB figure to the cent and 29 of 29 sampled values equal the printed page (`docs/ocr-results.md`).
7. **Limits found.** OCR misreads the FCOA code on many pages (`13.299`, `34499`), so the strict rule rejects those lines and 34-499 is rarely read; low-quality scans (Jamesburg 2018: 52 of 56 pages unreadable) give nothing; raising the resolution to 300 dpi did not help in one trial. Check 7 of `30_checks.py` compares 07-199 with the municipal + library levy only, so it differs for towns with a school levy in the budget (07-191, New Brunswick) or a State fiscal-year budget (North Brunswick); read such differences before calling them data errors.

### 2.6 Scanned budgets, line by line (script 59, 2026-12-26)

Section 2.5 reads only totals. To read every line of a scanned budget:

1. `python3 -I scripts/59_read_scanned_budget.py <scan.pdf> <out.txt> [--turn 90] [--shaded] [--reduced] [--corrections <file>]` straightens each page, clears its grid lines and lays the text out as `pdftotext -layout` would.
   The text as read is stored, before its corrections, so correcting a figure or running the script again does not read the scan again (`scripts/scan_cache.py`).

2. Scripts 60 and 61 then read `<out.txt>` as they read any other budget.
3. **Use the budget only if it balances:** its revenue lines, its appropriation lines, and the lines inside and outside the cap must each add up to the totals that it prints.
4. If the table's cells are shaded grey, add `--shaded`, which clears the shading first (Spotswood's 2025 budget). If the scan is of a page printed smaller than the form, add `--reduced`, which enlarges it first.
5. If it does not balance, compare the doubtful cells with the scan by eye. Record each misread one in `data/extractions/<town>_<year>_corrections.json`, with its page, what was read and what is printed, then run `scripts/scan_corrections.py place` to find where it is on the page. Never change a figure only to make a total work. A comma read as a period, as in 263.680.00, is put back by the script and needs no correction. If the scan has a page twice by mistake, list the second copy in the `Scan`'s `repeated_pages`.
6. If too much is misread to correct, but a person can read the scan, copy its lines by eye into `data/extractions/<town>_<year>_budget.json`, with their places (`scripts/extractions.py`; `scripts/copied_budget.py` describes the lines), and list the budget as a `CopiedBudget` in `scripts/town_documents.py`. Copy every printed total too, so that the same checks are made.

A balanced total does not rule out two misread lines that cancel out, or a misread label.

Millburn's 2025 budget is read this way too. It has text, but in a font that does not say which letters its shapes are.

**A budget as a workbook** (`scripts/budget_workbook.py`): towns fill in the state's form as an Excel workbook, and make the PDF from it. Script 60 reads the workbook too, by laying its pages out as text. A line's page is then its sheet's place in the workbook. A workbook can be a draft, so use it only if its property tax is the final levy in `tax_levies`.

### 2.7 Middlesex County's budget (script 73, 2026-12-26)

The county's site refuses scripts, so a person saved the files and uploaded them to `munibudget-staging`, under `saved/13/`. Files under `saved/` are named by their whole key in the manifest, and are never requested from the site. Files sent through the submission page are under `saved/submitted/`, renamed to say the town, the year and what they are. The originals, and any sent files not used yet, such as older years' audits, stay in `munibudget-staging` under `incoming/`.

- **Columns:** many grant lines are blank for the budget's year and filled in for the year before. Each amount is placed by its position under the page's heading, never by its order in the line.
- **Categories** come from the first two digits of each line's account code. Public safety includes the sheriff, prosecutor, jail, youth detention and medical examiner.
- **Checks:** each section's lines must add up to its printed total, revenue must equal appropriations, and the property tax must equal the county levy in the Abstract of Ratables. The script stops if a section does not add up.
- **A shared label is completed** with the heading above it, such as "County Counsel - Other Expenses".

- **The same form for every county.** `county_budget_form.py` reads it, since 2026-12-28. Amounts are placed in the budget year's column by their right edge.
- **Exceptions to the categories,** so that a service is in the same one everywhere: what a county pays for patients in the state's mental hospitals is `healthAndHumanServices`, though Bergen and Burlington code it as general government. Bergen's youth detention center is `publicSafety`, though it is coded with health.
- **The property tax may differ from the Abstract by up to $5.** Only Essex County's does, by $3 to $4, because the towns' shares are rounded.
- **Services** (`county_services.py`) are found by the account code and the label together, because counties use the codes differently. No line counts for two services.
- **Debt** (`county_debt.py`) is from the Annual Debt Statement for the end of 2025, or the latest one available, with a note for readers. Where the statement could not be had, it is from the summary of it in the county's audit, in whole dollars, and the file has `printed_in: audit`. That is so for Gloucester, Salem, Sussex and Union. The gross debt less the deductions must equal the net debt, and the net debt must be the printed share of the property value.
- **Bergen's debt statement for 2025** does not have its amounts in its text, so they were copied by eye, with their places on the page (`data/extractions/`).
- **What makes counties hard to compare** is in `data/manual/county_notes.json`, written by hand for readers: jails that hold people for others, and social services run by a separate board.

### 2.8 Budgets as introduced (2026-12-27)

A town proposes its budget (introduces it), and can change it before adopting it. Where the adopted budget is not available, the introduced one may stand in for it, under two rules:

1. **Its property tax must be the final levy to the cent,** as the state published it in `tax_levies`. Westfield's and Spotswood's 2025 budgets pass. Collingswood's 2025 budget does not: its municipal tax was cut by $219,363 before adoption, so it is not used.
2. **It must be marked as introduced.** Wrap it in `Introduced(...)` in `scripts/town_documents.py`. Each year of `budget_revenues` and `budget_appropriations` then has a `stage`, `adopted` or `introduced`, and an introduced one has a `stage_note` for readers.

An equal levy does not prove that every line stayed the same. When the adopted budget turns up, replace the introduced one.

### 2.9 The counties' statewide figures (scripts 63 and 77, 2026-12-28)

Every county's file has the same figures, for the year that the site shows:

- **Taxes and property** are from the county's Abstract of Ratables, which has one row for each municipality and a printed total. The script checks that the rows add up to the total.
- **State aid.** The levy in the file is before the aid that pays part of it. In 2025 that aid is in Essex ($30,000,000), Hudson ($3,000,000) and Sussex ($200) counties.
- **Value by class of property** is added up from the MOD-IV tax lists.
- **Land area** is the sum of the municipalities' areas in the Census gazetteer.
- **Census tables** are the county's own rows of the 5-year tables, not sums over its towns.

## 3. Checks and spot-checks (run after any pull)
`30_checks.py` writes `docs/checks.md` (class sums, rate x value vs levy, levy components, budget PDFs vs tidy tables, orphans); `34_spot_checks.py` writes `docs/spot-checks.md` (at least five figures per Tier 1 town re-read from the original with a separate parser). A re-run should reproduce the same exact matches; any new DIFF is listed, not hidden.

## 4. What to do when a pull is blocked (decision rule)
| Symptom | Meaning | Action |
|---|---|---|
| HTTP 403 for scripted requests, same URL loads in a normal browser (Highland Park `hpboro.com`) | site-side bot protection | do not automate around it; log in `gaps.md`; harvest the link list in the user's real browser if allowed (`_links.tsv`) and have a person save the files, or ask the clerk/CFO or file an OPRA request |
| 403 and no terms page (EMMA) | click-through not reachable by script | log; a person downloads in their own browser |
| Challenge page in HTML (Old Bridge "Client Challenge", Monroe Incapsula) | bot protection | log; use only document URLs that a search returned and that serve normally |
| Page loads but has no document links in the HTML | JavaScript-rendered navigation | discover the links in the in-app browser (rendered DOM) or ask a person; do not guess URLs |
| HTML returned in place of a PDF (Dropbox share links) | file lives on a third-party share page | log; manual download |
| 404 on early years | not published | log; OPRA for older years |
