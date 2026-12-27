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
| Brick Township | 2024 | 117,737,525 | 0 | -235,773 | 235,773 |
| Brick Township | 2025 | 122,711,490 | 0 | -526,721 | 526,721 |
| Brick Township | 2026 | 127,101,799 | 0 | -333,476 | 333,476 |
| Bridgewater Township | 2025 | 51,528,534 | 0 | -2,464,992 | 979,760 |
| Bridgewater Township | 2026 | 54,903,723 | 0 | -404,300 | 404,300 |
| Camden City | 2025 | 234,836,130 | 0 | 0 | 4,051,477 |
| Camden City | 2026 | 249,446,944 | 0 | -4,932,964 | 4,932,964 |
| Chatham Borough | 2025 | 18,410,232 | 0 | -20,846 | 20,846 |
| Chatham Borough | 2026 | 19,064,516 | 0 | -6,487 | 6,487 |
| Chatham Township | 2024 | 19,430,175 | 0 | -327,710 | 327,710 |
| Chatham Township | 2025 | 20,925,032 | 0 | -1,520,930 | 1,520,930 |
| Chatham Township | 2026 | 21,318,940 | 0 | -277,722 | 277,722 |
| Cherry Hill Township | 2025 | 81,705,720 | 0 | -264,806 | 237,702 |
| Cherry Hill Township | 2026 | 84,388,987 | 0 | -271,782 | 244,678 |
| Clifton City | 2024 | 139,323,951 | 0 | -8,151,024 | 3,634,624 |
| Clifton City | 2025 | 139,431,509 | 0 | 0 | 1,330,911 |
| Clifton City | 2026 | 143,306,264 | 0 | -997,980 | 997,980 |
| Collingswood Borough | 2026 | 22,297,540 | 0 | -120,781 | 120,781 |
| Cranbury Township | 2024 | 14,010,482 | 0 | 0 | 374,783 |
| Cranbury Township | 2025 | 14,096,480 | 0 | 0 | 1,910 |
| Cranford Township | 2025 | 48,243,383 | 0 | 0 | 109,474 |
| Cranford Township | 2026 | 51,315,979 | 0 | 0 | 780,370 |
| Dunellen Borough | 2025 | 11,043,715 | 0 | 0 | 0 |
| Dunellen Borough | 2026 | 11,676,642 | 0 | -2,579 | 2,579 |
| East Brunswick Township | 2025 | 81,469,456 | +386,861 | -201,599 | 201,599 |
| East Brunswick Township | 2026 | 89,410,072 | 0 | -64,464 | 64,464 |
| East Orange City | 2024 | 185,129,021 | 0 | -18,445,573 | 18,445,573 |
| East Orange City | 2025 | 173,104,111 | -484,084 | -4,409,268 | 3,925,184 |
| Edison Township | 2024 | 175,929,229 | 0 | -7,135,996 | 7,135,996 |
| Edison Township | 2025 | 175,549,333 | 0 | -2,256,604 | 2,256,604 |
| Edison Township | 2026 | 181,851,487 | -2,000 | -2,196,921 | 2,196,921 |
| Elizabeth City | 2025 | 333,829,119 | 0 | 0 | 5,899,132 |
| Elizabeth City | 2026 | 347,799,057 | 0 | 0 | 4,479,661 |
| Evesham Township | 2024 | 45,812,297 | 0 | -1,219,681 | 1,219,681 |
| Evesham Township | 2025 | 48,126,000 | 0 | 0 | 995,056 |
| Evesham Township | 2026 | 48,718,716 | 0 | 0 | 268,663 |
| Franklin Township | 2024 | 71,762,082 | 0 | -2,754,943 | 2,754,943 |
| Franklin Township | 2025 | 73,918,331 | 0 | -719,806 | 719,806 |
| Franklin Township | 2026 | 75,455,646 | 0 | -459,487 | 459,487 |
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
| Jersey City | 2024 | 734,131,532 | 0 | 0 | 14,024,724 |
| Jersey City | 2025 | 750,091,449 | 0 | -15,285,447 | 15,285,447 |
| Lakewood Township | 2025 | 159,449,774 | -34,942 | -12,467,336 | 20,432,395 |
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
| Middletown Township | 2024 | 100,372,613 | 0 | -331,334 | 331,334 |
| Middletown Township | 2025 | 102,660,804 | 0 | -341,477 | 341,477 |
| Middletown Township | 2026 | 106,274,748 | 0 | -244,646 | 244,646 |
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
| Passaic City | 2024 | 116,514,808 | 0 | 0 | 35,000 |
| Passaic City | 2025 | 118,671,554 | 0 | 0 | 35,000 |
| Passaic City | 2026 | 123,391,502 | 0 | 0 | 5,000 |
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
| Toms River Township | 2024 | 142,783,275 | 0 | -2,104,345 | 2,104,346 |
| Toms River Township | 2025 | 135,419,118 | 0 | -1,095,690 | 1,125,685 |
| Toms River Township | 2026 | 142,545,090 | 0 | -1,467,465 | 1,467,465 |
| Trenton City | 2024 | 282,630,188 | 0 | -26,606,859 | 26,510,092 |
| Trenton City | 2025 | 281,306,307 | 0 | -20,538,139 | 20,538,139 |
| Voorhees Township | 2024 | 51,535,000 | 0 | -1,650,486 | 1,650,486 |
| Voorhees Township | 2025 | 55,760,684 | 0 | -3,303,714 | 3,303,714 |
| Voorhees Township | 2026 | 58,345,792 | 0 | -3,275,551 | 3,275,551 |
| Washington Township | 2024 | 51,041,874 | 0 | -671,285 | 554,535 |
| Washington Township | 2025 | 50,454,069 | 0 | -502,393 | 502,393 |
| Washington Township | 2026 | 55,003,462 | 0 | -437,677 | 437,677 |
| West Windsor Township | 2025 | 53,465,919 | 0 | -7,356 | 7,356 |
| Westfield Town | 2025 | 57,991,254 | 0 | -25,507 | 25,507 |

