# The state budget database, compared with budgets read line by line

> 🤖 **Agent-written.** This document was written by an AI agent.

Written by `scripts/72_compare_budget_database.py`. It compares the general budget columns of the User-Friendly Budget database (`basis` `ufb_general_budget`) with the adopted budgets in the towns’ files.

## What it shows

- **Use the general budget columns.** They leave out utilities, open space and trust funds, as the documents’ own totals do. The by-service columns mix those in.
- **Revenue agrees.** The total is the same to the dollar in 19 of 23 budgets.
- **Spending often leaves out grants.** Where the spending total is short, the gap is almost always exactly the spending paid for by grants. Other towns include it, spread among the categories. A budget must balance, so revenue less spending shows which a town did, and how much grant spending is missing.
- **Some towns’ entries are wrong.** Jamesburg’s 2024 spending is $7.7 million more than its budget. An entry should be used only if its spending is no more than its revenue, and the gap is about its grants or nothing.
- **Check the levy too.** A few towns’ entries in the state’s workbook are another town’s. Helmetta’s for 2025 is Cranbury’s. Such an entry balances, but its property tax does not match the town’s levy.
- **Categories mostly agree, but towns file some costs differently.** Metuchen, Cranbury and Sayreville count costs as utilities that their budgets, as read here, put in public works. Police and fire are one figure. So categories should not be compared too finely between a town read this way and one read by line.
- **It is less detailed.** There are no named lines, and PILOTs are not separate.

## Totals

Differences are the database less the document. Grants are the document’s spending paid for by grants, with the towns’ matching funds.

| Town | Year | Revenue in the document | Revenue difference | Spending difference | Grants |
| --- | --- | ---: | ---: | ---: | ---: |
| Cranbury Township | 2024 | 14,010,482 | 0 | 0 | 374,783 |
| Cranbury Township | 2025 | 14,096,480 | 0 | 0 | 1,910 |
| Dunellen Borough | 2025 | 11,043,715 | 0 | 0 | 0 |
| Dunellen Borough | 2026 | 11,676,642 | 0 | -2,579 | 2,579 |
| East Brunswick Township | 2025 | 81,469,456 | +386,861 | -201,599 | 201,599 |
| East Brunswick Township | 2026 | 89,410,072 | 0 | -64,464 | 64,464 |
| Edison Township | 2024 | 175,929,229 | 0 | -7,135,996 | 7,135,996 |
| Edison Township | 2025 | 175,549,333 | 0 | -2,256,604 | 2,256,604 |
| Edison Township | 2026 | 181,851,487 | -2,000 | -2,196,921 | 2,196,921 |
| Helmetta Borough | 2025 | 2,686,255 | +11,410,225 | +11,410,225 | 114,313 |
| Jamesburg Borough | 2024 | 9,844,741 | -639,333 | +7,685,966 | 1,701,549 |
| Jamesburg Borough | 2026 | 9,834,607 | +58,921 | +58,921 | 34,297 |
| Metuchen Borough | 2024 | 27,470,635 | 0 | -3,373,374 | 3,373,374 |
| Metuchen Borough | 2025 | 26,578,726 | 0 | -441,006 | 528,159 |
| Milltown Borough | 2026 | 12,977,944 | 0 | 0 | 74,629 |
| Monroe Township | 2025 | 76,443,090 | 0 | -317,766 | 317,766 |
| North Brunswick Township | 2025 | 65,495,000 | 0 | -2,954,607 | 2,954,607 |
| North Brunswick Township | 2026 | 67,556,254 | 0 | -2,146,103 | 2,156,103 |
| Piscataway Township | 2026 | 98,666,034 | 0 | -497,542 | 497,542 |
| Sayreville Borough | 2025 | 80,049,893 | 0 | 0 | 2,088,009 |
| South Plainfield Borough | 2024 | 41,078,701 | 0 | 0 | 216,145 |
| South Plainfield Borough | 2025 | 42,832,191 | 0 | 0 | 374,533 |
| South Plainfield Borough | 2026 | 44,773,847 | 0 | -209,777 | 209,777 |

Not in the database for that year: East Brunswick Township 2024, Jamesburg Borough 2025, Metuchen Borough 2026, South Brunswick Township 2025, South Brunswick Township 2026.

## Towns whose 2025 budget was not read

An entry balances if revenue less spending is nothing, or about the grants. Matching funds can make the gap a little larger. The last column is the entry’s property tax for the town and its library, less the same levy in the Abstract of Ratables: anything but 0 means the entry is for another period, or wrong.

