# nj-municipal-finance

Open data collection for explaining New Jersey town finances to residents and comparing towns fairly. Scope of this delivery: statewide data (all 564 municipalities) + Tier 1 (Metuchen, Edison, Woodbridge, Highland Park, South Plainfield, Piscataway). Start with `docs/report.md`.

- `data/raw/<source>/` raw downloads, unchanged; `data/raw/manifest.csv` (path, source, url, retrieved_at, sha256, notes, found_on). Only the manifest is in git (see `.gitignore`); the files are copied to the R2 bucket `munibudget-staging` under `2026-12/raw/`, or can be downloaded again from the manifest URL and checked against the sha256.
- `data/tidy/*.csv` tidy tables (whole nominal dollars, long format, every row has `source_file` and `source_locator`). They are stored in R2, not in git: see "Derived tables" below. `data/interim/` is scratch/derived (not in git); also in staging).
- `docs/` `report.md`, `sources.md`, `gaps.md`, `tiers.md`, `category-mapping.md`, `checks.md` (automated checks), `spot-checks.md` (hand-verifiable comparisons with the original documents).
- `scripts/` re-runnable; the town list lives in the scripts' `TOWN` / tier definitions (`scripts/10_build_municipalities.py` sets tiers; `31`, `32`, `33`, `34`, `36` take the Tier 1 list from their `TOWN`/`TOWNS` dicts).

Run order (Python 3.10, pandas, openpyxl, xlrd, pdfplumber, requests, msoffcrypto-tool; `pdftotext` and `unzip` on PATH; run from the repo root with `python3 -I scripts/<name>.py`): `01_download_statewide`, `02_modiv_resume.sh`, `03_register_modiv`, `04_download_spr_acs`, `05_tier1_municipal_docs`, `06_tier1_school_docs` (downloads; they skip files already present), then `10_build_municipalities`, `12_modiv_aggregate` (stdin from `unzip -p ... '*.txt'`), `13_tax_tables`, `14_class_ratables_avgres`, `15_ufb_extract`, `16_ufb_tidy`, `17_demographics`, `18_spr_extract <folder>`, `19_school_tables`, `20_state_aid_calculators`, `21_state_context`, `22_housing_units_parcels`, `31_budget_pdf_key_figures`, `32_ads_debt`, `33_service_providers`, `35_outside_general_budget` (must run after 16), then the checks `30_checks`, `34_spot_checks`, `36_tier1_summary`, `37_coverage`. `recv_server.py` is an unused experiment and can be deleted.

## Tier 2 additions (2026-12-22)

Run after the Tier 1 steps: `python3 -I scripts/40_tier2_town_docs.py --list <town>` (discover; review `data/raw/town_<slug>/_links.tsv`), then `python3 -I scripts/40_tier2_town_docs.py --reuse <town>` (download; repeat until complete, each call must stay under 3 minutes), `41_tier2_known_urls.py` (search-found URLs), `43_tier2_school_docs.py`, then `31_budget_pdf_key_figures.py <codes>`, `32_ads_debt.py`, `30_checks.py`, `37_coverage.py tier2`, `36_tier1_summary.py tier2`. Methodology for every source: `docs/methodology.md`.

## The towns' files (`data/munibudget/`)

One JSON file for each covered town, which the site is built from. The aim is to cover all 564 of New Jersey's municipalities, but towns are added a group at a time, so that each group's figures can be checked. So far there are 376: all 25 in Middlesex County, and 351 outside it, among them the largest and smallest towns, those with the highest and lowest incomes, and the shore towns. Some have only the figures that come from statewide sources so far, not their own budgets: [docs/town-status.md](docs/town-status.md) says what each town has, and in which batch the others are planned. After adding documents or towns, update `data/manual/town_roadmap.csv` if the plan changed, and run `python3 -I scripts/76_town_status.py`. `scripts/covered_towns.py` lists them, and `scripts/town_documents.py` names the documents that each one's file is made from. `scripts/rebuild.py` makes the files, in these steps:

