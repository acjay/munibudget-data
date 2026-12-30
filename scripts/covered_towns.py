"""The towns that have a file in data/munibudget/.

The aim is to cover all 564 of New Jersey's municipalities. Towns are added a group at a time, because each group
brings documents, names and special cases that the scripts have not met before, and its figures are checked before the
next group starts. The lists here only say how far that has got: which group a town came in with means nothing to the
site, and no town's file says it. Once every town is covered, `COMPLETE_COUNTIES` and `OTHER_TOWN_CODES` can go.

`read_covered_towns` lists the towns from data/tidy/municipalities.csv, with the codes and names that each source uses,
so that the scripts that build data/munibudget/ (60 to 72) do not each keep a list.
"""

import csv
from collections import Counter
from pathlib import Path
from typing import NamedTuple

# The counties whose towns are all covered. To add a whole county, add its name here.
COMPLETE_COUNTIES = ('Middlesex',)

# The covered towns in other counties, by code: towns near Middlesex County, suburbs in South Jersey, the state's 20
# largest and 20 smallest towns, its 20 with the highest and 20 with the lowest median household income, and shore towns.
OTHER_TOWN_CODES = (
    '0101',  # Absecon
    '0102',  # Atlantic City
    '0103',  # Brigantine
    '0106',  # Corbin City
    '0108',  # Egg Harbor Township
    '0110',  # Folsom
    '0114',  # Linwood
    '0115',  # Longport
    '0116',  # Margate City
    '0117',  # Mullica
    '0118',  # Northfield
    '0119',  # Pleasantville
    '0120',  # Port Republic
    '0121',  # Somers Point
    '0122',  # Ventnor
    '0123',  # Weymouth
    '0201',  # Allendale
    '0202',  # Alpine
    '0205',  # Carlstadt
    '0206',  # Cliffside Park
    '0208',  # Cresskill
    '0211',  # Elmwood Park
    '0214',  # Emerson
    '0215',  # Englewood
    '0216',  # Englewood Cliffs
    '0219',  # Fort Lee
    '0220',  # Franklin Lakes
    '0221',  # Garfield
    '0222',  # Glen Rock
    '0225',  # Hasbrouck Heights
    '0226',  # Haworth
    '0228',  # Ho-Ho-Kus
    '0230',  # Little Ferry
    '0232',  # Lyndhurst
    '0233',  # Mahwah
    '0235',  # Midland Park
    '0237',  # Moonachie
    '0240',  # Northvale
    '0241',  # Norwood
    '0245',  # Palisades Park
    '0246',  # Paramus
    '0247',  # Park Ridge
    '0248',  # Ramsey
    '0249',  # Ridgefield
    '0251',  # Ridgewood
    '0252',  # River Edge
    '0253',  # River Vale
    '0254',  # Rochelle Park
    '0255',  # Rockleigh
    '0256',  # Rutherford
    '0258',  # Saddle River
    '0260',  # Teaneck
    '0261',  # Tenafly
    '0262',  # Teterboro
    '0263',  # Upper Saddle River
    '0265',  # Wallington
    '0267',  # Westwood
    '0306',  # Burlington Township
    '0308',  # Cinnaminson
    '0309',  # Delanco
    '0310',  # Delran
    '0312',  # Edgewater Park
    '0313',  # Evesham
    '0314',  # Fieldsboro
    '0315',  # Florence
    '0318',  # Mansfield, in Burlington County
    '0319',  # Maple Shade
    '0320',  # Medford
    '0321',  # Medford Lakes
    '0322',  # Moorestown
    '0324',  # Mount Laurel
    '0325',  # New Hanover
    '0326',  # North Hanover
    '0327',  # Palmyra
    '0328',  # Pemberton Borough
    '0332',  # Shamong
    '0333',  # Southampton
    '0336',  # Washington Township, in Burlington County
    '0339',  # Woodland
    '0340',  # Wrightstown
    '0402',  # Audubon Park
    '0403',  # Barrington
    '0405',  # Berlin Borough
    '0406',  # Berlin Township
    '0408',  # Camden
    '0409',  # Cherry Hill
    '0410',  # Chesilhurst
    '0411',  # Clementon
    '0412',  # Collingswood
    '0413',  # Gibbsboro
    '0417',  # Haddonfield
    '0418',  # Haddon Heights
    '0419',  # Hi-Nella
    '0420',  # Laurel Springs
    '0422',  # Lindenwold
    '0431',  # Somerdale
    '0433',  # Tavistock
    '0434',  # Voorhees
    '0436',  # Winslow
    '0501',  # Avalon
    '0502',  # Cape May
    '0503',  # Cape May Point
    '0504',  # Dennis
    '0505',  # Lower
    '0506',  # Middle
    '0507',  # North Wildwood
    '0508',  # Ocean City
    '0509',  # Sea Isle City
    '0510',  # Stone Harbor
    '0511',  # Upper
    '0512',  # West Cape May
    '0513',  # West Wildwood
    '0514',  # Wildwood
    '0515',  # Wildwood Crest
    '0516',  # Woodbine
    '0601',  # Bridgeton
    '0602',  # Commercial
    '0604',  # Downe
    '0610',  # Millville
    '0611',  # Shiloh
    '0614',  # Vineland
    '0702',  # Bloomfield
    '0705',  # East Orange
    '0706',  # Essex Fells
    '0708',  # Glen Ridge
    '0710',  # Livingston
    '0711',  # Maplewood
    '0712',  # Millburn
    '0713',  # Montclair
    '0714',  # Newark
    '0715',  # North Caldwell
    '0716',  # Nutley
    '0717',  # Orange
    '0718',  # Roseland
    '0719',  # South Orange
    '0720',  # Verona
    '0721',  # West Caldwell
    '0801',  # Clayton
    '0802',  # Deptford
    '0803',  # East Greenwich
    '0805',  # Franklin, in Gloucester County
    '0808',  # Harrison Township, in Gloucester County
    '0812',  # National Park
    '0814',  # Paulsboro
    '0816',  # South Harrison
    '0818',  # Washington Township, in Gloucester County
    '0821',  # Westville
    '0822',  # Woodbury
    '0823',  # Woodbury Heights
    '0824',  # Woolwich
    '0901',  # Bayonne
    '0902',  # East Newark
    '0906',  # Jersey City
    '0907',  # Kearny
    '0909',  # Secaucus
    '0910',  # Union City
    '1001',  # Alexandria
    '1008',  # East Amwell
    '1009',  # Flemington
    '1011',  # Frenchtown
    '1013',  # Hampton
    '1015',  # Holland
    '1016',  # Kingwood
    '1017',  # Lambertville
    '1019',  # Lebanon Township
    '1023',  # Stockton
    '1025',  # Union Township, in Hunterdon County
    '1026',  # West Amwell
    '1103',  # Hamilton Township, in Mercer County
    '1107',  # Lawrence, in Mercer County
    '1108',  # Pennington
    '1111',  # Trenton
    '1112',  # Robbinsville
    '1113',  # West Windsor
    '1114',  # Princeton
    '1301',  # Allenhurst
    '1303',  # Asbury Park
    '1305',  # Avon-by-the-Sea
    '1306',  # Belmar
    '1307',  # Bradley Beach
    '1308',  # Brielle
    '1309',  # Colts Neck
    '1310',  # Deal
    '1312',  # Englishtown
    '1313',  # Fair Haven
    '1314',  # Farmingdale
    '1317',  # Highlands
    '1319',  # Howell
    '1321',  # Keansburg
    '1323',  # Little Silver
    '1324',  # Loch Arbour
    '1325',  # Long Branch
    '1326',  # Manalapan
    '1327',  # Manasquan
    '1328',  # Marlboro
    '1329',  # Matawan
    '1330',  # Aberdeen
    '1331',  # Middletown
    '1333',  # Monmouth Beach
    '1334',  # Neptune
    '1339',  # Hazlet
    '1340',  # Red Bank
    '1341',  # Roosevelt
    '1342',  # Rumson
    '1343',  # Sea Bright
    '1344',  # Sea Girt
    '1345',  # Shrewsbury Borough
    '1346',  # Shrewsbury Township
    '1347',  # Lake Como
    '1348',  # Spring Lake
    '1353',  # West Long Branch
    '1401',  # Boonton
    '1402',  # Boonton Township
    '1403',  # Butler
    '1404',  # Chatham Borough
    '1405',  # Chatham Township
    '1406',  # Chester Borough
    '1407',  # Chester
    '1409',  # Dover
    '1411',  # Florham Park
    '1413',  # Harding
    '1415',  # Kinnelon
    '1416',  # Lincoln Park
    '1417',  # Madison
    '1418',  # Mendham Borough
    '1419',  # Mendham
    '1421',  # Montville
    '1422',  # Morris Township
    '1423',  # Morris Plains
    '1425',  # Mountain Lakes
    '1430',  # Long Hill
    '1431',  # Pequannock
    '1433',  # Riverdale
    '1436',  # Roxbury
    '1438',  # Washington Township, in Morris County
    '1439',  # Wharton
    '1501',  # Barnegat Light
    '1502',  # Bay Head
    '1503',  # Beach Haven
    '1504',  # Beachwood
    '1505',  # Berkeley
    '1506',  # Brick
    '1507',  # Toms River
    '1509',  # Harvey Cedars
    '1510',  # Island Heights
    '1511',  # Jackson
    '1514',  # Lakewood
    '1515',  # Lavallette
    '1516',  # Little Egg Harbor
    '1517',  # Long Beach
    '1518',  # Manchester
    '1519',  # Mantoloking
    '1520',  # Ocean Township, in Ocean County
    '1521',  # Ocean Gate
    '1523',  # Plumsted
    '1524',  # Point Pleasant
    '1525',  # Point Pleasant Beach
    '1526',  # Seaside Heights
    '1527',  # Seaside Park
    '1528',  # Ship Bottom
    '1529',  # South Toms River
    '1530',  # Stafford
    '1531',  # Surf City
    '1532',  # Tuckerton
    '1533',  # Barnegat
    '1601',  # Bloomingdale
    '1602',  # Clifton
    '1603',  # Haledon
    '1606',  # North Haledon
    '1607',  # Passaic
    '1608',  # Paterson
    '1609',  # Pompton Lakes
    '1610',  # Prospect Park
    '1612',  # Totowa
    '1614',  # Wayne
    '1615',  # West Milford
    '1703',  # Elsinboro
    '1705',  # Mannington
    '1707',  # Penns Grove
    '1709',  # Pilesgrove
    '1710',  # Pittsgrove
    '1712',  # Salem
    '1715',  # Woodstown
    '1802',  # Bernards
    '1803',  # Bernardsville
    '1806',  # Bridgewater
    '1808',  # Franklin Township, in Somerset County
    '1811',  # Manville
    '1812',  # Millstone
    '1816',  # Raritan Borough
    '1817',  # Rocky Hill
    '1819',  # South Bound Brook
    '1821',  # Watchung
    '1901',  # Andover
    '1903',  # Branchville
    '1904',  # Byram
    '1905',  # Frankford
    '1906',  # Franklin Borough, in Sussex County
    '1909',  # Hamburg
    '1911',  # Hardyston
    '1913',  # Lafayette
    '1915',  # Newton
    '1916',  # Ogdensburg
    '1918',  # Sparta
    '1919',  # Stanhope
    '1920',  # Stillwater
    '1921',  # Sussex Borough
    '1922',  # Vernon
    '1923',  # Walpack
    '1924',  # Wantage
    '2001',  # Berkeley Heights
    '2002',  # Clark
    '2003',  # Cranford
    '2004',  # Elizabeth
    '2005',  # Fanwood
    '2008',  # Kenilworth
    '2010',  # Mountainside
    '2011',  # New Providence
    '2012',  # Plainfield
    '2016',  # Scotch Plains
    '2017',  # Springfield, in Union County
    '2018',  # Summit
    '2020',  # Westfield
    '2021',  # Winfield
    '2101',  # Allamuchy
    '2102',  # Alpha
    '2109',  # Hardwick
    '2110',  # Harmony
    '2111',  # Hope
    '2112',  # Independence
    '0105',  # Buena Vista
    '0112',  # Hamilton Township, in Atlantic County
    '0113',  # Hammonton
    '0203',  # Bergenfield
    '0212',  # East Rutherford
    '0217',  # Fair Lawn
    '0223',  # Hackensack
    '0227',  # Hillsdale
    '0234',  # Maywood
    '0238',  # New Milford
    '0239',  # North Arlington
    '0242',  # Oakland
    '0244',  # Oradell
    '0264',  # Waldwick
    '0269',  # Wood-Ridge
    '0270',  # Wyckoff
    '0303',  # Bordentown City
    '2119',  # Phillipsburg
    '2120',  # Pohatcong
    '2122',  # Washington Township, in Warren County
    '2123',  # White
    '0304',  # Bordentown Township
    '0316',  # Hainesport Township
    '0317',  # Lumberton Township
    '0329',  # Pemberton Township
    '0330',  # Riverside Township
    '0331',  # Riverton Borough
    '0335',  # Tabernacle Township
    '0404',  # Bellmawr Borough
    '0407',  # Brooklawn Borough
    '0428',  # Pine Hill Borough
    '0432',  # Stratford Borough
    '0707',  # Fairfield Township, in Essex County
    '0806',  # Glassboro Borough
    '0810',  # Mantua Township
    '0813',  # Newfield Borough
    '0817',  # Swedesboro Borough
    '0819',  # Wenonah Borough
    '0908',  # North Bergen Township
    '1002',  # Bethlehem Township
    '1005',  # Clinton Town
    '1012',  # Glen Gardner Borough
    '1018',  # Lebanon Borough
    '1021',  # Raritan Township
    '1102',  # Ewing Township
    '1104',  # Hightstown Borough
    '1106',  # Hopewell Township, in Mercer County
    '1302',  # Allentown Borough
    '1304',  # Atlantic Highlands Borough
    '1311',  # Eatontown Borough
    '1318',  # Holmdel Township
    '1320',  # Interlaken Borough
    '1335',  # Neptune City Borough
    '1338',  # Oceanport Borough
    '1350',  # Union Beach Borough
    '1352',  # Wall Township
    '1410',  # East Hanover Township
    '1412',  # Hanover Township
    '1414',  # Jefferson Township
    '1420',  # Mine Hill Township
    '1424',  # Morristown Town
    '1426',  # Mount Arlington Borough
    '1427',  # Mount Olive Township
    '1429',  # Parsippany-Troy Hills Township
    '1432',  # Randolph Township
    '1434',  # Rockaway Borough
    '1435',  # Rockaway Township
    '1512',  # Lacey Township
    '1513',  # Lakehurst Borough
    '1613',  # Wanaque Borough
    '1701',  # Alloway Township
    '1702',  # Elmer Borough
    '1804',  # Bound Brook Borough
    '1805',  # Branchburg Township
    '1820',  # Warren Township
    '1902',  # Andover Township
    '1907',  # Fredon Township
    '1912',  # Hopatcong Borough
    '2006',  # Garwood Borough
    '2009',  # Linden City
    '2014',  # Roselle Borough
)

