"""Each covered town's population at every census since 1900, and in the latest yearly estimate.

`read_population_history` gives the list that 70_munibudget_assemble.py puts in a town's file. Every figure is
printed in one of six official documents, and none is worked out, except that Vineland's before 1940 and Union City's before 1930 add up two places:

- 1900 to 1920: the 1920 census, volume 1, table 53.
- 1930: the 1930 census, volume 1, table 4 of New Jersey.
- 1940 to 2000: the state's "New Jersey Population Trends", table 6. One count that it misprints comes from the
  Census Bureau's report on New Jersey's 2000 census, table 5.
- 2010 and 2020: the state's workbook of municipal estimates, which starts each decade with the census count.
- The latest year: the Census Bureau's Population Estimates Program.

The first two are scans, so data/manual/census_1900_1930.csv has a copy of them, made by eye, for each county that
has a covered town. The tests check that each county's places add up to the total printed for it.
"""

import csv
import re
import subprocess
from pathlib import Path

import openpyxl
from covered_towns import CoveredTown

SCANNED_COUNTS = Path(__file__).parent.parent / 'data' / 'manual' / 'census_1900_1930.csv'

# Paths under data/raw/.
CENSUS_1920 = 'census_decennial/1920/41084484v1ch4.pdf'
CENSUS_1930 = 'census_decennial/1930/03815512v1ch07.pdf'
POPULATION_TRENDS = 'nj_labor/population-trends-2000/njsdcp3.pdf'
CENSUS_2000 = 'census_decennial/2000/phc-3-32.pdf'
STATE_ESTIMATES = 'nj_labor/municipal-estimates-2025/mcdest.xlsx'
CENSUS_ESTIMATES = 'census_estimates/2025/sub-est2025_34.csv'

# The workbook's sheet for each census year: the last one to start from that census.
CENSUS_SHEETS = {2010: 'Mcd2020', 2020: 'Mcd2025'}

# The summary level of a county subdivision, which is what a New Jersey municipality is to the Census Bureau.
COUNTY_SUBDIVISION = '061'

# Counts that the state's report misprints, with the count in table 5 of the Census Bureau's report on the 2000 census.
# In a comparison of the counts for 2000 of 279 towns in the two reports, only this one differed.
MISPRINTED_IN_TRENDS = {
    ('1911', 2000): (6171, CENSUS_2000),
}

# What the scans call a town that was later renamed, or that is a village or town in them, or how they spell it.
SCANNED_NAMES = {
    '1112': 'Washington township',
    '1533': 'Union township',
    '0211': 'East Paterson borough',
    '0114': 'Linwood borough',
    '0217': 'Fairlawn borough',
    '0228': 'Hohokus borough',
    '0233': 'Hohokus township',
    '0251': 'Ridgewood village',
    '0252': 'Riverside borough',
    '0269': 'Wood Ridge borough',
    '0253': 'Rivervale township',
    '0319': 'Chester township',
    '0409': 'Delaware township',
    '0702': 'Bloomfield town',
    '0707': 'Caldwell township',
    '0713': 'Montclair town',
    '0716': 'Nutley town',
    '0719': 'South Orange village',
    '0720': 'Verona borough',
    '0721': 'West Caldwell borough',
    '1205': 'Raritan township',
    '1209': 'Madison township',
    '1309': 'Atlantic township',
    '1330': 'Matawan township',
    '1339': 'Raritan township',
    '1347': 'South Belmar borough',
    '1430': 'Passaic township',
    '1501': 'Barnegat City borough',
    '1507': 'Dover township',
    '1528': 'Ship Bottom-Beach Arlington borough',
    '1816': 'Raritan town',
    '2001': 'New Providence township',
}

# Towns made from two that the scans count apart until they merged. The state's report adds up Vineland's in the same way
# for 1940. The copy of the scans lists Union Town, which merged with West Hoboken in 1925, as Union City in every year.
MERGED_PLACES = {
    '0614': ('Landis township', 'Vineland borough'),
    '0910': ('Union City', 'West Hoboken town'),
}

# Towns that are newer than the scans.
FORMED_AFTER_SCANS = (
    '0321',  # Medford Lakes, incorporated in 1939
    '0402',  # Audubon Park
    '1324',  # Loch Arbour
    '1341',  # Roosevelt, incorporated in 1937
    '1406',  # Chester Borough, incorporated in 1930
    '2021',  # Winfield, incorporated in 1941
)

