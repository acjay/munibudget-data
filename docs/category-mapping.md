# Category mapping (printed line label -> project category)

Source: DLGS **User-Friendly Budget (UFB) Database** (`data/raw/dlgs/budgets/UFB Database - FINAL.xlsm`), one "Summary" sheet per year. The line label is kept verbatim in `line_label` in `muni_revenues.csv` / `muni_appropriations.csv`; the mapping below is applied by `scripts/16_ufb_tidy.py` (matching is on the start of the label).

## Bases (the `basis` column) — never add across bases

| basis | table | UFB block | meaning |
|---|---|---|---|
| `ufb_realized_actual` | revenues | "Total Realized Revenues (Actual)" | what was actually realized in the prior year (`year` = that prior year) |
| `ufb_anticipated_budget` | revenues | "Total Anticipated Revenues Current Year (Budgeted)" | budgeted revenue, including grant-offset items and the municipal dedicated utility budgets |
| `ufb_general_budget` | revenues / appropriations | "Total General Budget Revenues" / "General Budget Appropriations" | the general (current-fund) budget as on the state budget form; the appropriations side EXCLUDES Public & Private Programs Offset by Revenues (FCOA 40-999) — verified in `docs/spot-checks.md` |
| `ufb_budget_by_service` | appropriations | "Total Appropriations by Service Type (Current Year)" | budget by service type; includes grant-funded programs and dedicated utility budgets, so its total equals `ufb_anticipated_budget` revenues in about 73% of town-years (see docs/checks.md, check 4) |
| `ufb_modified_prior_year` | appropriations | "Total Modified Appropriations by Service Type (Prior Year)" | prior-year appropriations as modified by transfers |
| `ufb_outside_general_budget` | appropriations | derived | `ufb_budget_by_service` minus `ufb_general_budget` per function = everything outside the general budget: grants, open space, trust funds and utilities, which the database does not separate. Not a figure for grants |

## Revenue categories (`muni_revenues.category`)

| printed UFB label | category |
|---|---|
| Surplus | `surplus_used` |
| Local Revenue | `local_revenues` |
| State Aid (without offsetting appropriations) | `state_aid` |
| Uniform Construction Code Fees | `local_revenues` |
| Shared Services Agreements | `other` |
| Additional Revenue Offset by Appropriations | `grants_offset_by_appropriations` |
| Public and Private Revenue | `grants_offset_by_appropriations` |
| Other Special Items | `other` |
| Receipts from Delinquent Taxes | `other` |
| Local Tax for Municipal Purposes | `share_of_property_tax` |
| Minimum Library Tax | `share_of_property_tax` |
| Open Space Levy Tax | `share_of_property_tax` |
| Arts and Cultural Levy Tax | `share_of_property_tax` |
| Addition to Local District School Tax | `share_of_property_tax` |
| Deficit General Budget | `other` |
| Total | `total` |

Anything not matched falls to `other`.

## Spending functions (`muni_appropriations.function`)

| printed UFB label | function |
|---|---|
| General Government | `general_government` |
| Land-Use Administration | `general_government` |
| Uniform Construction Code | `general_government` |
| Insurance | `insurance` |
| Public Safety | `public_safety` |
| Public Works | `streets_sanitation_buildings` |
| Health and Human Services | `health_human_services` |
| Parks and Recreation | `parks_recreation` |
| Education (including Library | `library_education` |
| Unclassified | `other` |
| Utilities and Bulk Purchases | `utilities` |
| Landfill / Solid Waste Dispo | `streets_sanitation_buildings` |
| Contingency | `other` |
| Statutory Expenditures | `pension_social_security` |
| Judgements | `other` |
| Shared Services | `shared_service_payments` |
| Court and Public Defender | `general_government` |
| Capital | `capital_improvement` |
| Debt - Type 1 School | `debt_service` |
| Debt | `debt_service` |
| Deferred Charges | `other` |
| Reserve for Uncollected Taxe | `reserve_uncollected_taxes` |
| Surplus General Budget | `other` |
| TOTAL APPROPRIATION | `total` |
| Total General Budget | `total` |

Anything not matched falls to `other`.

## Where the brief's categories cannot be produced from the UFB (and what would)

| brief category | status | note / how to get it |
|---|---|---|
| police vs fire vs EMS vs other public safety | NOT SPLIT | UFB has a single "Public Safety" line. Split needs the adopted budget's FCOA operating lines (e.g. Police 25-xxx, Fire 25-xxx, First Aid, Emergency Management) — present in the state-format budget PDFs (Tier 1 PDFs collected; not yet parsed line-by-line). |
| group health insurance separate from other insurance | NOT SPLIT in appropriations | UFB `Insurance` includes group health. A health-cost block exists in the UFB personnel/health columns (see `muni_staffing.csv` / `ufb_long.csv` section "Employees and Personnel Costs"), and the budget PDF has a "Recap of Group Insurance Appropriation" page (e.g. Metuchen 2025 p.20). |
| state aid split CMPTRA / Energy Receipts Tax / other | NOT SPLIT | UFB gives one "State Aid (without offsetting appropriations)" line. The DLGS aid-calculator "Raw Data" sheet has total municipal aid only (`muni_state_aid.csv`). The split is in the budget PDF revenue sheets (Section B, FCOA 09-xxx: Energy Receipts Taxes, CMPTRA/Transitional Aid, Garden State Trust, etc.). |
| grants (Chapter 159) | PARTIAL | `grants_offset_by_appropriations` = "Public and Private Revenue" + "Additional Revenue Offset by Appropriations"; N.J.S.A. 40A:4-87 (Ch. 159) items are inside the first. Not separable in the UFB. |
| PILOTs | see `pilots.csv` | UFB prior-year long-term-exemption/PILOT block (aggregate by category; `year` = UFB year - 1). Per-project detail needs the DLGS PILOT filings / municipal PILOT lists (see docs/gaps.md). |
| utilities | `utilities` = "Utilities and Bulk Purchases" (electric, gas, telephone, fuel) | Dedicated utility funds (water, sewer, pool) are separate budgets and only appear inside the anticipated-revenue / by-service totals, not as separate lines. |
| shared-service payments | `shared_service_payments` | the UFB "Shared Services" appropriation line; counterparties are not named. |
| capital improvement fund, debt service, reserve for uncollected taxes | mapped (`capital_improvement`, `debt_service`, `reserve_uncollected_taxes`) | `Debt - Type 1 School District` is mapped to `debt_service` with the label kept. |