# The cities whose usual name includes the word, such as Jersey City. In others it only says what kind of town it is:
# "Newark City" is Newark.
NAMED_CITY_CODES = (
    '0102',  # Atlantic City
    '0106',  # Corbin City
    '0116',  # Margate City
    '0508',  # Ocean City
    '0509',  # Sea Isle City
    '0906',  # Jersey City
    '0910',  # Union City
)


class CoveredTown(NamedTuple):
    """One municipality."""

    # The Division of Local Government Services' code, which this repository uses everywhere.
    code: str

    # The Division of Taxation's code, which differs for a few towns, such as Metuchen.
    tax_code: str

    # Its name with its kind ("South River Borough"), and without ("South River"). Towns that share a name keep the
    # kind in both ("Chatham Borough" and "Chatham Township"), and towns of the same kind have their county too
    # ("Washington Township, Gloucester County").
    full_name: str
    place: str

    county: str
    census_geoid: str


def name_places(rows: dict[str, dict[str, str]]) -> dict[str, str]:
    """Each town's `place`, by code: the shortest name that no other covered town has. `rows` has their table rows."""
    # A name of one word, such as "Princeton", has no kind.
    short_names = {
        code: row['name'] if code in NAMED_CITY_CODES else row['name'].rsplit(' ', 1)[0] for code, row in rows.items()
    }
    full_names = {code: row['name'] for code, row in rows.items()}
    times_used = Counter(short_names.values())
    times_full_name_used = Counter(full_names.values())

    places = {}
    for code, row in rows.items():
        if times_used[short_names[code]] == 1:
            places[code] = short_names[code]
        elif times_full_name_used[full_names[code]] == 1:
            places[code] = full_names[code]
        else:
            places[code] = f'{full_names[code]}, {row["county"]} County'

    return places


def read_covered_towns(root: Path | str) -> dict[str, CoveredTown]:
    """Every covered town by its code, the complete counties' first. `root` is the folder that holds data/."""
    with open(Path(root) / 'data/tidy/municipalities.csv', newline='') as file:
        rows = {
            row['muni_code']: row
            for row in csv.DictReader(file)
            if row['county'] in COMPLETE_COUNTIES or row['muni_code'] in OTHER_TOWN_CODES
        }

    places = name_places(rows)
    codes = [*sorted(set(rows) - set(OTHER_TOWN_CODES)), *sorted(OTHER_TOWN_CODES)]

    return {
        code: CoveredTown(
            code=code,
            tax_code=rows[code]['tax_cd_code'],
            full_name=rows[code]['name'],
            place=places[code],
            county=rows[code]['county'],
            census_geoid=rows[code]['census_geoid'],
        )
        for code in codes
    }


def towns_by_county(root: Path | str) -> dict[str, list[CoveredTown]]:
    """The covered towns of each county, for the sources that have a file for each county."""
    counties: dict[str, list[CoveredTown]] = {}
    for town in read_covered_towns(root).values():
        counties.setdefault(town.county, []).append(town)

    return counties