1. `75_read_town_documents.py` reads a town's own documents: `60` and `61` read each adopted budget, after `59` if it is a scan, `67` the year-end surplus and `68` the debt statements. Statements that they cannot read, mostly scans, are copied by eye into `data/manual/surplus_statements.json` and `debt_statements.json`, as a budget is into `data/manual/copied_budgets/` when `59` cannot read its scan.
2. `63`, `64`, `65`, `66` and `69` make every town's Census, levy, school, condominium and county sections.
3. `70_munibudget_assemble.py` puts the files together. Each town's summary comes from the statewide tables (`town_summary.py`). Every other section has its code in `town_sections/`, one module for each group of sections.
4. `71_cite_sources.py` adds the source records.

The files are stored in R2, not in git ("The site's files in R2", below).

To change or add a town, edit those two lists, rebuild, and publish the rebuilt folder's files (below).

`docs/gaps.md`, G-47, G-53, G-61 and G-65, say what each town lacks.

### Notes for readers (`data_notes`)

Each file has a `data_notes` list for the site to show: what is missing, older than other towns' figures, taken from another document, or odd in the source. `docs/gaps.md` has the same facts for whoever works on the data, with what was tried. Major notes come first. Each note has:

| Field        | What it is                                                                                                                                                                |
| ------------ | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `topic`      | The part of the page it belongs to: `budget`, `property_tax`, `schools`, `debt`, `surplus`, `condominiums`, `population` or `income`                                      |
| `kind`       | `missing`, `older_year`, `substitute` (from another document than usual), `sources_disagree`, `as_printed` (an oddity in the source, kept) or `context` (easy to misread) |
| `importance` | `major` if a figure that the page leads with is missing, older or from another source, otherwise `minor`                                                                  |
| `years`      | The years of the figures it is about, if it is about some years only                                                                                                      |
| `text`       | One to three plain sentences, ready to show                                                                                                                               |
| `gap`        | The entry of `docs/gaps.md` with the details, if there is one                                                                                                             |

`town_sections/data_notes.py` works most of them out from the rest of the file, so they go away once the figure is found. The others are in `data/manual/town_notes.json`, by town code, with the town's name beside it. **When a new entry in `docs/gaps.md` is something a reader should know, add a note there too.** Text for readers has no file names, account codes or links.

## The boundaries (`data/boundaries/`)

`74_boundaries.py` writes every municipality's shape to `municipalities.geojson`, from the Census Bureau's boundary file. It needs pyshp (`pip install pyshp`).

## The counties' files (`data/counties/`)

One JSON file for each of the 21 counties, for the site's county pages. `77_county_files.py` makes them. They are kept apart from the towns' files because the site reads every file in `data/munibudget/` as a town.

- **Every county** has its population, land area, taxes (`levies`, with what each municipality pays), property (`property_base`) and Census tables, for the same year. These come from statewide sources: `63_acs_towns.py` reads the Census tables, and `12_modiv_aggregate.py` the value of each class of property.
- **A county's own budget and debt** are there once a script has read them into `data/interim/counties/budget_<county>.json`. `73_county_budgets.py` does that for the documents listed in `scripts/county_documents.py`: 11 counties' budgets and 13 counties' debt. The others have a note in `data_notes` that says so.
- **`budget_appropriations.services`** lists what a county spends on each service that readers know by name, such as `sheriff` or `countyCollege`. Each has the `amount` and the positions of the `lines` it adds up. A service without a line of its own is left out.
- **The levies are before state aid.** `general.total` is what the county's budget raises. `state_aid` is the part of it that the state pays for a few municipalities.

`71_cite_sources.py` adds the source records.

## Population history

`population_history` in each town's file has its count at every census since 1900 and the Census Bureau's latest yearly estimate, oldest first. `scripts/population_history.py` reads them, and says which document each year comes from. The counts for 1900 to 1930 are in scanned volumes, so `data/manual/census_1900_1930.csv` is a copy of them made by eye, for every place in the covered towns' counties. The notes on towns that were renamed or split come from those volumes and from the [1910 census, volume 3](https://www2.census.gov/library/publications/decennial/1910/volume-3/volume-3-p2.pdf) (PDF pages 111 to 115). `docs/gaps.md`, G-57, says what is missing.