# What the state's report calls a town, where it is not the name with its kind.
TRENDS_NAMES = {
    '0102': 'Atlantic City city',
    '0106': 'Corbin City city',
    '0116': 'Margate City city',
    '0122': 'Ventnor City city',
    '0251': 'Ridgewood village',
    '0508': 'Ocean City city',
    '0509': 'Sea Isle City city',
    '0717': 'City of Orange township',
    '0719': 'South Orange Village township',
    '0720': 'Verona Borough township',
    '0906': 'Jersey City city',
    '0910': 'Union City city',
    '1112': 'Washington township',
    '1347': 'South Belmar borough',
    '1507': 'Dover township',
}

# Princeton is the borough and the township that merged in 2013. Its 2010 row in the workbook has the borough's count
# alone, so 2020 is the first count of the whole town.
FIRST_CENSUS = {'1114': 2020}

# What a reader needs to know to compare a count with the ones beside it. From the notes in the 1910 census
# (volume 3, table 1 of New Jersey), the 1920 and 1930 censuses, and "New Jersey Population Trends".
RENAMED = {
    '0707': ('Caldwell Township', (1900, 1910, 1920, 1930, 1940, 1950, 1960)),
    '0211': ('East Paterson Borough', (1920, 1930, 1940, 1950, 1960, 1970)),
    '0309': ('Beverly Township', (1900, 1910, 1920)),
    '0116': ('South Atlantic City', (1900,)),
    '0232': ('Union Township', (1900, 1910)),
    '0233': ('Hohokus Township', (1900, 1910, 1920, 1930, 1940)),
    '0240': ('Harrington Township', (1900, 1910)),
    '0252': ('Riverside Borough', (1900, 1910, 1920, 1930)),
    '0254': ('Midland Township', (1900, 1910, 1920)),
    '0319': ('Chester Township', (1900, 1910, 1920, 1930, 1940)),
    '0409': ('Delaware Township', (1900, 1910, 1920, 1930, 1940, 1950, 1960)),
    '0507': ('Anglesea', (1900,)),
    '0711': ('South Orange Township', (1900, 1910, 1920)),
    '0716': ('Franklin Township', (1900,)),
    '1112': ('Washington Township', (1900, 1910, 1920, 1930, 1940, 1950, 1960, 1970, 1980, 1990, 2000)),
    '1201': ('Roosevelt Borough', (1910, 1920)),
    '1205': ('Raritan Township', (1900, 1910, 1920, 1930, 1940, 1950)),
    '1209': ('Madison Township', (1900, 1910, 1920, 1930, 1940, 1950, 1960, 1970)),
    '1309': ('Atlantic Township', (1900, 1910, 1920, 1930, 1940, 1950, 1960)),
    '1330': ('Matawan Township', (1900, 1910, 1920, 1930, 1940, 1950, 1960, 1970)),
    '1339': ('Raritan Township', (1900, 1910, 1920, 1930, 1940, 1950, 1960)),
    '1347': ('South Belmar Borough', (1930, 1940, 1950, 1960, 1970, 1980, 1990, 2000)),
    '1430': ('Passaic Township', (1900, 1910, 1920, 1930, 1940, 1950, 1960, 1970, 1980, 1990)),
    '1439': ('Port Oram Borough', (1900,)),
    '1501': ('Barnegat City Borough', (1910, 1920, 1930)),
    '1507': ('Dover Township', (1900, 1910, 1920, 1930, 1940, 1950, 1960, 1970, 1980, 1990, 2000)),
    '1528': ('Ship Bottom-Beach Arlington Borough', (1930,)),
    '1533': ('Union Township', (1900, 1910, 1920, 1930, 1940, 1950, 1960, 1970)),
    '1602': ('Acquackanonk Township', (1900, 1910)),
    '1921': ('Deckertown Borough', (1900,)),
    '2001': ('New Providence Township', (1900, 1910, 1920, 1930, 1940)),
    '2016': ('Fanwood Township', (1900, 1910)),
}
BOUNDARY_NOTES = {
    ('1320', 1930): 'Formed from part of Ocean Township in 1922.',
    ('1338', 1930): 'Formed from part of Eatontown Township in 1920.',
    ('1350', 1930): 'Formed from part of Raritan Township in 1925.',
    ('1352', 1920): 'Brielle and Sea Girt were formed from parts of the town after 1910.',
    (
        '1352',
        1930,
    ): 'South Belmar and Spring Lake Heights were formed from parts of the town in 1924 and 1927, and another part joined Belmar in 1927.',
    ('1410', 1930): 'Formed from part of Hanover Township in 1928.',
    (
        '1412',
        1930,
    ): 'Mountain Lakes, Morris Plains, East Hanover and Parsippany-Troy Hills were formed from parts of the town between 1924 and 1928.',
    ('1420', 1930): 'Formed from part of Randolph Township in 1923.',
    ('1429', 1930): 'Formed from part of Hanover Township in 1928.',
    ('1432', 1930): 'Mine Hill was formed from part of the town in 1923.',
    ('1434', 1920): 'Parts of Rockaway and Denville townships joined the borough after 1910.',
    ('1434', 1930): 'Part of Rockaway Township joined the borough in 1926.',
    ('1435', 1920): 'Denville was formed from part of the town after 1910, and another part joined Rockaway Borough.',
    ('1435', 1930): 'Parts of the town joined Dover in 1921 and Rockaway Borough in 1926.',
    ('1513', 1930): 'Formed from part of Manchester Township in 1921.',
    ('1613', 1920): 'Formed from part of Pompton Township after 1910.',
    ('1902', 1910): 'Andover Borough was formed from part of the town in 1904.',
    ('1902', 1930): 'Part of the town joined Newton in 1927.',
    ('1907', 1930): 'Part of the town joined Newton in 1920.',
    ('1912', 1930): 'Part of Byram Township joined the borough in 1922.',
    ('2006', 1910): 'Formed between 1900 and 1910, partly from Westfield.',
    ('2009', 1930): 'Linden Township, which had 6,612 people in 1920, joined the borough in 1925 to form the city.',
    ('0316', 1930): 'Formed from part of Lumberton in 1924.',
    ('0317', 1930): 'Hainesport was formed from part of the town in 1924.',
    ('0335', 1910): 'Formed from parts of Shamong, Southampton and Woodland townships in 1901.',
    ('0404', 1930): 'Formed from part of Centre Township in 1926.',
    ('0407', 1930): 'Formed from part of Centre Township in 1924.',
    ('0428', 1930): 'Formed from part of Clementon Township in 1929.',
    ('0432', 1930): 'Formed from part of Clementon Township in 1925.',
    ('0707', 1910): 'Essex Fells and West Caldwell were formed from parts of the town in 1902 and 1904.',
    ('0806', 1910): 'Pitman was formed from parts of Glassboro and Mantua in 1905.',
    ('0810', 1910): 'Pitman was formed from parts of Mantua and Glassboro in 1905.',
    ('0813', 1930): 'Formed from part of Franklin Township in 1924.',
    ('0817', 1910): 'Formed from part of Woolwich Township in 1902.',
    ('0819', 1930): 'Part of Deptford joined the borough in 1928.',
    ('1002', 1910): 'Bloomsbury was formed from part of the town in 1905.',
    ('1002', 1920): 'Glen Gardner was formed partly from the town after 1910.',
    ('1012', 1920): 'Formed from parts of Bethlehem and Lebanon townships after 1910.',
    ('1018', 1930): 'Formed from part of Clinton Township in 1926.',
    ('1102', 1910): 'Part of the town joined Trenton in 1900.',
    ('1104', 1930): 'Part of East Windsor joined the borough in 1927.',
    ('1311', 1930): 'Formed from part of Eatontown Township in 1926.',
    ('0108', 1910): 'Ventnor City was formed from part of the town in 1903, and Northfield in 1905.',
    ('0108', 1920): 'Part of the town joined Atlantic City after 1910.',
    ('0108', 1930): 'Parts of the town joined Absecon in 1926 and Pleasantville in 1927.',
    ('0123', 1930): 'Corbin City and Estell Manor were formed from parts of the town in 1922 and 1925.',
    ('0105', 1950): 'Buena was formed from part of the town in 1948.',
    ('0217', 1930): 'Formed from part of Saddle River Township in 1924.',
    ('0238', 1920): 'Includes 2,065 people at Camp Merritt, an Army camp.',
    ('0238', 1930): 'The count for 1920 included 2,065 people at Camp Merritt, an Army camp.',
    ('0264', 1920): 'Formed from part of Orvil Township after 1910.',
    ('0211', 1920): 'Formed from part of Saddle River Township after 1910.',
    ('0260', 1930): 'Parts of the town joined Overpeck Township, now Ridgefield Park, in 1921 and 1926.',
    ('0309', 1930): 'Edgewater Park was formed from part of the town in 1924.',
    ('0411', 1930): 'Formed from part of Clementon Township in 1925.',
    ('0419', 1930): 'Formed from part of Clementon Township in 1929.',
    ('0715', 1920): 'As corrected in 1930, when 217 people at the Essex County Penitentiary were moved from Caldwell.',
    ('0718', 1930): 'Part of Essex Fells joined the borough in 1924.',
    ('2111', 1930): 'Liberty was formed from part of the town in 1926.',
    ('2119', 1930): 'Part of Lopatcong joined the town in 1929.',
    ('2120', 1920): 'Alpha was formed from part of the town after 1910.',
    ('2123', 1920): 'Formed from part of Oxford Township after 1910.',
    ('1532', 1910): 'Formed from part of Little Egg Harbor Township in 1902.',
    ('1601', 1920): 'Formed from part of Pompton Township after 1910.',
    ('1606', 1910): 'Formed from part of Manchester Township in 1901.',
    ('1705', 1920): 'As corrected in 1930, when 39 people at the Salem County Almshouse were moved from Pilesgrove.',
    ('1709', 1920): 'As corrected in 1930, when 39 people at the Salem County Almshouse were moved to Mannington.',
    ('1811', 1930): 'Formed from part of Hillsborough Township in 1929.',
    ('1821', 1930): 'Formed from part of North Plainfield Township in 1926.',
    ('1904', 1910): 'Stanhope was formed from part of the town in 1904.',
    ('1904', 1930): 'Part of the town joined Hopatcong in 1922.',
    ('1906', 1920): 'Formed from part of Hardyston Township after 1910.',
    ('1909', 1930): 'Formed from part of Hardyston Township in 1920.',
    ('1911', 1920): 'Franklin was formed from part of the town after 1910.',
    ('1911', 1930): 'Hamburg was formed from part of the town in 1920.',
    ('1911', 2000): 'The state report prints 3,171. This is the count in the Census Bureau report.',
    ('1920', 1910): 'Fredon was formed partly from the town after 1900.',
    ('1915', 1930): 'Parts of Fredon and Andover townships joined the town in 1920 and 1927.',
    ('1916', 1920): 'Formed from part of Sparta Township after 1910.',
    ('1918', 1920): 'Ogdensburg was formed from part of the town after 1910.',
    ('1919', 1910): 'Formed from part of Byram Township in 1904.',
    ('2008', 1910): 'Formed from parts of Cranford and Union townships in 1907.',
    ('1339', 1920): 'Part of the town joined Keansburg, formed after 1910.',
    ('1339', 1930): 'Part of the town joined Keansburg in 1924, and Union Beach was formed from part of it in 1925.',
    ('1341', 1940): 'Formed from part of Millstone Township in 1937.',
    ('1345', 1930): 'Formed from part of Shrewsbury Township in 1926.',
    ('1346', 1910): 'Rumson was formed from part of the town in 1907.',
    ('1346', 1920): 'Fair Haven was formed from part of the town after 1910.',
    ('1346', 1930): 'Little Silver was formed from part of the town in 1923, and Shrewsbury Borough in 1926.',
    ('1353', 1910): 'Formed from part of Eatontown Township in 1908.',
    ('1401', 1910): 'Part of Boonton Township joined the town in 1906.',
    ('1402', 1910): 'Part of the town joined the Town of Boonton in 1906.',
    ('1402', 1930): 'Part of Mountain Lakes was formed from the town in 1924.',
    ('1403', 1910): 'Formed from part of Pequannock Township in 1901.',
    ('1406', 1940): 'Formed from part of Chester Township in 1930.',
    (
        '1411',
        1920,
    ): 'As corrected in 1930, when 217 people at the College of St. Elizabeth were moved to Morris Township.',
    (
        '1422',
        1920,
    ): 'As corrected in 1930, when 217 people at the College of St. Elizabeth were moved from Florham Park.',
    ('1415', 1930): 'Formed from part of Pequannock Township in 1922.',
    ('1416', 1930): 'Formed from part of Pequannock Township in 1922.',
    ('1430', 1930): 'Harding Township was formed from part of the town in 1922.',
    ('1431', 1910): 'Butler was formed from part of the town in 1901.',
    ('1431', 1930): 'Kinnelon and Lincoln Park were formed from parts of the town in 1922, and Riverdale in 1923.',
    ('1433', 1930): 'Formed from part of Pequannock Township in 1923.',
    ('1504', 1920): 'Formed from part of Berkeley Township after 1910.',
    ('1511', 1930): 'Part of Monmouth County joined the town in 1928.',
    ('1516', 1910): 'Tuckerton was formed from part of the town in 1902.',
    ('1518', 1930): 'Lakehurst was formed from part of the town in 1921.',
    ('1524', 1930): 'Formed from part of Brick Township in 1920.',
    ('1529', 1930): 'Formed from part of Berkeley Township in 1927.',
    ('0102', 1920): 'Parts of Egg Harbor and Galloway townships joined the city after 1910.',
    ('0101', 1930): 'Part of Egg Harbor Township joined the city in 1926.',
    ('0103', 1930): 'The city was called East Atlantic City until 1924, when part of Galloway Township joined it.',
    ('0106', 1930): 'Formed from part of Weymouth Township in 1922.',
    ('0118', 1910): 'Formed from part of Egg Harbor Township in 1905.',
    ('0120', 1910): 'Formed from part of Galloway Township in 1905.',
    ('0122', 1910): 'Formed from part of Egg Harbor Township in 1903.',
    ('0202', 1910): 'Formed from part of Harrington Township in 1903.',
    ('0205', 1910): 'Bergen Township joined the borough after 1900.',
    ('0219', 1910): 'Formed from Ridgefield Township in 1904.',
    ('0226', 1910): 'Formed from part of Harrington Township in 1904.',
    ('0228', 1910): 'Formed from part of Orvil Township in 1908.',
    ('0220', 1930): 'Formed from part of Franklin Township in 1922.',
    ('0233', 1910): 'Ramsey was formed from part of the town in 1908.',
    ('0237', 1910): 'Formed from part of Lodi Township in 1910.',
    ('0230', 1920): 'Part of the borough became part of Teterboro after 1910.',
    ('0237', 1920): 'Part of the borough became part of Teterboro after 1910.',
    ('0235', 1930): 'Part of Franklin Township, now Wyckoff, joined the borough in 1920.',
    ('0240', 1910): 'Several boroughs, including Alpine and Haworth, were formed from the township after 1900.',
    ('0248', 1910): 'Formed from part of Hohokus Township in 1908.',
    ('0240', 1920): 'Formed from what was left of Harrington Township after 1910.',
    ('0240', 1930): 'Rockleigh was formed from part of the borough in 1923.',
    ('0246', 1930): 'Formed from part of Midland Township, now Rochelle Park, in 1922.',
    ('0248', 1930): 'Part of the borough joined Saddle River in 1925.',
    ('0253', 1910): 'Formed from part of Washington Township in 1906.',
    ('0255', 1930): 'Formed from part of Northvale in 1923.',
    ('0254', 1930): 'Paramus was formed from part of the town in 1922.',
    ('0258', 1930): 'Parts of Ramsey and Waldwick joined the borough in 1925.',
    ('0262', 1920): 'Formed from parts of Little Ferry, Moonachie and Lodi Township after 1910.',
    ('0312', 1930): 'Formed in 1924 from part of Beverly Township, now Delanco.',
    ('0319', 1930): 'Moorestown was formed from part of the town in 1922.',
    ('0325', 1910): 'North Hanover was formed from part of the town in 1905.',
    ('0326', 1910): 'Formed from part of New Hanover Township in 1905.',
    ('0325', 1920): 'Includes 5,018 people at Camp Dix. Part of Wrightstown was formed from the town after 1910.',
    ('0326', 1920): 'Part of Wrightstown was formed from the town after 1910.',
    ('0322', 1930): 'Formed from part of Chester Township in 1922.',
    ('0332', 1910): 'Part of Tabernacle was formed from the town in 1901.',
    ('0333', 1910): 'Part of Tabernacle was formed from the town in 1901.',
    ('0339', 1910): 'Part of Tabernacle was formed from the town in 1901.',
    ('0406', 1910): 'Formed from part of Waterford Township in 1910.',
    ('0403', 1920): 'Formed from part of Centre Township after 1910.',
    ('0405', 1930): 'Formed from part of Berlin Township in 1927.',
    ('0406', 1930): 'Berlin Borough was formed from part of the town in 1927.',
    ('0402', 1950): 'Formed from part of Audubon in 1947.',
    ('0418', 1910): 'Formed from part of Haddon Township in 1904.',
    ('0412', 1930): 'Part of the borough joined Haddon Township in 1924.',
    ('0417', 1930): 'Part of Centre Township joined the borough in 1926.',
    ('0418', 1930): 'Part of Centre Township joined the borough in 1925.',
    ('0413', 1930): 'Formed from part of Voorhees Township in 1924.',
    ('0420', 1920): 'Formed from part of Clementon Township after 1910.',
    ('0434', 1930): 'Gibbsboro was formed from part of the town in 1924.',
    ('0431', 1930): 'Formed from part of Clementon Township in 1929.',
    ('0505', 1910): 'Wildwood Crest was formed from part of the town in 1910.',
    ('0504', 1910): 'Woodbine was formed from part of the town in 1903.',
    ('0506', 1920): 'Stone Harbor was formed from part of the town after 1910.',
    ('0508', 1930): 'Part of Upper Township joined the city in 1929.',
    ('0506', 1930): 'West Wildwood was formed from part of the town in 1920, and more of the town joined it in 1926.',
    ('0514', 1900): 'The counts of Holly Beach and Wildwood boroughs, which became the city after 1910.',
    ('0514', 1910): 'The counts of Holly Beach and Wildwood boroughs, which became the city after 1910.',
    ('0515', 1910): 'Formed from part of Lower Township in 1910.',
    ('0516', 1910): 'Formed from part of Dennis Township in 1903.',
    ('0510', 1920): 'Formed from part of Middle Township after 1910.',
    ('0511', 1930): 'Part of the town joined Ocean City in 1929.',
    ('0513', 1930): 'Formed from part of Middle Township in 1920.',
    ('0614', 1900): 'The counts of Vineland Borough and Landis Township, which merged into the city in 1952.',
    ('0614', 1910): 'The counts of Vineland Borough and Landis Township, which merged into the city in 1952.',
    ('0614', 1920): 'The counts of Vineland Borough and Landis Township, which merged into the city in 1952.',
    ('0611', 1930): 'Formed from parts of Hopewell and Stow Creek townships after 1920.',
    ('0614', 1930): 'The counts of Vineland Borough and Landis Township, which merged into the city in 1952.',
    ('0614', 1940): 'The counts of Vineland Borough and Landis Township, which merged into the city in 1952.',
    ('0614', 1950): 'The counts of Vineland Borough and Landis Township, which merged into the city in 1952.',
    ('0706', 1910): 'Formed from part of Caldwell Township in 1902.',
    ('0710', 1910): 'Roseland was formed from part of the town in 1908.',
    ('0714', 1910): 'Part of Clinton Township joined the city in 1902, and Vailsburg in 1905.',
    ('0720', 1910): 'Formed, like Cedar Grove, from Verona Township after 1900.',
    ('0721', 1910): 'Formed from part of Caldwell Township in 1904.',
    ('0801', 1910): 'Clayton Township joined the borough in 1908.',
    ('0802', 1920): 'Westville and Woodbury Heights were formed partly from the town after 1910.',
    ('0802', 1930): 'Part of the town joined Wenonah in 1928.',
    ('0803', 1940): 'Part of West Deptford Township joined the town in 1931.',
    ('0805', 1930): 'Newfield was formed from part of the town in 1924.',
    ('0814', 1910): 'Formed from part of Greenwich Township in 1904.',
    ('0818', 1930): 'Part of the town joined Camden County in 1926.',
    ('0821', 1920): 'Formed from parts of Deptford and West Deptford townships after 1910.',
    ('0822', 1930): 'Parts of West Deptford Township joined the city in 1923 and 1929.',
    ('0823', 1920): 'Formed from part of Deptford Township after 1910.',
    ('0823', 1930): 'The borough and Woodbury exchanged parts in 1925.',
    ('0910', 1900): 'The counts of Union Town and West Hoboken, which merged into the city in 1925.',
    ('0910', 1910): 'The counts of Union Town and West Hoboken, which merged into the city in 1925.',
    ('0910', 1920): 'The counts of Union Town and West Hoboken, which merged into the city in 1925.',
    ('1015', 1920): 'Milford was formed from part of the town after 1910.',
    ('1019', 1920): 'Califon and Glen Gardner were formed partly from the town after 1910.',
    ('1103', 1930): 'Part of the town joined Trenton in 1921.',
    ('1111', 1930): 'Part of Hamilton Township joined the city in 1921.',
    ('1114', 2020): 'Princeton Borough and Princeton Township merged in 2013, so earlier censuses did not count the '
    'town as a whole.',
    ('1201', 1910): 'Formed from part of Woodbridge in 1906.',
    ('1204', 1910): 'Spotswood was formed from part of the town in 1908, and part joined Milltown in 1902.',
    ('1205', 1910): 'Highland Park was formed from part of the town in 1905.',
    ('1207', 1910): 'Formed from part of what is now Edison in 1905.',
    ('1202', 1920): 'Plainsboro was formed partly from the town after 1910.',
    ('1211', 1920): 'Formed from part of Piscataway after 1910.',
    ('1217', 1920): 'Middlesex Borough was formed from part of the town after 1910.',
    ('1218', 1920): 'Formed from parts of Cranbury and South Brunswick after 1910.',
    ('1217', 1930): 'South Plainfield was formed from part of the town in 1926.',
    ('1224', 1910): 'Formed from part of East Brunswick in 1908.',
    ('1225', 1910): 'Carteret, then called Roosevelt, was formed from part of the town in 1906.',
    ('1221', 1920): 'Plainsboro was formed partly from the town after 1910.',
    ('1222', 1930): 'Formed from part of Piscataway in 1926.',
    ('1303', 1910): 'Part of Neptune Township joined the city in 1907.',
    ('1305', 1910): 'Formed from part of Neptune Township in 1900.',
    ('1308', 1920): 'Formed from part of Wall Township after 1910.',
    ('1313', 1920): 'Formed from part of Shrewsbury Township after 1910.',
    ('1314', 1910): 'Formed from part of Howell Township in 1903.',
    ('1319', 1910): 'Farmingdale was formed from part of the town in 1903.',
    ('1319', 1930): 'Part of the town joined Ocean County in 1928.',
    ('1325', 1910): 'Part of Ocean Township joined the city in 1904.',
    ('1323', 1930): 'Formed from part of Shrewsbury Township in 1923.',
    ('1324', 1960): 'Formed from part of Ocean Township in 1958.',
    (
        '1329',
        1940,
    ): 'Parts of Matawan Township joined the borough in 1931 and 1933, and part of Madison Township in 1939.',
    ('1333', 1910): 'Formed from part of Ocean Township in 1906.',
    ('1334', 1910): 'Avon was formed from part of the town in 1900, and part joined Asbury Park in 1907.',
    ('1342', 1910): 'Formed from part of Shrewsbury Township in 1907.',
    ('1348', 1910): 'North Spring Lake joined the borough in 1903.',
    ('1344', 1920): 'Formed from part of Wall Township after 1910.',
    ('1347', 1930): 'Formed from part of Wall Township in 1924.',
    ('1407', 1940): 'Chester Borough was formed from part of the town in 1930.',
    ('1419', 1910): 'Mendham Borough was formed from part of the town in 1906.',
    ('1425', 1930): 'Formed from parts of Boonton and Hanover townships in 1924.',
    ('1501', 1910): 'Formed from part of Long Beach Township in 1904.',
    ('1505', 1920): 'Beachwood, Ocean Gate and part of Seaside Heights were formed from the town after 1910.',
    ('1506', 1920): 'Mantoloking was formed from part of the town after 1910.',
    ('1507', 1920): 'Part of Seaside Heights was formed from the town after 1910.',
    ('1505', 1930): 'Pine Beach was formed from part of the town in 1925, and South Toms River in 1927.',
    ('1506', 1930): 'Point Pleasant was formed from part of the town in 1920.',
    ('1505', 1970): 'Includes the former Island Beach Borough, which earlier censuses counted on its own.',
    ('1517', 1910): 'Barnegat City, now Barnegat Light, was formed from part of the town in 1904.',
    ('1519', 1920): 'Formed from part of Brick Township after 1910.',
    ('1517', 1930): 'Ship Bottom was formed from part of the town in 1925.',
    ('1521', 1920): 'Formed from part of Berkeley Township after 1910.',
    ('1526', 1920): 'Formed from parts of Berkeley and Dover townships after 1910.',
    ('1528', 1930): 'Formed from part of Long Beach Township in 1925.',
    ('1610', 1910): 'Formed from part of Manchester Township in 1901.',
    ('1803', 1930): 'Formed from part of Bernards Township in 1924.',
    ('1808', 1950): 'East Millstone joined the town in 1949.',
    ('1901', 1910): 'Formed from part of Andover Township in 1904.',
    ('2004', 1910): 'Part of Union Township joined the city in 1908.',
    ('0824', 1910): 'Swedesboro was formed from part of the town in 1902.',
    ('1013', 1940): 'Parts of Bethlehem Township and Glen Gardner joined the borough in 1931.',
    ('1321', 1920): 'Formed from parts of Middletown and Raritan townships after 1910.',
    ('1321', 1930): 'Parts of Middletown and Raritan townships joined the borough in 1924 and 1925.',
    ('1409', 1930): 'Part of Rockaway Township joined the town in 1921.',
    ('1413', 1930): 'Formed from part of Passaic Township, now Long Hill, in 1922.',
    ('1418', 1910): 'Formed from part of Mendham Township in 1906.',
    ('1423', 1930): 'Formed from part of Hanover Township in 1926.',
    ('1603', 1910): 'Formed from part of Manchester Township after 1900.',
    ('1802', 1930): 'Far Hills was formed from part of the town in 1921, and Bernardsville in 1924.',
    ('2102', 1920): 'Formed from part of Pohatcong Township after 1910.',
    ('2020', 1910): 'Formed from part of Westfield Township in 1903.',
}

