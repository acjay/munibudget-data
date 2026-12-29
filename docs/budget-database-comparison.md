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
| Aberdeen Township | 2025 | 26,453,579 | 0 | 0 | 960,275 |
| Aberdeen Township | 2026 | 27,816,124 | +29,840 | +29,840 | 896,133 |
| Absecon City | 2024 | 12,280,261 | 0 | -323,887 | 323,887 |
| Absecon City | 2025 | 12,122,569 | 0 | -2,800 | 2,800 |
| Alexandria Township | 2024 | 3,779,716 | 0 | -175,464 | 175,464 |
| Alexandria Township | 2025 | 3,883,707 | 0 | -212,976 | 212,976 |
| Allamuchy Township | 2024 | 4,476,597 | 0 | -57,434 | 57,434 |
| Allamuchy Township | 2025 | 4,477,807 | 0 | -95,166 | 95,166 |
| Allamuchy Township | 2026 | 4,552,753 | 0 | -118,543 | 118,543 |
| Allendale Borough | 2024 | 16,659,501 | 0 | -52,775 | 52,775 |
| Allendale Borough | 2025 | 17,466,876 | 0 | -19,356 | 19,356 |
| Allendale Borough | 2026 | 18,602,004 | 0 | -28,981 | 28,981 |
| Allenhurst Borough | 2024 | 7,272,920 | 0 | -7,153 | 12,153 |
| Allenhurst Borough | 2025 | 7,561,037 | 0 | 0 | 32,514 |
| Allenhurst Borough | 2026 | 8,182,116 | 0 | 0 | 157,675 |
| Allentown Borough | 2024 | 3,181,469 | 0 | -336,603 | 336,603 |
| Allentown Borough | 2025 | 3,137,660 | 0 | -191,177 | 191,177 |
| Alloway Township | 2024 | 2,305,102 | 0 | -85,563 | 144,063 |
| Alloway Township | 2025 | 2,273,345 | 0 | -74,123 | 74,123 |
| Alloway Township | 2026 | 2,371,924 | +49,491 | -49,944 | 49,944 |
| Alpha Borough | 2026 | 7,002,537 | 0 | -3,494,609 | 3,405,609 |
| Andover Borough | 2024 | 882,224 | 0 | -234,324 | 142,463 |
| Andover Borough | 2025 | 806,785 | 0 | -4,500 | 4,500 |
| Andover Borough | 2026 | 821,637 | 0 | -500 | 500 |
| Asbury Park City | 2025 | 61,885,552 | 0 | -1,676,857 | 1,689,583 |
| Asbury Park City | 2026 | 63,085,014 | 0 | -548,462 | 548,462 |
| Atlantic City | 2024 | 283,869,384 | 0 | -29,132,944 | 29,132,944 |
| Atlantic City | 2025 | 279,855,151 | 0 | -21,971,849 | 21,971,849 |
| Atlantic City | 2026 | 283,841,910 | 0 | -9,743,831 | 9,743,831 |
| Atlantic Highlands Borough | 2024 | 9,646,526 | +116,533 | -621,434 | 621,434 |
| Atlantic Highlands Borough | 2025 | 9,697,854 | 0 | -426,104 | 426,104 |
| Atlantic Highlands Borough | 2026 | 9,903,992 | 0 | -242,729 | 242,729 |
| Avalon Borough | 2024 | 35,805,409 | 0 | -47,902 | 47,902 |
| Avalon Borough | 2025 | 36,487,090 | 0 | -248,080 | 248,080 |
| Avalon Borough | 2026 | 38,708,424 | 0 | -2,469,414 | 1,497,068 |
| Barnegat Township | 2024 | 34,598,841 | 0 | -382,026 | 382,026 |
| Barnegat Township | 2025 | 35,708,658 | 0 | -417,115 | 417,115 |
| Barnegat Township | 2026 | 37,259,261 | 0 | -439,580 | 439,580 |
| Barrington Borough | 2024 | 10,172,194 | 0 | -45,781 | 47,781 |
| Barrington Borough | 2025 | 10,690,195 | 0 | -48,391 | 50,391 |
| Barrington Borough | 2026 | 11,271,675 | 0 | -13,937 | 13,937 |
| Bayonne City | 2025 | 167,387,015 | 0 | -3,358,650 | 3,358,650 |
| Beachwood Borough | 2024 | 12,950,927 | 0 | -323,035 | 323,035 |
| Beachwood Borough | 2025 | 12,618,040 | 0 | -186,724 | 186,724 |
| Bellmawr Borough | 2024 | 17,887,657 | -2,400 | -60,124 | 60,124 |
| Bellmawr Borough | 2025 | 18,723,631 | 0 | -104,121 | 104,121 |
| Bellmawr Borough | 2026 | 19,274,804 | 0 | -69,738 | 69,738 |
| Belmar Borough | 2025 | 23,940,354 | 0 | -778,969 | 778,969 |
| Belmar Borough | 2026 | 26,196,030 | 0 | 0 | 1,844,687 |
| Bergenfield Borough | 2024 | 45,581,107 | 0 | 0 | 702,742 |
| Bergenfield Borough | 2025 | 47,641,900 | 0 | 0 | 420,285 |
| Bergenfield Borough | 2026 | 50,733,205 | 0 | 0 | 1,609,191 |
| Berkeley Heights Township | 2024 | 31,116,236 | 0 | -1,869,611 | 1,869,611 |
| Berkeley Heights Township | 2025 | 30,535,150 | 0 | -159,840 | 159,840 |
| Berkeley Heights Township | 2026 | 34,771,365 | +199,998 | -1,273,316 | 1,273,316 |
| Berkeley Township | 2024 | 61,450,458 | -5,248,912 | -716,339 | 716,339 |
| Berkeley Township | 2025 | 62,814,771 | -3,370 | -487,008 | 483,638 |
| Berkeley Township | 2026 | 68,600,648 | +546,964 | +2,000 | 941,396 |
| Berlin Borough | 2024 | 10,027,312 | -172,900 | -174,680 | 174,680 |
| Berlin Borough | 2025 | 10,617,320 | 0 | -17,843 | 17,843 |
| Berlin Borough | 2026 | 11,182,754 | 0 | -2,960 | 2,960 |
| Berlin Township | 2024 | 12,137,559 | 0 | -52,884 | 52,884 |
| Berlin Township | 2025 | 13,008,900 | 0 | -506,283 | 506,283 |
| Berlin Township | 2026 | 16,152,051 | 0 | -122,736 | 122,736 |
| Bernards Township | 2024 | 46,252,884 | 0 | -324,007 | 324,007 |
| Bernards Township | 2025 | 48,534,609 | 0 | -306,369 | 306,369 |
| Bernardsville Borough | 2024 | 18,555,804 | 0 | -33,880 | 33,880 |
| Bernardsville Borough | 2025 | 21,282,312 | 0 | -46,442 | 46,442 |
| Bernardsville Borough | 2026 | 21,601,633 | 0 | -38,166 | 38,166 |
| Bethlehem Township | 2024 | 3,580,011 | 0 | -209,452 | 209,452 |
| Bethlehem Township | 2025 | 4,023,340 | +74,900 | -246,232 | 246,232 |
| Bethlehem Township | 2026 | 3,767,575 | 0 | -244,235 | 244,235 |
| Bloomfield Township | 2025 | 104,421,536 | 0 | -3,241,289 | 3,241,289 |
| Bloomfield Township | 2026 | 114,514,853 | 0 | -4,129,731 | 4,129,731 |
| Bloomingdale Borough | 2024 | 14,416,217 | 0 | -27,152 | 27,152 |
| Bloomingdale Borough | 2025 | 15,410,672 | 0 | -38,920 | 38,920 |
| Bloomingdale Borough | 2026 | 16,628,784 | 0 | -20,491 | 20,491 |
| Boonton Town | 2024 | 17,182,605 | 0 | 0 | 195,482 |
| Boonton Town | 2025 | 16,726,438 | 0 | -209,236 | 209,236 |
| Boonton Town | 2026 | 17,769,364 | 0 | -242,640 | 242,640 |
| Boonton Township | 2024 | 8,673,649 | +3,000 | -61,104 | 269,608 |
| Boonton Township | 2025 | 8,542,847 | 0 | -194,960 | 194,960 |
| Boonton Township | 2026 | 8,641,297 | 0 | -59,606 | 59,606 |
| Bordentown Township | 2026 | 19,841,365 | 0 | -1,026,461 | 1,026,461 |
| Branchburg Township | 2024 | 26,224,665 | 0 | -127,786 | 127,786 |
| Branchburg Township | 2025 | 27,405,356 | 0 | -155,079 | 215,079 |
| Branchburg Township | 2026 | 28,437,329 | 0 | -233,986 | 233,986 |
| Branchville Borough | 2025 | 1,533,580 | 0 | -55,966 | 55,966 |
| Brick Township | 2024 | 117,737,525 | 0 | -235,773 | 235,773 |
| Brick Township | 2025 | 122,711,490 | 0 | -526,721 | 526,721 |
| Brick Township | 2026 | 127,101,799 | 0 | -333,476 | 333,476 |
| Bridgeton City | 2024 | 29,437,522 | +98,581 | -181,230 | 181,230 |
| Bridgewater Township | 2025 | 51,528,534 | 0 | -2,464,992 | 979,760 |
| Bridgewater Township | 2026 | 54,903,723 | 0 | -404,300 | 404,300 |
| Brielle Borough | 2024 | 13,353,805 | 0 | -266,141 | 266,141 |
| Brielle Borough | 2025 | 14,140,698 | 0 | -39,978 | 39,978 |
| Brielle Borough | 2026 | 14,167,912 | 0 | -17,559 | 17,559 |
| Brooklawn Borough | 2026 | 4,792,113 | 0 | 0 | 73,903 |
| Buena Vista Township | 2024 | 6,332,910 | 0 | +642,589 | 2,897 |
| Buena Vista Township | 2025 | 6,872,274 | 0 | +355,103 | 402,897 |
| Buena Vista Township | 2026 | 7,094,699 | 0 | -2,897 | 2,897 |
| Burlington Township | 2024 | 28,114,246 | 0 | -312,229 | 312,229 |
| Burlington Township | 2025 | 27,803,650 | 0 | -38,916 | 38,916 |
| Burlington Township | 2026 | 29,808,475 | 0 | -53,594 | 53,594 |
| Butler Borough | 2025 | 14,123,624 | -470,887 | +52,016 | 34,926 |
| Butler Borough | 2026 | 14,903,865 | 0 | -48,115 | 48,115 |
| Byram Township | 2024 | 12,855,331 | 0 | 0 | 145,984 |
| Byram Township | 2025 | 13,465,387 | 0 | -208,736 | 208,736 |
| Byram Township | 2026 | 14,226,781 | -10,000 | -154,208 | 154,208 |
| Camden City | 2025 | 234,836,130 | 0 | 0 | 4,051,477 |
| Camden City | 2026 | 249,446,944 | 0 | -4,932,964 | 4,932,964 |
| Cape May City | 2024 | 26,906,960 | -178,484 | -82,893 | 82,893 |
| Cape May City | 2025 | 28,235,635 | 0 | -688,269 | 688,269 |
| Carlstadt Borough | 2024 | 29,843,205 | 0 | -738,830 | 738,830 |
| Carlstadt Borough | 2025 | 34,481,104 | 0 | -1,509,235 | 1,509,235 |
| Carlstadt Borough | 2026 | 33,362,045 | 0 | -263,944 | 263,944 |
| Chatham Borough | 2025 | 18,410,232 | 0 | -20,846 | 20,846 |
| Chatham Borough | 2026 | 19,064,516 | 0 | -6,487 | 6,487 |
| Chatham Township | 2024 | 19,430,175 | 0 | -327,710 | 327,710 |
| Chatham Township | 2025 | 20,925,032 | 0 | -1,520,930 | 1,520,930 |
| Chatham Township | 2026 | 21,318,940 | 0 | -277,722 | 277,722 |
| Cherry Hill Township | 2025 | 81,705,720 | 0 | -264,806 | 237,702 |
| Cherry Hill Township | 2026 | 84,388,987 | 0 | -271,782 | 244,678 |
| Chesilhurst Borough | 2024 | 4,204,378 | 0 | 0 | 216,558 |
| Chesilhurst Borough | 2025 | 3,919,581 | 0 | 0 | 174,337 |
| Chesilhurst Borough | 2026 | 4,921,268 | 0 | 0 | 1,028,685 |
| Chester Borough | 2024 | 5,416,037 | 0 | 0 | 54,171 |
| Chester Borough | 2025 | 6,041,282 | 0 | -573,625 | 572,625 |
| Chester Borough | 2026 | 5,895,042 | 0 | -205,046 | 205,046 |
| Chester Township | 2024 | 15,815,841 | 0 | -89,834 | 89,834 |
| Chester Township | 2025 | 17,222,944 | 0 | -32,694 | 32,694 |
| Chester Township | 2026 | 16,560,249 | 0 | -28,538 | 28,538 |
| Cinnaminson Township | 2024 | 21,918,574 | 0 | -655,664 | 1,971,472 |
| Cinnaminson Township | 2025 | 21,120,000 | 0 | 0 | 418,742 |
| Cinnaminson Township | 2026 | 21,208,000 | 0 | -402,333 | 402,333 |
| Clark Township | 2024 | 30,447,179 | 0 | -58,194 | 13,194 |
| Clark Township | 2025 | 33,625,772 | 0 | -2,146,812 | 2,125,351 |
| Clark Township | 2026 | 32,597,505 | 0 | -115,410 | 115,410 |
| Clayton Borough | 2024 | 9,513,359 | 0 | -68,717 | 428,518 |
| Clayton Borough | 2025 | 9,831,167 | 0 | -160,601 | 410,499 |
| Clayton Borough | 2026 | 10,401,034 | 0 | -68,095 | 68,095 |
| Clementon Borough | 2024 | 7,477,809 | 0 | -382,868 | 382,868 |
| Clementon Borough | 2026 | 8,105,359 | 0 | -553,742 | 553,742 |
| Cliffside Park Borough | 2024 | 54,757,206 | 0 | -8,027,994 | 8,027,994 |
| Cliffside Park Borough | 2025 | 52,904,506 | 0 | -5,272,490 | 5,272,490 |
| Cliffside Park Borough | 2026 | 53,057,159 | 0 | -381,246 | 381,246 |
| Clifton City | 2024 | 139,323,951 | 0 | -8,151,024 | 3,634,624 |
| Clifton City | 2025 | 139,431,509 | 0 | 0 | 1,330,911 |
| Clifton City | 2026 | 143,306,264 | 0 | -997,980 | 997,980 |
| Clinton Town | 2024 | 5,977,916 | -217 | -174,494 | 174,277 |
| Clinton Town | 2025 | 6,209,315 | 0 | 0 | 32,714 |
| Clinton Town | 2026 | 6,493,113 | +106,760 | +900,000 | 110,796 |
| Collingswood Borough | 2026 | 22,297,540 | 0 | -120,781 | 120,781 |
| Colts Neck Township | 2024 | 17,713,677 | 0 | -25,011 | 25,011 |
| Colts Neck Township | 2025 | 20,077,504 | 0 | -58,748 | 58,748 |
| Colts Neck Township | 2026 | 19,118,182 | 0 | -37,810 | 37,810 |
| Commercial Township | 2024 | 4,429,309 | 0 | -623,524 | 623,524 |
| Commercial Township | 2025 | 4,298,617 | 0 | -488,345 | 488,345 |
| Commercial Township | 2026 | 4,673,910 | 0 | -448,036 | 448,036 |
| Cranbury Township | 2024 | 14,010,482 | 0 | 0 | 374,783 |
| Cranbury Township | 2025 | 14,096,480 | 0 | 0 | 1,910 |
| Cranford Township | 2025 | 48,243,383 | 0 | 0 | 109,474 |
| Cranford Township | 2026 | 51,315,979 | 0 | 0 | 780,370 |
| Cresskill Borough | 2024 | 25,712,854 | 0 | -426,915 | 426,915 |
| Cresskill Borough | 2025 | 26,449,007 | -10,066 | -10,066 | 10,066 |
| Cresskill Borough | 2026 | 27,842,059 | 0 | -2,322 | 2,322 |
| Delanco Township | 2026 | 8,823,506 | 0 | -570,386 | 577,886 |
| Delran Township | 2024 | 19,364,211 | 0 | -319,229 | 319,229 |
| Delran Township | 2025 | 20,380,000 | 0 | -148,135 | 148,135 |
| Delran Township | 2026 | 21,349,662 | 0 | 0 | 620,847 |
| Dennis Township | 2024 | 5,456,597 | 0 | -18,263 | 18,263 |
| Dennis Township | 2025 | 5,866,522 | 0 | -7,999 | 7,999 |
| Dennis Township | 2026 | 6,115,151 | 0 | -155,482 | 155,482 |
| Deptford Township | 2024 | 39,868,455 | 0 | -291,198 | 291,198 |
| Deptford Township | 2025 | 41,436,416 | 0 | -980,110 | 980,110 |
| Deptford Township | 2026 | 43,433,459 | 0 | -418,896 | 418,896 |
| Dover Town | 2024 | 31,493,580 | 0 | -205,916 | 205,916 |
| Dover Town | 2025 | 33,080,639 | 0 | -411,203 | 411,203 |
| Downe Township | 2024 | 2,227,784 | 0 | 0 | 464,332 |
| Downe Township | 2025 | 2,954,488 | 0 | 0 | 88,312 |
| Downe Township | 2026 | 2,260,648 | 0 | -104,655 | 104,655 |
| Dunellen Borough | 2025 | 11,043,715 | 0 | 0 | 0 |
| Dunellen Borough | 2026 | 11,676,642 | 0 | -2,579 | 2,579 |
| East Amwell Township | 2024 | 2,865,244 | -250,000 | -51,490 | 51,590 |
| East Amwell Township | 2025 | 3,082,159 | -51 | 0 | 136,346 |
| East Brunswick Township | 2025 | 81,469,456 | +386,861 | -201,599 | 201,599 |
| East Brunswick Township | 2026 | 89,410,072 | 0 | -64,464 | 64,464 |
| East Greenwich Township | 2024 | 10,149,000 | 0 | -357,089 | 322,089 |
| East Greenwich Township | 2025 | 10,655,000 | 0 | 0 | 413,764 |
| East Greenwich Township | 2026 | 11,200,000 | 0 | -314,362 | 314,362 |
| East Hanover Township | 2024 | 29,983,526 | 0 | -1,190,045 | 1,190,045 |
| East Hanover Township | 2026 | 33,995,393 | 0 | -604,116 | 604,116 |
| East Newark Borough | 2024 | 5,482,434 | 0 | -173,694 | 173,694 |
| East Newark Borough | 2025 | 6,719,118 | +861 | -1,974,316 | 1,974,211 |
| East Newark Borough | 2026 | 5,688,741 | 0 | -59,890 | 59,890 |
| East Orange City | 2024 | 185,129,021 | 0 | -18,445,573 | 18,445,573 |
| East Orange City | 2025 | 173,104,111 | -484,084 | -4,409,268 | 3,925,184 |
| East Rutherford Borough | 2024 | 31,156,763 | 0 | 0 | 173,233 |
| East Rutherford Borough | 2025 | 32,908,690 | 0 | 0 | 65,740 |
| East Rutherford Borough | 2026 | 34,147,625 | 0 | -287,992 | 287,992 |
| Eatontown Borough | 2024 | 32,552,449 | 0 | -260,855 | 250,855 |
| Eatontown Borough | 2025 | 34,196,025 | 0 | -280,100 | 280,100 |
| Eatontown Borough | 2026 | 35,598,752 | 0 | -87,202 | 87,202 |
| Edgewater Park Township | 2024 | 11,321,657 | +1,203 | -660,449 | 661,652 |
| Edgewater Park Township | 2025 | 11,257,349 | 0 | -214,042 | 214,042 |
| Edgewater Park Township | 2026 | 12,161,430 | 0 | -254,980 | 254,980 |
| Edison Township | 2024 | 175,929,229 | 0 | -7,135,996 | 7,135,996 |
| Edison Township | 2025 | 175,549,333 | 0 | -2,256,604 | 2,256,604 |
| Edison Township | 2026 | 181,851,487 | -2,000 | -2,196,921 | 2,196,921 |
| Egg Harbor Township | 2024 | 50,217,416 | 0 | -284,657 | 284,657 |
| Egg Harbor Township | 2025 | 52,826,120 | 0 | -417,735 | 851,087 |
| Egg Harbor Township | 2026 | 56,944,522 | 0 | -272,294 | 272,294 |
| Elizabeth City | 2025 | 333,829,119 | 0 | 0 | 5,899,132 |
| Elizabeth City | 2026 | 347,799,057 | 0 | 0 | 4,479,661 |
| Elmwood Park Borough | 2026 | 41,403,464 | 0 | 0 | 112,517 |
| Elsinboro Township | 2024 | 920,360 | 0 | -231,978 | 8,305 |
| Elsinboro Township | 2025 | 1,064,169 | 0 | -147,349 | 147,349 |
| Elsinboro Township | 2026 | 960,924 | 0 | -11,094 | 7,555 |
| Emerson Borough | 2024 | 15,815,200 | 0 | 0 | 266,687 |
| Emerson Borough | 2025 | 16,774,933 | 0 | -176,156 | 176,156 |
| Emerson Borough | 2026 | 16,904,285 | 0 | -237,687 | 240,687 |
| Englewood City | 2024 | 77,358,955 | 0 | -100,883 | 100,883 |
| Englewood City | 2025 | 81,574,119 | 0 | -1,055,822 | 1,055,822 |
| Englishtown Borough | 2024 | 2,815,971 | +1,500 | -392 | 1,892 |
| Englishtown Borough | 2025 | 3,016,119 | 0 | -2,527 | 2,527 |
| Englishtown Borough | 2026 | 3,396,563 | -30,991 | -30,991 | 28,991 |
| Essex Fells Borough | 2024 | 6,874,382 | 0 | -2,270 | 2,270 |
| Essex Fells Borough | 2025 | 7,103,586 | 0 | -25,464 | 25,464 |
| Essex Fells Borough | 2026 | 7,416,611 | 0 | 0 | 15,271 |
| Evesham Township | 2024 | 45,812,297 | 0 | -1,219,681 | 1,219,681 |
| Evesham Township | 2025 | 48,126,000 | 0 | 0 | 995,056 |
| Evesham Township | 2026 | 48,718,716 | 0 | 0 | 268,663 |
| Fair Lawn Borough | 2024 | 62,582,021 | -2,727,677 | 0 | 39,000 |
| Fair Lawn Borough | 2025 | 64,960,280 | 0 | 0 | 37,652 |
| Fair Lawn Borough | 2026 | 67,706,891 | 0 | 0 | 85,387 |
| Fairfield Township | 2024 | 26,640,750 | 0 | -119,825 | 119,825 |
| Fanwood Borough | 2024 | 11,383,664 | 0 | 0 | 228,781 |
| Fanwood Borough | 2025 | 13,407,436 | 0 | -1,401,493 | 1,401,493 |
| Fanwood Borough | 2026 | 13,272,677 | 0 | 0 | 530,943 |
| Farmingdale Borough | 2024 | 1,204,710 | 0 | -39,000 | 39,000 |
| Farmingdale Borough | 2025 | 1,232,422 | 0 | -12,353 | 12,353 |
| Farmingdale Borough | 2026 | 1,278,743 | 0 | -8,701 | 8,701 |
| Flemington Borough | 2024 | 8,643,219 | 0 | -510,061 | 510,061 |
| Florence Township | 2024 | 14,807,004 | 0 | 0 | 92,158 |
| Florence Township | 2025 | 15,456,304 | 0 | -46,936 | 46,936 |
| Florence Township | 2026 | 16,458,211 | 0 | 0 | 3,068 |
| Florham Park Borough | 2024 | 25,670,065 | 0 | 0 | 19,864 |
| Florham Park Borough | 2025 | 25,796,400 | 0 | 0 | 28,471 |
| Florham Park Borough | 2026 | 27,316,010 | 0 | 0 | 142,746 |
| Folsom Borough | 2024 | 1,627,174 | 0 | -252,763 | 252,763 |
| Folsom Borough | 2025 | 1,711,896 | 0 | -7,313 | 282,341 |
| Folsom Borough | 2026 | 1,742,057 | 0 | -238,281 | 238,281 |
| Fort Lee Borough | 2024 | 94,601,575 | 0 | -483,125 | 483,125 |
| Fort Lee Borough | 2025 | 98,433,838 | 0 | -1,853,611 | 1,853,611 |
| Fort Lee Borough | 2026 | 104,868,800 | 0 | -1,413,453 | 1,413,453 |
| Frankford Township | 2024 | 4,846,414 | 0 | 0 | 83,587 |
| Frankford Township | 2025 | 4,907,576 | -9,950 | 0 | 41,343 |
| Frankford Township | 2026 | 5,551,077 | 0 | -10,000 | 30,184 |
| Franklin Borough | 2024 | 8,664,242 | -20,000 | -97,398 | 97,998 |
| Franklin Borough | 2025 | 9,131,247 | 0 | -33,237 | 33,237 |
| Franklin Borough | 2026 | 9,832,941 | 0 | -258,766 | 258,766 |
| Franklin Township | 2024 | 18,147,985 | 0 | -438,792 | 651,237 |
| Franklin Township | 2025 | 19,200,670 | 0 | -530,054 | 530,054 |
| Franklin Township | 2026 | 19,294,128 | 0 | -280,222 | 280,222 |
| Franklin Township | 2024 | 71,762,082 | 0 | -2,754,943 | 2,754,943 |
| Franklin Township | 2025 | 73,918,331 | 0 | -719,806 | 719,806 |
| Franklin Township | 2026 | 75,455,646 | 0 | -459,487 | 459,487 |
| Fredon Township | 2024 | 3,562,043 | 0 | 0 | 0 |
| Fredon Township | 2025 | 3,623,861 | 0 | -23,153 | 23,153 |
| Fredon Township | 2026 | 3,678,476 | +21,676 | 0 | 0 |
| Frenchtown Borough | 2024 | 2,553,304 | 0 | -824,129 | 59,656 |
| Frenchtown Borough | 2025 | 3,120,000 | 0 | -287,498 | 287,498 |
| Frenchtown Borough | 2026 | 2,886,272 | 0 | 0 | 89,799 |
| Garfield City | 2024 | 46,072,520 | -10,000 | 0 | 229,339 |
| Garfield City | 2025 | 46,453,730 | 0 | 0 | 0 |
| Garfield City | 2026 | 49,276,211 | -33 | -16,299 | 16,299 |
| Garwood Borough | 2025 | 11,394,780 | 0 | -46,342 | 46,342 |
| Garwood Borough | 2026 | 12,107,952 | 0 | -141,544 | 141,544 |
| Gibbsboro Borough | 2024 | 5,282,754 | 0 | -1,647,561 | 1,647,561 |
| Gibbsboro Borough | 2025 | 4,782,375 | 0 | -1,031,793 | 1,031,793 |
| Gibbsboro Borough | 2026 | 4,369,644 | 0 | -196,573 | 195,553 |
| Glassboro Borough | 2024 | 31,179,675 | 0 | -1,428,287 | 1,428,287 |
| Glassboro Borough | 2025 | 32,823,572 | -192 | -1,570,377 | 1,570,377 |
| Glassboro Borough | 2026 | 34,290,470 | 0 | -1,453,479 | 1,453,479 |
| Glen Ridge Borough | 2024 | 17,945,980 | 0 | -40,740 | 40,740 |
| Glen Ridge Borough | 2025 | 18,485,308 | 0 | -30,299 | 30,299 |
| Glen Ridge Borough | 2026 | 19,875,835 | 0 | -16,153 | 16,153 |
| Glen Rock Borough | 2025 | 25,832,267 | 0 | 0 | 65,172 |
| Hackensack City | 2025 | 132,391,327 | 0 | -846,425 | 846,425 |
| Hackensack City | 2026 | 146,451,219 | 0 | -330,519 | 330,519 |
| Haddon Heights Borough | 2024 | 10,049,281 | 0 | -126,964 | 126,964 |
| Haddon Heights Borough | 2025 | 11,557,630 | 0 | -566,014 | 566,014 |
| Haddonfield Borough | 2024 | 27,219,602 | 0 | -5,902,728 | 5,902,728 |
| Haddonfield Borough | 2025 | 25,041,640 | 0 | -206,515 | 206,515 |
| Haddonfield Borough | 2026 | 25,005,957 | 0 | -1,043,058 | 1,043,058 |
| Hainesport Township | 2024 | 4,646,462 | 0 | -291,317 | 291,317 |
| Hainesport Township | 2025 | 5,301,707 | 0 | 0 | 0 |
| Hainesport Township | 2026 | 5,712,220 | 0 | -225,470 | 224,470 |
| Hamburg Borough | 2024 | 4,298,928 | 0 | 0 | 174,835 |
| Hamburg Borough | 2025 | 4,143,910 | 0 | 0 | 5,171 |
| Hamburg Borough | 2026 | 4,189,544 | 0 | -7 | 89,120 |
| Hamilton Township | 2024 | 162,582,567 | 0 | -1,154,780 | 1,154,780 |
| Hamilton Township | 2025 | 175,430,936 | 0 | -2,889,615 | 2,889,615 |
| Hamilton Township | 2026 | 179,132,998 | 0 | 0 | 1,655,603 |
| Hammonton Town | 2024 | 17,402,857 | 0 | 0 | 536,652 |
| Hammonton Town | 2025 | 17,081,739 | 0 | 0 | 22,217 |
| Hammonton Town | 2026 | 18,047,650 | 0 | 0 | 12,209 |
| Hampton Borough | 2024 | 1,501,807 | 0 | -1,515 | 1,515 |
| Hanover Township | 2024 | 32,625,165 | 0 | -25,199 | 25,199 |
| Hanover Township | 2025 | 32,893,929 | 0 | -235,984 | 45,984 |
| Hanover Township | 2026 | 33,813,754 | 0 | -3,482 | 3,482 |
| Harding Township | 2024 | 11,288,550 | 0 | -266,375 | 266,375 |
| Harding Township | 2025 | 11,277,288 | 0 | -83,344 | 83,344 |
| Harding Township | 2026 | 11,509,348 | 0 | -58,713 | 58,713 |
| Hardwick Township | 2024 | 1,624,604 | 0 | -51,879 | 51,879 |
| Hardwick Township | 2026 | 1,718,084 | 0 | -1,506 | 1,506 |
| Hardyston Township | 2024 | 12,732,367 | -7,969,028 | -272,369 | 272,369 |
| Hardyston Township | 2025 | 13,035,733 | 0 | -165,698 | 165,698 |
| Hardyston Township | 2026 | 13,521,966 | 0 | -260,087 | 260,087 |
| Harmony Township | 2025 | 3,815,305 | 0 | 0 | 369,183 |
| Harrison Township | 2024 | 14,676,306 | 0 | -60,034 | 60,034 |
| Harrison Township | 2025 | 14,590,331 | 0 | -110,784 | 110,784 |
| Harrison Township | 2026 | 14,394,738 | -13,289,938 | -79,714 | 79,714 |
| Hasbrouck Heights Borough | 2024 | 24,154,860 | 0 | -297,197 | 297,197 |
| Hasbrouck Heights Borough | 2025 | 24,999,099 | 0 | -119,806 | 119,806 |
| Hasbrouck Heights Borough | 2026 | 26,955,109 | 0 | -45,897 | 45,897 |
| Haworth Borough | 2024 | 9,960,144 | -175,000 | -46,105 | 46,105 |
| Haworth Borough | 2025 | 10,636,065 | 0 | -11,228 | 11,228 |
| Haworth Borough | 2026 | 11,086,860 | 0 | -15,151 | 15,151 |
| Hazlet Township | 2024 | 24,214,630 | +357,096 | -87,268 | 87,268 |
| Hazlet Township | 2025 | 24,666,071 | 0 | +3,014,933 | 83,067 |
| Helmetta Borough | 2025 | 2,686,255 | +11,410,225 | +11,410,225 | 114,313 |
| Hi-Nella Borough | 2026 | 1,241,490 | 0 | -4,583 | 4,583 |
| Highland Park Borough | 2024 | 20,348,284 | 0 | -582,437 | 582,437 |
| Highland Park Borough | 2025 | 22,266,927 | 0 | -1,946,912 | 1,946,912 |
| Highland Park Borough | 2026 | 22,263,994 | 0 | -1,328,968 | 1,329,043 |
| Highlands Borough | 2024 | 14,209,038 | 0 | 0 | 90,694 |
| Highlands Borough | 2025 | 14,710,664 | 0 | 0 | 133,885 |
| Highlands Borough | 2026 | 15,553,536 | 0 | -57,179 | 57,179 |
| Hightstown Borough | 2025 | 9,288,220 | 0 | 0 | 45,302 |
| Hightstown Borough | 2026 | 9,637,202 | 0 | -3,627 | 3,627 |
| Hillsdale Borough | 2024 | 19,294,063 | 0 | -85,553 | 85,553 |
| Hillsdale Borough | 2025 | 18,971,000 | 0 | -77,180 | 77,180 |
| Hillsdale Borough | 2026 | 18,655,000 | 0 | -54,748 | 54,748 |
| Ho-Ho-Kus Borough | 2024 | 11,798,002 | 0 | -20,488 | 20,488 |
| Ho-Ho-Kus Borough | 2025 | 12,060,064 | 0 | -71,758 | 71,758 |
| Ho-Ho-Kus Borough | 2026 | 12,815,846 | 0 | -49,018 | 49,018 |
| Holland Township | 2024 | 6,438,602 | 0 | -355,025 | 355,025 |
| Holland Township | 2025 | 6,438,598 | 0 | -280,738 | 280,738 |
| Holland Township | 2026 | 7,286,659 | 0 | -741,661 | 741,661 |
| Holmdel Township | 2024 | 30,715,153 | 0 | -215,939 | 225,939 |
| Holmdel Township | 2025 | 32,496,064 | 0 | -93,933 | 103,933 |
| Hopatcong Borough | 2024 | 19,066,978 | 0 | -508,083 | 508,083 |
| Hopatcong Borough | 2025 | 19,085,588 | 0 | -19,876 | 19,876 |
| Hopatcong Borough | 2026 | 20,517,795 | 0 | -22,213 | 22,213 |
| Hope Township | 2024 | 1,676,397 | 0 | -188,080 | 188,080 |
| Hope Township | 2025 | 2,134,055 | 0 | -210,733 | 589,520 |
| Hope Township | 2026 | 1,748,139 | 0 | -140,472 | 140,472 |
| Hopewell Township | 2024 | 27,068,548 | 0 | -601,125 | 602,125 |
| Hopewell Township | 2025 | 30,323,282 | 0 | -563,824 | 564,824 |
| Hopewell Township | 2026 | 36,783,819 | 0 | -1,877,482 | 1,877,482 |
| Howell Township | 2024 | 61,473,327 | 0 | -529,710 | 529,710 |
| Howell Township | 2025 | 64,277,160 | 0 | -921,776 | 867,374 |
| Howell Township | 2026 | 67,409,713 | 0 | -597,248 | 630,748 |
| Independence Township | 2024 | 5,156,518 | 0 | -179,071 | 179,071 |
| Independence Township | 2025 | 5,452,893 | 0 | -206,172 | 206,172 |
| Independence Township | 2026 | 5,548,249 | 0 | -152,533 | 152,533 |
| Interlaken Borough | 2025 | 2,783,270 | 0 | 0 | 0 |
| Interlaken Borough | 2026 | 2,899,509 | 0 | 0 | 5,000 |
| Island Heights Borough | 2024 | 3,512,072 | 0 | 0 | 0 |
| Island Heights Borough | 2025 | 3,621,567 | 0 | 0 | 0 |
| Island Heights Borough | 2026 | 3,498,711 | 0 | 0 | 0 |
| Jackson Township | 2025 | 58,762,798 | -105,218 | -1,125,006 | 1,031,788 |
| Jackson Township | 2026 | 62,950,903 | +1,272,111 | -239,896 | 172,797 |
| Jamesburg Borough | 2024 | 9,844,741 | -639,333 | +7,685,966 | 1,701,549 |
| Jamesburg Borough | 2026 | 9,834,607 | +58,921 | +58,921 | 34,297 |
| Jersey City | 2024 | 734,131,532 | 0 | 0 | 14,024,724 |
| Jersey City | 2025 | 750,091,449 | 0 | -15,285,447 | 15,285,447 |
| Keansburg Borough | 2024 | 20,208,311 | 0 | -282,255 | 368,994 |
| Keansburg Borough | 2025 | 21,259,715 | 0 | -366,674 | 366,674 |
| Kearny Town | 2024 | 90,000,000 | 0 | 0 | 0 |
| Kearny Town | 2025 | 93,000,000 | 0 | 0 | 0 |
| Kenilworth Borough | 2024 | 20,144,634 | 0 | -18,997 | 18,997 |
| Kenilworth Borough | 2025 | 20,873,049 | 0 | -19,328 | 19,328 |
| Kenilworth Borough | 2026 | 23,235,169 | 0 | -13,679 | 13,679 |
| Kingwood Township | 2024 | 3,565,700 | 0 | -69,000 | 69,000 |
| Kingwood Township | 2025 | 8,043,285 | 0 | -4,462,582 | 4,458,582 |
| Kingwood Township | 2026 | 3,812,849 | 0 | -187,949 | 187,449 |
| Kinnelon Borough | 2024 | 18,053,010 | 0 | -833,598 | 833,598 |
| Kinnelon Borough | 2025 | 17,946,072 | 0 | -78,801 | 78,801 |
| Kinnelon Borough | 2026 | 18,360,570 | 0 | -69,382 | 69,382 |
| Lacey Township | 2024 | 41,292,245 | 0 | -256,840 | 256,840 |
| Lacey Township | 2025 | 41,864,018 | 0 | -131,406 | 131,406 |
| Lacey Township | 2026 | 47,027,876 | 0 | -81,264 | 81,264 |
| Lafayette Township | 2024 | 2,831,460 | 0 | -250,248 | 250,248 |
| Lake Como Borough | 2024 | 4,764,216 | 0 | -156,005 | 156,005 |
| Lake Como Borough | 2025 | 4,829,473 | 0 | -8,141 | 8,141 |
| Lake Como Borough | 2026 | 5,125,306 | 0 | -181,103 | 181,103 |
| Lakehurst Borough | 2024 | 5,081,931 | 0 | -247,522 | 247,522 |
| Lakehurst Borough | 2025 | 5,345,912 | 0 | -287,414 | 287,414 |
| Lakehurst Borough | 2026 | 5,695,349 | 0 | -365,272 | 365,272 |
| Lakewood Township | 2025 | 159,449,774 | -34,942 | -12,467,336 | 20,432,395 |
| Lambertville City | 2024 | 8,399,928 | 0 | -77,540 | 77,540 |
| Lambertville City | 2025 | 8,105,332 | 0 | -62,984 | 62,984 |
| Lambertville City | 2026 | 8,572,689 | 0 | 0 | 12,356 |
| Laurel Springs Borough | 2024 | 3,158,209 | 0 | -19,761 | 19,761 |
| Laurel Springs Borough | 2025 | 3,440,437 | 0 | -539,597 | 539,597 |
| Lavallette Borough | 2024 | 10,304,924 | 0 | -12,415 | 12,415 |
| Lavallette Borough | 2025 | 10,771,817 | 0 | -101,685 | 101,685 |
| Lavallette Borough | 2026 | 11,113,344 | 0 | -1,494 | 1,494 |
| Lawrence Township | 2024 | 60,720,228 | 0 | -3,658,158 | 3,694,158 |
| Lawrence Township | 2025 | 60,445,007 | 0 | -1,920,145 | 1,956,145 |
| Lawrence Township | 2026 | 60,964,152 | 0 | -1,028,551 | 1,064,551 |
| Lebanon Borough | 2024 | 2,415,552 | 0 | -175,000 | 175,000 |
| Lebanon Borough | 2025 | 2,405,641 | 0 | -130,445 | 148,845 |
| Lebanon Borough | 2026 | 2,458,573 | 0 | -121,685 | 131,685 |
| Lebanon Township | 2024 | 7,457,021 | 0 | -47,899 | 47,899 |
| Lebanon Township | 2025 | 7,572,563 | 0 | 0 | 0 |
| Lebanon Township | 2026 | 7,983,284 | 0 | -260,543 | 260,543 |
| Lincoln Park Borough | 2024 | 23,545,057 | 0 | -23,845 | 23,845 |
| Lincoln Park Borough | 2025 | 24,965,175 | 0 | -59,360 | 59,360 |
| Lincoln Park Borough | 2026 | 27,000,546 | 0 | -179,809 | 179,809 |
| Linden City | 2024 | 127,637,262 | 0 | 0 | 293,694 |
| Linden City | 2025 | 138,709,903 | 0 | 0 | 3,435,934 |
| Linden City | 2026 | 144,053,553 | 0 | 0 | 2,285,771 |
| Lindenwold Borough | 2024 | 19,731,012 | 0 | -191,025 | 191,025 |
| Lindenwold Borough | 2025 | 20,272,128 | 0 | -216,047 | 216,047 |
| Lindenwold Borough | 2026 | 21,271,484 | 0 | -278,902 | 278,902 |
| Linwood City | 2024 | 14,406,730 | 0 | 0 | 568,148 |
| Linwood City | 2025 | 14,234,784 | 0 | 0 | 273,303 |
| Linwood City | 2026 | 15,094,299 | +88,527 | +1,027 | 404,082 |
| Little Egg Harbor Township | 2024 | 28,673,918 | 0 | -651,070 | 651,070 |
| Little Egg Harbor Township | 2025 | 33,166,174 | 0 | -4,651,732 | 4,651,732 |
| Little Egg Harbor Township | 2026 | 28,869,990 | 0 | -177,503 | 177,503 |
| Little Ferry Borough | 2024 | 19,300,394 | 0 | -166,368 | 166,368 |
| Little Ferry Borough | 2025 | 20,117,747 | 0 | -112,685 | 112,685 |
| Little Ferry Borough | 2026 | 21,426,963 | 0 | -73,211 | 73,211 |
| Little Silver Borough | 2024 | 12,770,000 | 0 | -1,524 | 1,524 |
| Little Silver Borough | 2025 | 13,425,000 | 0 | -50,000 | 50,000 |
| Little Silver Borough | 2026 | 14,035,000 | 0 | 0 | 0 |
| Livingston Township | 2025 | 69,255,671 | 0 | -3,880,366 | 3,880,366 |
| Livingston Township | 2026 | 68,995,066 | 0 | -144,084 | 144,084 |
| Long Hill Township | 2024 | 17,012,322 | 0 | 0 | 87,036 |
| Long Hill Township | 2025 | 17,698,074 | 0 | 0 | 26,044 |
| Long Hill Township | 2026 | 19,148,569 | 0 | 0 | 537,746 |
| Longport Borough | 2024 | 10,788,917 | 0 | -56,545 | 28,245 |
| Longport Borough | 2025 | 13,262,921 | 0 | -3,391,221 | 2,348,927 |
| Longport Borough | 2026 | 12,572,083 | 0 | -1,442,213 | 235,483 |
| Lower Township | 2024 | 34,688,496 | 0 | 0 | 865,359 |
| Lower Township | 2025 | 35,015,826 | 0 | 0 | 92,535 |
| Lower Township | 2026 | 36,298,794 | 0 | -45,975 | 45,975 |
| Lyndhurst Township | 2024 | 49,169,621 | 0 | -216,127 | 216,127 |
| Lyndhurst Township | 2025 | 52,505,014 | 0 | -549,402 | 549,402 |
| Lyndhurst Township | 2026 | 58,291,252 | 0 | -3,231,450 | 3,231,450 |
| Madison Borough | 2025 | 38,161,664 | 0 | -267,824 | 267,824 |
| Madison Borough | 2026 | 37,647,681 | 0 | -219,702 | 219,702 |
| Mahwah Township | 2025 | 49,141,922 | 0 | -172,830 | 172,830 |
| Mahwah Township | 2026 | 51,666,000 | 0 | +225 | 0 |
| Manalapan Township | 2024 | 43,078,439 | 0 | -87,516 | 87,516 |
| Manalapan Township | 2025 | 45,427,534 | 0 | -85,502 | 85,502 |
| Manalapan Township | 2026 | 46,941,536 | 0 | -27,050 | 27,050 |
| Manchester Township | 2024 | 47,549,973 | -37,690 | -1,015,422 | 1,571,755 |
| Manchester Township | 2025 | 49,448,367 | 0 | -904,618 | 737,231 |
| Manchester Township | 2026 | 53,796,912 | -1,890,241 | -1,890,241 | 1,490,321 |
| Mannington Township | 2024 | 1,896,923 | 0 | -497,075 | 497,075 |
| Mannington Township | 2025 | 1,576,607 | 0 | -102,399 | 102,399 |
| Mansfield Township | 2024 | 11,128,291 | 0 | 0 | 34,564 |
| Mansfield Township | 2025 | 12,899,600 | 0 | 0 | 650,004 |
| Mansfield Township | 2026 | 12,536,000 | 0 | 0 | 312,095 |
| Mantua Township | 2024 | 16,887,044 | 0 | -194,086 | 194,086 |
| Mantua Township | 2025 | 17,616,790 | 0 | -140,410 | 140,410 |
| Mantua Township | 2026 | 18,530,199 | 0 | -128,737 | 128,737 |
| Manville Borough | 2024 | 16,083,278 | 0 | -465,656 | 465,656 |
| Manville Borough | 2025 | 17,740,839 | 0 | -1,388,055 | 1,388,055 |
| Manville Borough | 2026 | 17,358,796 | 0 | -642,344 | 642,344 |
| Maple Shade Township | 2024 | 21,183,472 | 0 | -452,252 | 452,252 |
| Maple Shade Township | 2025 | 21,216,216 | 0 | -49,785 | 49,785 |
| Maple Shade Township | 2026 | 21,642,719 | 0 | -55,182 | 55,182 |
| Maplewood Township | 2024 | 59,059,205 | +620,022 | -162,163 | 633,739 |
| Maplewood Township | 2025 | 59,588,373 | +621,065 | -227,873 | 459,993 |
| Marlboro Township | 2024 | 44,952,488 | 0 | 0 | 0 |
| Marlboro Township | 2025 | 46,883,435 | 0 | -15,400 | 15,400 |
| Marlboro Township | 2026 | 50,641,013 | 0 | 0 | 0 |
| Matawan Borough | 2024 | 15,325,541 | 0 | -70,219 | 70,219 |
| Matawan Borough | 2025 | 15,861,925 | 0 | -107,900 | 107,900 |
| Matawan Borough | 2026 | 17,202,931 | 0 | -38,256 | 38,256 |
| Maywood Borough | 2024 | 20,891,964 | 0 | -496,896 | 496,896 |
| Maywood Borough | 2025 | 20,040,396 | 0 | -98,251 | 98,251 |
| Maywood Borough | 2026 | 20,895,216 | 0 | -77,313 | 77,313 |
| Medford Lakes Borough | 2024 | 5,591,761 | 0 | -347,724 | 347,724 |
| Medford Township | 2024 | 26,130,588 | 0 | -398,641 | 398,641 |
| Medford Township | 2025 | 26,426,723 | 0 | -1,109,846 | 919,821 |
| Medford Township | 2026 | 27,125,420 | 0 | 0 | 237,127 |
| Mendham Borough | 2024 | 9,250,220 | 0 | -25,191 | 25,191 |
| Mendham Borough | 2025 | 9,493,706 | 0 | -54,137 | 54,137 |
| Mendham Borough | 2026 | 10,020,728 | 0 | -16,301 | 16,301 |
| Mendham Township | 2024 | 11,785,832 | 0 | -235,507 | 235,507 |
| Mendham Township | 2025 | 11,301,527 | 0 | -18,431 | 18,431 |
| Mendham Township | 2026 | 11,169,697 | 0 | -82,830 | 82,830 |
| Metuchen Borough | 2024 | 27,470,635 | 0 | -3,373,374 | 3,373,374 |
| Metuchen Borough | 2025 | 26,578,726 | 0 | -441,006 | 528,159 |
| Middle Township | 2024 | 27,589,652 | 0 | -631,385 | 631,385 |
| Middle Township | 2025 | 28,295,411 | 0 | -71,610 | 71,610 |
| Middle Township | 2026 | 29,806,078 | 0 | -88,592 | 88,592 |
| Middlesex Borough | 2025 | 24,865,085 | 0 | -125,311 | 125,311 |
| Middletown Township | 2024 | 100,372,613 | 0 | -331,334 | 331,334 |
| Middletown Township | 2025 | 102,660,804 | 0 | -341,477 | 341,477 |
| Middletown Township | 2026 | 106,274,748 | 0 | -244,646 | 244,646 |
| Midland Park Borough | 2024 | 13,385,487 | 0 | -82,998 | 32,998 |
| Midland Park Borough | 2025 | 14,071,104 | 0 | -71,477 | 15,477 |
| Midland Park Borough | 2026 | 14,803,587 | 0 | -5,745 | 5,745 |
| Millburn Township | 2025 | 71,564,430 | 0 | -559,985 | 559,985 |
| Millstone Borough | 2024 | 827,579 | 0 | -175,840 | 175,840 |
| Millstone Borough | 2025 | 1,045,296 | 0 | -287,452 | 287,452 |
| Millstone Borough | 2026 | 786,107 | 0 | 0 | 0 |
| Milltown Borough | 2025 | 12,527,551 | -86,928 | -86,928 | 267,180 |
| Milltown Borough | 2026 | 12,977,944 | 0 | 0 | 74,629 |
| Millville City | 2024 | 38,130,154 | 0 | -1,642,575 | 1,642,575 |
| Millville City | 2025 | 39,295,629 | 0 | -223,863 | 223,863 |
| Millville City | 2026 | 42,157,112 | 0 | -1,863,789 | 1,863,789 |
| Monroe Township | 2025 | 76,443,090 | 0 | -317,766 | 317,766 |
| Montclair Township | 2024 | 104,078,016 | 0 | -1,717,542 | 1,717,542 |
| Montclair Township | 2025 | 107,236,860 | +779,474 | -3,011,366 | 3,011,366 |
| Montville Township | 2024 | 34,053,859 | 0 | -116,170 | 116,170 |
| Montville Township | 2025 | 36,425,175 | 0 | -115,961 | 115,961 |
| Montville Township | 2026 | 38,915,746 | 0 | -55,586 | 55,586 |
| Moonachie Borough | 2024 | 14,150,322 | 0 | -20,994 | 20,994 |
| Moonachie Borough | 2025 | 14,350,187 | 0 | -84,248 | 84,248 |
| Moonachie Borough | 2026 | 15,925,517 | 0 | -500 | 7,679 |
| Moorestown Township | 2025 | 30,161,386 | 0 | -116,071 | 122,050 |
| Moorestown Township | 2026 | 31,499,666 | 0 | -6,645 | 6,645 |
| Morris Plains Borough | 2024 | 18,784,435 | 0 | 0 | 38,028 |
| Morris Plains Borough | 2025 | 19,689,919 | 0 | 0 | 62,075 |
| Morris Plains Borough | 2026 | 20,397,752 | 0 | 0 | 53,052 |
| Morris Township | 2024 | 42,702,683 | 0 | 0 | 55,097 |
| Morris Township | 2025 | 42,898,070 | 0 | 0 | 151,495 |
| Morris Township | 2026 | 45,236,423 | 0 | +10,000 | 29,602 |
| Morristown Town | 2024 | 49,047,945 | 0 | 0 | 2,163,129 |
| Morristown Town | 2025 | 51,727,282 | 0 | 0 | 984,201 |
| Morristown Town | 2026 | 52,817,254 | 0 | 0 | 87,000 |
| Mount Arlington Borough | 2024 | 11,737,257 | 0 | -25,284 | 25,284 |
| Mount Arlington Borough | 2025 | 13,116,877 | 0 | -22,875 | 22,875 |
| Mount Arlington Borough | 2026 | 12,740,238 | 0 | -25,179 | 25,179 |
| Mount Laurel Township | 2024 | 49,742,048 | 0 | -555,646 | 555,646 |
| Mount Laurel Township | 2025 | 52,410,000 | 0 | -507,923 | 507,923 |
| Mount Laurel Township | 2026 | 55,062,766 | 0 | -338,555 | 338,555 |
| Mount Olive Township | 2024 | 36,442,348 | 0 | 0 | 366,286 |
| Mount Olive Township | 2025 | 39,147,659 | 0 | 0 | 239,657 |
| Mount Olive Township | 2026 | 45,843,333 | 0 | 0 | 414,344 |
| Mountain Lakes Borough | 2024 | 10,742,304 | 0 | -118,753 | 118,753 |
| Mountain Lakes Borough | 2025 | 12,076,613 | 0 | -729,300 | 729,300 |
| Mountain Lakes Borough | 2026 | 11,839,578 | 0 | -249,140 | 249,140 |
| Mountainside Borough | 2024 | 15,358,626 | 0 | -95,592 | 95,592 |
| Mountainside Borough | 2025 | 16,222,686 | 0 | -232,059 | 232,059 |
| Mountainside Borough | 2026 | 18,550,322 | 0 | -100,230 | 100,230 |
| Mullica Township | 2024 | 7,569,544 | -23,138 | -353,960 | 337,770 |
| Mullica Township | 2025 | 7,955,383 | 0 | -91,825 | 321,015 |
| Mullica Township | 2026 | 7,987,676 | 0 | -343,191 | 343,101 |
| National Park Borough | 2024 | 3,231,371 | 0 | -196,669 | 196,669 |
| National Park Borough | 2026 | 3,133,109 | 0 | -50,000 | 50,000 |
| Neptune City Borough | 2024 | 9,133,161 | 0 | -122,935 | 127,935 |
| Neptune City Borough | 2025 | 10,126,027 | -7,401 | -429,799 | 434,799 |
| Neptune City Borough | 2026 | 10,289,022 | 0 | -136,857 | 141,857 |
| New Brunswick City | 2025 | 112,446,339 | 0 | -1,077,292 | 1,077,292 |
| New Hanover Township | 2024 | 2,268,073 | 0 | -227,699 | 227,699 |
| New Hanover Township | 2025 | 2,073,653 | 0 | -26,749 | 26,750 |
| New Hanover Township | 2026 | 2,181,077 | 0 | -92,449 | 92,449 |
| New Milford Borough | 2024 | 25,433,205 | 0 | -57,466 | 57,466 |
| New Milford Borough | 2025 | 26,280,692 | 0 | -43,399 | 43,399 |
| New Milford Borough | 2026 | 27,945,060 | 0 | -635,907 | 635,907 |
| New Providence Borough | 2025 | 26,573,376 | 0 | -13,421 | 297,372 |
| New Providence Borough | 2026 | 28,138,727 | 0 | -22,400 | 38,780 |
| Newark City | 2024 | 968,151,493 | 0 | -69,240,205 | 112,240,205 |
| Newfield Borough | 2024 | 1,872,510 | 0 | 0 | 9,014 |
| Newfield Borough | 2025 | 1,833,995 | 0 | 0 | 8,268 |
| Newfield Borough | 2026 | 1,888,925 | 0 | 0 | 1,725 |
| Newton Town | 2024 | 15,612,938 | 0 | +66,123 | 293,877 |
| Newton Town | 2025 | 16,087,577 | 0 | -173,933 | 173,933 |
| Newton Town | 2026 | 17,080,346 | 0 | -6,337 | 6,337 |
| North Arlington Borough | 2024 | 30,190,713 | 0 | 0 | 104,502 |
| North Arlington Borough | 2025 | 30,833,347 | 0 | 0 | 151,638 |
| North Arlington Borough | 2026 | 31,922,455 | 0 | 0 | 130,671 |
| North Bergen Township | 2024 | 116,096,548 | 0 | -1,472,621 | 1,472,621 |
| North Bergen Township | 2025 | 119,389,537 | 0 | -97,524 | 97,524 |
| North Bergen Township | 2026 | 122,091,179 | 0 | 0 | 17,592 |
| North Brunswick Township | 2025 | 65,495,000 | 0 | -2,954,607 | 2,954,607 |
| North Brunswick Township | 2026 | 67,556,254 | 0 | -2,146,103 | 2,156,103 |
| North Caldwell Borough | 2024 | 11,846,136 | 0 | -52,546 | 52,546 |
| North Caldwell Borough | 2025 | 14,116,619 | 0 | -1,003,278 | 1,003,278 |
| North Caldwell Borough | 2026 | 13,086,944 | 0 | -29,518 | 29,518 |
| North Haledon Borough | 2024 | 17,986,242 | 0 | -36,979 | 36,979 |
| North Haledon Borough | 2025 | 18,557,695 | 0 | -64,002 | 64,002 |
| North Haledon Borough | 2026 | 19,523,790 | 0 | -48,309 | 48,309 |
| North Hanover Township | 2024 | 4,181,000 | 0 | 0 | 261,022 |
| North Hanover Township | 2025 | 4,855,500 | 0 | -342,473 | 342,473 |
| North Hanover Township | 2026 | 5,103,000 | 0 | -329,996 | 298,296 |
| North Wildwood City | 2025 | 39,815,634 | 0 | -113,894 | 113,894 |
| North Wildwood City | 2026 | 41,423,726 | 0 | -64,121 | 64,121 |
| Northfield City | 2024 | 14,779,715 | 0 | -471,905 | 471,905 |
| Northfield City | 2025 | 15,298,336 | 0 | -445,717 | 410,717 |
| Northfield City | 2026 | 15,591,112 | 0 | -419,053 | 419,053 |
| Northvale Borough | 2024 | 11,812,379 | 0 | 0 | 643,370 |
| Northvale Borough | 2025 | 11,667,931 | -10,000 | 0 | 53,242 |
| Northvale Borough | 2026 | 12,408,017 | 0 | 0 | 98,034 |
| Norwood Borough | 2024 | 13,198,827 | -200 | -127,470 | 127,470 |
| Norwood Borough | 2025 | 13,677,766 | 0 | 0 | 0 |
| Norwood Borough | 2026 | 14,358,500 | 0 | -29,649 | 29,649 |
| Nutley Township | 2024 | 62,574,954 | 0 | 0 | 0 |
| Nutley Township | 2025 | 64,799,792 | 0 | 0 | 0 |
| Nutley Township | 2026 | 67,904,322 | 0 | 0 | 0 |
| Oakland Borough | 2024 | 24,685,000 | 0 | -302,134 | 302,134 |
| Oakland Borough | 2025 | 26,146,000 | 0 | -46,224 | 46,224 |
| Oakland Borough | 2026 | 27,016,000 | 0 | -102,670 | 102,670 |
| Ocean City | 2024 | 113,673,503 | 0 | -7,343,211 | 7,343,211 |
| Ocean City | 2025 | 112,496,147 | 0 | -375,106 | 375,106 |
| Ocean Township | 2024 | 15,080,216 | 0 | 0 | 155,365 |
| Ocean Township | 2025 | 16,307,891 | +334,708 | +334,708 | 392,191 |
| Ocean Township | 2026 | 16,856,903 | 0 | -160,374 | 160,374 |
| Ogdensburg Borough | 2024 | 3,535,172 | 0 | -121,603 | 121,603 |
| Ogdensburg Borough | 2025 | 3,676,974 | 0 | -26,534 | 26,534 |
| Ogdensburg Borough | 2026 | 3,778,799 | 0 | -60,275 | 60,275 |
| Old Bridge Township | 2025 | 73,382,378 | 0 | -1,215,678 | 1,225,678 |
| Old Bridge Township | 2026 | 79,446,817 | 0 | -2,046,549 | 2,056,549 |
| Oradell Borough | 2024 | 20,143,273 | 0 | 0 | 63,405 |
| Oradell Borough | 2025 | 21,219,900 | 0 | 0 | 700,106 |
| Oradell Borough | 2026 | 21,347,841 | 0 | 0 | 50,706 |
| Orange City | 2025 | 96,391,910 | 0 | -6,720,161 | 6,720,161 |
| Palisades Park Borough | 2024 | 29,153,173 | 0 | 0 | 95,884 |
| Palisades Park Borough | 2025 | 30,538,636 | 0 | 0 | 153,771 |
| Palisades Park Borough | 2026 | 32,623,903 | +90 | -183,096 | 183,096 |
| Palmyra Borough | 2024 | 11,006,584 | 0 | 0 | 0 |
| Palmyra Borough | 2025 | 11,090,655 | 0 | 0 | 0 |
| Palmyra Borough | 2026 | 12,349,319 | 0 | 0 | 0 |
| Paramus Borough | 2024 | 90,908,679 | -1,000 | -1,961,923 | 1,961,923 |
| Paramus Borough | 2025 | 94,963,676 | 0 | -824,832 | 824,832 |
| Paramus Borough | 2026 | 98,134,489 | 0 | -762,015 | 762,015 |
| Park Ridge Borough | 2024 | 17,442,387 | 0 | -58,399 | 58,399 |
| Park Ridge Borough | 2025 | 18,015,863 | 0 | -38,340 | 38,340 |
| Park Ridge Borough | 2026 | 18,762,772 | 0 | -40,964 | 40,964 |
| Passaic City | 2024 | 116,514,808 | 0 | 0 | 35,000 |
| Passaic City | 2025 | 118,671,554 | 0 | 0 | 35,000 |
| Passaic City | 2026 | 123,391,502 | 0 | 0 | 5,000 |
| Paulsboro Borough | 2024 | 11,502,017 | 0 | -1,246,883 | 1,246,883 |
| Paulsboro Borough | 2025 | 11,189,550 | 0 | 0 | 318,205 |
| Paulsboro Borough | 2026 | 13,240,000 | 0 | 0 | 1,652,209 |
| Pemberton Borough | 2025 | 1,660,437 | 0 | 0 | 96,224 |
| Pemberton Township | 2024 | 27,342,453 | 0 | -117,154 | 117,154 |
| Pemberton Township | 2025 | 28,382,324 | 0 | -1,348,515 | 1,348,515 |
| Pemberton Township | 2026 | 31,805,932 | 0 | -1,729,905 | 1,729,905 |
| Pennington Borough | 2024 | 4,507,573 | 0 | -948 | 948 |
| Pennington Borough | 2025 | 4,813,808 | 0 | 0 | 8,229 |
| Pennington Borough | 2026 | 4,964,294 | 0 | 0 | 7,750 |
| Pequannock Township | 2024 | 21,804,379 | 0 | -493,445 | 493,445 |
| Pequannock Township | 2025 | 23,060,967 | 0 | -521,747 | 521,747 |
| Pequannock Township | 2026 | 24,459,173 | 0 | -485,749 | 485,749 |
| Perth Amboy City | 2025 | 99,955,544 | 0 | -3,372,905 | 3,372,905 |
| Phillipsburg Town | 2024 | 23,385,918 | -192,686 | -50,000 | 106,896 |
| Phillipsburg Town | 2025 | 24,394,834 | 0 | 0 | 26,484 |
| Phillipsburg Town | 2026 | 25,720,912 | 0 | -772,229 | 1,230,380 |
| Pilesgrove Township | 2024 | 4,042,725 | 0 | 0 | 64,291 |
| Pilesgrove Township | 2025 | 3,713,974 | 0 | -299,022 | 299,022 |
| Pilesgrove Township | 2026 | 3,941,423 | 0 | -7,578 | 7,578 |
| Pine Hill Borough | 2024 | 11,524,919 | 0 | -44,464 | 38,374 |
| Pine Hill Borough | 2025 | 11,974,202 | 0 | -3,364 | 6,364 |
| Pine Hill Borough | 2026 | 12,824,207 | 0 | -73,958 | 73,958 |
| Piscataway Township | 2026 | 98,666,034 | 0 | -497,542 | 497,542 |
| Pittsgrove Township | 2024 | 4,992,938 | +61,302 | -544,627 | 11,856 |
| Pittsgrove Township | 2025 | 5,155,213 | +548,455 | -674,800 | 103,342 |
| Pittsgrove Township | 2026 | 5,141,745 | +61,559 | +33,000 | 94,514 |
| Plainfield City | 2024 | 99,829,621 | 0 | -4,987,522 | 4,987,522 |
| Plainfield City | 2025 | 108,073,426 | 0 | -7,745,644 | 7,745,644 |
| Plainsboro Township | 2025 | 39,581,001 | 0 | -446,392 | 446,392 |
| Pleasantville City | 2024 | 32,592,457 | 0 | +603,231 | 388,500 |
| Plumsted Township | 2024 | 6,907,284 | 0 | -364,448 | 364,448 |
| Plumsted Township | 2025 | 8,061,092 | 0 | -635,975 | 638,115 |
| Plumsted Township | 2026 | 9,676,575 | 0 | -408,510 | 408,510 |
| Pohatcong Township | 2024 | 7,186,805 | 0 | -103,779 | 112,915 |
| Pohatcong Township | 2025 | 8,180,900 | 0 | -53,707 | 918,740 |
| Pohatcong Township | 2026 | 7,817,588 | 0 | -62,265 | 150,663 |
| Point Pleasant Borough | 2024 | 24,510,456 | 0 | -67,055 | 77,055 |
| Point Pleasant Borough | 2025 | 26,499,400 | 0 | -1,786,069 | 1,786,069 |
| Point Pleasant Borough | 2026 | 26,168,743 | 0 | -705,028 | 705,028 |
| Pompton Lakes Borough | 2024 | 16,956,799 | 0 | -173,442 | 173,442 |
| Pompton Lakes Borough | 2025 | 18,102,479 | -22,200 | +9,486 | 436,314 |
| Pompton Lakes Borough | 2026 | 19,613,108 | 0 | -202,692 | 136,692 |
| Port Republic City | 2024 | 1,511,295 | 0 | -2,891 | 2,981 |
| Port Republic City | 2025 | 1,460,869 | 0 | -1,589 | 1,589 |
| Port Republic City | 2026 | 1,648,156 | 0 | -143,850 | 143,850 |
| Princeton | 2025 | 77,982,417 | 0 | -64,747 | 64,747 |
| Princeton | 2026 | 84,909,338 | 0 | -96,956 | 96,956 |
| Prospect Park Borough | 2024 | 8,470,569 | 0 | 0 | 410,330 |
| Prospect Park Borough | 2025 | 9,098,372 | +7,006 | +7,006 | 321,270 |
| Ramsey Borough | 2024 | 29,329,678 | 0 | -63,608 | 63,608 |
| Ramsey Borough | 2025 | 30,377,947 | 0 | -63,608 | 90,737 |
| Ramsey Borough | 2026 | 32,058,800 | 0 | 0 | 792,048 |
| Randolph Township | 2024 | 44,986,881 | 0 | -684,424 | 684,424 |
| Randolph Township | 2025 | 46,221,844 | 0 | -2,916 | 2,916 |
| Randolph Township | 2026 | 50,256,252 | 0 | -63,482 | 63,482 |
| Raritan Borough | 2024 | 14,510,832 | 0 | -41,844 | 41,844 |
| Raritan Borough | 2025 | 14,768,780 | 0 | -25,779 | 25,779 |
| Raritan Borough | 2026 | 16,108,579 | 0 | 0 | 101,813 |
| Red Bank Borough | 2024 | 30,446,776 | 0 | -3,205,610 | 3,205,610 |
| Red Bank Borough | 2025 | 30,170,893 | 0 | -998,326 | 998,326 |
| Red Bank Borough | 2026 | 31,458,857 | 0 | -1,228,298 | 1,228,298 |
| Ridgefield Borough | 2024 | 26,412,797 | 0 | -90,466 | 90,466 |
| Ridgefield Borough | 2025 | 27,246,512 | 0 | -86,373 | 86,373 |
| Ridgefield Borough | 2026 | 28,432,966 | 0 | -6,786 | 6,786 |
| River Edge Borough | 2024 | 20,498,552 | 0 | -33,427 | 33,427 |
| River Edge Borough | 2025 | 21,625,032 | 0 | -44,963 | 44,963 |
| River Edge Borough | 2026 | 22,876,294 | 0 | -119,213 | 119,213 |
| River Vale Township | 2024 | 21,879,193 | 0 | -139,221 | 139,221 |
| River Vale Township | 2025 | 23,833,306 | 0 | -697,101 | 697,101 |
| River Vale Township | 2026 | 24,898,675 | 0 | -233,604 | 422,275 |
| Riverdale Borough | 2025 | 8,709,279 | 0 | -16,919 | 16,919 |
| Riverside Township | 2024 | 9,195,965 | 0 | -28,868 | 28,868 |
| Riverside Township | 2025 | 10,396,700 | 0 | -554,922 | 554,922 |
| Riverside Township | 2026 | 10,895,039 | 0 | -200,887 | 202,387 |
| Riverton Borough | 2024 | 4,007,343 | 0 | -261,258 | 261,258 |
| Riverton Borough | 2025 | 4,070,744 | 0 | -1,508 | 1,508 |
| Riverton Borough | 2026 | 4,352,498 | 0 | -1,187 | 1,187 |
| Robbinsville Township | 2026 | 34,916,829 | 0 | -651,245 | 651,245 |
| Rochelle Park Township | 2024 | 15,354,907 | 0 | 0 | 175,636 |
| Rochelle Park Township | 2025 | 15,848,044 | 0 | 0 | 74,472 |
| Rochelle Park Township | 2026 | 16,737,612 | 0 | 0 | 86,561 |
| Rockaway Borough | 2024 | 10,336,844 | 0 | -47,674 | 47,674 |
| Rockaway Borough | 2025 | 12,549,458 | 0 | -877,439 | 877,439 |
| Rockaway Township | 2024 | 44,316,620 | 0 | 0 | 3,955 |
| Rockaway Township | 2025 | 45,024,340 | 0 | 0 | 129,326 |
| Rockaway Township | 2026 | 45,934,955 | 0 | 0 | 5,801 |
| Rockleigh Borough | 2024 | 1,325,792 | 0 | 0 | 0 |
| Rockleigh Borough | 2025 | 1,442,745 | 0 | 0 | 2,501 |
| Rockleigh Borough | 2026 | 1,570,537 | 0 | -132,749 | 132,749 |
| Rocky Hill Borough | 2026 | 1,662,000 | +35,773 | 0 | 281,008 |
| Roosevelt Borough | 2025 | 1,344,511 | 0 | -4,000 | 4,000 |
| Roseland Borough | 2024 | 16,610,633 | 0 | -58,766 | 58,766 |
| Roseland Borough | 2025 | 17,739,147 | 0 | -30,095 | 30,095 |
| Roseland Borough | 2026 | 19,101,440 | 0 | -65,971 | 65,971 |
| Roselle Borough | 2024 | 56,164,842 | 0 | -4,169,547 | 4,169,547 |
| Roselle Borough | 2025 | 53,909,242 | 0 | -249,101 | 249,101 |
| Roxbury Township | 2024 | 32,843,454 | 0 | 0 | 52,848 |
| Roxbury Township | 2025 | 36,439,187 | 0 | 0 | 180,371 |
| Roxbury Township | 2026 | 36,272,874 | 0 | 0 | 103,873 |
| Rumson Borough | 2024 | 21,415,235 | 0 | -50,878 | 55,878 |
| Rumson Borough | 2025 | 22,477,124 | 0 | -47,609 | 47,609 |
| Rumson Borough | 2026 | 23,922,632 | 0 | 0 | 7,074 |
| Rutherford Borough | 2024 | 42,923,095 | 0 | -6,370,932 | 6,380,932 |
| Rutherford Borough | 2025 | 40,759,410 | 0 | -3,236,101 | 3,236,101 |
| Rutherford Borough | 2026 | 41,151,158 | 0 | -2,401,804 | 2,401,804 |
| Saddle River Borough | 2024 | 16,082,707 | 0 | -105,859 | 105,859 |
| Saddle River Borough | 2025 | 16,778,995 | 0 | -11,352 | 11,352 |
| Saddle River Borough | 2026 | 17,650,893 | 0 | -27,348 | 27,348 |
| Sayreville Borough | 2025 | 80,049,893 | 0 | 0 | 2,088,009 |
| Scotch Plains Township | 2024 | 31,716,433 | 0 | -518,401 | 518,401 |
| Scotch Plains Township | 2025 | 34,656,950 | +300 | -1,012,200 | 1,012,500 |
| Scotch Plains Township | 2026 | 36,700,000 | 0 | 0 | 41,784 |
| Sea Bright Borough | 2024 | 7,897,798 | 0 | -92,030 | 92,030 |
| Sea Bright Borough | 2025 | 8,045,222 | 0 | 0 | 14,382 |
| Sea Bright Borough | 2026 | 9,097,046 | 0 | -54,745 | 64,745 |
| Sea Girt Borough | 2024 | 8,996,885 | 0 | -49,512 | 49,512 |
| Sea Girt Borough | 2025 | 9,246,576 | 0 | -11,312 | 11,312 |
| Sea Girt Borough | 2026 | 10,215,498 | 0 | -11,518 | 11,518 |
| Sea Isle City | 2024 | 30,153,292 | 0 | -34,449 | 34,449 |
| Sea Isle City | 2025 | 32,591,244 | 0 | -38,933 | 38,933 |
| Sea Isle City | 2026 | 34,457,781 | 0 | -39,158 | 39,158 |
| Seaside Park Borough | 2024 | 12,916,790 | 0 | -388,017 | 388,017 |
| Seaside Park Borough | 2025 | 13,678,427 | 0 | 0 | 419,197 |
| Seaside Park Borough | 2026 | 13,494,559 | 0 | 0 | 80,311 |
| Secaucus Town | 2024 | 75,857,647 | 0 | -1,863,508 | 1,863,508 |
| Secaucus Town | 2025 | 83,356,337 | 0 | -5,123,732 | 5,123,732 |
| Secaucus Town | 2026 | 87,004,553 | 0 | -1,466,849 | 1,466,849 |
| Shamong Township | 2024 | 3,704,595 | 0 | -486,285 | 451,285 |
| Shamong Township | 2025 | 3,349,527 | 0 | -77,458 | 77,458 |
| Shamong Township | 2026 | 3,820,255 | 0 | -383,982 | 383,982 |
| Shrewsbury Borough | 2024 | 10,056,880 | 0 | -147,658 | 147,658 |
| Shrewsbury Borough | 2025 | 10,434,230 | 0 | -82,111 | 82,111 |
| Shrewsbury Borough | 2026 | 11,258,185 | 0 | -77,135 | 77,135 |
| Shrewsbury Township | 2024 | 1,272,563 | 0 | 0 | 0 |
| Shrewsbury Township | 2025 | 1,682,982 | 0 | 0 | 0 |
| Shrewsbury Township | 2026 | 1,200,102 | 0 | 0 | 15,190 |
| Somerdale Borough | 2024 | 8,476,389 | 0 | -393,869 | 394,069 |
| Somerdale Borough | 2025 | 8,341,960 | 0 | -246,484 | 246,484 |
| Somers Point City | 2024 | 19,381,816 | -6,036 | -709,818 | 703,783 |
| Somers Point City | 2025 | 21,006,760 | 0 | -1,441,702 | 1,234,802 |
| Somers Point City | 2026 | 21,775,398 | 0 | -1,066,036 | 1,066,036 |
| South Amboy City | 2025 | 23,174,709 | 0 | -90,307 | 93,307 |
| South Bound Brook Borough | 2024 | 7,549,141 | 0 | -4,776 | 4,751 |
| South Bound Brook Borough | 2025 | 7,729,684 | 0 | -16,912 | 16,912 |
| South Bound Brook Borough | 2026 | 8,333,987 | 0 | -1,577 | 1,577 |
| South Harrison Township | 2024 | 2,726,993 | 0 | -90,349 | 90,349 |
| South Harrison Township | 2025 | 2,896,122 | 0 | -16,049 | 16,049 |
| South Harrison Township | 2026 | 3,132,952 | 0 | -11,653 | 11,653 |
| South Orange Village | 2024 | 45,120,812 | 0 | -339,659 | 339,659 |
| South Orange Village | 2025 | 48,076,820 | 0 | -372,514 | 372,514 |
| South Orange Village | 2026 | 50,197,018 | 0 | -68,259 | 68,259 |
| South Plainfield Borough | 2024 | 41,078,701 | 0 | 0 | 216,145 |
| South Plainfield Borough | 2025 | 42,832,191 | 0 | 0 | 374,533 |
| South Plainfield Borough | 2026 | 44,773,847 | 0 | -209,777 | 209,777 |
| South River Borough | 2025 | 22,665,711 | 0 | 0 | 168,224 |
| South Toms River Borough | 2024 | 5,633,269 | -132 | -68,961 | 212,454 |
| South Toms River Borough | 2025 | 5,858,065 | 0 | 0 | 157,001 |
| South Toms River Borough | 2026 | 6,182,392 | 0 | -226,345 | 226,345 |
| Southampton Township | 2024 | 8,153,112 | -8,386 | -8,386 | 68,557 |
| Southampton Township | 2025 | 7,868,948 | 0 | +95 | 0 |
| Southampton Township | 2026 | 7,899,908 | +198,850 | 0 | 0 |
| Sparta Township | 2024 | 30,738,526 | 0 | -149,440 | 149,440 |
| Sparta Township | 2025 | 31,614,101 | 0 | -256,476 | 256,476 |
| Sparta Township | 2026 | 32,706,822 | 0 | -148,789 | 148,789 |
| Spring Lake Borough | 2024 | 15,342,114 | 0 | -443,032 | 443,032 |
| Spring Lake Borough | 2025 | 15,503,804 | 0 | -320,335 | 320,335 |
| Spring Lake Borough | 2026 | 16,349,724 | 0 | -278,024 | 278,024 |
| Springfield Township | 2024 | 40,668,274 | -30,092,655 | -479,025 | 479,025 |
| Springfield Township | 2025 | 42,780,648 | 0 | -445,523 | 445,523 |
| Springfield Township | 2026 | 44,059,577 | -200 | -38,065 | 38,065 |
| Stafford Township | 2024 | 56,047,367 | 0 | -117,834 | 117,834 |
| Stafford Township | 2025 | 60,025,831 | 0 | -81,800 | 81,800 |
| Stafford Township | 2026 | 64,060,749 | 0 | -50,323 | 50,323 |
| Stanhope Borough | 2024 | 5,569,087 | 0 | -5,126 | 5,126 |
| Stanhope Borough | 2025 | 5,718,464 | 0 | -1,104 | 1,104 |
| Stanhope Borough | 2026 | 5,904,711 | 0 | -13,474 | 13,474 |
| Stillwater Township | 2024 | 4,130,446 | +12,274 | -106,216 | 106,216 |
| Stillwater Township | 2025 | 4,205,028 | +12,278 | -24,876 | 24,876 |
| Stillwater Township | 2026 | 4,350,180 | +11,596 | -109,993 | 113,564 |
| Stockton Borough | 2024 | 1,009,444 | 0 | -74,031 | 74,031 |
| Stockton Borough | 2025 | 1,088,436 | 0 | 0 | 94,031 |
| Stockton Borough | 2026 | 1,380,299 | -291,863 | -291,863 | 49,460 |
| Stone Harbor Borough | 2024 | 22,425,407 | 0 | -652,885 | 652,885 |
| Stone Harbor Borough | 2025 | 23,989,730 | 0 | -1,253,477 | 1,253,477 |
| Stone Harbor Borough | 2026 | 23,418,038 | 0 | -165,961 | 165,961 |
| Stratford Borough | 2024 | 7,874,545 | 0 | -132,346 | 370,698 |
| Stratford Borough | 2025 | 8,348,321 | 0 | -302,275 | 547,185 |
| Stratford Borough | 2026 | 8,069,912 | 0 | -31,133 | 31,133 |
| Summit City | 2025 | 59,769,230 | 0 | -608,531 | 608,531 |
| Sussex Borough | 2024 | 1,817,222 | 0 | -16,300 | 16,300 |
| Sussex Borough | 2025 | 1,802,470 | 0 | -7,379 | 7,379 |
| Sussex Borough | 2026 | 2,008,019 | 0 | -14,022 | 14,022 |
| Tabernacle Township | 2024 | 6,270,871 | 0 | -305,490 | 305,490 |
| Tabernacle Township | 2025 | 6,481,760 | 0 | -368,389 | 368,389 |
| Tabernacle Township | 2026 | 6,240,795 | 0 | -13,876 | 11,250 |
| Tavistock Borough | 2024 | 186,141 | 0 | 0 | 0 |
| Tavistock Borough | 2025 | 194,472 | 0 | 0 | 0 |
| Tavistock Borough | 2026 | 198,897 | 0 | 0 | 0 |
| Teaneck Township | 2024 | 83,478,110 | 0 | -295,454 | 295,454 |
| Teaneck Township | 2025 | 86,579,320 | 0 | -707,879 | 707,879 |
| Tenafly Borough | 2024 | 35,374,902 | 0 | -148,243 | 148,244 |
| Tenafly Borough | 2025 | 37,672,513 | 0 | -110,956 | 110,955 |
| Teterboro Borough | 2024 | 6,424,304 | 0 | 0 | 49,697 |
| Teterboro Borough | 2025 | 6,594,823 | 0 | 0 | 26,318 |
| Teterboro Borough | 2026 | 6,925,556 | 0 | 0 | 87,900 |
| Toms River Township | 2024 | 142,783,275 | 0 | -2,104,345 | 2,104,346 |
| Toms River Township | 2025 | 135,419,118 | 0 | -1,095,690 | 1,125,685 |
| Toms River Township | 2026 | 142,545,090 | 0 | -1,467,465 | 1,467,465 |
| Totowa Borough | 2024 | 23,350,451 | 0 | -1,802,845 | 258,972 |
| Totowa Borough | 2025 | 23,814,662 | 0 | -1,358,170 | 109,455 |
| Totowa Borough | 2026 | 25,129,540 | 0 | -1,480,745 | 105,647 |
| Trenton City | 2024 | 282,630,188 | 0 | -26,606,859 | 26,510,092 |
| Trenton City | 2025 | 281,306,307 | 0 | -20,538,139 | 20,538,139 |
| Tuckerton Borough | 2024 | 5,464,625 | 0 | +295,081 | 9,019 |
| Tuckerton Borough | 2025 | 6,391,491 | -513,671 | -42,391 | 270,933 |
| Tuckerton Borough | 2026 | 6,718,521 | 0 | -570,565 | 482,065 |
| Union Beach Borough | 2024 | 12,908,678 | 0 | -52,697 | 52,697 |
| Union Beach Borough | 2025 | 14,047,257 | 0 | -56,370 | 56,370 |
| Union City | 2024 | 190,442,293 | 0 | -18,582,180 | 18,582,180 |
| Union City | 2025 | 199,419,590 | 0 | -29,405,173 | 29,405,173 |
| Union City | 2026 | 214,180,966 | -28,828,637 | -28,833,380 | 28,502,930 |
| Union Township | 2024 | 4,410,052 | 0 | 0 | 144,226 |
| Union Township | 2025 | 4,519,934 | 0 | -92,877 | 92,877 |
| Union Township | 2026 | 4,377,076 | 0 | -27,237 | 27,237 |
| Upper Saddle River Borough | 2024 | 16,347,122 | 0 | -59,197 | 59,197 |
| Upper Saddle River Borough | 2025 | 17,107,943 | 0 | -25,822 | 25,822 |
| Upper Saddle River Borough | 2026 | 20,078,105 | 0 | -47,938 | 47,938 |
| Upper Township | 2024 | 17,601,348 | 0 | -436,249 | 436,249 |
| Upper Township | 2025 | 17,586,095 | 0 | -95,618 | 95,618 |
| Upper Township | 2026 | 18,409,035 | 0 | -68,962 | 68,962 |
| Vernon Township | 2024 | 31,328,000 | 0 | -60,947 | 60,947 |
| Vernon Township | 2025 | 32,433,355 | 0 | -195,701 | 200,701 |
| Vernon Township | 2026 | 34,603,492 | 0 | -774,801 | 774,801 |
| Verona Township | 2025 | 28,818,981 | -16,942 | -29,167 | 12,225 |
| Verona Township | 2026 | 30,983,270 | 0 | -1,688,332 | 1,688,332 |
| Vineland City | 2024 | 89,516,251 | 0 | -4,952,666 | 4,952,666 |
| Vineland City | 2025 | 92,329,385 | 0 | -3,989,968 | 3,989,968 |
| Vineland City | 2026 | 102,625,832 | 0 | -7,875,621 | 7,875,621 |
| Voorhees Township | 2024 | 51,535,000 | 0 | -1,650,486 | 1,650,486 |
| Voorhees Township | 2025 | 55,760,684 | 0 | -3,303,714 | 3,303,714 |
| Voorhees Township | 2026 | 58,345,792 | 0 | -3,275,551 | 3,275,551 |
| Waldwick Borough | 2024 | 16,283,936 | 0 | +2,140,251 | 54,820 |
| Waldwick Borough | 2025 | 17,283,001 | 0 | -1,064,219 | 87,004 |
| Waldwick Borough | 2026 | 17,892,729 | 0 | -50,968 | 50,968 |
| Wall Township | 2025 | 48,858,666 | 0 | -322,752 | 322,752 |
| Wall Township | 2026 | 49,930,843 | 0 | -88,952 | 88,952 |
| Wallington Borough | 2024 | 16,087,678 | 0 | -364,164 | 364,164 |
| Wallington Borough | 2025 | 16,550,942 | 0 | -99,527 | 99,527 |
| Wallington Borough | 2026 | 17,434,646 | 0 | -34,503 | 34,503 |
| Wanaque Borough | 2024 | 16,311,764 | 0 | -43,023 | 47,703 |
| Wanaque Borough | 2025 | 17,763,086 | 0 | 0 | 82,610 |
| Wanaque Borough | 2026 | 18,566,362 | 0 | 0 | 65,321 |
| Wantage Township | 2024 | 6,966,548 | 0 | -417,444 | 417,444 |
| Wantage Township | 2025 | 7,080,832 | 0 | -33,252 | 33,252 |
| Wantage Township | 2026 | 7,552,961 | 0 | 0 | 385,893 |
| Warren Township | 2024 | 24,334,375 | 0 | -38,018 | 38,018 |
| Warren Township | 2025 | 25,492,526 | 0 | -36,498 | 36,498 |
| Warren Township | 2026 | 27,058,363 | 0 | -135,455 | 135,455 |
| Washington Township | 2024 | 1,566,602 | 0 | -989 | 989 |
| Washington Township | 2025 | 1,427,102 | 0 | 0 | 10,000 |
| Washington Township | 2026 | 1,358,368 | 0 | 0 | 10,000 |
| Washington Township | 2024 | 51,041,874 | 0 | -671,285 | 554,535 |
| Washington Township | 2025 | 50,454,069 | 0 | -502,393 | 502,393 |
| Washington Township | 2026 | 55,003,462 | 0 | -437,677 | 437,677 |
| Washington Township | 2024 | 21,589,897 | 0 | -967,597 | 1,228,227 |
| Washington Township | 2025 | 21,303,838 | 0 | -71,579 | 71,579 |
| Washington Township | 2026 | 22,728,760 | 0 | -710,113 | 710,113 |
| Washington Township | 2024 | 12,810,483 | 0 | -10 | 21,398 |
| Washington Township | 2025 | 13,457,992 | 0 | 0 | 126,573 |
| Washington Township | 2026 | 14,061,525 | 0 | 0 | 185,496 |
| Watchung Borough | 2024 | 21,298,000 | 0 | -212,420 | 212,420 |
| Watchung Borough | 2025 | 19,732,500 | 0 | 0 | 254,058 |
| Watchung Borough | 2026 | 21,919,000 | 0 | 0 | 783,020 |
| Wayne Township | 2024 | 97,588,900 | 0 | -501,789 | 501,789 |
| Wayne Township | 2025 | 101,180,458 | 0 | -234,381 | 234,381 |
| Wayne Township | 2026 | 104,750,132 | 0 | -346,848 | 346,848 |
| Wenonah Borough | 2024 | 2,627,990 | 0 | 0 | 56,426 |
| Wenonah Borough | 2025 | 2,703,701 | 0 | 0 | 15,430 |
| Wenonah Borough | 2026 | 2,828,229 | 0 | 0 | 13,000 |
| West Amwell Township | 2024 | 4,799,487 | 0 | -406,563 | 406,563 |
| West Amwell Township | 2025 | 5,454,140 | 0 | -852,540 | 852,540 |
| West Amwell Township | 2026 | 4,961,141 | 0 | -19,813 | 19,813 |
| West Caldwell Township | 2024 | 25,421,148 | 0 | 0 | 426,570 |
| West Caldwell Township | 2025 | 25,806,686 | 0 | 0 | 167,774 |
| West Caldwell Township | 2026 | 27,040,312 | -32,619 | -32,619 | 140,551 |
| West Long Branch Borough | 2024 | 14,248,690 | 0 | -165,610 | 165,610 |
| West Long Branch Borough | 2025 | 14,779,718 | 0 | -67,685 | 67,685 |
| West Long Branch Borough | 2026 | 15,235,526 | +18,600 | -88,925 | 56,125 |
| West Milford Township | 2024 | 39,903,491 | 0 | -104,913 | 104,913 |
| West Milford Township | 2025 | 39,676,452 | -1,090,000 | -83,528 | 83,528 |
| West Milford Township | 2026 | 41,170,719 | 0 | -177,091 | 177,091 |
| West Windsor Township | 2025 | 53,465,919 | 0 | -7,356 | 7,356 |
| Westfield Town | 2025 | 57,991,254 | 0 | -25,507 | 25,507 |
| Westville Borough | 2024 | 6,639,700 | 0 | -60,899 | 59,899 |
| Westville Borough | 2025 | 6,936,000 | 0 | -82,584 | 82,584 |
| Westville Borough | 2026 | 7,363,000 | 0 | 0 | 92,195 |
| Westwood Borough | 2024 | 22,544,117 | 0 | -35,148 | 35,148 |
| Westwood Borough | 2025 | 22,537,272 | 0 | 0 | 2,447 |
| Westwood Borough | 2026 | 23,161,544 | 0 | -19,586 | 19,586 |
| Weymouth Township | 2024 | 2,017,140 | 0 | -278,882 | 278,882 |
| Weymouth Township | 2025 | 1,839,513 | 0 | 0 | 7,231 |
| Weymouth Township | 2026 | 2,228,214 | 0 | 0 | 187,084 |
| Wharton Borough | 2024 | 14,264,453 | 0 | -351,178 | 351,178 |
| Wharton Borough | 2025 | 13,626,775 | -556,253 | -8,178 | 8,178 |
| Wharton Borough | 2026 | 13,852,453 | 0 | 0 | 0 |
| White Township | 2024 | 3,067,076 | 0 | 0 | 157,216 |
| White Township | 2025 | 3,385,709 | 0 | 0 | 299,399 |
| White Township | 2026 | 3,431,968 | 0 | 0 | 252,126 |
| Wildwood Crest Borough | 2024 | 28,595,589 | 0 | -180,939 | 180,939 |
| Wildwood Crest Borough | 2025 | 31,160,359 | 0 | -1,230,332 | 1,230,332 |
| Wildwood Crest Borough | 2026 | 30,050,751 | 0 | -181,064 | 181,064 |
| Wildwood City | 2024 | 45,606,945 | 0 | -10,351,060 | 10,351,060 |
| Wildwood City | 2025 | 42,138,316 | 0 | -5,470,335 | 5,470,335 |
| Wildwood City | 2026 | 41,246,678 | 0 | -2,993,828 | 2,993,828 |
| Winfield Township | 2024 | 2,610,778 | 0 | 0 | 328,997 |
| Winfield Township | 2025 | 2,383,951 | 0 | -6,879 | 6,879 |
| Winslow Township | 2024 | 37,601,800 | 0 | 0 | 72,912 |
| Winslow Township | 2025 | 39,064,031 | 0 | 0 | 200,427 |
| Wood-Ridge Borough | 2024 | 33,857,280 | 0 | -105,192 | 105,192 |
| Wood-Ridge Borough | 2025 | 32,463,151 | 0 | -58,861 | 58,861 |
| Woodbine Borough | 2026 | 6,323,890 | 0 | -4,275,005 | 4,275,005 |
| Woodbridge Township | 2024 | 213,735,886 | 0 | -7,487,739 | 7,487,739 |
| Woodbridge Township | 2025 | 205,649,521 | 0 | -3,324,662 | 3,324,662 |
| Woodbridge Township | 2026 | 219,603,427 | 0 | -3,100,209 | 3,100,209 |
| Woodbury Heights Borough | 2024 | 4,591,979 | 0 | -17,975 | 17,975 |
| Woodbury Heights Borough | 2025 | 4,743,186 | 0 | -18,795 | 18,795 |
| Woodbury Heights Borough | 2026 | 4,835,165 | 0 | -9,296 | 9,296 |
| Woodbury City | 2024 | 18,732,719 | 0 | -815,554 | 815,554 |
| Woodbury City | 2025 | 19,204,779 | 0 | -232,725 | 232,725 |
| Woodbury City | 2026 | 20,438,730 | 0 | -157,850 | 157,850 |
| Woodland Township | 2024 | 1,821,245 | 0 | -267,665 | 267,665 |
| Woodland Township | 2025 | 1,832,044 | 0 | -219,760 | 219,760 |
| Woodland Township | 2026 | 1,829,926 | 0 | -201,497 | 201,497 |
| Woodstown Borough | 2024 | 4,370,522 | 0 | -79,635 | 79,635 |
| Woodstown Borough | 2025 | 4,587,416 | 0 | -192,731 | 192,731 |
| Woodstown Borough | 2026 | 4,790,434 | 0 | -118,188 | 118,188 |
| Woolwich Township | 2024 | 17,957,843 | -364,000 | -634,886 | 634,886 |
| Woolwich Township | 2025 | 21,921,379 | 0 | -1,987,379 | 347,874 |
| Woolwich Township | 2026 | 19,320,957 | +856,819 | -84,055 | 84,055 |
| Wrightstown Borough | 2024 | 1,244,411 | 0 | -63,235 | 63,235 |
| Wrightstown Borough | 2025 | 1,245,376 | 0 | -9,260 | 9,260 |
| Wrightstown Borough | 2026 | 1,265,484 | -1,981 | 0 | 9,106 |
| Wyckoff Township | 2025 | 26,764,670 | 0 | -38,280 | 38,280 |
| Wyckoff Township | 2026 | 28,240,631 | 0 | -12,909 | 12,909 |

