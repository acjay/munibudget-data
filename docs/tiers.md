# Tiers and codes

## Two numbering schemes (important)
New Jersey agencies use two different 4-digit municipal codes that agree for some towns and differ for others:

* **DLGS code** (Dept. of Community Affairs, Division of Local Government Services): used in DLGS tables, the municipal budget/AFS workbooks (the "Muni Code" cell), and in the brief. Metuchen = 1210.
* **Taxation C/D code** (Division of Taxation): used in the Abstract of Ratables, equalization tables, Average Residential statistics. Metuchen = 1209.

`muni_code` in every tidy table is the **DLGS code**. `municipalities.csv` also carries `tax_cd_code` so Taxation files join. The brief's expected codes below were checked against `data/raw/dlgs/property_tax/22abstract.xls` and are correct as DLGS codes.

> Correction note: an earlier draft of this file (2026-12-15) called the brief's Metuchen/Monroe codes "wrong". That was a mistake: it compared against the Taxation C/D list, not the DLGS list.

## Tier 1
| Town | DLGS code | Taxation C/D code |
| --- | --- | --- |
| Metuchen Borough | 1210 | 1209 |
| Edison Township | 1205 | 1205 |
| Woodbridge Township | 1225 | 1225 |
| Highland Park Borough | 1207 | 1207 |
| South Plainfield Borough | 1222 | 1222 |
| Piscataway Township | 1217 | 1217 |



## Tiers 2-5 (from the brief; Tier 2 collected 2026-12-22, see report section 10; Tier 3 collected 2026-12-23, see report section 11; Tier 4 collected 2026-12-26; Tiers 5-6 not yet collected)

Tier 3 status (2026-12-26): every town has a file in `data/munibudget/`, and all 19 have their own 2025 budget in it, Westfield's as introduced. `docs/gaps.md`, G-53, says what the others lack.

Tier 4 status (2026-12-26): every town has a file, and 10 of the 11 have their own 2025 budget in it. `docs/gaps.md`, G-61, says what the others lack. Only the documents that their files use were collected, for 2024 to 2026.

Tier 3 documents (2026-12-23): 15 of 19 towns have town documents (1,697 files, about 7.2 GB): Westfield 2020, Cranford 2003, Summit 2018, Bridgewater 1806, Scotch Plains 2016 (3 files only), New Providence 2011, Livingston 0710, South Orange 0719, Glen Ridge 0708, Chatham Borough 1404, Chatham Township 1405 (budgets from search only), Madison 1417, Ridgewood 0251, Princeton 1114, West Windsor 1113. Not collected: Millburn 0712, Maplewood 0711, Montclair 0713 (site blocks), Berkeley Heights 2001 (site not identified); see gaps G-30 to G-39.

Tier 2 status: Tier 2 = the other 19 Middlesex County municipalities (DLGS codes 1201-1224 except Tier 1). Documents: 15 of 19 towns (899 files); no or few documents for Old Bridge, Perth Amboy, South River, Spotswood, South Amboy, Helmetta, Middlesex Borough, Monroe (see gaps G-22 to G-24).
| Tier | Definition (brief) | Count |
|---|---|---|
| 2 | Rest of Middlesex County: Carteret, Cranbury, Plainsboro, South Brunswick, East Brunswick, Monroe, Dunellen, Helmetta, Jamesburg, Old Bridge, Middlesex Borough, Milltown, New Brunswick, North Brunswick, Perth Amboy, Sayreville, South Amboy, South River, Spotswood | 19 |
| 3 | Affluent north-central peers: Westfield, Cranford, Summit, Bridgewater, Scotch Plains, New Providence, Berkeley Heights, Millburn, Livingston, Maplewood, South Orange, Montclair, Glen Ridge, Chatham Borough, Chatham Township, Madison, Ridgewood, Princeton, West Windsor | 19 |
| 4 | Suburban South Jersey: Haddonfield, Moorestown, Cherry Hill, Voorhees, Haddon Heights, Collingswood, Mount Laurel, Evesham, Medford, Harrison Township (Gloucester), Washington Township (Gloucester) | 11 |
| 6 | Shore / tourist rule below | 37 (by ACS rule) |
| 5 | All other municipalities | 564 - 6 - 19 - 19 - 11 - 37 = 472 |

`municipalities.csv` carries `tier` for Tier 1 only; Tiers 2-6 are not assigned in the data (towns with the same name in different counties - Washington, Harrison, Chatham - need a county check when this is done).

## Shore-town rule (Tier 6)
Rule from the brief: ACS housing units "for seasonal, recreational, or occasional use" (B25004_006) are more than 20% of all housing units (B25002_001), ACS 5-year 2020-2024. Computed by `scripts/23_tier6_rule.py` (all 564 towns with their share: `data/tidy/tier6_candidates.csv`). **The second clause of the rule - towns whose budget gets a large share of revenue from beach fees or similar tourist revenue - has not been applied** (needs a review of budgets); so this list is the ACS part only. Result: 37 towns.

| DLGS code | Town | County | Seasonal share of housing units |
|---|---|---|---|
| 1501 | Barnegat Light Borough | Ocean | 82.6% |
| 1517 | Long Beach Township | Ocean | 81.3% |
| 0501 | Avalon Borough | Cape May | 81.2% |
| 0510 | Stone Harbor Borough | Cape May | 80.5% |
| 1503 | Beach Haven Borough | Ocean | 79.4% |
| 1509 | Harvey Cedars Borough | Ocean | 77.2% |
| 0509 | Sea Isle City | Cape May | 75.7% |
| 1528 | Ship Bottom Borough | Ocean | 75.2% |
| 0507 | North Wildwood City | Cape May | 74.2% |
| 1531 | Surf City Borough | Ocean | 73.7% |
| 1310 | Deal Borough | Monmouth | 72.7% |
| 0503 | Cape May Point Borough | Cape May | 70.1% |
| 0513 | West Wildwood Borough | Cape May | 68.9% |
| 0508 | Ocean City City | Cape May | 66.3% |
| 0115 | Longport City | Atlantic | 66.0% |
| 1515 | Lavallette Borough | Ocean | 65.6% |
| 1527 | Seaside Park Borough | Ocean | 64.2% |
| 0515 | Wildwood Crest Borough | Cape May | 61.1% |
| 0116 | Margate City | Atlantic | 59.4% |
| 0103 | Brigantine City | Atlantic | 54.1% |
| 1519 | Mantoloking Borough | Ocean | 52.3% |
| 0514 | Wildwood City | Cape May | 51.8% |
| 1526 | Seaside Heights Borough | Ocean | 50.6% |
| 0502 | Cape May City | Cape May | 47.8% |
| 1301 | Allenhurst Borough | Monmouth | 46.8% |
| 1324 | Loch Arbour Village | Monmouth | 45.9% |
| 0512 | West Cape May Borough | Cape May | 43.5% |
| 1502 | Bay Head Borough | Ocean | 39.0% |
| 0122 | Ventnor City | Atlantic | 37.5% |
| 1521 | Ocean Gate Borough | Ocean | 35.8% |
| 1348 | Spring Lake Borough | Monmouth | 29.9% |
| 1525 | Point Pleasant Beach Borough | Ocean | 28.1% |
| 0505 | Lower Township | Cape May | 27.9% |
| 1307 | Bradley Beach Borough | Monmouth | 25.5% |
| 1344 | Sea Girt Borough | Monmouth | 25.2% |
| 0516 | Woodbine Borough | Cape May | 23.2% |
| 1347 | Lake Como Borough | Monmouth | 21.9% |
