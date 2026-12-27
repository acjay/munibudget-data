"""Tests of town_summary.py: the summary sections of the towns' files."""

import json
import sys
from pathlib import Path

import pandas
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / 'scripts'))
import town_summary

ROOT = Path(__file__).resolve().parent.parent

# Copied by hand from the 2022 abstract, before a script read it: the equalized value for each resident, and the
# equalization ratio.
VALUES_IN_2022 = {
    'Metuchen': (182175, 39.97),
    'Edison': (178430, 38.19),
    'Woodbridge': (124621, 24.72),
    'Highland-Park': (93948, 41.93),
    'South-Plainfield': (191292, 31.36),
    'Piscataway': (152035, 92.75),
}


def test_the_earlier_year_matches_the_figures_copied_by_hand() -> None:
    for name, (value_per_resident, ratio) in VALUES_IN_2022.items():
        town = json.loads((ROOT / f'data/munibudget/{name}-latest-finances-munibudget.json').read_text())
        base = town['property_base']
        assert base['equalized_value_per_resident'][0] == {'year': 2022, 'value': value_per_resident}
        assert base['equalization_ratio_pct'][0] == {'year': 2022, 'value': ratio}


def test_reads_the_abstract_and_skips_rows_that_are_not_towns(tmp_path: Path) -> None:
    path = tmp_path / 'data/raw' / town_summary.EARLIER_ABSTRACT
    path.parent.mkdir(parents=True)
    rows = [
        ['column', '11', '16'],
        ['Mcode', '7', '11'],
        ['Mcode', 'County Equalization Ratio', 'Net Valuation For County Tax Apportionment (Col 9)'],
        ['0101', 92.79, 777327102],
        [None, None, 5],
    ]
    with pandas.ExcelWriter(path.with_suffix('.xlsx')) as writer:
        pandas.DataFrame(rows).to_excel(writer, sheet_name='Abstracts', header=False, index=False)
    path.with_suffix('.xlsx').rename(path)

    assert town_summary.earlier_property_bases(tmp_path) == {'0101': town_summary.PropertyBase(777327102, 92.79)}


def test_every_town_has_the_same_sections() -> None:
    """The one section that only some towns have is the regional school district's."""
    sections = {
        frozenset(json.loads(path.read_text())) - {'regional_school_district'}
        for path in (ROOT / 'data/munibudget').glob('*-munibudget.json')
    }
    assert len(sections) == 1


def test_a_blank_debt_percent_is_zero_only_without_debt() -> None:
    without_debt = {'rows': {'total': {'net_debt': 0.0}}}
    assert town_summary.debt_percent(without_debt, 'on the form')['value'] == 0

    with pytest.raises(KeyError):
        town_summary.debt_percent({'rows': {'total': {'net_debt': 5.0}}}, 'on the form')