## Tier 3 additions (2026-12-23)

Town documents: `python3 -I scripts/40_tier2_town_docs.py --list <slug>` then `--reuse <slug>` (slugs: westfield cranford summit bridgewater scotch_plains new_providence livingston south_orange glen_ridge chatham_borough chatham_township madison ridgewood princeton west_windsor; for a site that answers 429 add `--workers=1 --delay=1 --burst=12 --pause=60`). Search-found URLs: `scripts/51_tier3_known_urls.py`. Schools: `python3 -I scripts/43_tier2_school_docs.py tier3`. Tables: `python3 -I scripts/36_tier1_summary.py tier3`, `python3 -I scripts/37_coverage.py tier3`; parsers `31` and `32` include the Tier 3 codes. Details: `docs/methodology.md` 2.4, `docs/gaps.md` section F, `docs/report.md` section 11.

## OCR (2026-12-23)

`scripts/44_ocr_scanned.py` (plan, run, rotate, assemble); method in `docs/methodology.md` 2.5; results in `docs/ocr-results.md`. `scripts/59_read_scanned_budget.py` reads one scanned budget line by line (`docs/methodology.md` 2.6).

## R2 access (2026-12-26)

`r2-gateway/` is the Cloudflare Worker through which the fetch session reads `munibudget-staging` and adds to `munibudget-data`; `scripts/r2.py` is its client. Rules, requests and deployment: `r2-gateway/README.md`.

**Files that a person has to download** are listed in `data/manual/file_requests.json`, most wanted first. The gateway shows the list at `/submit/`, where a person drops the files, and `scripts/file_requests.py` publishes the list and fetches what was sent.

## Source records (2026-12-26)

Every original file that a table or a town's JSON file cites is stored in R2 (`munibudget-data`, `files/<sha256>.<ext>`), and has a record in `sources/<publisher>/<series>/<year>/<scope>.json`: what it is, where it came from, and each version held. `scripts/source_records.py` is the schema.

- `sources/` is not in git. `python3 -I scripts/source_files.py` keeps all of it in R2, as three compressed files that anyone can read, with their current versions in `source-files/index.json`. **Run `fetch` first in a new clone**, and again after switching to a commit with another index: it writes the files to `sources/`, and names any that the current version lacks, to delete unless they are new. After a change to `sources/`, run `publish`, and put the output of `diff origin/main` in the pull request. `publish` stops if a source or a cited path has gone.
- `sources/staging-paths.csv` gives the source of each `source_file` path the tables cite.
- `sources/staging-unused.csv` lists the staged files that nothing cites. They stay in `munibudget-staging`, under `2026-12/`, and each one moves across when a table first uses it. Do not delete that folder: it is the only copy the project has of them.
- `scripts/reorganize_staging.py` did the move. It needs `requests` and `pydantic`.
- `python3 -I scripts/check_sources.py` checks that every recorded version is stored, and `python3 -m pytest tests` tests how files are matched to sources.

## Derived tables (2026-12-26)

Everything built from the original files is stored in R2, gzipped, under `tables/`. `tables/index.json` says which version of each table is current: its hash, row count and columns. `scripts/tables.py` works with them:

- **Get them:** `python3 -I scripts/tables.py fetch` downloads every table to `data/tidy/`, or name the ones you need.
- **Store a new version:** `python3 -I scripts/tables.py publish --commit <sha>`, after a script changes a table. Then commit the index.
- **See what changed:** `python3 -I scripts/tables.py diff origin/main` lists the rows and cells that differ, as Markdown. Put its output in the pull request, so that changes to figures can be reviewed.

These tables are not in git, so **run `fetch` first in a new clone**: the scripts and checks read them from `data/tidy/`. `fetch` replaces a table there that differs from the index, so publish a new version before fetching again. Two are in git as well: `park_restrooms.csv`, which is filled in by hand, and `municipalities.csv`, which the site copies from here (`npm run data:pull` in `acjay/munibudget`). When `municipalities.csv` changes, publish it and commit it together: a test checks that the two copies match.

