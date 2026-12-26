"""Tests for scripts/18_spr_extract.py: labels go on the figures they belong to."""

import csv
import subprocess
import sys
from pathlib import Path

import openpyxl

SCRIPT = Path(__file__).parent.parent / 'scripts/18_spr_extract.py'
DISTRICT = ['CountyCode', 'DistrictCode', 'DistrictName']


def extract(folder: Path, sheets: dict[str, list[list[object]]]) -> list[tuple[str, str, str, str]]:
    """Runs the script on a made-up report for 2016-2017, and returns each figure with its labels."""
    report = folder / 'data/raw/njdoe_spr/2016-2017/Database_DistrictStateDetail.xlsx'
    report.parent.mkdir(parents=True)
    (folder / 'data/interim').mkdir()
    workbook = openpyxl.Workbook()
    for name, rows in sheets.items():
        sheet = workbook.create_sheet(name)
        for row in rows:
            sheet.append(row)

    workbook.save(report)
    subprocess.run([sys.executable, '-I', str(SCRIPT), '2016-2017'], cwd=folder, check=True, capture_output=True)
    with open(folder / 'data/interim/spr_2016-2017.csv', newline='') as file:
        return [
            (row['measure'], row['student_group'], row['breakdown'], row['value_text']) for row in csv.DictReader(file)
        ]


def test_a_plural_heading_still_names_the_student_group(tmp_path: Path) -> None:
    rows = [[*DISTRICT, 'Student Groups', 'Valid Scores'], ['23', '3140', 'Metuchen', 'Asian', '120']]
    assert extract(tmp_path, {'MathParticipationPerformance': rows}) == [('Valid Scores', 'Asian', '', '120')]


def test_a_grade_labels_its_figures(tmp_path: Path) -> None:
    rows = [[*DISTRICT, 'Grade_Subject', 'MetExcExpPerc'], ['23', '3140', 'Metuchen', 'Algebra I', '61']]
    assert extract(tmp_path, {'MathPerformanceTrends': rows}) == [('MetExcExpPerc', '', 'Algebra I', '61')]


def test_the_2017_graduation_rate_column_holds_the_type_of_rate(tmp_path: Path) -> None:
    rows = [
        [*DISTRICT, 'CohortYear', 'GraduationRate', 'GradRatePerc'],
        ['23', '3140', 'Metuchen', '2016', '4-Year Rate', '95.1'],
    ]
    assert extract(tmp_path, {'GraduationRateTrends': rows}) == [
        ('GradRatePerc', '', '4-Year Rate, Cohort 2016', '95.1')
    ]
