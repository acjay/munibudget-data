# Town status and roadmap

> 🤖 **Agent-written.** This document was written by an AI agent.

Where each of New Jersey's 564 towns stands. `scripts/76_town_status.py` writes this page, from the towns' files and the plan in `data/manual/town_roadmap.csv`, so change those rather than this page. What each town lacks, and why, is in `docs/gaps.md`.

## Status

| Status | Towns | Meaning |
| --- | ---: | --- |
| Complete | 344 | Its file has a budget by line, and debt and year-end surplus from its own documents. |
| Partial | 42 | Its file has some of those three. |
| Statewide figures only | 50 | Its file has the taxes, property values, population and schools that statewide sources give. |
| Not started | 128 | It has no file yet. |

## Roadmap

The towns that still need work are added 30 at a time, the easiest first. In each group, the towns that already have a file come first. A town can move to another group once its documents are opened. The groups come from a survey of the towns' websites in December 2026, by a program that opened a few pages of each. Where it found no budget, one may still be there.

| Group | Towns | Meaning |
| --- | ---: | --- |
| text | 237 | Its latest budget is online as text, and nothing known makes it unusual. |
| scan | 110 | Its budget needs more processing: it is a scan or a workbook, or is behind a document portal or viewer. |
| reconcile | 28 | Its budget is online, but figures from different sources disagree, or its budget is unusual. |
| by hand | 128 | Its website refuses scripts, or no recent budget was found on it, so a person may have to help. |

| Batch | Group | Done | Towns |
| ---: | --- | ---: | --- |
| 1 | text | 25 of 30 | Pleasantville City, Haworth Borough, Rockleigh Borough, Teterboro Borough, Lindenwold Borough, Tavistock Borough, Avalon Borough, Cape May City, Lower Township, Ocean City, Upper Township, Wildwood City, Wildwood Crest Borough, Woodbine Borough, Bridgeton City, Commercial Township, Essex Fells Borough, Orange City, Stockton Borough, Belmar Borough, Little Silver Borough, Rumson Borough, Sea Girt Borough, Lake Como Borough, Spring Lake Borough, Mendham Township, Berkeley Township, Lavallette Borough, Bernardsville Borough, Millstone Borough |
| 2 | text | 26 of 30 | Absecon City, Linwood City, Northfield City, Port Republic City, Somers Point City, Allendale Borough, Carlstadt Borough, Cliffside Park Borough, Cresskill Borough, Englewood City, Fort Lee Borough, Garfield City, Glen Rock Borough, Hasbrouck Heights Borough, Little Ferry Borough, Lyndhurst Township, Mahwah Township, Midland Park Borough, Moonachie Borough, Northvale Borough, Palisades Park Borough, Paramus Borough, Ramsey Borough, Ridgefield Borough, River Edge Borough, River Vale Township, Seaside Park Borough, Prospect Park Borough, Rocky Hill Borough, Andover Borough |
| 3 | text | 26 of 30 | Rochelle Park Township, Rutherford Borough, Saddle River Borough, Tenafly Borough, Wallington Borough, Westwood Borough, Edgewater Park Township, Florence Township, Mansfield Township, Maple Shade Township, New Hanover Township, North Hanover Township, Palmyra Borough, Pemberton Borough, Shamong Township, Southampton Township, Woodland Township, Barrington Borough, Berlin Borough, Berlin Township, Chesilhurst Borough, Gibbsboro Borough, Laurel Springs Borough, Somerdale Borough, Winslow Township, Dennis Township, Middle Township, Downe Township, Vineland City, Bloomfield Township |
| 4 | text | 30 of 30 | Nutley Township, Verona Township, West Caldwell Township, Clayton Borough, Deptford Township, East Greenwich Township, Franklin Township, Paulsboro Borough, Westville Borough, Woodbury City, Woodbury Heights Borough, Kearny Town, Secaucus Town, Union City, Alexandria Township, East Amwell Township, Frenchtown Borough, Holland Township, Lambertville City, Lebanon Township, Lawrence Township, Pennington Borough, Brielle Borough, Colts Neck Township, Englishtown Borough, Farmingdale Borough, Howell Township, Manalapan Township, Marlboro Township, Matawan Borough |
| 5 | text | 27 of 30 | Aberdeen Township, Hazlet Township, Red Bank Borough, Roosevelt Borough, Shrewsbury Borough, Shrewsbury Township, West Long Branch Borough, Boonton Town, Boonton Township, Butler Borough, Chester Borough, Florham Park Borough, Kinnelon Borough, Lincoln Park Borough, Montville Township, Morris Township, Long Hill Township, Pequannock Township, Riverdale Borough, Roxbury Township, Washington Township, Beachwood Borough, Island Heights Borough, Jackson Township, Little Egg Harbor Township, Manchester Township, Ocean Township, Plumsted Township, Point Pleasant Borough, South Toms River Borough |
| 6 | text | 30 of 30 | Stafford Township, Tuckerton Borough, Bloomingdale Borough, North Haledon Borough, Pompton Lakes Borough, West Milford Township, Mannington Township, Pilesgrove Township, Pittsgrove Township, Woodstown Borough, Manville Borough, Raritan Borough, South Bound Brook Borough, Watchung Borough, Branchville Borough, Byram Township, Frankford Township, Franklin Borough, Hamburg Borough, Hardyston Township, Newton Town, Ogdensburg Borough, Sparta Township, Stanhope Borough, Sussex Borough, Vernon Township, Wantage Township, Clark Township, Fanwood Borough, Kenilworth Borough |
| 7 | text | 25 of 30 | Egg Harbor Township, Folsom Borough, Mullica Township, Weymouth Township, Elmwood Park Borough, Emerson Borough, Norwood Borough, Park Ridge Borough, Teaneck Township, Burlington Township, Cinnaminson Township, Delanco Township, Delran Township, Medford Lakes Borough, Clementon Borough, Hi-Nella Borough, Millville City, North Caldwell Borough, Roseland Borough, National Park Borough, South Harrison Township, Mountainside Borough, Plainfield City, Winfield Township, Allamuchy Township, Hope Township, Phillipsburg Town, Pohatcong Township, Washington Township, White Township |
| 8 | text, scan | 22 of 30 | Atlantic City, Longport Borough, Franklin Lakes Borough, Woolwich Township, Flemington Borough, Hampton Borough, Kingwood Township, Union Township, West Amwell Township, Robbinsville Township, Highlands Borough, Keansburg Borough, Dover Town, Harding Township, Mendham Borough, Morris Plains Borough, Wharton Borough, Barnegat Township, Haledon Borough, Totowa Borough, Wayne Township, Elsinboro Township, Bernards Township, Lafayette Township, Stillwater Township, Springfield Township, Alpha Borough, Hardwick Township, Harmony Township, Independence Township |
| 9 | scan | 27 of 30 | Buena Vista Township, Hamilton Township, Hammonton Town, Bergenfield Borough, East Rutherford Borough, Fair Lawn Borough, Hackensack City, Hillsdale Borough, Ho-Ho-Kus Borough, Maywood Borough, New Milford Borough, North Arlington Borough, Oakland Borough, Oradell Borough, Upper Saddle River Borough, Waldwick Borough, Wood-Ridge Borough, Wyckoff Township, Bordentown City, Washington Township, Wrightstown Borough, North Wildwood City, Sea Isle City, Stone Harbor Borough, East Newark Borough, Allenhurst Borough, Asbury Park City, Sea Bright Borough, Chester Township, Mountain Lakes Borough |
| 10 | scan | 21 of 30 | Bordentown Township, Hainesport Township, Lumberton Township, Pemberton Township, Riverside Township, Riverton Borough, Tabernacle Township, Bellmawr Borough, Brooklawn Borough, Pine Hill Borough, Stratford Borough, Fairfield Township, Glassboro Borough, Mantua Township, Newfield Borough, Swedesboro Borough, Wenonah Borough, North Bergen Township, Bethlehem Township, Clinton Town, Glen Gardner Borough, Lebanon Borough, Raritan Township, Ewing Township, Hightstown Borough, Hopewell Township, Allentown Borough, Atlantic Highlands Borough, Eatontown Borough, Holmdel Township |
| 11 | scan | 21 of 30 | Interlaken Borough, Neptune City Borough, Oceanport Borough, Union Beach Borough, Wall Township, East Hanover Township, Hanover Township, Jefferson Township, Mine Hill Township, Morristown Town, Mount Arlington Borough, Mount Olive Township, Parsippany-Troy Hills Township, Randolph Township, Rockaway Borough, Rockaway Township, Lacey Township, Lakehurst Borough, Wanaque Borough, Alloway Township, Elmer Borough, Bound Brook Borough, Branchburg Township, Warren Township, Andover Township, Fredon Township, Hopatcong Borough, Garwood Borough, Linden City, Roselle Borough |
| 12 | scan, reconcile | 0 of 30 | Brigantine City, Margate City, Ventnor City, Closter Borough, Edgewater Borough, Lodi Borough, Ridgefield Park Village, Pennsauken Township, Clinton Township, Milford Borough, Bradley Beach Borough, Barnegat Light Borough, Harvey Cedars Borough, Long Beach Township, Mantoloking Borough, Surf City Borough, Oldmans Township, Penns Grove Borough, Pennsville Township, Salem City, Green Township, Hampton Township, Roselle Park Borough, Union Township, Blairstown Township, Franklin Township, Hackettstown Town, Knowlton Township, Mansfield Township, Washington Borough |
| 13 | reconcile, by hand | 3 of 30 | Corbin City, Alpine Borough, Englewood Cliffs Borough, Fieldsboro Borough, Audubon Park Borough, Gloucester City, Waterford Township, Cape May Point Borough, West Cape May Borough, West Wildwood Borough, Shiloh Borough, Irvington Township, Newark City, West Orange Township, Bayonne City, Guttenberg Town, Harrison Town, West New York Town, Bloomsbury Borough, Readington Township, Hamilton Township, Carteret Borough, Highland Park Borough, Old Bridge Township, Spring Lake Heights Borough, Upper Freehold Township, Netcong Borough, Hawthorne Borough, Peapack-Gladstone Borough, Hillside Township |
| 14 | by hand | 0 of 30 | Buena Borough, Egg Harbor City, Estell Manor City, Galloway Township, Bogota Borough, Demarest Borough, Dumont Borough, Fairview Borough, Harrington Park Borough, Leonia Borough, Montvale Borough, Perth Amboy City, South River Borough, Spotswood Borough, Woodbridge Township, Avon-by-the-Sea Borough, Deal Borough, Fair Haven Borough, Loch Arbour Village, Long Branch City, Manasquan Borough, Monmouth Beach Borough, Neptune Township, Bay Head Borough, Beach Haven Borough, Ocean Gate Borough, Point Pleasant Beach Borough, Seaside Heights Borough, Ship Bottom Borough, Walpack Township |
| 15 | by hand | 0 of 30 | Old Tappan Borough, Saddle Brook Township, South Hackensack Township, Washington Township, Woodcliff Lake Borough, Bass River Township, Beverly City, Burlington City, Chesterfield Township, Eastampton Township, Mount Holly Township, Springfield Township, Westampton Township, Willingboro Township, Audubon Borough, Gloucester Township, Haddon Township, Lawnside Borough, Magnolia Borough, Merchantville Borough, Mount Ephraim Borough, Oaklyn Borough, Runnemede Borough, Woodlynne Borough, Deerfield Township, Fairfield Township, Greenwich Township, Hopewell Township, Lawrence Township, Maurice River Township |
| 16 | by hand | 0 of 30 | Stow Creek Township, Upper Deerfield Township, Belleville Township, Caldwell Borough, Cedar Grove Township, Elk Township, Greenwich Township, Logan Township, Monroe Township, Pitman Borough, West Deptford Township, Hoboken City, Weehawken Township, Califon Borough, Delaware Township, Franklin Township, High Bridge Borough, Tewksbury Township, East Windsor Township, Hopewell Borough, Freehold Borough, Freehold Township, Keyport Borough, Millstone Township, Tinton Falls Borough, Ocean Township, Denville Township, Victory Gardens Borough, Eagleswood Township, Pine Beach Borough |
| 17 | by hand | 0 of 23 | Little Falls Township, Ringwood Borough, Woodland Park Borough, Lower Alloways Creek Township, Quinton Township, Carneys Point Township, Upper Pittsgrove Township, Bedminster Township, Far Hills Borough, Green Brook Township, Hillsborough Township, Montgomery Township, North Plainfield Borough, Somerville Borough, Montague Township, Sandyston Township, Rahway City, Belvidere Town, Frelinghuysen Township, Greenwich Township, Liberty Township, Lopatcong Township, Oxford Township |

## Every town

### Atlantic County