## The site's files in R2 (2026-12-26)

The towns' and the county's files are built from the tables and documents, so they are stored in R2 too, gzipped, at `tables/site_files/<name>/<sha256>.json.gz`. `site-files/index.json` lists the current version of each: where the file belongs, and the hashes of the stored file and of the JSON inside it. `scripts/site_files.py` works with them:

- **Store new versions:** `python3 -I scripts/site_files.py publish <rebuilt folder>` stores the files that changed, copies them to `data/`, and updates the index. A file with only a new date is left as it was. Add `--allow-removals` if a town's file has gone, as when its name changes.
- **Get them:** `python3 -I scripts/site_files.py fetch` downloads the current files to `data/`.
- **See what changed:** `python3 -I scripts/site_files.py diff origin/main` lists each changed figure, and groups other changes by field, as Markdown. Put its output in the pull request.

The files are not in git, so **run `fetch` first in a new clone**, and again after switching to a commit with another index: the tests read them from `data/`, and one fails if they are not the versions in the index. The site reads the index from a commit of this repository, and downloads the files through the gateway's public route (`r2-gateway/README.md`).

## Figures copied by eye, in R2 (2026-12-28)

Some documents cannot be read by software, so an agent copied their figures by eye. A pull request cannot show whether such a figure is right, so they are not in git. Each document's figures are one file, stored as the site's files are, and `extractions/index.json` lists the current versions. A file has:

- the document's path and SHA-256;
- the figures;
- **each figure's place:** its page, and its box as parts of the page's width and height. `covers` says whether the box is the figure itself, its row or the whole page;
- the reason, for a figure that the document does not print.

`scripts/extractions.py` works with them. `place` finds most places by itself, from the PDF file's text or by reading the page with Tesseract, and lists the figures that are not on the page, or are there more than once. `set` gives those a place. `publish` refuses a file that has a figure without one. `fetch` and `diff` work as for the site's files, so **run `fetch` first in a new clone**.

Figures copied before this are still in `data/manual/`: `debt_statements.json`, `surplus_statements.json` and `copied_budgets/`. The scripts read both. [Issue 101](https://github.com/acjay/munibudget-data/issues/101) has what is left to do.

### Corrections to misread scans

Where Tesseract misread part of a scanned budget, the text that the page shows is recorded in the same way, in `data/extractions/<town>_<year>_corrections.json`. Each correction has its page, text that picks out the line, what was read, what is printed, and its place on the page. `python3 -I scripts/scan_corrections.py place <town>_<year>` finds the places, by reading those pages again. It fails if a page is not read as it was when it was corrected. `extractions.py` publishes, fetches and compares these files with the others.

## Rebuilding the tables and the towns' files (2026-12-26)

`python3 -I scripts/rebuild.py <folder>` builds every table, every town's file and the county's file from the originals stored in R2, in a separate folder. It compares each table with the index, and each town's or county's file with `site-files/index.json`. It needs about 5 GB of disk and `unzip` and `pdftotext`, and takes a few minutes. Run it after changing a script: only what was meant to change should differ. Its `STEPS` list is the run order for the scripts.

The rebuilt folder also has everything the checks read. Run them from inside it, by their full path (`python3 -I <repository>/scripts/30_checks.py`, then `34_spot_checks.py`), and copy `docs/checks.md` and `docs/spot-checks.md` back if they change. `30_checks.py` needs `tabulate`.

For the towns' files, it reads the scanned budgets with Tesseract, unless their text is already stored in R2 under `derived/scan-text/` (`scripts/scan_cache.py`). A text is used again only if the scan, its settings, the reading script and the versions of Tesseract and the other programs are all the same. `--reread-scans` reads every one again and checks that the text is the one stored. For the tables, it does not read scans again. It uses the text the download session read from them, which is still in `munibudget-staging`, under `2026-12/interim/ocr/`.
