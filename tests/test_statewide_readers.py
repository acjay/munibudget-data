"""Tests of the scripts that read a town's figures from statewide files: 63, 64, 66 and 69."""

import importlib
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / 'scripts'))
census = importlib.import_module('63_acs_towns')
levies = importlib.import_module('64_levy_split')
condominiums = importlib.import_module('66_condos_modiv')
shares = importlib.import_module('69_county_share')


@pytest.mark.parametrize(
    ('text', 'has_decimals', 'expected'),
    [
        ('1200', False, (1200, None)),
        ('39.1', True, (39.1, None)),
        ('-666666666', False, (None, '-666666666')),
        ('', False, (None, 'blank')),
    ],
)
def test_census_codes_are_not_numbers(text: str, has_decimals: bool, expected: tuple) -> None:
    assert census.number_or_code(text, has_decimals) == expected


def test_a_capped_median_is_marked() -> None:
    capped = census.describe_row('B19013', 1, 'Median', '250001', '-333333333')
    assert capped['is_capped']
    assert (capped['margin_of_error'], capped['margin_of_error_code']) == (None, '-333333333')
    assert 'is_capped' not in census.describe_row('B01003', 1, 'Total', '250001', '10')


def test_homes_are_grouped_by_the_size_of_their_building() -> None:
    rows = [{'estimate': number, 'margin_of_error': 3} for number in range(1, 24)]
    grouped = census.group_homes(rows)
    assert grouped['owner']['homes_1_to_4_units'] == {'estimate': 3 + 4 + 5 + 6, 'margin_of_error': 6.0}
    assert grouped['all_tenures']['mobile_home_boat_rv_other']['estimate'] == 11 + 12 + 22 + 23


def test_every_row_with_people_is_in_one_group() -> None:
    for groups, tenures, rows in (
        (census.PEOPLE_GROUPS, ('owner', 'renter'), {*range(3, 8), *range(9, 14)}),
        (census.PEOPLE_GROUPS, ('all_tenures',), {*range(3, 8), *range(9, 14)}),
        (census.HOME_GROUPS, ('owner', 'renter'), {*range(3, 13), *range(14, 24)}),
    ):
        numbers = [number for tenure in tenures for group in groups[tenure].values() for number in group]
        assert sorted(numbers) == sorted(rows)


def levy_figures(**changes: float) -> dict[str, dict]:
    values = {**dict.fromkeys(levies.LEVY_COLUMNS, 100.0), 'total_levy': 1000.0}
    values |= {'net_taxable_value': 50_000.0, 'general_tax_rate_per_100': 2.0, **changes}

    return {name: {'value': value} for name, value in values.items()}


@pytest.mark.parametrize(
    ('changes', 'results'),
    [
        ({}, ['passed', 'passed']),
        ({'school_local': 90.0}, ['failed', 'passed']),
        ({'general_tax_rate_per_100': 2.1}, ['passed', 'failed']),
        # State aid pays 25 of the county's levy.
        ({'county_general': 125.0, 'state_aid_for_county_general': 25.0}, ['passed', 'passed']),
    ],
)
def test_levy_checks(changes: dict, results: list[str]) -> None:
    assert [result['result'] for result in levies.check_levy(levy_figures(**changes), 'Essex')] == results


def test_cumberland_county_rounds_every_part_of_the_rate_up() -> None:
    # Up by 0.004, on a value where the total alone may be off by 0.001.
    figures = levy_figures(net_taxable_value=50_000_000.0, general_tax_rate_per_100=0.006)
    assert levies.check_levy(figures, 'Essex')[1]['result'] == 'failed'
    assert levies.check_levy(figures, 'Cumberland')[1]['result'] == 'passed'


def test_a_town_that_a_census_file_leaves_out_has_blank_rows() -> None:
    [row] = census.describe_table('B19301', ['Per capita income'], None)
    assert (row['estimate'], row['estimate_code']) == (None, 'not published')
    assert census.describe_table('B19301', ['Per capita income'], ['10', '2'])[0]['estimate'] == 10


def test_heading_joins_its_rows() -> None:
    assert (
        levies.read_heading([('Net',), (None,), ('Taxable\nValue',), ('',), ('',), ('01',)], 0) == 'Net / Taxable Value'
    )


def tax_list_line(town: str, lot: str, qualifier: str, location: str, value: str, kind: str = '2') -> str:
    line = [' '] * 447
    for field, text in (
        (condominiums.TOWN, town),
        (condominiums.BLOCK, '12'),
        (condominiums.LOT, lot),
        (condominiums.QUALIFIER, qualifier),
        (condominiums.PROPERTY_CLASS, kind),
        (condominiums.LOCATION, location),
        (condominiums.NET_VALUE, value),
    ):
        line[field.start : field.start + len(text)] = text

    return ''.join(line)


def test_condominiums_are_counted_by_lot_and_by_address() -> None:
    lines = [
        *(tax_list_line('1209', '1', f'C000{unit}', f'5 MAIN ST UNIT {unit}', '000000100') for unit in range(5)),
        *(tax_list_line('1209', '2', f'C000{unit}', f'{unit} OAK CT', '000000010') for unit in range(5)),
        tax_list_line('1209', '3', 'C0001', '9 ELM ST', ''),
        tax_list_line('1209', '4', 'HM', '10 ELM ST', '000000500'),
        tax_list_line('1209', '5', '', '11 ELM ST', '000000900', kind='4A'),
        tax_list_line('9999', '5', '', '11 ELM ST', '000000900'),
    ]
    [homes] = condominiums.read_homes(iter(lines), {'1209'}).values()
    assert (homes.count, homes.value, len(homes.units)) == (12, 1050, 11)
    assert homes.other_qualifiers == {'H': 1}

    on_same_lot = condominiums.units_in_large_groups(homes.units, condominiums.Unit.master_lot)
    at_same_address = condominiums.units_in_large_groups(homes.units, condominiums.Unit.address)
    assert (len(on_same_lot), len(at_same_address)) == (10, 5)


def abstract_row(code: str | None, name: str | None, value: float) -> tuple:
    row = [0.0] * 34
    row[0], row[1], row[8], row[15], row[21] = code, name, value, value, value

    return tuple(row)


def test_county_totals_are_checked_against_the_towns() -> None:
    rows = [abstract_row('01', 'A', 2e6), abstract_row('02', 'B', 1e6), abstract_row(None, None, 3e6)]
    number, total_row = shares.find_total_row([abstract_row(None, None, 5.0), *rows])
    totals = shares.describe_row(total_row, 'file.xlsx', f'row {number}')
    assert number == 4
    assert shares.check_totals(rows[:2], totals)['equalized_value']['passed']
    assert not shares.check_totals(rows[:1], totals)['equalized_value']['passed']
    assert shares.share_of({'value': 1.0}, totals['county_open_space']) is None
    assert shares.share_of({'value': 1e6}, totals['equalized_value']) == 0.333333
