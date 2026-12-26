"""The `condominiums` section: how many homes are condominium units, from the state's tax list (MOD-IV)."""

from town_sections.checks import DOLLAR, check, format_amount
from town_sections.inputs import SITE_YEAR, TownInputs, read_table

RESIDENTIAL_CLASS = '2'

# A tax list that marks no more units than this probably does not mark them at all.
FEWEST_UNITS = 2

COUNTS = (
    'condo_class2_parcels',
    'condo_class2_net_value',
    'class2_parcels_all',
    'class2_net_value_all',
    'condo_share_of_class2_parcels',
    'condo_share_of_class2_value',
    'master_lots_with_condos',
    'units_in_master_lots_with_5plus_condo_units',
    'value_in_master_lots_with_5plus_condo_units',
    'units_sharing_a_street_address_with_5plus_units',
    'value_sharing_a_street_address_with_5plus_units',
)


def condominium_problem(condominiums: dict) -> str | None:
    """Why a town's condominium counts cannot be used, or None if they can.

    A count of none may only mean that the town does not mark its units, or gives each one a lot of its own, so it is
    never shown as a fact.
    """
    units, lots = condominiums['condo_class2_parcels'], condominiums['master_lots_with_condos']

    # In Princeton and Madison, nearly every unit has a lot of its own, so the few that share one say little.
    has_lot_for_each_unit = lots > units / 2
    if condominiums['units_in_master_lots_with_5plus_condo_units'] > 0 and not has_lot_for_each_unit:
        return None

    if units <= FEWEST_UNITS:
        return f'the tax list marks {units} condominium units, so the town probably does not mark them'

    gives = 'gives most of them a lot of their own' if lots < units else 'gives each a lot of its own'

    return f'the tax list marks {units} condominium units, but {gives}, so units in the same complex cannot be told'


def condominium_section(inputs: TownInputs) -> dict | None:
    """The `condominiums` section, or None if the counts cannot be used."""
    condominiums = inputs.condominiums
    if condominium_problem(condominiums):
        return None

    return {
        'year': SITE_YEAR,
        'source': condominiums['source']['file'],
        'fields_used': condominiums['source']['fields'],
        **{name: condominiums[name] for name in COUNTS},
        'method': condominiums['method'],
        'value_basis': 'MOD-IV net value (land + improvement) of each condo parcel; the same basis as the class totals '
        'in ratables.csv',
    }


def condominium_checks(inputs: TownInputs) -> list[dict]:
    """Checks that the homes counted here are as many, and worth as much, as in the ratables table."""
    condominiums = inputs.condominiums
    if condominium_problem(condominiums):
        return []

    rows = [
        row
        for row in read_table(inputs.root, 'ratables')
        if (row['muni_code'], row['year'], row['property_class'])
        == (inputs.town.code, str(SITE_YEAR), RESIDENTIAL_CLASS)
    ]
    if not rows:
        return []

    parcels, value = condominiums['class2_parcels_all'], condominiums['class2_net_value_all']
    tidy_parcels, tidy_value = rows[0]['parcel_count'], float(rows[0]['assessed_value'])

    return [
        check(
            'condos: class-2 parcel count and net value match the tidy MOD-IV class total',
            int(float(tidy_parcels)) == parcels and abs(tidy_value - value) < DOLLAR,
            f'extract {parcels} parcels / {format_amount(value)} vs tidy {tidy_parcels} / {format_amount(tidy_value)}',
        )
    ]