Count = dict[str, object]


def read_scanned_counts(town: CoveredTown) -> dict[int, int]:
    """The town's counts from 1900 to 1930, by year. A year before it existed is left out."""
    if town.code in FORMED_AFTER_SCANS:
        return {}

    names = MERGED_PLACES.get(town.code, (SCANNED_NAMES.get(town.code, town.full_name),))
    with SCANNED_COUNTS.open(newline='') as file:
        counts = {row['place'].lower(): row for row in csv.DictReader(file) if row['county'] == town.county}

    places = [counts[name.lower()] for name in names]

    return {
        year: sum(int(place[str(year)] or 0) for place in places)
        for year in (1900, 1910, 1920, 1930)
        if any(place[str(year)] for place in places)
    }


def read_trends_counts(pages: str, town: CoveredTown) -> dict[int, int]:
    """The town's counts from 1940 to 2000, by year, from the text of the state's report."""
    table = pages[pages.index('Table 6. New Jersey Resident Population by Municipality') :]
    table = table[: table.index('Table 7')]

    # Each county starts with its name in capitals. A long one continues on the next page under the same name.
    parts = re.split(r'^\s*(?P<county>[A-Z][A-Z ]+) County', table, flags=re.MULTILINE)
    sections = ''.join(
        text for county, text in zip(parts[1::2], parts[2::2], strict=True) if county == town.county.upper()
    )

    name = TRENDS_NAMES.get(town.code, town.full_name)
    pattern = rf'^{re.escape(name)}\**\s{{2,}}(?P<counts>[\d,NA ]+)$'
    [match] = re.finditer(pattern, sections, flags=re.MULTILINE | re.IGNORECASE)
    counts = match['counts'].split()

    return {
        year: int(count.replace(',', ''))
        for year, count in zip(range(1940, 2001, 10), counts, strict=True)
        if count != 'NA'
    }


