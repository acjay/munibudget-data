"""The tables of school outcomes, `school_outcomes_<year>.csv`, from the files that 18_spr_extract.py writes.

Each row is one figure of the state's School Performance Reports for a district: a measure, and the student group and
breakdown (a grade or graduating class) that it describes. A year is the one that a school year ends in.
"""

from pathlib import Path

import pandas as pd

# The columns that say what a figure describes.
LABELS = ['district_code', 'year', 'measure', 'student_group', 'breakdown']


def make_outcomes(root: Path, districts: pd.DataFrame) -> pd.DataFrame:
    """The outcomes of every year. `districts` is the table of districts, and others are left out.

    Raises ValueError if two rows have the same labels, since it is then not clear what either describes.
    """
    paths = sorted((root / 'data/interim').glob('spr_*.csv'))
    reports = pd.concat([pd.read_csv(path, dtype=str) for path in paths], ignore_index=True)
    first_year, century, end = reports.school_year.str[:4], reports.school_year.str[:2], reports.school_year.str[-2:]

    outcomes = pd.DataFrame(
        {
            'district_code': reports.county_code.str.zfill(2) + reports.district_code4.str.zfill(4),
            'year': first_year.astype(int) + 1,
            'measure': reports.sheet + '|' + reports.measure,
            'student_group': reports.student_group.fillna(''),
            'breakdown': reports.breakdown.fillna(''),
            'value': reports.value,
            # The text is kept only for a cell without a number, e.g. one that is hidden to protect students' privacy.
            'value_text': reports.value_text.where(reports.value.isna(), ''),
            'source_file': 'njdoe_spr/' + first_year + '-' + century + end + '/Database_DistrictStateDetail.xlsx',
            'source_locator': reports.source_locator,
        }
    )
    outcomes = outcomes[outcomes.district_code.isin(set(districts.district_code))]

    unclear = outcomes[outcomes.duplicated(LABELS, keep=False)]
    if len(unclear):
        raise ValueError(
            f'{len(unclear)} school outcomes share all their labels with another, so do not say what they describe:\n'
            f'{unclear.head(10).to_string()}'
        )

    return outcomes
