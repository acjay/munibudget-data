"""The `pilots_by_agreement` section: payments in lieu of taxes (PILOTs), which some new buildings make to the town
instead of property tax.
"""

from town_sections.inputs import SITE_YEAR, TownInputs, read_table

DATABASE_YEARS = ('2024', '2025')
DATABASE_FIELDS = (
    'year',
    'amount',
    'assessed_value',
    'taxes_if_billed_at_full_rate',
    'source_file',
    'source_locator',
)

BUDGET_LINE_FIELDS = ('label_in_source', 'fcoa', 'amount', 'source_page', 'source_sheet')


def pilots_section(inputs: TownInputs) -> dict:
    return {
        'year': SITE_YEAR,
        'by_agreement': None,
        'not_available': 'No per-agreement PILOT list (project, parcel, amount) was collected. Given instead: PILOT '
        'revenue lines in the adopted budget and the aggregate long-term exemption/PILOT total from the UFB database.',
        'budget_pilot_revenue_lines': {
            str(year): [
                {field: line[field] for field in BUDGET_LINE_FIELDS}
                for line in budget['revenue_lines']
                if line['category'] == 'pilots'
            ]
            for year, budget in inputs.budgets.items()
        },
        'ufb_aggregate_long_term_exemptions_and_pilots': [
            {field: row[field] for field in DATABASE_FIELDS}
            for row in read_table(inputs.root, 'pilots')
            if row['muni_code'] == inputs.town.code
            and row['year'] in DATABASE_YEARS
            and row['project_or_property'].startswith('TOTAL')
        ],
        'ufb_aggregate_note': 'year = calendar year of the UFB prior-year block (UFB year minus 1); aggregate by '
        'category, not per project',
    }