def read_workbook_counts(path: Path, town: CoveredTown) -> dict[int, int]:
    """The town's 2010 and 2020 counts, by year, from the state's workbook."""
    county, subdivision = town.census_geoid[2:5], int(town.census_geoid[5:])
    workbook = openpyxl.load_workbook(path, read_only=True)
    counts = {}
    for year, sheet in CENSUS_SHEETS.items():
        rows = list(workbook[sheet].iter_rows(values_only=True))
        headings = next(row for row in rows if row[2] == 'Area Name')
        assert headings[3].strip() == 'Census' and rows[rows.index(headings) - 1][3] == f'April 1, {year}'

        [row] = [row for row in rows if row[0] == county and str(row[1]).isdigit() and int(row[1]) == subdivision]
        counts[year] = int(row[3])

    return counts


def read_latest_estimate(path: Path, town: CoveredTown) -> tuple[int, int]:
    """The year of the Census Bureau's latest estimate, and the town's population in it."""
    with path.open(newline='', encoding='latin-1') as file:
        [row] = [
            row
            for row in csv.DictReader(file)
            if row['SUMLEV'] == COUNTY_SUBDIVISION
            and row['STATE'] + row['COUNTY'].zfill(3) + row['COUSUB'].zfill(5) == town.census_geoid
        ]

    column = max(column for column in row if column.startswith('POPESTIMATE'))

    return int(column.removeprefix('POPESTIMATE')), int(row[column])


