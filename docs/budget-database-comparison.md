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
| Berkeley Heights Township | 2024 | 31,116,236 | 0 | -1,869,611 | 1,869,611 |
| Berkeley Heights Township | 2025 | 30,535,150 | 0 | -159,840 | 159,840 |
| Berkeley Heights Township | 2026 | 34,771,365 | +199,998 | -1,273,316 | 1,273,316 |
| Bridgewater Township | 2025 | 51,528,534 | 0 | -2,464,992 | 979,760 |
| Bridgewater Township | 2026 | 54,903,723 | 0 | -404,300 | 404,300 |
| Chatham Borough | 2025 | 18,410,232 | 0 | -20,846 | 20,846 |
| Chatham Borough | 2026 | 19,064,516 | 0 | -6,487 | 6,487 |
| Chatham Township | 2024 | 19,430,175 | 0 | -327,710 | 327,710 |
| Chatham Township | 2025 | 20,925,032 | 0 | -1,520,930 | 1,520,930 |
| Chatham Township | 2026 | 21,318,940 | 0 | -277,722 | 277,722 |
| Cherry Hill Township | 2025 | 81,705,720 | 0 | -264,806 | 237,702 |
| Cherry Hill Township | 2026 | 84,388,987 | 0 | -271,782 | 244,678 |
| Collingswood Borough | 2026 | 22,297,540 | 0 | -120,781 | 120,781 |
| Cranbury Township | 2024 | 14,010,482 | 0 | 0 | 374,783 |
| Cranbury Township | 2025 | 14,096,480 | 0 | 0 | 1,910 |
| Cranford Township | 2025 | 48,243,383 | 0 | 0 | 109,474 |
| Cranford Township | 2026 | 51,315,979 | 0 | 0 | 780,370 |
| Dunellen Borough | 2025 | 11,043,715 | 0 | 0 | 0 |
| Dunellen Borough | 2026 | 11,676,642 | 0 | -2,579 | 2,579 |
| East Brunswick Township | 2025 | 81,469,456 | +386,861 | -201,599 | 201,599 |
| East Brunswick Township | 2026 | 89,410,072 | 0 | -64,464 | 64,464 |
| Edison Township | 2024 | 175,929,229 | 0 | -7,135,996 | 7,135,996 |
| Edison Township | 2025 | 175,549,333 | 0 | -2,256,604 | 2,256,604 |
| Edison Township | 2026 | 181,851,487 | -2,000 | -2,196,921 | 2,196,921 |
| Evesham Township | 2024 | 45,812,297 | 0 | -1,219,681 | 1,219,681 |
| Evesham Township | 2025 | 48,126,000 | 0 | 0 | 995,056 |
| Evesham Township | 2026 | 48,718,716 | 0 | 0 | 268,663 |
| Glen Ridge Borough | 2024 | 17,945,980 | 0 | -40,740 | 40,740 |
| Glen Ridge Borough | 2025 | 18,485,308 | 0 | -30,299 | 30,299 |
| Glen Ridge Borough | 2026 | 19,875,835 | 0 | -16,153 | 16,153 |
| Haddon Heights Borough | 2024 | 10,049,281 | 0 | -126,964 | 126,964 |
| Haddon Heights Borough | 2025 | 11,557,630 | 0 | -566,014 | 566,014 |
| Haddonfield Borough | 2024 | 27,219,602 | 0 | -5,902,728 | 5,902,728 |
| Haddonfield Borough | 2025 | 25,041,640 | 0 | -206,515 | 206,515 |
| Haddonfield Borough | 2026 | 25,005,957 | 0 | -1,043,058 | 1,043,058 |
| Harrison Township | 2024 | 14,676,306 | 0 | -60,034 | 60,034 |
| Harrison Township | 2025 | 14,590,331 | 0 | -110,784 | 110,784 |
| Harrison Township | 2026 | 14,394,738 | -13,289,938 | -79,714 | 79,714 |
| Helmetta Borough | 2025 | 2,686,255 | +11,410,225 | +11,410,225 | 114,313 |
| Jamesburg Borough | 2024 | 9,844,741 | -639,333 | +7,685,966 | 1,701,549 |
| Jamesburg Borough | 2026 | 9,834,607 | +58,921 | +58,921 | 34,297 |
| Livingston Township | 2025 | 69,255,671 | 0 | -3,880,366 | 3,880,366 |
| Livingston Township | 2026 | 68,995,066 | 0 | -144,084 | 144,084 |
| Madison Borough | 2025 | 38,161,664 | 0 | -267,824 | 267,824 |
| Madison Borough | 2026 | 37,647,681 | 0 | -219,702 | 219,702 |
| Maplewood Township | 2024 | 59,059,205 | +620,022 | -162,163 | 633,739 |
| Maplewood Township | 2025 | 59,588,373 | +621,065 | -227,873 | 459,993 |
| Medford Township | 2024 | 26,130,588 | 0 | -398,641 | 398,641 |
| Medford Township | 2025 | 26,426,723 | 0 | -1,109,846 | 919,821 |
| Medford Township | 2026 | 27,125,420 | 0 | 0 | 237,127 |
| Metuchen Borough | 2024 | 27,470,635 | 0 | -3,373,374 | 3,373,374 |
| Metuchen Borough | 2025 | 26,578,726 | 0 | -441,006 | 528,159 |
| Middlesex Borough | 2025 | 24,865,085 | 0 | -125,311 | 125,311 |
| Millburn Township | 2025 | 71,564,430 | 0 | -559,985 | 559,985 |
| Milltown Borough | 2025 | 12,527,551 | -86,928 | -86,928 | 267,180 |
| Milltown Borough | 2026 | 12,977,944 | 0 | 0 | 74,629 |
| Monroe Township | 2025 | 76,443,090 | 0 | -317,766 | 317,766 |
| Montclair Township | 2024 | 104,078,016 | 0 | -1,717,542 | 1,717,542 |
| Montclair Township | 2025 | 107,236,860 | +779,474 | -3,011,366 | 3,011,366 |
| Moorestown Township | 2025 | 30,161,386 | 0 | -116,071 | 122,050 |
| Moorestown Township | 2026 | 31,499,666 | 0 | -6,645 | 6,645 |
| Mount Laurel Township | 2024 | 49,742,048 | 0 | -555,646 | 555,646 |
| Mount Laurel Township | 2025 | 52,410,000 | 0 | -507,923 | 507,923 |
| Mount Laurel Township | 2026 | 55,062,766 | 0 | -338,555 | 338,555 |
| New Brunswick City | 2025 | 112,446,339 | 0 | -1,077,292 | 1,077,292 |
| New Providence Borough | 2025 | 26,573,376 | 0 | -13,421 | 297,372 |
| New Providence Borough | 2026 | 28,138,727 | 0 | -22,400 | 38,780 |
| North Brunswick Township | 2025 | 65,495,000 | 0 | -2,954,607 | 2,954,607 |
| North Brunswick Township | 2026 | 67,556,254 | 0 | -2,146,103 | 2,156,103 |
| Old Bridge Township | 2025 | 73,382,378 | 0 | -1,215,678 | 1,225,678 |
| Old Bridge Township | 2026 | 79,446,817 | 0 | -2,046,549 | 2,056,549 |
| Perth Amboy City | 2025 | 99,955,544 | 0 | -3,372,905 | 3,372,905 |
| Piscataway Township | 2026 | 98,666,034 | 0 | -497,542 | 497,542 |
| Plainsboro Township | 2025 | 39,581,001 | 0 | -446,392 | 446,392 |
| Princeton | 2025 | 77,982,417 | 0 | -64,747 | 64,747 |
| Princeton | 2026 | 84,909,338 | 0 | -96,956 | 96,956 |
| Sayreville Borough | 2025 | 80,049,893 | 0 | 0 | 2,088,009 |
| Scotch Plains Township | 2024 | 31,716,433 | 0 | -518,401 | 518,401 |
| Scotch Plains Township | 2025 | 34,656,950 | +300 | -1,012,200 | 1,012,500 |
| Scotch Plains Township | 2026 | 36,700,000 | 0 | 0 | 41,784 |
| South Amboy City | 2025 | 23,174,709 | 0 | -90,307 | 93,307 |
| South Orange Village | 2024 | 45,120,812 | 0 | -339,659 | 339,659 |
| South Orange Village | 2025 | 48,076,820 | 0 | -372,514 | 372,514 |
| South Orange Village | 2026 | 50,197,018 | 0 | -68,259 | 68,259 |
| South Plainfield Borough | 2024 | 41,078,701 | 0 | 0 | 216,145 |
| South Plainfield Borough | 2025 | 42,832,191 | 0 | 0 | 374,533 |
| South Plainfield Borough | 2026 | 44,773,847 | 0 | -209,777 | 209,777 |
| South River Borough | 2025 | 22,665,711 | 0 | 0 | 168,224 |
| Summit City | 2025 | 59,769,230 | 0 | -608,531 | 608,531 |
| Voorhees Township | 2024 | 51,535,000 | 0 | -1,650,486 | 1,650,486 |
| Voorhees Township | 2025 | 55,760,684 | 0 | -3,303,714 | 3,303,714 |
| Voorhees Township | 2026 | 58,345,792 | 0 | -3,275,551 | 3,275,551 |
| Washington Township | 2024 | 51,041,874 | 0 | -671,285 | 554,535 |
| Washington Township | 2025 | 50,454,069 | 0 | -502,393 | 502,393 |
| Washington Township | 2026 | 55,003,462 | 0 | -437,677 | 437,677 |
| West Windsor Township | 2025 | 53,465,919 | 0 | -7,356 | 7,356 |