Not in the database for that year: Aberdeen Township 2024, Belmar Borough 2024, Bridgeton City 2026, East Brunswick Township 2024, East Orange City 2026, Haledon Borough 2026, Jackson Township 2024, Jamesburg Borough 2025, Jersey City 2026, Lakewood Township 2026, Metuchen Borough 2026, Newark City 2025, Ocean City 2026, Orange City 2024, Orange City 2026, Paterson City 2024, Paterson City 2025, Plainfield City 2026, Pleasantville City 2026, Prospect Park Borough 2026, Ridgewood Village 2025, Roosevelt Borough 2024, Roosevelt Borough 2026, South Brunswick Township 2025, South Brunswick Township 2026, Spotswood Borough 2025, Trenton City 2026, Union Beach Borough 2026, Wood-Ridge Borough 2026.

## Towns whose 2025 budget was not read

An entry balances if revenue less spending is nothing, or about the grants. Matching funds can make the gap a little larger. The last column is the entry’s property tax for the town and its library, less the same levy in the Abstract of Ratables: anything but 0 means the entry is for another period, or wrong.

| Town | Revenue | Revenue less spending | Grants in revenue | Levy difference |
| --- | ---: | ---: | ---: | ---: |
| Alpha Borough | 3,753,465 | 278,813 | 278,813 | 0 |
| Alpine Borough | 7,228,394 | 37,073 | 37,073 | 0 |
| Andover Township | 11,184,807 | 404,945 | 404,945 | -31,494 |
| Audubon Park Borough | 1,293,000 | 0 | 29,000 | 0 |
| Avon-by-the-Sea Borough | 6,659,519 | 14,223 | 14,223 | 0 |
| Barnegat Light Borough | 4,207,101 | 112,424 | 112,424 | 0 |
| Bay Head Borough | 7,245,154 | 1,171 | 0 | 0 |
| Beach Haven Borough | 16,208,150 | 82,169 | 97,169 | 0 |
| Bordentown City | 7,822,244 | 2,336,931 | 1,500,606 | +70,000 |
| Bordentown Township | 17,550,000 | 103,543 | 103,543 | 0 |
| Bound Brook Borough | 20,830,366 | 129,264 | 129,264 | 0 |
| Bradley Beach Borough | 3,634,383 | -8,178,926 | 1,708 | -8,563,366 |
| Bridgeton City | 30,970,155 | 1,398,713 | 1,296,739 | +98,809 |
| Brigantine City | 37,178,527 | 27,009 | 1,865,883 | +1,000,000 |
| Brooklawn Borough | 4,579,371 | 0 | 26,506 | 0 |
| Cape May Point Borough | 2,464,615 | 5,525 | 5,525 | 0 |
| Carteret Borough | 60,499,921 | 1,593,398 | 1,146,786 | 0 |
| Clementon Borough | 8,230,302 | 699,424 | 630,717 | 0 |
| Collingswood Borough | 22,947,973 | 807,272 | 993,200 | 0 |
| Corbin City | 495,013 | 3,600 | 4,000 | 0 |
| Deal Borough | 1,435,391 | 0 | 0 | -8,449,844 |
| Delanco Township | 8,406,116 | 242,844 | 0 | 0 |
| East Hanover Township | 30,496,049 | 21,320 | 20,112 | 0 |
| Elmer Borough | 1,391,285 | 0 | 64,903 | 0 |
| Elmwood Park Borough | 39,693,499 | 0 | 194,269 | 0 |
| Englewood Cliffs Borough | 23,563,826 | 0 | 0 | 0 |
| Ewing Township | 59,306,688 | 1,180,322 | 1,163,408 | 0 |
| Fair Haven Borough | 12,382,759 | 51,625 | 51,625 | 0 |
| Fairfield Township | 28,121,037 | 571,363 | 546,663 | 0 |
| Fieldsboro Borough | 1,014,379 | 0 | 254,928 | 0 |
| Flemington Borough | 9,046,000 | 0 | 0 | 0 |
| Franklin Lakes Borough | 23,383,942 | 26,642 | 26,642 | 0 |
| Glen Gardner Borough | 1,394,852 | 0 | 2,023 | 0 |
| Haledon Borough | 14,430,065 | -28 | 83,744 | 0 |
| Hamilton Township | 30,727,703 | 59,117 | 59,117 | +12,166 |
| Hampton Borough | 1,531,874 | 0 | 1,561 | 0 |
| Hardwick Township | 1,603,264 | 916 | 916 | 0 |
| Harvey Cedars Borough | 6,595,396 | 2,204,230 | 42,207 | 0 |
| Hi-Nella Borough | 1,163,293 | 7,194 | 7,194 | 0 |
| Jefferson Township | 35,065,238 | 114,690 | 112,490 | 0 |
| Lafayette Township | 2,920,988 | 168,349 | 168,349 | 0 |
| Loch Arbour Village | 1,435,391 | 0 | 0 | 0 |
| Long Beach Township | 36,572,554 | 0 | 690,667 | 0 |
| Long Branch City | 80,282,191 | 0 | 447,569 | 0 |
| Lumberton Township | 11,311,800 | 350,611 | 350,611 | 0 |
| Manasquan Borough | 14,744,550 | 74,565 | 67,227 | 0 |
| Mantoloking Borough | not in the database | | | |
| Margate City | 40,501,172 | 8,677 | 3,677 | +1,001,000 |
| Medford Lakes Borough | 5,783,345 | 322,725 | 321,225 | 0 |
| Mine Hill Township | 5,690,855 | 14,934 | 14,934 | 0 |
| Monmouth Beach Borough | 10,517,400 | 19,337 | 19,337 | 0 |
| National Park Borough | 3,152,807 | 209,311 | 212,311 | 0 |
| Neptune Township | 56,560,000 | 732,589 | 349,292 | 0 |
| Ocean Gate Borough | 4,793,465 | 125,636 | 143,636 | 0 |
| Oceanport Borough | 15,109,894 | 1,674,353 | 1,674,345 | 0 |
| Parsippany-Troy Hills Township | 94,049,445 | 431,742 | 431,742 | 0 |
| Penns Grove Borough | not in the database | | | |
| Piscataway Township | 86,250,688 | 0 | 10,000 | 0 |
| Pleasantville City | 39,208,167 | 2,598,461 | 4,420,466 | 0 |
| Point Pleasant Beach Borough | 19,020,453 | 354,875 | 80,960 | 0 |
| Raritan Township | 25,558,309 | 163,077 | 162,381 | 0 |
| Robbinsville Township | 32,329,063 | 1,682,968 | 2,082,870 | 0 |
| Rocky Hill Borough | 2,005,298 | 33,298 | 625,822 | +33,298 |
| Salem City | not in the database | | | |
| Seaside Heights Borough | 21,195,812 | 0 | 3,231,442 | -246,000 |
| Shiloh Borough | 335,655 | 4,673 | 4,673 | 0 |
| Ship Bottom Borough | 10,430,274 | 292,795 | 72,123 | 0 |
| Surf City Borough | 8,634,500 | 27,670 | 21,733 | 0 |
| Swedesboro Borough | 3,020,092 | 99,392 | 97,917 | 0 |
| Ventnor City | 1,460,869 | 1,589 | 1,589 | -27,341,003 |
| Walpack Township | 132,593 | -0 | 0 | 0 |
| West Cape May Borough | 3,839,239 | 0 | 0 | 0 |
| West Wildwood Borough | 3,653,572 | 10,000 | 10,000 | 0 |
| Woodbine Borough | 4,509,587 | 2,489,664 | 2,436,664 | 0 |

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
| Revenues | Property tax | 964 of 985 | 0.0% | 73.3% |
| Revenues | Surplus | 975 of 985 | 0.0% | 14.7% |
| Revenues | State aid | 976 of 985 | 0.0% | 44.0% |
| Revenues | Grants | 920 of 985 | 0.0% | 44.0% |
| Revenues | Local and other revenue, with PILOTs | 900 of 985 | 0.0% | 70.8% |
| Appropriations | General government | 779 of 985 | 0.2% | 9.3% |
| Appropriations | Police, fire and EMS | 681 of 985 | 0.3% | 38.9% |
| Appropriations | Public works | 708 of 985 | 0.0% | 20.8% |
| Appropriations | Parks and recreation | 964 of 985 | 0.0% | 8.4% |
| Appropriations | Library | 959 of 985 | 0.0% | 15.2% |
| Appropriations | Insurance | 957 of 985 | 0.0% | 7.7% |
| Appropriations | Utilities | 727 of 985 | 0.0% | 22.1% |
| Appropriations | Pensions | 963 of 985 | 0.0% | 12.2% |
| Appropriations | Capital | 949 of 985 | 0.0% | 17.7% |
| Appropriations | Debt service | 961 of 985 | 0.0% | 17.1% |
| Appropriations | Reserve for uncollected taxes | 964 of 985 | 0.0% | 24.3% |
| Appropriations | Other | 525 of 985 | 0.9% | 40.1% |