def note_on(town: CoveredTown, year: int) -> str | None:
    """What to know about the town's count in a year, if anything."""
    former_name, years = RENAMED.get(town.code, ('', ()))
    notes = [f'Counted as {former_name}, its name then.'] if year in years else []
    if boundary_note := BOUNDARY_NOTES.get((town.code, year)):
        notes.append(boundary_note)

    return ' '.join(notes) or None


def read_population_history(raw: Path, town: CoveredTown) -> list[Count]:
    """The town's counts and latest estimate, oldest first. `raw` is the folder of the original files."""
    trends = subprocess.run(
        ['pdftotext', '-layout', raw / POPULATION_TRENDS, '-'], capture_output=True, text=True, check=True
    ).stdout
    scanned = read_scanned_counts(town) if town.code not in FIRST_CENSUS else {}
    printed = read_trends_counts(trends, town) if town.code not in FIRST_CENSUS else {}
    counts = {
        **{year: (count, CENSUS_1920 if year <= 1920 else CENSUS_1930) for year, count in scanned.items()},
        **{year: (count, POPULATION_TRENDS) for year, count in printed.items()},
        **{year: correction for (code, year), correction in MISPRINTED_IN_TRENDS.items() if code == town.code},
        **{year: (count, STATE_ESTIMATES) for year, count in read_workbook_counts(raw / STATE_ESTIMATES, town).items()},
    }

    history = []
    for year, (population, path) in sorted(counts.items()):
        if year < FIRST_CENSUS.get(town.code, 0):
            continue

        entry = {'year': year, 'population': population, 'kind': 'census', 'source_file': path}
        if note := note_on(town, year):
            entry['note'] = note
        history.append(entry)

    year, population = read_latest_estimate(raw / CENSUS_ESTIMATES, town)
    history.append({'year': year, 'population': population, 'kind': 'estimate', 'source_file': CENSUS_ESTIMATES})

    return history