Not in the database for that year: East Brunswick Township 2024, Jamesburg Borough 2025, Metuchen Borough 2026, Ridgewood Village 2025, South Brunswick Township 2025, South Brunswick Township 2026.

## Towns whose 2025 budget was not read

An entry balances if revenue less spending is nothing, or about the grants. Matching funds can make the gap a little larger. The last column is the entry’s property tax for the town and its library, less the same levy in the Abstract of Ratables: anything but 0 means the entry is for another period, or wrong.

| Town | Revenue | Revenue less spending | Grants in revenue | Levy difference |
| --- | ---: | ---: | ---: | ---: |
| Carteret Borough | 60,499,921 | 1,593,398 | 1,146,786 | 0 |
| Collingswood Borough | 22,947,973 | 807,272 | 993,200 | 0 |
| Highland Park Borough | 22,266,927 | 1,946,912 | 1,915,746 | 0 |
| Piscataway Township | 86,250,688 | 0 | 10,000 | 0 |
| Spotswood Borough | not in the database | | | |
| Westfield Town | 57,991,254 | 25,507 | 25,507 | 0 |
| Woodbridge Township | 205,649,521 | 3,324,662 | 3,319,662 | -5,817,009 |

- **Usable:** Carteret, Highland Park, Piscataway and Woodbridge. Woodbridge’s levy differs because its budget year runs from July to June.
- **Not usable:** Spotswood (none).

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
| Revenues | Property tax | 89 of 94 | 0.0% | 70.6% |
| Revenues | Surplus | 91 of 94 | 0.0% | 5.8% |
| Revenues | State aid | 93 of 94 | 0.0% | 3.8% |
| Revenues | Grants | 87 of 94 | 0.0% | 12.4% |
| Revenues | Local and other revenue, with PILOTs | 83 of 94 | 0.0% | 17.3% |
| Appropriations | General government | 81 of 94 | 0.2% | 2.5% |
| Appropriations | Police, fire and EMS | 64 of 94 | 0.4% | 15.8% |
| Appropriations | Public works | 65 of 94 | 0.2% | 8.8% |
| Appropriations | Parks and recreation | 89 of 94 | 0.0% | 1.6% |
| Appropriations | Library | 88 of 94 | 0.0% | 3.7% |
| Appropriations | Insurance | 88 of 94 | 0.0% | 3.4% |
| Appropriations | Utilities | 64 of 94 | 0.1% | 8.8% |
| Appropriations | Pensions | 93 of 94 | 0.0% | 1.1% |
| Appropriations | Capital | 91 of 94 | 0.0% | 2.4% |
| Appropriations | Debt service | 93 of 94 | 0.0% | 1.1% |
| Appropriations | Reserve for uncollected taxes | 94 of 94 | 0.0% | 0.4% |
| Appropriations | Other | 58 of 94 | 0.7% | 16.2% |