| Town | Status | Budgets | Debt | Surplus | Batch | Group | Website | Notes |
| --- | --- | --- | --- | --- | ---: | --- | --- | --- |
| Absecon City (0101) | Complete | 2024, 2025 | 2025 | 2025 | 2 | text | [Page](https://abseconnj.gov/finance/) |  |
| Atlantic City (0102) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 8 | scan | [Page](https://www.acnj.gov/) |  |
| Brigantine City (0103) | Statewide figures only |  |  |  | 12 | reconcile | [Page](https://brigantinebeach.org/municipal/departments/finance/budget/) | For 2025, the state database has $26,556,936 of property tax for the town, and the levy is $25,556,936; Its own budget raises some school tax |
| Buena Borough (0104) | Not started |  |  |  | 14 | by hand | [Page](https://www.buenaboro.gov/budget) | No recent budget was found on its website |
| Buena Vista Township (0105) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 9 | scan | [Page](https://buenavistanj.com/departments/finance/financial-statements-and-budgets/) | Its budget page was found, but the file could not be opened automatically |
| Corbin City (0106) | Statewide figures only |  |  |  | 13 | by hand |  | No recent budget was found on its website |
| Egg Harbor City (0107) | Not started |  |  |  | 14 | by hand | [Page](https://www.eggharborcity.org/finance) | No recent budget was found on its website |
| Egg Harbor Township (0108) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 7 | text | [Page](https://www.ehtnj.gov/departments/finance/audits_budgets_financial_statements.php) |  |
| Estell Manor City (0109) | Not started |  |  |  | 14 | by hand | [Page](http://www.estellmanor.org/) | No recent budget was found on its website |
| Folsom Borough (0110) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 7 | text | [Page](https://folsomborough.com/government/budgets.asp) |  |
| Galloway Township (0111) | Not started |  |  |  | 14 | by hand | [Page](https://www.gtnj.org/) | No recent budget was found on its website |
| Hamilton Township (0112) | Statewide figures only |  |  |  | 9 | scan | [Page](https://www.ecode360.com/documents/pub/HA0315/Budgets/?subCategory=Bill+List) | Its documents are in a separate document portal |
| Hammonton Town (0113) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 9 | scan | [Page](https://www.townofhammonton.org/budget-financials/) |  |
| Linwood City (0114) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 2 | text | [Page](http://www.linwoodcity.org/government/reports.asp) |  |
| Longport Borough (0115) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 8 | scan | [Page](https://www.longportnj.gov/) |  |
| Margate City (0116) | Statewide figures only |  |  |  | 12 | reconcile | [Page](https://www.margate-nj.com/1330/Municipal-Budgets) | Its own budget raises some school tax |
| Mullica Township (0117) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 7 | text | [Page](https://www.mullicatownship.org/departments/revenue-finance/chief-financial-officer/) |  |
| Northfield City (0118) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 2 | text | [Page](https://www.cityofnorthfield.org/government/budgets.asp) |  |
| Pleasantville City (0119) | Complete | 2024, 2026 | 2025 | 2025 | 1 | text | [Page](https://www.pleasantville-nj.org/government/budgets-audits.asp) | Done but for its 2025 budget, which is not on its website |
| Port Republic City (0120) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 2 | text | [Page](https://www.portrepublicnj.org/government/financial/) |  |
| Somers Point City (0121) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 2 | text | [Page](https://www.somerspointgov.org/mainpages/adopted_budgets.asp) |  |
| Ventnor City (0122) | Statewide figures only |  |  |  | 12 | reconcile | [Page](https://www.ventnorcity.org/departments/Finance/municipal-budgets) | For 2025, the state database has $895,358 of property tax for the town, and the levy is $28,236,361; Its own budget raises some school tax |
| Weymouth Township (0123) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 7 | text | [Page](https://www.weymouthnj.org/township_offices/finance_office/budgets.php) |  |

### Bergen County

| Town | Status | Budgets | Debt | Surplus | Batch | Group | Website | Notes |
| --- | --- | --- | --- | --- | ---: | --- | --- | --- |
| Allendale Borough (0201) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 2 | text | [Page](https://www.allendalenj.gov/your-government/budget-and-finance/budget/) |  |
| Alpine Borough (0202) | Statewide figures only |  |  |  | 13 | by hand | [Page](https://www.alpinenj.gov/) | No recent budget was found on its website |
| Bergenfield Borough (0203) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 9 | scan | [Page](https://bergenfieldnj.gov/documents/finance/) | Its budget page was found, but the file could not be opened automatically |
| Bogota Borough (0204) | Not started |  |  |  | 14 | by hand | [Page](https://www.bogotanj.gov/boro-finances) | No recent budget was found on its website |
| Carlstadt Borough (0205) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 2 | text | [Page](https://www.carlstadtnj.us/) |  |
| Cliffside Park Borough (0206) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 2 | text | [Page](https://www.cliffsideparknj.gov/mayor_and_council/annual_borough_budgets_financial_statements_audits.php) |  |
| Closter Borough (0207) | Not started |  |  |  | 12 | scan | [Page](https://boroughofclosternj.sites.thrillshare.com/documents/budgets%2C-audits%2C-and-statements/introduced-budgets/565189) | Only an introduced budget was found for 2025 |
| Cresskill Borough (0208) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 2 | text | [Page](https://www.cresskillboro.com/index.php/government/budgets/2024-2) |  |
| Demarest Borough (0209) | Not started |  |  |  | 14 | by hand | [Page](http://www.demarestnj.net/) | Its website was not found or did not answer |
| Dumont Borough (0210) | Not started |  |  |  | 14 | by hand | [Page](https://www.dumontnj.gov/) | No recent budget was found on its website |
| Elmwood Park Borough (0211) | Complete | 2026 | 2024 | 2024 | 7 | text | [Page](https://www.elmwoodparknj.us/elmwood-park-municipal-budgets) |  |
| East Rutherford Borough (0212) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 9 | scan | [Page](https://www.eastrutherfordnj.net/Archive.aspx?AMID=40) |  |
| Edgewater Borough (0213) | Not started |  |  |  | 12 | reconcile | [Page](https://www.edgewaternj.org/208/Finance) | For 2025, the state database has $28,698,392 of property tax for the town, and the levy is $28,394,650 |
| Emerson Borough (0214) | Partial | 2024, 2025, 2026 |  |  | 7 | text | [Page](https://emersonnj.gov/index.asp?SEC=173522C8-8ABB-4581-B19A-22698FCFA6F7&DE=066B8C0B-3E64-48F8-BC21-3B6D670C80D0) |  |
| Englewood City (0215) | Complete | 2024, 2025 | 2024 | 2025 | 2 | text | [Page](https://cityofenglewood.org/Archive.aspx?AMID=37) |  |
| Englewood Cliffs Borough (0216) | Statewide figures only |  |  |  | 13 | by hand | [Page](https://englewoodcliffsnj.org/departments/finance.php) | No recent budget was found on its website |
| Fair Lawn Borough (0217) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 9 | scan | [Page](https://www.fairlawn.org/index.asp?SEC=C3E1F817-030A-490F-B830-108FCEA4186E) |  |
| Fairview Borough (0218) | Not started |  |  |  | 14 | by hand | [Page](https://www.fairviewborough.com/) | Its website refuses scripts |
| Fort Lee Borough (0219) | Partial | 2024, 2025, 2026 |  | 2025 | 2 | text | [Page](https://www.fortleenj.org/DocumentCenter/Index/118) | No debt statement was found |
| Franklin Lakes Borough (0220) | Statewide figures only |  |  |  | 8 | scan | [Page](https://portal.laserfiche.com/Portal/Browse.aspx?id=170977&repo=r-5d2b351c) | Its document portal refuses scripts; its files have to be saved by hand (issue 92) |
| Garfield City (0221) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 2 | text | [Page](https://www.garfieldnj.org/) |  |
| Glen Rock Borough (0222) | Partial | 2025 | 2025 |  | 2 | text | [Page](https://glenrocknj.net/government/documents/forms-documents/financial-documents/2024) | No financial statement or audit was found |
| Hackensack City (0223) | Complete | 2025, 2026 | 2025 | 2025 | 9 | scan | [Page](https://www.hackensack.org/finance/) |  |
| Harrington Park Borough (0224) | Not started |  |  |  | 14 | by hand | [Page](https://www.harringtonparknj.gov/government/budgets) | No recent budget was found on its website |
| Hasbrouck Heights Borough (0225) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 2 | text | [Page](https://hasbrouck-heightsnj.org/pages/budgets-and-financials) |  |
| Haworth Borough (0226) | Partial | 2024, 2025, 2026 |  | 2025 | 1 | text | [Page](https://haworthnj.org/index.asp?SEC=2B879FB4-E441-44D9-B812-4A865F79B426&DE=FE2B255B-2DCE-4D44-9088-CD2598148020) | Done but for its debt statement, which was not found |
| Hillsdale Borough (0227) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 9 | scan | [Page](https://www.hillsdalenj.org/budgetreports) |  |
| Ho-Ho-Kus Borough (0228) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 9 | scan | [Page](https://www.hhkborough.com/1422/Budgets) |  |
| Leonia Borough (0229) | Not started |  |  |  | 14 | by hand | [Page](https://www.leonianj.gov/) | Its website refuses scripts |
| Little Ferry Borough (0230) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 2 | text | [Page](https://littleferrynj.org/departments-boards/finance/financial-documents/2025-financial-documents) |  |
| Lodi Borough (0231) | Not started |  |  |  | 12 | reconcile | [Page](https://www.lodi-nj.org/p/budgets) | For 2025, the state database has $14,009,290 of property tax for the town, and the levy is $22,314,398 |
| Lyndhurst Township (0232) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 2 | text | [Page](https://www.lyndhurstnj.org/) |  |
| Mahwah Township (0233) | Complete | 2025, 2026 | 2025 | 2025 | 2 | text | [Page](https://www.mahwahtwp.org/177/Budgets-Reports-Statements) |  |
| Maywood Borough (0234) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 9 | scan | [Page](https://www.maywoodnj.com/index.asp?SEC=1A08A386-9370-4C64-9B37-BA070BB4C65D) |  |
| Midland Park Borough (0235) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 2 | text | [Page](https://www.midlandparknj.gov/1271/Finance-Documents) |  |
| Montvale Borough (0236) | Not started |  |  |  | 14 | by hand | [Page](https://www.montvalenj.gov/your-government/budget-and-financial-documents/) | Its website refuses scripts |
| Moonachie Borough (0237) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 2 | text | [Page](https://www.moonachie.us/222/Forms-Applications) |  |
| New Milford Borough (0238) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 9 | scan | [Page](https://www.newmilfordnj.gov/page/budgets-tax-records) | Its budget page was found, but the file could not be opened automatically |
| North Arlington Borough (0239) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 9 | scan | [Page](https://www.northarlington.org/) |  |
| Northvale Borough (0240) | Partial | 2024, 2025, 2026 |  | 2025 | 2 | text | [Page](https://www.boroughofnorthvale.com/financial) | No debt statement was found |
| Norwood Borough (0241) | Partial | 2024, 2025, 2026 | 2024 |  | 7 | text | [Page](https://boroughnorwoodnj.sites.thrillshare.com/documents/departments/finance-and-tax/budgets/25498030) |  |
| Oakland Borough (0242) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 9 | scan | [Page](https://www.oakland-nj.gov/1249/Budgets) |  |
| Old Tappan Borough (0243) | Not started |  |  |  | 15 | by hand | [Page](https://oldtappan.net/departments/tax) | No recent budget was found on its website |
| Oradell Borough (0244) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 9 | scan | [Page](https://www.oradell.org/1320/Budgets-Audits) |  |
| Palisades Park Borough (0245) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 2 | text | [Page](https://palisadesparknj.org/government/municipal-budgets/) |  |
| Paramus Borough (0246) | Complete | 2024, 2025, 2026 | 2024 | 2024 | 2 | text | [Page](https://www.paramusborough.gov/Archive.aspx?AMID=36) |  |
| Park Ridge Borough (0247) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 7 | text | [Page](https://www.parkridgeboro.com/forms-documents/forms/financial-documents/2026) | Its website began to show a bot check; its files have to be saved by hand (issue 88) |
| Ramsey Borough (0248) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 2 | text | [Page](https://www.ramseynj.com/Archive.aspx?AMID=40) |  |
| Ridgefield Borough (0249) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 2 | text | [Page](https://www.ridgefieldnj.gov/index.asp?SEC=C2B694E1-C17B-4063-B21C-0E04497F0CB4) |  |
| Ridgefield Park Village (0250) | Not started |  |  |  | 12 | scan | [Page](https://www.ridgefieldpark.org/Archive.aspx?AMID=42) | No 2025 budget was found, only 2026 |
| Ridgewood Village (0251) | Complete | 2025 | 2025 | 2025 |  |  |  |  |
| River Edge Borough (0252) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 2 | text | [Page](https://www.riveredgenj.org/departments/Finance/Budgets) |  |
| River Vale Township (0253) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 2 | text | [Page](https://www.rivervalenj.org/documents/government/departments/finance-%2F-budget/municipal-budgets/559033) |  |
| Rochelle Park Township (0254) | Partial | 2024, 2025, 2026 |  | 2025 | 3 | text | [Page](https://www.rochelleparknj.gov/departments/Finance) | No debt statement was found |
| Rockleigh Borough (0255) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 1 | text | [Page](https://www.rockleighnj.org/) |  |
| Rutherford Borough (0256) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 3 | text | [Page](https://www.rutherfordboronj.com/government/budgets/2024) |  |
| Saddle Brook Township (0257) | Not started |  |  |  | 15 | by hand |  | Its website was not found or did not answer |
| Saddle River Borough (0258) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 3 | text | [Page](https://saddleriver.gov/budget) |  |
| South Hackensack Township (0259) | Not started |  |  |  | 15 | by hand | [Page](https://www.southhackensacknj.org/) | No recent budget was found on its website |
| Teaneck Township (0260) | Complete | 2024, 2025 | 2025 | 2025 | 7 | text | [Page](https://www.teanecknj.gov/our-government/budget-documents/budget/) |  |
| Tenafly Borough (0261) | Complete | 2024, 2025 | 2025 | 2025 | 3 | text | [Page](https://www.tenaflynj.gov/Archive.aspx?AMID=36) |  |
| Teterboro Borough (0262) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 1 | text | [Page](https://www.teterboronj.org/government/financial-documents/budgets) |  |
| Upper Saddle River Borough (0263) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 9 | scan | [Page](https://www.usrtoday.org/Archive.aspx?AMID=38) |  |
| Waldwick Borough (0264) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 9 | scan | [Page](https://www.waldwicknj.gov/departments/budgetfinance/financialstatements) |  |
| Wallington Borough (0265) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 3 | text | [Page](https://www.wallingtonnj.org/1512/Financial-Reports) |  |
| Washington Township (0266) | Not started |  |  |  | 15 | by hand | [Page](https://www.twpofwashington.us/page/tax-finance) | No recent budget was found on its website |
| Westwood Borough (0267) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 3 | text | [Page](https://www.westwoodnj.gov/Archive.aspx?AMID=41) |  |
| Woodcliff Lake Borough (0268) | Not started |  |  |  | 15 | by hand | [Page](http://www.wclnj.com/) | Its website refuses scripts |
| Wood-Ridge Borough (0269) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 9 | scan | [Page](https://www.woodridgenj.gov/) |  |
| Wyckoff Township (0270) | Complete | 2025, 2026 | 2025 | 2025 | 9 | scan | [Page](https://www.wyckoffnj.gov/municipal-records/pages/municipal-budget-adverts) |  |

### Burlington County

| Town | Status | Budgets | Debt | Surplus | Batch | Group | Website | Notes |
| --- | --- | --- | --- | --- | ---: | --- | --- | --- |
| Bass River Township (0301) | Not started |  |  |  | 15 | by hand | [Page](https://bassriver-nj.org/) | No recent budget was found on its website |
| Beverly City (0302) | Not started |  |  |  | 15 | by hand | [Page](https://thecityofbeverly.com/) | No recent budget was found on its website |
| Bordentown City (0303) | Statewide figures only |  |  |  | 9 | scan | [Page](https://ecode360.com/BO1079/documents/Municipal_Financial_Documents) | Its documents are in a separate document portal |
| Bordentown Township (0304) | Partial | 2026 |  |  | 10 | scan | [Page](https://www.bordentowntownship.com/article/2783213) | Its budget page was found, but the file could not be opened automatically |
| Burlington City (0305) | Not started |  |  |  | 15 | by hand | [Page](https://www.burlingtonnj.us/finance/) | No recent budget was found on its website |
| Burlington Township (0306) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 7 | text | [Page](https://twp.burlington.nj.us/content/84/193/default.aspx) |  |
| Chesterfield Township (0307) | Not started |  |  |  | 15 | by hand | [Page](http://www.chesterfieldtwp.com/) | No recent budget was found on its website |
| Cinnaminson Township (0308) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 7 | text | [Page](https://cinnaminsonnj.org/budgets/) |  |
| Delanco Township (0309) | Complete | 2026 | 2025 | 2025 | 7 | text | [Page](https://nj-delancotownship.civicplus.com/1200/Finance-Documents) |  |
| Delran Township (0310) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 7 | text | [Page](https://delrantownship.org/document-category/financial/) |  |
| Eastampton Township (0311) | Not started |  |  |  | 15 | by hand | [Page](https://www.eastampton.com/) | Its website refuses scripts |
| Edgewater Park Township (0312) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 3 | text | [Page](https://edgewaterpark-nj.com/content/163/336/426.aspx) |  |
| Evesham Township (0313) | Complete | 2024, 2025, 2026 | 2025 | 2025 |  |  |  |  |
| Fieldsboro Borough (0314) | Statewide figures only |  |  |  | 13 | by hand |  | Its website refuses scripts |
| Florence Township (0315) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 3 | text | [Page](https://florence-nj.gov/departments/finance/budgets/) |  |
| Hainesport Township (0316) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 10 | scan | [Page](https://www.hainesporttownship.com/253/Budget-DocumentsRFQ-StatementsReports) |  |
| Lumberton Township (0317) | Statewide figures only |  |  |  | 10 | scan | [Page](https://ecode360.com/LU1362/documents/Budgets) | Its documents are in a separate document portal |
| Mansfield Township (0318) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 3 | text | [Page](https://www.mansfieldtwp.com/227/Budgets) |  |
| Maple Shade Township (0319) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 3 | text | [Page](https://mapleshade.com/finance-office/) |  |
| Medford Township (0320) | Complete | 2024, 2025, 2026 | 2025 | 2025 |  |  |  |  |
| Medford Lakes Borough (0321) | Complete | 2024 | 2025 | 2025 | 7 | text | [Page](https://www.medfordlakes.com/Archive.aspx?AMID=36) |  |
| Moorestown Township (0322) | Complete | 2025, 2026 | 2025 | 2025 |  |  |  |  |
| Mount Holly Township (0323) | Not started |  |  |  | 15 | by hand | [Page](https://twp.mountholly.nj.us/) | No recent budget was found on its website |
| Mount Laurel Township (0324) | Complete | 2024, 2025, 2026 | 2025 | 2025 |  |  |  |  |
| New Hanover Township (0325) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 3 | text | [Page](https://www.newhanovertwp.com/finance) |  |
| North Hanover Township (0326) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 3 | text | [Page](https://northhanovertwp.com/government/budgets-financial-reports/2021-2030-financial-reports/2024-financial-reports) |  |
| Palmyra Borough (0327) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 3 | text | [Page](https://boroughofpalmyra.com/departments/finance/finance_documents.php) |  |
| Pemberton Borough (0328) | Partial | 2025 |  |  | 3 | text | [Page](https://www.pembertonborough.us/budgets.html) | No debt statement or audit was found |
| Pemberton Township (0329) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 10 | scan | [Page](https://www.pemberton-twp.com/government/township_financials/index.php) | Its budget page was found, but the file could not be opened automatically |
| Riverside Township (0330) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 10 | scan | [Page](https://riversidetwp.org/annual-budgets/) |  |
| Riverton Borough (0331) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 10 | scan | [Page](https://riverton-nj.com/finance/) |  |
| Shamong Township (0332) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 3 | text | [Page](https://www.shamong.net/department_contacts__hours/finance/index.php) |  |
| Southampton Township (0333) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 3 | text | [Page](https://www.southamptonnj.org/government/finance.php) |  |
| Springfield Township (0334) | Not started |  |  |  | 15 | by hand | [Page](https://www.springfieldtownshipnj.org/budget) | No recent budget was found on its website |
| Tabernacle Township (0335) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 10 | scan | [Page](https://www.tabernacle-nj.gov/municipal_budget/index.php) |  |
| Washington Township (0336) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 9 | scan | [Page](https://wtbcnj.org/financial-documents/) |  |
| Westampton Township (0337) | Not started |  |  |  | 15 | by hand | [Page](https://www.westamptonnj.gov/1297/Financial-Documents) | No recent budget was found on its website; For 2025, the state database has $9,487,299 of property tax for the town, and the levy is $9,957,160 |
| Willingboro Township (0338) | Not started |  |  |  | 15 | by hand | [Page](https://www.willingboronj.gov/Archive.aspx?AMID=37) | No recent budget was found on its website |
| Woodland Township (0339) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 3 | text | [Page](https://www.woodlandtownship.org/index.asp?SEC=82B836B7-9FA0-40A4-A281-FD72185AEA17&DE=E746C104-9892-40D5-8505-A99400E8CA28) |  |
| Wrightstown Borough (0340) | Partial | 2024, 2025, 2026 |  |  | 9 | scan | [Page](https://drive.google.com/folderview?id=0B3xvAba6MtucZElGVm5Xa0l1Sm8&usp=sharing) | Its documents are in a separate document portal |

### Camden County

| Town | Status | Budgets | Debt | Surplus | Batch | Group | Website | Notes |
| --- | --- | --- | --- | --- | ---: | --- | --- | --- |
| Audubon Borough (0401) | Not started |  |  |  | 15 | by hand | [Page](http://www.boroughofaudubon.com/) | Its website was not found or did not answer; For 2025, the state database has $0 of property tax for the town, and the levy is $7,462,058 |
| Audubon Park Borough (0402) | Statewide figures only |  |  |  | 13 | by hand | [Page](https://audubonparknj.org/) | No recent budget was found on its website |
| Barrington Borough (0403) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 3 | text | [Page](https://barringtonboro.com/government/financials/) |  |
| Bellmawr Borough (0404) | Complete | 2024, 2025, 2026 | 2024 | 2024 | 10 | scan | [Page](https://www.bellmawr.com/Archive.aspx?AMID=41) | Its budget page was found, but the file could not be opened automatically |
| Berlin Borough (0405) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 3 | text | [Page](https://www.berlinnj.org/financial-reports/) |  |
| Berlin Township (0406) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 3 | text | [Page](https://berlintwp.com/finance-department/) |  |
| Brooklawn Borough (0407) | Partial | 2026 |  |  | 10 | scan | [Page](https://brooklawn-nj.com/departments/municipal-clerk-finance/) | Its budget is a workbook rather than a PDF |
| Camden City (0408) | Complete | 2025, 2026 | 2025 | 2025 |  |  |  |  |
| Cherry Hill Township (0409) | Complete | 2025, 2026 | 2026 | 2025 |  |  |  |  |
| Chesilhurst Borough (0410) | Partial | 2024, 2025, 2026 |  |  | 3 | text | [Page](https://chesilhurstboro.org/public-records/) | No debt statement or audit was found |
| Clementon Borough (0411) | Complete | 2024, 2026 | 2025 | 2025 | 7 | text | [Page](https://clementon-nj.com/finance/) |  |
| Collingswood Borough (0412) | Complete | 2026 | 2025 | 2025 |  |  |  |  |
| Gibbsboro Borough (0413) | Partial | 2024, 2025, 2026 |  | 2025 | 3 | text | [Page](https://gibbsborotownhall.com/budget/) | No debt statement was found |
| Gloucester City (0414) | Not started |  |  |  | 13 | reconcile | [Page](https://www.cityofgloucester.org/departments/finance-department/municipal-budgets-annual-financial-statements-and-audit-reports/) | For 2025, the state database has $14,833,955 of property tax for the town, and the levy is $15,813,789 |
| Gloucester Township (0415) | Not started |  |  |  | 15 | by hand | [Page](https://glotwp.com/department/tax-office/) | No recent budget was found on its website |
| Haddon Township (0416) | Not started |  |  |  | 15 | by hand | [Page](https://www.haddontwp.com/departmets/finance-and-taxes/) | No recent budget was found on its website |
| Haddonfield Borough (0417) | Complete | 2024, 2025, 2026 | 2025 | 2025 |  |  |  |  |
| Haddon Heights Borough (0418) | Complete | 2024, 2025 | 2025 | 2025 |  |  |  |  |
| Hi-Nella Borough (0419) | Partial | 2026 |  |  | 7 | text | [Page](https://www.hinellaboro.org/forms-documents) |  |
| Laurel Springs Borough (0420) | Complete | 2024, 2025 | 2025 | 2025 | 3 | text | [Page](https://www.laurelsprings-nj.com/1284/Budgets) |  |
| Lawnside Borough (0421) | Not started |  |  |  | 15 | by hand | [Page](https://www.lawnside.net/) | No recent budget was found on its website |
| Lindenwold Borough (0422) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 1 | text | [Page](https://www.lindenwoldnj.gov/189/Budgets) |  |
| Magnolia Borough (0423) | Not started |  |  |  | 15 | by hand | [Page](http://www.magnolia-nj.org/) | Its website refuses scripts |
| Merchantville Borough (0424) | Not started |  |  |  | 15 | by hand | [Page](https://merchantville.com/) | No recent budget was found on its website |
| Mount Ephraim Borough (0425) | Not started |  |  |  | 15 | by hand | [Page](https://www.mountephraim-nj.com/) | No recent budget was found on its website |
| Oaklyn Borough (0426) | Not started |  |  |  | 15 | by hand | [Page](https://www.oaklyn-nj.net/) | No recent budget was found on its website |
| Pennsauken Township (0427) | Not started |  |  |  | 12 | scan | [Page](https://www.pennsauken.gov/Archive.aspx?AMID=36) | Only an introduced budget was found for 2025 |
| Pine Hill Borough (0428) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 10 | scan | [Page](https://www.pinehillboronj.com/pine-hill-adopted-budgets-archive/) |  |
| Runnemede Borough (0430) | Not started |  |  |  | 15 | by hand | [Page](https://runnemedenj.org/) | No recent budget was found on its website |
| Somerdale Borough (0431) | Complete | 2024, 2025 | 2025 | 2025 | 3 | text | [Page](https://somerdale-nj.com/departments/finance-department/municipal-budget/) |  |
| Stratford Borough (0432) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 10 | scan | [Page](https://www.stratfordnj.org/Archive.aspx?AMID=36) | Its budget page was found, but the file could not be opened automatically |
| Tavistock Borough (0433) | Partial | 2024, 2025, 2026 |  | 2025 | 1 | text | [Page](https://tavistocknj.org/finance/) | Done but for its debt: its audit says that it has none, but gives no table |
| Voorhees Township (0434) | Complete | 2024, 2025, 2026 | 2025 | 2025 |  |  |  |  |
| Waterford Township (0435) | Not started |  |  |  | 13 | reconcile | [Page](https://waterfordtwp.org/departments/finance/) | For 2025, the state database has $20,671,119 of property tax for the town, and the levy is $9,355,771 |
| Winslow Township (0436) | Complete | 2024, 2025 | 2024 | 2024 | 3 | text | [Page](https://www.winslowtownship.com/content/3298/3505/default.aspx) |  |
| Woodlynne Borough (0437) | Not started |  |  |  | 15 | by hand | [Page](https://www.woodlynnenj.org/general-9) | No recent budget was found on its website |

### Cape May County

| Town | Status | Budgets | Debt | Surplus | Batch | Group | Website | Notes |
| --- | --- | --- | --- | --- | ---: | --- | --- | --- |
| Avalon Borough (0501) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 1 | text | [Page](https://avalonboro.net/government/departments/department-of-revenue-finance/) |  |
| Cape May City (0502) | Complete | 2024, 2025 | 2025 | 2025 | 1 | text | [Page](https://www.capemaycity.com/financialreporting) |  |
| Cape May Point Borough (0503) | Statewide figures only |  |  |  | 13 | by hand | [Page](http://www.cmpnj.com/) | Its website refuses scripts |
| Dennis Township (0504) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 3 | text | [Page](https://dennistwp.org/financial-documents/) |  |
| Lower Township (0505) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 1 | text | [Page](https://townshipoflower.org/treasurer) |  |
| Middle Township (0506) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 3 | text | [Page](https://middletownship.com/departments/finance/budget/) |  |
| North Wildwood City (0507) | Complete | 2025, 2026 | 2025 | 2025 | 9 | scan | [Page](https://northwildwood.com/departments/treasurers-department/) |  |
| Ocean City (0508) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 1 | text | [Page](https://www.ocnj.us/finance) |  |
| Sea Isle City (0509) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 9 | scan | [Page](https://www.seaislecitynj.us/departments/financeaccountspayable/cityauditsbudgets) |  |
| Stone Harbor Borough (0510) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 9 | scan | [Page](https://stoneharbornj.org/departments/finance/department-of-finance/) |  |
| Upper Township (0511) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 1 | text | [Page](https://uppertownship.com/departments/finance-and-treasurer/budget-documents/) |  |
| West Cape May Borough (0512) | Statewide figures only |  |  |  | 13 | by hand | [Page](http://www.westcapemay.us/) | Its website refuses scripts |
| West Wildwood Borough (0513) | Statewide figures only |  |  |  | 13 | by hand | [Page](http://westwildwoodnj.com/) | Its website refuses scripts |
| Wildwood City (0514) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 1 | text | [Page](https://wildwoodnj.gov/documentcenter/25/Budgets/2024) |  |
| Wildwood Crest Borough (0515) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 1 | text | [Page](https://wildwoodcrest.org/budgets.php) |  |
| Woodbine Borough (0516) | Partial | 2026 |  |  | 1 | text | [Page](https://www.boroughofwoodbine.net/) | Only its introduced 2026 budget was found |

### Cumberland County

| Town | Status | Budgets | Debt | Surplus | Batch | Group | Website | Notes |
| --- | --- | --- | --- | --- | ---: | --- | --- | --- |
| Bridgeton City (0601) | Partial | 2024, 2026 |  |  | 1 | text | [Page](https://www.cityofbridgetonnj.gov/262/Financial-Budgets) | Its 2025 budget, debt and surplus were not found |
| Commercial Township (0602) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 1 | text | [Page](https://www.commercialtwp.com/182/Finance) |  |
| Deerfield Township (0603) | Not started |  |  |  | 15 | by hand | [Page](https://sites.google.com/view/deerfieldtownship/departments/finance) | No recent budget was found on its website; For 2025, the state database has $291,140 of property tax for the town, and the levy is $330,052 |
| Downe Township (0604) | Complete | 2024, 2025, 2026 | 2024 | 2024 | 3 | text | [Page](https://downetwpnj.org/departments/finance/?eeFolder=finance/Township-Budgets&eeFront=1&eeListID=1&ee=1) |  |
| Fairfield Township (0605) | Not started |  |  |  | 15 | by hand | [Page](http://www.fairfieldtwp-nj.com/index.htm) | Its website refuses scripts |
| Greenwich Township (0606) | Not started |  |  |  | 15 | by hand |  | Its website was not found or did not answer |
| Hopewell Township (0607) | Not started |  |  |  | 15 | by hand |  | Its website was not found or did not answer |
| Lawrence Township (0608) | Not started |  |  |  | 15 | by hand |  | Its website was not found or did not answer |
| Maurice River Township (0609) | Not started |  |  |  | 15 | by hand | [Page](https://www.mauricerivertwp.org/) | No recent budget was found on its website |
| Millville City (0610) | Complete | 2024, 2025, 2026 | 2024 | 2024 | 7 | text | [Page](https://www.millvillenj.gov/Archive.aspx?AMID=37) |  |
| Shiloh Borough (0611) | Statewide figures only |  |  |  | 13 | by hand | [Page](https://shilohborough.com/) | Its website was not found or did not answer |
| Stow Creek Township (0612) | Not started |  |  |  | 16 | by hand | [Page](https://stowcreektwp.org/) | No recent budget was found on its website |
| Upper Deerfield Township (0613) | Not started |  |  |  | 16 | by hand | [Page](https://upperdeerfield.com/) | Its website was not found or did not answer |
| Vineland City (0614) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 3 | text | [Page](https://www.vinelandcity.org/financial-information/) |  |

### Essex County

| Town | Status | Budgets | Debt | Surplus | Batch | Group | Website | Notes |
| --- | --- | --- | --- | --- | ---: | --- | --- | --- |
| Belleville Township (0701) | Not started |  |  |  | 16 | by hand | [Page](https://www.bellevillenj.org/Archive.aspx?AMID=38) | No recent budget was found on its website |
| Bloomfield Township (0702) | Complete | 2025, 2026 | 2025 | 2025 | 3 | text | [Page](https://www.bloomfieldtwpnj.com/Archive.aspx?AMID=49) |  |
| Caldwell Borough (0703) | Not started |  |  |  | 16 | by hand | [Page](https://caldwell-nj.com/financials) | No recent budget was found on its website |
| Cedar Grove Township (0704) | Not started |  |  |  | 16 | by hand | [Page](https://cedargrovenj.org/209/Annual-Financial-Statements) | No recent budget was found on its website |
| East Orange City (0705) | Complete | 2024, 2025, 2026 | 2025 | 2025 |  |  |  |  |
| Essex Fells Borough (0706) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 1 | text | [Page](https://www.essexfellsboro.com/) |  |
| Fairfield Township (0707) | Complete | 2024 | 2024 | 2024 | 10 | scan | [Page](https://www.fairfieldtownshipnj.gov/432/Finance-Budget-Audit-Tax-Sale) | Its budget is a workbook rather than a PDF |
| Glen Ridge Borough (0708) | Complete | 2024, 2025, 2026 | 2025 | 2025 |  |  |  |  |
| Irvington Township (0709) | Not started |  |  |  | 13 | reconcile | [Page](https://irvingtonnj.gov/revenue-finance/) | Its own budget raises some school tax |
| Livingston Township (0710) | Complete | 2025, 2026 | 2025 | 2025 |  |  |  |  |
| Maplewood Township (0711) | Complete | 2024, 2025 | 2025 | 2025 |  |  |  |  |
| Millburn Township (0712) | Complete | 2025 | 2025 | 2025 |  |  |  |  |
| Montclair Township (0713) | Complete | 2024, 2025 | 2025 | 2025 |  |  |  |  |
| Newark City (0714) | Complete | 2024, 2025 | 2025 | 2025 | 13 | by hand | [Page](https://www.newarknj.gov/643/2025-Budget) | Its website refuses scripts; a person saved its documents (issue 62) |
| North Caldwell Borough (0715) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 7 | text | [Page](https://www.northcaldwell.org/1258/2025-Budget-Documents) |  |
| Nutley Township (0716) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 4 | text | [Page](https://www.nutleynj.org/budget-and-financial-documents) |  |
| Orange City (0717) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 1 | text | [Page](https://orangenj.gov/302/Financial-Transparency) |  |
| Roseland Borough (0718) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 7 | text | [Page](https://www.roselandnj.org/Archive.aspx?AMID=41) |  |
| South Orange Village (0719) | Complete | 2024, 2025, 2026 | 2025 | 2025 |  |  |  |  |
| Verona Township (0720) | Complete | 2025, 2026 | 2025 | 2025 | 4 | text | [Page](https://www.veronanj.org/departments/finance/budgetinfo) |  |
| West Caldwell Township (0721) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 4 | text | [Page](https://www.westcaldwell.com/) |  |
| West Orange Township (0722) | Not started |  |  |  | 13 | reconcile | [Page](https://www.westorange.org/114/Budget) | Its budget page was found, but the file could not be opened automatically; The state database has no 2025 budget for it |

### Gloucester County

| Town | Status | Budgets | Debt | Surplus | Batch | Group | Website | Notes |
| --- | --- | --- | --- | --- | ---: | --- | --- | --- |
| Clayton Borough (0801) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 4 | text | [Page](https://www.claytonnj.com/1268/Financial-Documents) |  |
| Deptford Township (0802) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 4 | text | [Page](https://www.deptford-nj.org/government/municipal-budget) |  |
| East Greenwich Township (0803) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 4 | text | [Page](https://www.eastgreenwichnj.com/government/financial-information) |  |
| Elk Township (0804) | Not started |  |  |  | 16 | by hand | [Page](https://www.elktownshipnj.gov/departments/chief_financial_officer/annual_financial_statement_annual_debt_statement.php) | No recent budget was found on its website |
| Franklin Township (0805) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 4 | text | [Page](https://www.franklintownshipnj.org/Archive.aspx?AMID=38) |  |
| Glassboro Borough (0806) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 10 | scan | [Page](https://drive.google.com/drive/u/3/folders/1iTCgd-bdJ2bBXiDSD7l9EtwuCYCajA6i) | Its documents are in a separate document portal |
| Greenwich Township (0807) | Not started |  |  |  | 16 | by hand | [Page](http://www.greenwich-twp.com/) | Its website refuses scripts |
| Harrison Township (0808) | Complete | 2024, 2025, 2026 | 2025 | 2025 |  |  |  |  |
| Logan Township (0809) | Not started |  |  |  | 16 | by hand | [Page](https://www.logan-twp.org/departments/treasurer-finance/) | No recent budget was found on its website |
| Mantua Township (0810) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 10 | scan | [Page](https://mantuatownship.com/public-records/2026-introduced-budget/) | Its budget page was found, but the file could not be opened automatically |
| Monroe Township (0811) | Not started |  |  |  | 16 | by hand | [Page](http://www.monroetownshipnj.org/) | Its website was not found or did not answer |
| National Park Borough (0812) | Partial | 2024, 2026 |  |  | 7 | text | [Page](https://www.nationalparknj.com/government/budgets/index.php) |  |
| Newfield Borough (0813) | Partial | 2024, 2025, 2026 |  |  | 10 | scan | [Page](https://newfieldborough.org/documents/budget-financial/) |  |
| Paulsboro Borough (0814) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 4 | text | [Page](https://paulsboronj.org/departments/finance/budget/) |  |
| Pitman Borough (0815) | Not started |  |  |  | 16 | by hand | [Page](https://www.pitman.org/departments/2026_financial_documents.php) | Its website refuses scripts |
| South Harrison Township (0816) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 7 | text | [Page](https://www.southharrison-nj.org/documents/municipal-budget) |  |
| Swedesboro Borough (0817) | Statewide figures only |  |  |  | 10 | scan | [Page](https://ecode360.com/SW0669/documents/Budgets) | Its documents are in a separate document portal |
| Washington Township (0818) | Complete | 2024, 2025, 2026 | 2025 | 2025 |  |  |  |  |
| Wenonah Borough (0819) | Complete | 2024, 2025, 2026 | 2024 | 2024 | 10 | scan | [Page](https://boroughofwenonah.com/budgets-audits/) |  |
| West Deptford Township (0820) | Not started |  |  |  | 16 | by hand | [Page](https://www.westdeptford.com/services/departments/finance/index.php) | No recent budget was found on its website |
| Westville Borough (0821) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 4 | text | [Page](https://westville-nj.com/borough-government/budgets-and-audit-reports/) |  |
| Woodbury City (0822) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 4 | text | [Page](https://woodbury.nj.us/Archive.aspx?AMID=41) |  |
| Woodbury Heights Borough (0823) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 4 | text | [Page](https://www.bwhnj.com/243/Previous-Years-Financial-Documents) |  |
| Woolwich Township (0824) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 8 | text | [Page](https://woolwichtwp.org/government/finance/) |  |

### Hudson County

| Town | Status | Budgets | Debt | Surplus | Batch | Group | Website | Notes |
| --- | --- | --- | --- | --- | ---: | --- | --- | --- |
| Bayonne City (0901) | Complete | 2025 | 2025 | 2025 | 13 | by hand |  | Its 2025 budget was copied by eye; those of 2024 and 2026 are not read |
| East Newark Borough (0902) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 9 | scan | [Page](https://www.boroughofeastnewark.com/) |  |
| Guttenberg Town (0903) | Not started |  |  |  | 13 | reconcile | [Page](https://www.guttenbergnj.org/) | For 2025, the state database has $16,736,802 of property tax for the town, and the levy is $16,486,802 |
| Harrison Town (0904) | Not started |  |  |  | 13 | reconcile | [Page](https://townofharrison.com/Archive.aspx?AMID=42) | Only an introduced budget was found for 2025; Its own budget raises some school tax |
| Hoboken City (0905) | Not started |  |  |  | 16 | by hand | [Page](https://www.hobokennj.gov/departments/finance) | No recent budget was found on its website |
| Jersey City (0906) | Complete | 2024, 2025, 2026 | 2025 | 2025 |  |  |  |  |
| Kearny Town (0907) | Complete | 2024, 2025 | 2024 | 2025 | 4 | text | [Page](https://www.kearnynj.org/town-financials-documents/) |  |
| North Bergen Township (0908) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 10 | scan | [Page](https://www.northbergen.org/) |  |
| Secaucus Town (0909) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 4 | text | [Page](https://secaucusnj.gov/government/documents/forms-documents/financial-documents/2024) |  |
| Union City (0910) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 4 | text | [Page](https://www.ucnj.com/) |  |
| Weehawken Township (0911) | Not started |  |  |  | 16 | by hand | [Page](http://www.weehawken-nj.us/) | Its website refuses scripts; For 2025, the state database has $36,408,239 of property tax for the town, and the levy is $36,958,239 |
| West New York Town (0912) | Not started |  |  |  | 13 | reconcile | [Page](https://www.westnewyorknj.org/) | Only an introduced budget was found for 2025; Its own budget raises some school tax |

### Hunterdon County

| Town | Status | Budgets | Debt | Surplus | Batch | Group | Website | Notes |
| --- | --- | --- | --- | --- | ---: | --- | --- | --- |
| Alexandria Township (1001) | Complete | 2024, 2025 | 2025 | 2025 | 4 | text | [Page](https://www.alexandrianj.gov/government/budgets/2024) |  |
| Bethlehem Township (1002) | Complete | 2024, 2025, 2026 | 2024 | 2024 | 10 | scan | [Page](https://bethlehemnj.org/municipal-budgets/) |  |
| Bloomsbury Borough (1003) | Not started |  |  |  | 13 | reconcile | [Page](https://bloomsburyborough.com/chief-finance-officer/) | No 2025 budget was found, only 2026; The state database has no 2025 budget for it |
| Califon Borough (1004) | Not started |  |  |  | 16 | by hand | [Page](https://califonborough-nj.org/) | No recent budget was found on its website |
| Clinton Town (1005) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 10 | scan | [Page](https://www.clintonnj.gov/297/Financial-Documents) |  |
| Clinton Township (1006) | Not started |  |  |  | 12 | scan | [Page](https://www.clintontwpnj.gov/pages/audits-budgets-vendors) | No 2025 budget was found, only 2026 |
| Delaware Township (1007) | Not started |  |  |  | 16 | by hand | [Page](http://www.delawaretwpnj.org/) | Its website refuses scripts |
| East Amwell Township (1008) | Complete | 2024, 2025 | 2025 | 2024 | 4 | text | [Page](https://www.eastamwelltownship.com/155/Financial-Documents) |  |
| Flemington Borough (1009) | Partial | 2024 | 2024 |  | 8 | text | [Page](https://www.historicflemington.com/government/budgets/2024) | Its website began to show a bot check; its files have to be saved by hand (issue 92) |
| Franklin Township (1010) | Not started |  |  |  | 16 | by hand | [Page](https://www.franklin-twp.org/) | Its website refuses scripts |
| Frenchtown Borough (1011) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 4 | text | [Page](https://frenchtownboro.com/local-government/municipal-budget/) |  |
| Glen Gardner Borough (1012) | Statewide figures only |  |  |  | 10 | scan | [Page](https://ecode360.com/GL1524/documents/Budgets) | Its documents are in a separate document portal |
| Hampton Borough (1013) | Partial | 2024 |  |  | 8 | text | [Page](https://www.hamptonboro.org/government/budgets/2025) | Its website began to show a bot check; its files have to be saved by hand (issue 92) |
| High Bridge Borough (1014) | Not started |  |  |  | 16 | by hand | [Page](https://highbridge.org/) | No recent budget was found on its website |
| Holland Township (1015) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 4 | text | [Page](https://www.hollandtownshipnj.gov/) |  |
| Kingwood Township (1016) | Complete | 2024, 2025, 2026 | 2025 | 2024 | 8 | text | [Page](https://www.kingwoodtownship.gov/government/budgets/2024) | Its website began to show a bot check; its files have to be saved by hand (issue 92) |
| Lambertville City (1017) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 4 | text | [Page](https://www.lambertvillenj.org/forms-documents/forms/financial-documents/2024) |  |
| Lebanon Borough (1018) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 10 | scan | [Page](https://www.lebanonboro.com/) |  |
| Lebanon Township (1019) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 4 | text | [Page](https://nj-lebanontownship.civicplus.com/211/Finance) |  |
| Milford Borough (1020) | Not started |  |  |  | 12 | scan | [Page](https://www.milfordnj.gov/finance-department) | Only an introduced budget was found for 2026 |
| Raritan Township (1021) | Statewide figures only |  |  |  | 10 | scan | [Page](https://www.ecode360.com/documents/pub/RA0805/Budgets/) | Its documents are in a separate document portal |
| Readington Township (1022) | Not started |  |  |  | 13 | reconcile | [Page](https://www.readington.gov/government/budgets/2024) | For 2025, the state database has $18,400,123 of property tax for the town, and the levy is $18,891,123 |
| Stockton Borough (1023) | Partial | 2024, 2025, 2026 |  |  | 1 | text | [Page](https://stocktonboronj.us/departments/finance/) | Its debt and surplus were not found |
| Tewksbury Township (1024) | Not started |  |  |  | 16 | by hand | [Page](https://www.tewksburynj.gov/) | No recent budget was found on its website |
| Union Township (1025) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 8 | text | [Page](https://uniontwp-hcnj.gov/index.asp?SEC=4D655058-DE7D-4E4C-B3F8-289B9B33A232&DE=C20705A3-3D47-4778-B96B-D8EC26520700) |  |
| West Amwell Township (1026) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 8 | text | [Page](https://www.westamwelltwp.org/1389/Annual-Budget-Documents) |  |

### Mercer County

| Town | Status | Budgets | Debt | Surplus | Batch | Group | Website | Notes |
| --- | --- | --- | --- | --- | ---: | --- | --- | --- |
| East Windsor Township (1101) | Not started |  |  |  | 16 | by hand | [Page](https://www.east-windsor.nj.us/financial-statements) | No recent budget was found on its website |
| Ewing Township (1102) | Statewide figures only |  |  |  | 10 | scan | [Page](https://ecode360.com/EW1628/documents/Financial_Documents) | Its documents are in a separate document portal |
| Hamilton Township (1103) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 13 | by hand | [Page](https://www.hamiltonnj.com/budget) | Its website refuses scripts; a person saved its documents (issue 62) |
| Hightstown Borough (1104) | Complete | 2025, 2026 | 2025 | 2025 | 10 | scan | [Page](https://www.hightstownborough.com/finance/) |  |
| Hopewell Borough (1105) | Not started |  |  |  | 16 | by hand | [Page](https://www.hopewellboroughnj.gov/) | No recent budget was found on its website |
| Hopewell Township (1106) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 10 | scan | [Page](https://www.hopewelltwp.org/Archive.aspx?AMID=40) | Its budget page was found, but the file could not be opened automatically |
| Lawrence Township (1107) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 4 | text | [Page](https://www.lawrencetwp.com/budget-and-financial-documents) |  |
| Pennington Borough (1108) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 4 | text | [Page](https://www.penningtonboro.org/1195/Departments) |  |
| Trenton City (1111) | Complete | 2024, 2025, 2026 | 2024 | 2024 |  |  |  |  |
| Robbinsville Township (1112) | Complete | 2026 | 2025 | 2025 | 8 | text | [Page](https://www.robbinsville.net/departments/finance/2026_municipal_budget_guide_for_residents.php) |  |
| West Windsor Township (1113) | Complete | 2025 | 2025 | 2025 |  |  |  |  |
| Princeton (1114) | Complete | 2025, 2026 | 2025 | 2025 |  |  |  |  |

### Middlesex County

| Town | Status | Budgets | Debt | Surplus | Batch | Group | Website | Notes |
| --- | --- | --- | --- | --- | ---: | --- | --- | --- |
| Carteret Borough (1201) | Partial |  | 2025 |  | 13 | by hand |  | Lacks its budget and surplus; see docs/gaps.md |
| Cranbury Township (1202) | Complete | 2024, 2025 | 2025 | 2025 |  |  |  |  |
| Dunellen Borough (1203) | Complete | 2025, 2026 | 2024 | 2025 |  |  |  |  |
| East Brunswick Township (1204) | Complete | 2024, 2025, 2026 | 2025 | 2025 |  |  |  |  |
| Edison Township (1205) | Complete | 2024, 2025, 2026 | 2025 | 2025 |  |  |  |  |
| Helmetta Borough (1206) | Complete | 2025 | 2024 | 2025 |  |  |  |  |
| Highland Park Borough (1207) | Partial |  | 2025 | 2025 | 13 | by hand |  | Lacks its budget; see docs/gaps.md |
| Jamesburg Borough (1208) | Complete | 2024, 2025, 2026 | 2024 | 2025 |  |  |  |  |
| Old Bridge Township (1209) | Partial | 2025, 2026 | 2025 |  | 13 | by hand |  | Lacks its surplus; see docs/gaps.md |
| Metuchen Borough (1210) | Complete | 2024, 2025, 2026 | 2024 | 2025 |  |  |  |  |
| Middlesex Borough (1211) | Complete | 2025 | 2025 | 2025 |  |  |  |  |
| Milltown Borough (1212) | Complete | 2025, 2026 | 2025 | 2025 |  |  |  |  |
| Monroe Township (1213) | Complete | 2025 | 2023 | 2025 |  |  |  |  |
| New Brunswick City (1214) | Complete | 2025 | 2025 | 2025 |  |  |  |  |
| North Brunswick Township (1215) | Complete | 2025, 2026 | 2025 | 2025 |  |  |  |  |
| Perth Amboy City (1216) | Partial | 2025 | 2025 |  | 14 | by hand |  | Lacks its surplus; see docs/gaps.md |
| Piscataway Township (1217) | Complete | 2026 | 2025 | 2025 |  |  |  |  |
| Plainsboro Township (1218) | Complete | 2025 | 2025 | 2025 |  |  |  |  |
| Sayreville Borough (1219) | Complete | 2025 | 2025 | 2025 |  |  |  |  |
| South Amboy City (1220) | Complete | 2025 | 2025 | 2025 |  |  |  |  |
| South Brunswick Township (1221) | Complete | 2025, 2026 | 2025 | 2025 |  |  |  |  |
| South Plainfield Borough (1222) | Complete | 2024, 2025, 2026 | 2024 | 2025 |  |  |  |  |
| South River Borough (1223) | Partial | 2025 | 2025 |  | 14 | by hand |  | Lacks its surplus; see docs/gaps.md |
| Spotswood Borough (1224) | Partial | 2025 | 2024 |  | 14 | by hand |  | Lacks its surplus; see docs/gaps.md |
| Woodbridge Township (1225) | Partial |  | 2025 | 2025 | 14 | by hand |  | Lacks its budget; see docs/gaps.md |

### Monmouth County

| Town | Status | Budgets | Debt | Surplus | Batch | Group | Website | Notes |
| --- | --- | --- | --- | --- | ---: | --- | --- | --- |
| Allenhurst Borough (1301) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 9 | scan | [Page](https://www.allenhurstnj.org/247/Budget-Statements) | Only an introduced budget was found for 2025 |
| Allentown Borough (1302) | Complete | 2024, 2025 | 2025 | 2025 | 10 | scan | [Page](https://allentownboronj.com/index.asp?SEC=15163395-C6EB-410E-999A-BDDB2F2CE42C&DE=664A5850-456D-4A5D-AD99-8F53362B9B52) |  |
| Asbury Park City (1303) | Complete | 2025, 2026 | 2025 | 2025 | 9 | scan | [Page](https://www.cityofasburypark.com/220/Finance) |  |
| Atlantic Highlands Borough (1304) | Partial | 2024, 2025, 2026 |  |  | 10 | scan | [Page](https://www.ahnj.com/ahnj/Government/Budget%20Information/#gsc.tab=0) |  |
| Avon-by-the-Sea Borough (1305) | Statewide figures only |  |  |  | 14 | by hand | [Page](http://www.avon-by-the-sea.com/) | Its website was not found or did not answer; For 2025, the state database has $4,398,679 of property tax for the town, and the levy is $3,798,686 |
| Belmar Borough (1306) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 1 | text | [Page](https://www.belmar.com/government/documents/resident-forms/financial-documents/2025) |  |
| Bradley Beach Borough (1307) | Statewide figures only |  |  |  | 12 | reconcile | [Page](https://www.bradleybeachnj.gov/budgets-and-audits/) | Only an introduced budget was found for 2025; For 2025, the state database has $0 of property tax for the town, and the levy is $8,563,366 |
| Brielle Borough (1308) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 4 | text | [Page](https://www.briellenj.gov/230/Budgets) |  |
| Colts Neck Township (1309) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 4 | text | [Page](https://coltsneck.org/budgets/) |  |
| Deal Borough (1310) | Statewide figures only |  |  |  | 14 | by hand | [Page](http://www.dealborough.com/) | Its website was not found or did not answer; For 2025, the state database has $630,400 of property tax for the town, and the levy is $9,080,244 |
| Eatontown Borough (1311) | Complete | 2024, 2025, 2026 | 2025 | 2024 | 10 | scan | [Page](https://www.eatontownnj.com/budget-documents/) |  |
| Englishtown Borough (1312) | Complete | 2024, 2025, 2026 | 2024 | 2024 | 4 | text | [Page](https://www.englishtownnj.com/217/Finance) |  |
| Fair Haven Borough (1313) | Statewide figures only |  |  |  | 14 | by hand | [Page](https://www.fairhavennj.org/home) | Its website refuses scripts |
| Farmingdale Borough (1314) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 4 | text | [Page](https://www.farmingdaleborough.org/departments/municipal_budgets.php) |  |
| Freehold Borough (1315) | Not started |  |  |  | 16 | by hand | [Page](https://www.freeholdboroughnj.gov/departments/finance/finance) | No recent budget was found on its website |
| Freehold Township (1316) | Not started |  |  |  | 16 | by hand | [Page](https://www.twp.freehold.nj.us/) | No recent budget was found on its website |
| Highlands Borough (1317) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 8 | text | [Page](https://highlandsnj.gov/1317_certifiedintrobudget_2026/) |  |
| Holmdel Township (1318) | Complete | 2024, 2025 | 2025 | 2025 | 10 | scan | [Page](https://www.holmdeltownship.com/439/Budget-Financial-Info) |  |
| Howell Township (1319) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 4 | text | [Page](https://www.twp.howell.nj.us/Archive.aspx?AMID=59) |  |
| Interlaken Borough (1320) | Complete | 2025, 2026 | 2025 | 2025 | 11 | scan | [Page](https://www.interlakenboro.com/budgets.html) |  |
| Keansburg Borough (1321) | Complete | 2024, 2025 | 2025 | 2025 | 8 | text | [Page](https://keansburgnj.gov/keansburg-government/municipal-budgets/) |  |
| Keyport Borough (1322) | Not started |  |  |  | 16 | by hand | [Page](https://keyportonline.com/government/finance/) | No recent budget was found on its website |
| Little Silver Borough (1323) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 1 | text | [Page](https://www.littlesilvernj.gov/211/Budgets-and-Financial-Reports) |  |
| Loch Arbour Village (1324) | Statewide figures only |  |  |  | 14 | by hand | [Page](http://www.locharbournj.us/index.html) | Its website was not found or did not answer |
| Long Branch City (1325) | Statewide figures only |  |  |  | 14 | by hand | [Page](https://www.longbranch.org/200/Finance) | No recent budget was found on its website |
| Manalapan Township (1326) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 4 | text | [Page](https://mtnj.org/departments/finance_department/) |  |
| Manasquan Borough (1327) | Statewide figures only |  |  |  | 14 | by hand | [Page](https://www.manasquan-nj.gov/finance) | No recent budget was found on its website |
| Marlboro Township (1328) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 4 | text | [Page](https://www.marlboro-nj.gov/) |  |
| Matawan Borough (1329) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 4 | text | [Page](https://www.matawanborough.com/matawan/Borough%20SERVICES/Finance/) |  |
| Aberdeen Township (1330) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 5 | text | [Page](https://www.aberdeennj.org/Archive.aspx?AMID=39) |  |
| Middletown Township (1331) | Complete | 2024, 2025, 2026 | 2025 | 2025 |  |  |  |  |
| Millstone Township (1332) | Not started |  |  |  | 16 | by hand | [Page](https://www.millstonenj.gov/departments/finance/) | No recent budget was found on its website |
| Monmouth Beach Borough (1333) | Statewide figures only |  |  |  | 14 | by hand | [Page](https://www.monmouthbeach.org/) | Its website was not found or did not answer |
| Neptune Township (1334) | Statewide figures only |  |  |  | 14 | by hand | [Page](https://neptunetownship.org/) | No recent budget was found on its website |
| Neptune City Borough (1335) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 11 | scan | [Page](https://neptunecitynj.com/finance-department/budgets/) |  |
| Tinton Falls Borough (1336) | Not started |  |  |  | 16 | by hand | [Page](http://www.tintonfalls.com/) | Its website refuses scripts |
| Ocean Township (1337) | Not started |  |  |  | 16 | by hand | [Page](https://www.oceantwp.org/p/budget-financials) | No recent budget was found on its website |
| Oceanport Borough (1338) | Statewide figures only |  |  |  | 11 | scan | [Page](https://ecode360.com/OC0304/documents/Financial_Documents) | Its documents are in a separate document portal |
| Hazlet Township (1339) | Complete | 2024, 2025 | 2024 | 2024 | 5 | text | [Page](https://www.hazlettwp.org/Archive.aspx?AMID=39) |  |
| Red Bank Borough (1340) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 5 | text | [Page](https://www.redbanknj.org/Archive.aspx?AMID=36) |  |
| Roosevelt Borough (1341) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 5 | text | [Page](https://www.rooseveltnj.us/) |  |
| Rumson Borough (1342) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 1 | text | [Page](https://www.rumsonnj.gov/budgets) |  |
| Sea Bright Borough (1343) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 9 | scan | [Page](https://www.seabrightnj.org/sbnj/Departments/Finance/Budgets/) |  |
| Sea Girt Borough (1344) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 1 | text | [Page](https://www.seagirt-nj.gov/288/Budgets) |  |
| Shrewsbury Borough (1345) | Complete | 2024, 2025, 2026 | 2024 | 2025 | 5 | text | [Page](https://www.shrewsburyboro.com/snj/Transparency/Financial%20Information/Budgets/) |  |
| Shrewsbury Township (1346) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 5 | text | [Page](https://townshipofshrewsbury.com/finance.html) |  |
| Lake Como Borough (1347) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 1 | text | [Page](https://lakecomonj.org/home/page/16) |  |
| Spring Lake Borough (1348) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 1 | text | [Page](https://springlakeboro.org/government/budgets/2024) |  |
| Spring Lake Heights Borough (1349) | Not started |  |  |  | 13 | reconcile | [Page](https://springlakehts.com/budgets-financial-statements-audits/) | For 2025, the state database has $6,899,542 of property tax for the town, and the levy is $7,111,669 |
| Union Beach Borough (1350) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 11 | scan | [Page](https://www.unionbeachnj.gov/ubnj/Administration/Financial%20Information/) |  |
| Upper Freehold Township (1351) | Not started |  |  |  | 13 | reconcile | [Page](https://uftnj.com/departments/Finance/) | Its budget page was found, but the file could not be opened automatically; For 2025, the state database has $4,122,270 of property tax for the town, and the levy is $4,284,504 |
| Wall Township (1352) | Complete | 2025, 2026 | 2025 | 2025 | 11 | scan | [Page](https://www.wallnj.gov/751/Budgets-Audits-and-More) |  |
| West Long Branch Borough (1353) | Partial | 2024, 2025, 2026 |  |  | 5 | text | [Page](https://www.westlongbranch.org/1283/Proposed-Adopted-Budgets) | No debt statement, audit or financial statement was found on its website |

### Morris County

| Town | Status | Budgets | Debt | Surplus | Batch | Group | Website | Notes |
| --- | --- | --- | --- | --- | ---: | --- | --- | --- |
| Boonton Town (1401) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 5 | text | [Page](https://www.boonton.org/207/Budget-Summaries) |  |
| Boonton Township (1402) | Partial | 2024, 2025, 2026 |  |  | 5 | text | [Page](https://www.boontontownship.com/municipal-budget) | No debt statement, audit or financial statement was found on its website |
| Butler Borough (1403) | Complete | 2025, 2026 | 2025 | 2025 | 5 | text | [Page](https://www.butlerborough.com/cn/FormCenter/?tpid=19247&DID=585) |  |
| Chatham Borough (1404) | Complete | 2025, 2026 | 2025 | 2025 |  |  |  |  |
| Chatham Township (1405) | Complete | 2024, 2025, 2026 | 2025 | 2025 |  |  |  |  |
| Chester Borough (1406) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 5 | text | [Page](https://www.chesterborough.org/forms-documents/forms/financial-documents/2025) |  |
| Chester Township (1407) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 9 | scan | [Page](https://drive.google.com/drive/folders/0BzfNq4BnE5lGb19fNVgxT1AxeVU?resourcekey=0-s1TIQDUgi5DWnd3kKQiRrA&usp=sharing) | Its documents are in a separate document portal |
| Denville Township (1408) | Not started |  |  |  | 16 | by hand | [Page](https://www.denvillenj.gov/departments/municipal_budget.php) | No recent budget was found on its website |
| Dover Town (1409) | Complete | 2024, 2025 | 2025 | 2025 | 8 | text | [Page](https://www.dover.nj.us/cn/FormCenter/?tpid=18701) |  |
| East Hanover Township (1410) | Complete | 2024, 2026 | 2025 | 2025 | 11 | scan | [Page](https://www.easthanovertownship.com/) |  |
| Florham Park Borough (1411) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 5 | text | [Page](https://www.florhamparknj.gov/BudgetandFinancials) |  |
| Hanover Township (1412) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 11 | scan | [Page](https://www.hanovertownship.com/Archive.aspx?AMID=37) |  |
| Harding Township (1413) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 8 | text | [Page](https://www.hardingnj.org/forms-documents/forms/financial-documents/municipal-budget) | Its website began to show a bot check; its files have to be saved by hand (issue 92) |
| Jefferson Township (1414) | Statewide figures only |  |  |  | 11 | scan | [Page](https://ecode360.com/documents/pub/JE0145/Budgets/) | Its documents are in a separate document portal |
| Kinnelon Borough (1415) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 5 | text | [Page](https://www.kinnelonboro.org/cn/FormCenter/?tpid=18039) |  |
| Lincoln Park Borough (1416) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 5 | text | [Page](https://www.lincolnpark.org/220/Budgets-Financial-Documents) |  |
| Madison Borough (1417) | Complete | 2025, 2026 | 2025 | 2025 |  |  |  |  |
| Mendham Borough (1418) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 8 | text | [Page](https://www.mendhamnj.org/cn/webpage.cfm?tpid=16258) |  |
| Mendham Township (1419) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 1 | text | [Page](https://www.mendhamtownship.org/290/Budget-Financial-Documents) |  |
| Mine Hill Township (1420) | Statewide figures only |  |  |  | 11 | scan | [Page](https://ecode360.com/MI3185/documents/Budgets/) | Its documents are in a separate document portal |
| Montville Township (1421) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 5 | text | [Page](http://montvillenj.org/Archive.aspx?AMID=43) |  |
| Morris Township (1422) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 5 | text | [Page](https://www.morristwp.com/404/Municipal-BudgetsAudits) |  |
| Morris Plains Borough (1423) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 8 | text | [Page](https://morrisplainsboro.org/budget/) |  |
| Morristown Town (1424) | Complete | 2024, 2025, 2026 | 2024 | 2024 | 11 | scan | [Page](https://www.townofmorristown.org/index.asp?SEC=DEB3C52F-7C87-4647-8F14-2FF0DD1D1EF6&DE=FBD389F9-AF18-48D3-BF15-4E961316160E) |  |
| Mountain Lakes Borough (1425) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 9 | scan | [Page](https://mountainlakes.gov/departments/finance-office/budget-and-finances/) |  |
| Mount Arlington Borough (1426) | Partial | 2024, 2025, 2026 |  | 2025 | 11 | scan | [Page](https://mountarlingtonnj.org/2026-municipal-budget/) |  |
| Mount Olive Township (1427) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 11 | scan | [Page](https://www.mountolivetwpnj.org/307/2024-Budgets-Statements-and-Reports) |  |
| Netcong Borough (1428) | Not started |  |  |  | 13 | reconcile | [Page](https://netcong.org/budgets/) | For 2025, the state database has $3,245,445 of property tax for the town, and the levy is $3,155,445 |
| Parsippany-Troy Hills Township (1429) | Statewide figures only |  |  |  | 11 | scan | [Page](https://www.parsippany.net/Department/Index?menuId=ySUwpLAL1ic=) | Its budget page was found, but the file could not be opened automatically |
| Long Hill Township (1430) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 5 | text | [Page](https://www.longhillnj.gov/) |  |
| Pequannock Township (1431) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 5 | text | [Page](https://www.peqtwp.org/Archive.aspx?AMID=44) |  |
| Randolph Township (1432) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 11 | scan | [Page](https://www.randolphnj.org/Archive.aspx?AMID=37) | Its budget page was found, but the file could not be opened automatically |
| Riverdale Borough (1433) | Complete | 2025 | 2025 | 2025 | 5 | text | [Page](https://www.riverdalenj.gov/) |  |
| Rockaway Borough (1434) | Complete | 2024, 2025 | 2024 | 2024 | 11 | scan | [Page](https://www.rockawayborough.org/departments/finance/) |  |
| Rockaway Township (1435) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 11 | scan | [Page](https://www.rockawaytownship.org/Archive.aspx?AMID=37) |  |
| Roxbury Township (1436) | Partial | 2024, 2025, 2026 |  | 2024 | 5 | text | [Page](https://www.roxburynj.us/199/Municipal-Budget-Information) | No debt statement was found on its website |
| Victory Gardens Borough (1437) | Not started |  |  |  | 16 | by hand | [Page](https://www.victorygardensnj.gov/budget/) | No recent budget was found on its website |
| Washington Township (1438) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 5 | text | [Page](https://www.wtmorris.org/index.php/government/budgets-audits) |  |
| Wharton Borough (1439) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 8 | text | [Page](https://www.whartonnj.com/index.php/departments/finance) |  |

### Ocean County

| Town | Status | Budgets | Debt | Surplus | Batch | Group | Website | Notes |
| --- | --- | --- | --- | --- | ---: | --- | --- | --- |
| Barnegat Light Borough (1501) | Statewide figures only |  |  |  | 12 | reconcile | [Page](https://barnegatlight.org/departments/finance/2022-municipal-budget/) | Only an introduced budget was found for 2025; Its own budget raises some school tax |
| Bay Head Borough (1502) | Statewide figures only |  |  |  | 14 | by hand | [Page](https://www.bayhead.org/) | No recent budget was found on its website |
| Beach Haven Borough (1503) | Statewide figures only |  |  |  | 14 | by hand | [Page](https://beachhaven-nj.gov/) | Its website was not found or did not answer |
| Beachwood Borough (1504) | Complete | 2024, 2025 | 2024 | 2024 | 5 | text | [Page](https://www.beachwoodusa.com/Archive.aspx?AMID=39) |  |
| Berkeley Township (1505) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 1 | text | [Page](https://www.berkeleytownship.org/176/Ordinances-Financial-Documents) |  |
| Brick Township (1506) | Complete | 2024, 2025, 2026 | 2025 | 2025 |  |  |  |  |
| Toms River Township (1507) | Complete | 2024, 2025, 2026 | 2025 | 2025 |  |  |  |  |
| Eagleswood Township (1508) | Not started |  |  |  | 16 | by hand | [Page](https://eagleswoodtwpnj.us/) | No recent budget was found on its website |
| Harvey Cedars Borough (1509) | Statewide figures only |  |  |  | 12 | reconcile | [Page](https://www.harveycedars.org/cn/webpage.cfm?tpid=14871) | Its own budget raises some school tax |
| Island Heights Borough (1510) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 5 | text | [Page](https://islandheightsborough.gov/finance/) |  |
| Jackson Township (1511) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 5 | text | [Page](https://www.jacksontwpnj.net/Archive.aspx?AMID=37) |  |
| Lacey Township (1512) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 11 | scan | [Page](https://www.laceytownship.org/1242/Finance-Documents) |  |
| Lakehurst Borough (1513) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 11 | scan | [Page](https://www.lakehurst-nj.gov/department/finance.php) |  |
| Lakewood Township (1514) | Complete | 2025, 2026 | 2025 | 2025 |  |  |  |  |
| Lavallette Borough (1515) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 1 | text | [Page](https://www.lavallette.org/finance.html) |  |
| Little Egg Harbor Township (1516) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 5 | text | [Page](https://www.leht.com/finance/) |  |
| Long Beach Township (1517) | Statewide figures only |  |  |  | 12 | reconcile | [Page](https://www.longbeachtownship.com/revenue-finance/) | Its own budget raises some school tax |
| Manchester Township (1518) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 5 | text | [Page](https://manchestertwp.com/departments/department-of-finance/finance/budget-archive/) |  |
| Mantoloking Borough (1519) | Statewide figures only |  |  |  | 12 | reconcile | [Page](https://www.mantoloking.org/1232/Muncipal-Budgets-Audits-Annual-Debt-Stat) | The state database has no 2025 budget for it |
| Ocean Township (1520) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 5 | text | [Page](https://www.twpoceannj.gov/) |  |
| Ocean Gate Borough (1521) | Statewide figures only |  |  |  | 14 | by hand | [Page](https://oceangatenjgov.com/) | Its website was not found or did not answer |
| Pine Beach Borough (1522) | Not started |  |  |  | 16 | by hand | [Page](https://www.pinebeachnj.gov/financedepartment) | No recent budget was found on its website |
| Plumsted Township (1523) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 5 | text | [Page](https://www.plumsted.gov/1259/Budgets) |  |
| Point Pleasant Borough (1524) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 5 | text | [Page](https://ptboro.com/departments/borough-clerkadministrator/budgets-financials/) |  |
| Point Pleasant Beach Borough (1525) | Statewide figures only |  |  |  | 14 | by hand | [Page](https://www.pointpleasantbeach.gov/203/Point-Pleasant-Beach-Municipal-Budgets) | No recent budget was found on its website |
| Seaside Heights Borough (1526) | Statewide figures only |  |  |  | 14 | by hand | [Page](https://www.seaside-heightsnj.org/266/Finance) | No recent budget was found on its website; For 2025, the state database has $7,903,672 of property tax for the town, and the levy is $8,149,672 |
| Seaside Park Borough (1527) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 2 | text | [Page](https://www.seasideparknj.org/departments/finance.php) | Only an introduced budget was found for 2025 |
| Ship Bottom Borough (1528) | Statewide figures only |  |  |  | 14 | by hand | [Page](https://www.shipbottom.org/) | Its website was not found or did not answer; Its own budget raises some school tax |
| South Toms River Borough (1529) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 5 | text | [Page](https://www.southtomsriver.org/municipalfinancialinformation) |  |
| Stafford Township (1530) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 6 | text | [Page](https://www.staffordnj.gov/Archive.aspx?AMID=38) |  |
| Surf City Borough (1531) | Statewide figures only |  |  |  | 12 | reconcile | [Page](https://surfcitynj.org/finance-department/) | Only an introduced budget was found for 2025; Its own budget raises some school tax |
| Tuckerton Borough (1532) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 6 | text | [Page](https://tuckertonborough.com/government/departments/finance/) |  |
| Barnegat Township (1533) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 8 | text | [Page](https://www.barnegat.net/finance-office/budgets/) |  |

### Passaic County

| Town | Status | Budgets | Debt | Surplus | Batch | Group | Website | Notes |
| --- | --- | --- | --- | --- | ---: | --- | --- | --- |
| Bloomingdale Borough (1601) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 6 | text | [Page](https://www.bloomingdalenj.net/cn/webpage.cfm?tpid=13072) |  |
| Clifton City (1602) | Complete | 2024, 2025, 2026 | 2025 | 2025 |  |  |  |  |
| Haledon Borough (1603) | Complete | 2026 | 2024 | 2024 | 8 | text | [Page](https://www.haledonboronj.com/budget) |  |
| Hawthorne Borough (1604) | Not started |  |  |  | 13 | reconcile | [Page](https://www.hawthornenj.org/261/Financial-Documents) | For 2025, the state database has $19,930,205 of property tax for the town, and the levy is $18,732,228 |
| Little Falls Township (1605) | Not started |  |  |  | 17 | by hand | [Page](https://littlefallsnj.gov/budgets-financial-docs) | No recent budget was found on its website |
| North Haledon Borough (1606) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 6 | text | [Page](https://www.northhaledon.com/government/municipal_budget.php) |  |
| Passaic City (1607) | Complete | 2024, 2025, 2026 | 2025 | 2025 |  |  |  |  |
| Paterson City (1608) | Complete | 2024, 2025 | 2024 | 2024 |  |  |  |  |
| Pompton Lakes Borough (1609) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 6 | text | [Page](https://www.pomptonlakes-nj.gov/335/Financial-Documents) |  |
| Prospect Park Borough (1610) | Complete | 2024, 2025, 2026 | 2024 | 2024 | 2 | text | [Page](https://www.prospectpark.net/government/transparency/index.php) | Only an introduced budget was found for 2025 |
| Ringwood Borough (1611) | Not started |  |  |  | 17 | by hand | [Page](https://www.ringwoodnj.net/content/2347/2367/2406/default.aspx) | No recent budget was found on its website |
| Totowa Borough (1612) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 8 | text | [Page](https://www.totowanj.org/financials) |  |
| Wanaque Borough (1613) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 11 | scan | [Page](https://wanaquenj.gov/index.asp?SEC=A546A22A-E5AA-4640-B1B5-41CD776A17D1&Type=B_BASIC) |  |
| Wayne Township (1614) | Partial | 2024, 2025, 2026 | 2025 |  | 8 | text | [Page](https://waynetownship.com/finance/finance-documents/) |  |
| West Milford Township (1615) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 6 | text | [Page](https://www.westmilford.org/cn/formcenter/index.cfm?DID=456) |  |
| Woodland Park Borough (1616) | Not started |  |  |  | 17 | by hand | [Page](https://wpnj.us/) | No recent budget was found on its website |

### Salem County

| Town | Status | Budgets | Debt | Surplus | Batch | Group | Website | Notes |
| --- | --- | --- | --- | --- | ---: | --- | --- | --- |
| Alloway Township (1701) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 11 | scan | [Page](https://allowaytownship.com/budget-information) |  |
| Elmer Borough (1702) | Statewide figures only |  |  |  | 11 | scan | [Page](https://ecode360.com/documents/pub/EL4070/Budgets/) | Its documents are in a separate document portal |
| Elsinboro Township (1703) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 8 | text | [Page](https://elsinborotownship.com/budget-and-audits-elsinboro-township) |  |
| Lower Alloways Creek Township (1704) | Not started |  |  |  | 17 | by hand | [Page](https://www.lowerallowayscreek-nj.gov/) | Its website refuses scripts |
| Mannington Township (1705) | Complete | 2024, 2025 | 2025 | 2025 | 6 | text | [Page](https://manningtontwp.com/finance/) |  |
| Oldmans Township (1706) | Not started |  |  |  | 12 | scan | [Page](https://oldmanstownship.com/financials/) | No 2025 budget was found, only 2026 |
| Penns Grove Borough (1707) | Statewide figures only |  |  |  | 12 | reconcile | [Page](https://pennsgrove-nj.org/finance-office/) | The state database has no 2025 budget for it |
| Pennsville Township (1708) | Not started |  |  |  | 12 | scan | [Page](https://www.pennsville.org/Archive.aspx?AMID=37) | No 2025 budget was found, only 2026 |
| Pilesgrove Township (1709) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 6 | text | [Page](https://www.pilesgrovenj.org/219/Budgets) |  |
| Pittsgrove Township (1710) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 6 | text | [Page](https://www.pittsgrovetownship.com/departments/finance/budgets/) |  |
| Quinton Township (1711) | Not started |  |  |  | 17 | by hand | [Page](https://www.quintonnj.com/) | No recent budget was found on its website |
| Salem City (1712) | Statewide figures only |  |  |  | 12 | reconcile | [Page](https://cityofsalemnj.gov/public-documents/) | The state database has no 2025 budget for it |
| Carneys Point Township (1713) | Not started |  |  |  | 17 | by hand | [Page](http://www.carneyspointnj.gov/) | Its website was not found or did not answer |
| Upper Pittsgrove Township (1714) | Not started |  |  |  | 17 | by hand | [Page](https://upperpittsgrovenj.org/) | No recent budget was found on its website; For 2025, the state database has $0 of property tax for the town, and the levy is $779,030 |
| Woodstown Borough (1715) | Complete | 2024, 2025, 2026 | 2024 | 2024 | 6 | text | [Page](https://historicwoodstown.org/index.asp?SEC=5181D0CF-296D-459B-986B-6EF7DE0CBBF5&DE=DC2462CB-6811-48E1-B946-A9C40CFD211C&Type=B_PR) |  |

### Somerset County

| Town | Status | Budgets | Debt | Surplus | Batch | Group | Website | Notes |
| --- | --- | --- | --- | --- | ---: | --- | --- | --- |
| Bedminster Township (1801) | Not started |  |  |  | 17 | by hand | [Page](https://www.bedminster.us/government/financial_information) | No recent budget was found on its website |
| Bernards Township (1802) | Partial | 2024, 2025 | 2025 |  | 8 | text | [Page](https://www.bernards.org/government/documents/forms-documents/department-documents/financial-documents/2024) |  |
| Bernardsville Borough (1803) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 1 | text | [Page](https://bernardsville.gov/government/budgets/2024) |  |
| Bound Brook Borough (1804) | Statewide figures only |  |  |  | 11 | scan | [Page](https://ecode360.com/BO3867/documents/Budgets) | Its documents are in a separate document portal |
| Branchburg Township (1805) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 11 | scan | [Page](https://www.branchburg.nj.us/documents/index.php) |  |
| Bridgewater Township (1806) | Complete | 2025, 2026 | 2025 | 2025 |  |  |  |  |
| Far Hills Borough (1807) | Not started |  |  |  | 17 | by hand | [Page](https://www.farhillsnj.org/budget_financial_statements.php) | No recent budget was found on its website |
| Franklin Township (1808) | Complete | 2024, 2025, 2026 | 2025 | 2025 |  |  |  |  |
| Green Brook Township (1809) | Not started |  |  |  | 17 | by hand | [Page](https://www.greenbrooktwp.org/cms.php?page_id=18&page_name=Financial%20Reports) | No recent budget was found on its website |
| Hillsborough Township (1810) | Not started |  |  |  | 17 | by hand | [Page](http://www.hillsborough-nj.org/) | Its website refuses scripts |
| Manville Borough (1811) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 6 | text | [Page](https://www.manvillenj.org/365/Municipal-Budgets) |  |
| Millstone Borough (1812) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 1 | text | [Page](https://millstoneboro.org/ordinances_and_documents/budget_audit_documents.php) |  |
| Montgomery Township (1813) | Not started |  |  |  | 17 | by hand | [Page](https://www.montgomerynj.gov/228/Financial-Documents) | No recent budget was found on its website |
| North Plainfield Borough (1814) | Not started |  |  |  | 17 | by hand | [Page](https://northplainfieldnj.gov/government/budgets) | No recent budget was found on its website |
| Peapack-Gladstone Borough (1815) | Not started |  |  |  | 13 | reconcile | [Page](https://www.peapackgladstone.org/government/budgets/2025-1) | For 2025, the state database has $0 of property tax for the town, and the levy is $4,678,371 |
| Raritan Borough (1816) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 6 | text | [Page](https://www.raritanboro.org/) |  |
| Rocky Hill Borough (1817) | Partial | 2026 |  |  | 2 | text | [Page](https://www.rockyhill-nj.gov/216/Budget) | No 2025 budget, debt statement or audit was found, only its 2026 budget |
| Somerville Borough (1818) | Not started |  |  |  | 17 | by hand | [Page](https://www.somervillenj.org/) | Its website refuses scripts |
| South Bound Brook Borough (1819) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 6 | text | [Page](https://sbbnj.com/budgets-and-audits/) |  |
| Warren Township (1820) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 11 | scan | [Page](https://warrennj.org/Archive.aspx?AMID=38) | Its budget page was found, but the file could not be opened automatically |
| Watchung Borough (1821) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 6 | text | [Page](https://watchungnj.gov/government/budgets/2024-1) |  |

### Sussex County

| Town | Status | Budgets | Debt | Surplus | Batch | Group | Website | Notes |
| --- | --- | --- | --- | --- | ---: | --- | --- | --- |
| Andover Borough (1901) | Complete | 2024, 2025, 2026 | 2024 | 2025 | 2 | text | [Page](https://www.andoverboroughnj.org/1198/Annual-Municipal-Budgets) | Only an introduced budget was found for 2025 |
| Andover Township (1902) | Statewide figures only |  |  |  | 11 | scan | [Page](https://www.ecode360.com/documents/pub/AN2011/Budgets/) | Its documents are in a separate document portal |
| Branchville Borough (1903) | Complete | 2025 | 2025 | 2025 | 6 | text | [Page](https://branchvilleborough.org/municipal/financial_statements/) |  |
| Byram Township (1904) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 6 | text | [Page](https://www.byramtwp.org/index.php/town_hall/office_article/2022_municipal_budget_information) |  |
| Frankford Township (1905) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 6 | text | [Page](https://frankfordtownship.org/municipal/financialstatements/) |  |
| Franklin Borough (1906) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 6 | text | [Page](https://www.franklinborough.org/index.php/departments/finance/budget) |  |
| Fredon Township (1907) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 11 | scan | [Page](https://fredonnj.gov/document/2026-municipal-budget/) |  |
| Green Township (1908) | Not started |  |  |  | 12 | scan | [Page](https://www.greentwp.com:443/cn/webpage.cfm?tpid=14284) | Only an introduced budget was found for 2026 |
| Hamburg Borough (1909) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 6 | text | [Page](https://hamburgnj.org/departments/finance-department/) |  |
| Hampton Township (1910) | Not started |  |  |  | 12 | scan | [Page](https://www.hamptontownshipnj.info/1241/Township-Budget) | No 2025 budget was found, only 2026 |
| Hardyston Township (1911) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 6 | text | [Page](https://hardyston.com/directories/finance/municipal-budget/) |  |
| Hopatcong Borough (1912) | Partial | 2024, 2025, 2026 | 2024 |  | 11 | scan | [Page](https://hopatcong.org/departments/finance/budgets.php) | Its budget page was found, but the file could not be opened automatically |
| Lafayette Township (1913) | Complete | 2024 | 2025 | 2025 | 8 | text | [Page](https://www.lafayettetwp.org/municipal/financialstatements/) |  |
| Montague Township (1914) | Not started |  |  |  | 17 | by hand | [Page](https://www.montaguenj.org/departments___services/finance___treasurer/budgets.php) | Its website refuses scripts |
| Newton Town (1915) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 6 | text | [Page](http://www.newtontownhall.com/26/Finance) |  |
| Ogdensburg Borough (1916) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 6 | text | [Page](https://ogdensburgnj.org/departments/finance/) |  |
| Sandyston Township (1917) | Not started |  |  |  | 17 | by hand | [Page](http://www.sandystontownship.com/) | Its website refuses scripts |
| Sparta Township (1918) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 6 | text | [Page](https://www.spartanj.org/205/Annual-Budgets-Documents) |  |
| Stanhope Borough (1919) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 6 | text | [Page](https://stanhopenj.gov/government/financial/municipal-budgets/) |  |
| Stillwater Township (1920) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 8 | text | [Page](https://stillwatertownshipnj.com/government/budgets-and-audits/) |  |
| Sussex Borough (1921) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 6 | text | [Page](https://www.sussexboro.com/municipal/financialstatements/) |  |
| Vernon Township (1922) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 6 | text | [Page](https://www.vernontwp.com/index.php/government/codes-documents/annual-budget) |  |
| Walpack Township (1923) | Statewide figures only |  |  |  | 14 | by hand | [Page](https://walpackhistory.org/) | No recent budget was found on its website |
| Wantage Township (1924) | Complete | 2024, 2025, 2026 | 2024 | 2025 | 6 | text | [Page](https://wantagetwp.com/municipal/financial_statements/) |  |

### Union County

| Town | Status | Budgets | Debt | Surplus | Batch | Group | Website | Notes |
| --- | --- | --- | --- | --- | ---: | --- | --- | --- |
| Berkeley Heights Township (2001) | Complete | 2024, 2025, 2026 | 2025 | 2025 |  |  |  |  |
| Clark Township (2002) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 6 | text | [Page](https://www.ourclark.com/153/Finance-Department) |  |
| Cranford Township (2003) | Complete | 2025, 2026 | 2025 | 2025 |  |  |  |  |
| Elizabeth City (2004) | Complete | 2025, 2026 | 2025 | 2025 |  |  |  |  |
| Fanwood Borough (2005) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 6 | text | [Page](https://fanwoodnj.org/government/budgets-financial-statements/) |  |
| Garwood Borough (2006) | Complete | 2025, 2026 | 2025 | 2025 | 11 | scan | [Page](https://garwood.org/municipal_budgets) |  |
| Hillside Township (2007) | Not started |  |  |  | 13 | reconcile | [Page](https://hillsidenj.us/finance-department) | The state database has no 2025 budget for it |
| Kenilworth Borough (2008) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 6 | text | [Page](https://www.kenilworthborough.com/Archive.aspx?AMID=37) |  |
| Linden City (2009) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 11 | scan | [Page](https://drive.google.com/drive/folders/1m3bnWRLIfeb8Sxfrasm9Gq_z6y9tjd-O?usp=sharing) | Its documents are in a separate document portal |
| Mountainside Borough (2010) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 7 | text | [Page](https://www.mountainside-nj.com/department/finance-officetax-collector/) |  |
| New Providence Borough (2011) | Complete | 2025, 2026 | 2025 | 2025 |  |  |  |  |
| Plainfield City (2012) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 7 | text | [Page](https://plainfieldnj.gov/government/plainfield_municipal_finance.php) |  |
| Rahway City (2013) | Not started |  |  |  | 17 | by hand | [Page](https://cityofrahway.org/237/Revenue-Finance) | No recent budget was found on its website; The state database has no 2025 budget for it |
| Roselle Borough (2014) | Complete | 2024, 2025 | 2024 | 2024 | 11 | scan | [Page](https://www.boroughofroselle.com/departments/finance_department/audits___budgets.php) |  |
| Roselle Park Borough (2015) | Not started |  |  |  | 12 | scan | [Page](https://www.rosellepark.gov/190/Budget) |  |
| Scotch Plains Township (2016) | Complete | 2024, 2025, 2026 | 2025 | 2025 |  |  |  |  |
| Springfield Township (2017) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 8 | text | [Page](https://springfield-nj.us/departments/finance/) |  |
| Summit City (2018) | Complete | 2025 | 2025 | 2025 |  |  |  |  |
| Union Township (2019) | Not started |  |  |  | 12 | scan | [Page](https://www.uniontownship.com/139/Fiscal-Audit-Budget) | Only an introduced budget was found for 2025 |
| Westfield Town (2020) | Complete | 2025 | 2025 | 2025 |  |  |  |  |
| Winfield Township (2021) | Partial | 2024, 2025 |  |  | 7 | text | [Page](https://www.winfield-nj.org/budgets--audits.html) |  |

### Warren County

| Town | Status | Budgets | Debt | Surplus | Batch | Group | Website | Notes |
| --- | --- | --- | --- | --- | ---: | --- | --- | --- |
| Allamuchy Township (2101) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 7 | text | [Page](https://allamuchynj.org/budgets) |  |
| Alpha Borough (2102) | Partial | 2026 |  |  | 8 | text | [Page](https://www.alphaboronj.org/offices/finance_office/index.php) |  |
| Belvidere Town (2103) | Not started |  |  |  | 17 | by hand | [Page](https://www.belviderenj.net/) | Its website refuses scripts |
| Blairstown Township (2104) | Not started |  |  |  | 12 | scan | [Page](https://www.blairstowntownship.org/departments/finance_officer_(cmfo).php) |  |
| Franklin Township (2105) | Not started |  |  |  | 12 | scan | [Page](https://www.franklintwpwarren.org/municipal-budgets/) |  |
| Frelinghuysen Township (2106) | Not started |  |  |  | 17 | by hand | [Page](http://www.frelinghuysen-nj.us/) | Its website refuses scripts |
| Greenwich Township (2107) | Not started |  |  |  | 17 | by hand | [Page](http://www.greenwichtwp.com/) | No recent budget was found on its website |
| Hackettstown Town (2108) | Not started |  |  |  | 12 | scan | [Page](https://www.hackettstown.net/Archive.aspx?AMID=37) | Its budget page was found, but the file could not be opened automatically |
| Hardwick Township (2109) | Partial | 2024, 2026 |  |  | 8 | text | [Page](https://www.hardwicktwp.com/budgets/2024-budget/) |  |
| Harmony Township (2110) | Complete | 2025 | 2025 | 2025 | 8 | text | [Page](https://harmonytwp-nj.gov/resources/budget/) |  |
| Hope Township (2111) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 7 | text | [Page](https://www.hopetwp-nj.us/local-municipal-budget) |  |
| Independence Township (2112) | Partial | 2024, 2025, 2026 |  | 2024 | 8 | text | [Page](https://independencenj.com/municipal-budget-and-finances/) |  |
| Knowlton Township (2113) | Not started |  |  |  | 12 | scan | [Page](https://knowlton-nj.com/government/budgets/) |  |
| Liberty Township (2114) | Not started |  |  |  | 17 | by hand | [Page](https://www.libertytownship.org/) | No recent budget was found on its website |
| Lopatcong Township (2115) | Not started |  |  |  | 17 | by hand | [Page](http://www.lopatcongtwp.com/) | Its website refuses scripts |
| Mansfield Township (2116) | Not started |  |  |  | 12 | scan | [Page](https://www.mansfieldtownship-nj.gov/index.php/offices/finance-office) |  |
| Oxford Township (2117) | Not started |  |  |  | 17 | by hand | [Page](https://oxfordtwpnj.org/) | No recent budget was found on its website |
| Phillipsburg Town (2119) | Complete | 2024, 2025, 2026 | 2024 | 2024 | 7 | text | [Page](https://phillipsburgnj.org/our-town/departments/finance/budgets/) |  |
| Pohatcong Township (2120) | Complete | 2024, 2025, 2026 | 2025 | 2024 | 7 | text | [Page](https://www.pohatcongtwp.org/) |  |
| Washington Borough (2121) | Not started |  |  |  | 12 | scan | [Page](https://www.washingtonboro-nj.gov/Archive.aspx?AMID=36) | Its budget page was found, but the file could not be opened automatically |
| Washington Township (2122) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 7 | text | [Page](https://www.washington-twp-warren.org/government/township_administration/financial_information.php) |  |
| White Township (2123) | Complete | 2024, 2025, 2026 | 2025 | 2025 | 7 | text | [Page](https://www.white-township.com/new-page-5) |  |