Not in the database for that year: East Brunswick Township 2024, East Orange City 2026, Jamesburg Borough 2025, Jersey City 2026, Lakewood Township 2026, Metuchen Borough 2026, Paterson City 2024, Paterson City 2025, Ridgewood Village 2025, South Brunswick Township 2025, South Brunswick Township 2026, Spotswood Borough 2025, Trenton City 2026.

## Towns whose 2025 budget was not read

An entry balances if revenue less spending is nothing, or about the grants. Matching funds can make the gap a little larger. The last column is the entry’s property tax for the town and its library, less the same levy in the Abstract of Ratables: anything but 0 means the entry is for another period, or wrong.

| Town | Revenue | Revenue less spending | Grants in revenue | Levy difference |
| --- | ---: | ---: | ---: | ---: |
| Allenhurst Borough | 7,561,037 | 0 | 27,514 | 0 |
| Alpine Borough | 7,228,394 | 37,073 | 37,073 | 0 |
| Andover Borough | 806,785 | 4,500 | 4,000 | 0 |
| Asbury Park City | 61,885,552 | 1,676,857 | 1,676,857 | 0 |
| Atlantic City | 279,855,151 | 21,971,849 | 21,671,849 | 0 |
| Audubon Park Borough | 1,293,000 | 0 | 29,000 | 0 |
| Avalon Borough | 36,487,090 | 248,080 | 233,080 | 0 |
| Avon-by-the-Sea Borough | 6,659,519 | 14,223 | 14,223 | 0 |
| Barnegat Light Borough | 4,207,101 | 112,424 | 112,424 | 0 |
| Bay Head Borough | 7,245,154 | 1,171 | 0 | 0 |
| Bayonne City | 167,387,015 | 3,358,650 | 1,560,460 | +5,328,934 |
| Beach Haven Borough | 16,208,150 | 82,169 | 97,169 | 0 |
| Belmar Borough | 23,940,354 | 778,969 | 761,469 | 0 |
| Berkeley Township | 62,811,401 | 483,638 | 1,928,638 | 0 |
| Bernardsville Borough | 21,282,312 | 46,442 | 46,342 | 0 |
| Bradley Beach Borough | 3,634,383 | -8,178,926 | 1,708 | -8,563,366 |
| Bridgeton City | 30,970,155 | 1,398,713 | 1,296,739 | +98,809 |
| Brigantine City | 37,178,527 | 27,009 | 1,865,883 | +1,000,000 |
| Cape May Point Borough | 2,464,615 | 5,525 | 5,525 | 0 |
| Cape May City | 28,235,635 | 688,269 | 663,269 | 0 |
| Carteret Borough | 60,499,921 | 1,593,398 | 1,146,786 | 0 |
| Chester Township | 17,222,944 | 32,694 | 30,237 | 0 |
| Collingswood Borough | 22,947,973 | 807,272 | 993,200 | 0 |
| Commercial Township | 4,298,617 | 488,345 | 409,383 | 0 |
| Corbin City | 495,013 | 3,600 | 4,000 | 0 |
| Deal Borough | 1,435,391 | 0 | 0 | -8,449,844 |
| East Newark Borough | 6,719,980 | 1,975,177 | 1,974,211 | 0 |
| Englewood Cliffs Borough | 23,563,826 | 0 | 0 | 0 |
| Essex Fells Borough | 7,103,586 | 25,464 | 25,464 | 0 |
| Fair Haven Borough | 12,382,759 | 51,625 | 51,625 | 0 |
| Fieldsboro Borough | 1,014,379 | 0 | 254,928 | 0 |
| Franklin Lakes Borough | 23,383,942 | 26,642 | 26,642 | 0 |
| Hamilton Township | 175,430,936 | 2,889,615 | 2,889,615 | 0 |
| Harvey Cedars Borough | 6,595,396 | 2,204,230 | 42,207 | 0 |
| Haworth Borough | 10,636,065 | 11,228 | 11,228 | 0 |
| Highland Park Borough | 22,266,927 | 1,946,912 | 1,915,746 | 0 |
| Ho-Ho-Kus Borough | 12,060,064 | 71,758 | 36,758 | 0 |
| Lake Como Borough | 4,829,473 | 8,141 | 10,641 | 0 |
| Lavallette Borough | 10,771,817 | 101,685 | 97,185 | 0 |
| Lindenwold Borough | 20,272,128 | 216,047 | 216,047 | 0 |
| Little Silver Borough | 13,425,000 | 50,000 | 50,000 | 0 |
| Loch Arbour Village | 1,435,391 | 0 | 0 | 0 |
| Long Beach Township | 36,572,554 | 0 | 690,667 | 0 |
| Long Branch City | 80,282,191 | 0 | 447,569 | 0 |
| Longport Borough | 13,262,921 | 3,391,221 | 2,348,927 | 0 |
| Lower Township | 35,015,826 | 0 | 471,506 | 0 |
| Manasquan Borough | 14,744,550 | 74,565 | 67,227 | 0 |
| Mantoloking Borough | not in the database | | | |
| Margate City | 40,501,172 | 8,677 | 3,677 | +1,001,000 |
| Mendham Township | 11,301,527 | 18,431 | 18,431 | 0 |
| Millstone Borough | 1,045,296 | 287,452 | 287,452 | 0 |
| Monmouth Beach Borough | 10,517,400 | 19,337 | 19,337 | 0 |
| Mountain Lakes Borough | 12,076,613 | 729,300 | 729,300 | 0 |
| Neptune Township | 56,560,000 | 732,589 | 349,292 | 0 |
| Newark City | not in the database | | | |
| North Wildwood City | 39,815,634 | 113,894 | 113,894 | 0 |
| Ocean City | 112,496,147 | 375,106 | 332,272 | 0 |
| Ocean Gate Borough | 4,793,465 | 125,636 | 143,636 | 0 |
| Orange City | 96,391,910 | 6,720,161 | 6,720,161 | 0 |
| Penns Grove Borough | not in the database | | | |
| Piscataway Township | 86,250,688 | 0 | 10,000 | 0 |
| Pleasantville City | 39,208,167 | 2,598,461 | 4,420,466 | 0 |
| Point Pleasant Beach Borough | 19,020,453 | 354,875 | 80,960 | 0 |
| Prospect Park Borough | 9,105,378 | 0 | 192,456 | 0 |
| Rockleigh Borough | 1,442,745 | 0 | 2,501 | 0 |
| Rocky Hill Borough | 2,005,298 | 33,298 | 625,822 | +33,298 |
| Rumson Borough | 22,477,124 | 47,609 | 42,609 | 0 |
| Salem City | not in the database | | | |
| Sea Bright Borough | 8,045,222 | -0 | 4,382 | 0 |
| Sea Girt Borough | 9,246,576 | 11,312 | 11,312 | 0 |
| Sea Isle City | 32,591,244 | 38,933 | 1,038,933 | 0 |
| Seaside Heights Borough | 21,195,812 | 0 | 3,231,442 | -246,000 |
| Seaside Park Borough | 13,678,427 | -0 | 417,530 | 0 |
| Shiloh Borough | 335,655 | 4,673 | 4,673 | 0 |
| Ship Bottom Borough | 10,430,274 | 292,795 | 72,123 | 0 |
| Spring Lake Borough | 15,503,804 | 320,335 | 320,335 | 0 |
| Stockton Borough | 1,088,436 | 0 | 96,208 | 0 |
| Stone Harbor Borough | 23,989,730 | 1,253,477 | 1,443,477 | 0 |
| Surf City Borough | 8,634,500 | 27,670 | 21,733 | 0 |
| Tavistock Borough | 194,472 | 0 | 0 | 0 |
| Teterboro Borough | 6,594,823 | 0 | 0 | 0 |
| Upper Saddle River Borough | 17,107,943 | 25,822 | 24,863 | 0 |
| Upper Township | 17,586,096 | 95,618 | 90,894 | 0 |
| Ventnor City | 1,460,869 | 1,589 | 1,589 | -27,341,003 |
| Walpack Township | 132,593 | -0 | 0 | 0 |
| Washington Township | 1,427,102 | 0 | 0 | 0 |
| West Cape May Borough | 3,839,239 | 0 | 0 | 0 |
| West Wildwood Borough | 3,653,572 | 10,000 | 10,000 | 0 |
| Wildwood Crest Borough | 31,160,359 | 1,230,332 | 1,225,332 | 0 |
| Wildwood City | 42,138,316 | 5,470,335 | 5,445,335 | 0 |
| Woodbine Borough | 4,509,587 | 2,489,664 | 2,436,664 | 0 |
| Woodbridge Township | 205,649,521 | 3,324,662 | 3,319,662 | -5,817,009 |
| Wrightstown Borough | 1,245,376 | 9,260 | 0 | 0 |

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
| Revenues | Property tax | 119 of 124 | 0.0% | 70.6% |
| Revenues | Surplus | 121 of 124 | 0.0% | 5.8% |
| Revenues | State aid | 122 of 124 | 0.0% | 4.4% |
| Revenues | Grants | 109 of 124 | 0.0% | 12.4% |
| Revenues | Local and other revenue, with PILOTs | 106 of 124 | 0.0% | 17.3% |
| Appropriations | General government | 106 of 124 | 0.1% | 4.6% |
| Appropriations | Police, fire and EMS | 82 of 124 | 0.5% | 38.9% |
| Appropriations | Public works | 93 of 124 | 0.1% | 8.8% |
| Appropriations | Parks and recreation | 118 of 124 | 0.0% | 1.6% |
| Appropriations | Library | 121 of 124 | 0.0% | 3.8% |
| Appropriations | Insurance | 119 of 124 | 0.0% | 2.3% |
| Appropriations | Utilities | 92 of 124 | 0.0% | 8.8% |
| Appropriations | Pensions | 124 of 124 | 0.0% | 0.8% |
| Appropriations | Capital | 121 of 124 | 0.0% | 2.4% |
| Appropriations | Debt service | 121 of 124 | 0.0% | 4.7% |
| Appropriations | Reserve for uncollected taxes | 121 of 124 | 0.0% | 4.7% |
| Appropriations | Other | 76 of 124 | 0.6% | 40.1% |