| Town | Revenue | Revenue less spending | Grants in revenue | Levy difference |
| --- | ---: | ---: | ---: | ---: |
| Carteret Borough | 60,499,921 | 1,593,398 | 1,146,786 | 0 |
| Highland Park Borough | 22,266,927 | 1,946,912 | 1,915,746 | 0 |
| Middlesex Borough | 24,865,085 | 125,311 | 122,317 | 0 |
| Milltown Borough | 12,440,623 | 0 | 340,587 | -183,136 |
| New Brunswick City | 112,446,339 | 1,077,292 | 1,077,292 | +1,192,552 |
| Old Bridge Township | 73,382,378 | 1,215,678 | 805,551 | 0 |
| Perth Amboy City | 99,955,544 | 3,372,905 | 3,372,905 | 0 |
| Piscataway Township | 86,250,688 | 0 | 10,000 | 0 |
| Plainsboro Township | 39,581,001 | 446,392 | 41,392 | 0 |
| South Amboy City | 23,174,709 | 90,307 | 88,735 | 0 |
| South River Borough | 22,665,711 | 0 | 110,244 | 0 |
| Spotswood Borough | not in the database | | | |
| Woodbridge Township | 205,649,521 | 3,324,662 | 3,319,662 | -5,817,009 |

- **Usable:** Carteret, Highland Park, Middlesex, Perth Amboy, Piscataway, South Amboy, South River and Woodbridge. Woodbridge’s levy differs because its budget year runs from July to June.
- **Usable with a note:** Old Bridge and Plainsboro, whose gaps are about $400,000 more than their grants, and New Brunswick, whose property tax is $1,192,552 more than its levy. The causes were not found.
- **Not usable:** Milltown (its property tax is exactly 2024’s levy, so the entry is probably the 2024 budget) and Spotswood (none).

## Entries copied from another town

These towns have the same entry as another, line for line, in the state’s own workbook. The levy shows whose it is: the town with a difference has the wrong entry.

| Year | Town | Same as | Levy difference |
| --- | --- | --- | ---: |
| 2020 | Chatham Borough | Chester Borough | -5,447,198 |
| 2020 | Chester Borough | Chatham Borough | 0 |
| 2025 | Port Republic City | Ventnor City | 0 |
| 2025 | Ventnor City | Port Republic City | -27,341,003 |
| 2025 | Lodi Borough | Maywood Borough | -8,793,952 |
| 2025 | Maywood Borough | Lodi Borough | 0 |
| 2025 | Cranbury Township | Helmetta Borough | 0 |
| 2025 | Helmetta Borough | Cranbury Township | +6,091,684 |
| 2025 | Deal Borough | Loch Arbour Village | -8,449,844 |
| 2025 | Loch Arbour Village | Deal Borough | 0 |

## Categories

How many budgets have a category within 1% of the whole budget, and the middle and largest differences as a share of the whole budget. Helmetta 2025 and Jamesburg 2024 are left out, as their entries are wrong.

| Side | Category | Within 1% | Middle | Largest |
| --- | --- | ---: | ---: | ---: |
| Revenues | Property tax | 20 of 21 | 0.0% | 5.7% |
| Revenues | Surplus | 20 of 21 | 0.0% | 3.1% |
| Revenues | State aid | 21 of 21 | 0.0% | 0.0% |
| Revenues | Grants | 18 of 21 | 0.0% | 12.4% |
| Revenues | Local and other revenue, with PILOTs | 17 of 21 | 0.0% | 12.4% |
| Appropriations | General government | 19 of 21 | 0.3% | 2.5% |
| Appropriations | Police, fire and EMS | 14 of 21 | 0.6% | 7.4% |
| Appropriations | Public works | 13 of 21 | 0.4% | 7.4% |
| Appropriations | Parks and recreation | 20 of 21 | 0.3% | 1.0% |
| Appropriations | Library | 20 of 21 | 0.0% | 1.3% |
| Appropriations | Insurance | 20 of 21 | 0.0% | 1.3% |
| Appropriations | Utilities | 14 of 21 | 0.0% | 5.6% |
| Appropriations | Pensions | 21 of 21 | 0.0% | 0.1% |
| Appropriations | Capital | 20 of 21 | 0.0% | 2.4% |
| Appropriations | Debt service | 21 of 21 | 0.0% | 0.1% |
| Appropriations | Reserve for uncollected taxes | 21 of 21 | 0.0% | 0.4% |
| Appropriations | Other | 13 of 21 | 0.6% | 5.7% |
