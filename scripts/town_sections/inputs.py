"""What a town's file is made from: its rows of the tables in data/tidy/, and the files that other scripts made for it
in data/interim/munibudget/.
"""

import csv
import json
from dataclasses import dataclass
from functools import cache
from pathlib import Path

from covered_towns import CoveredTown
from extractions import Kind, read_statements
from town_documents import TOWN_DOCUMENTS, TownDocuments, document_name

# The year that the site shows. A section gives its other years under `other_years`.
SITE_YEAR = 2025

# The years of the tax levy that are read, if the state has published them.
LEVY_YEARS = (2024, 2025, 2026)

# The figures copied by eye are always the repository's, even in a folder made by rebuild.py.
MANUAL = Path(__file__).resolve().parent.parent.parent / 'data/manual'


@cache
def read_table(root: Path, table: str) -> list[dict[str, str]]:
    """Every row of one of the tables in data/tidy/."""
    with open(root / f'data/tidy/{table}.csv', newline='') as file:
        return list(csv.DictReader(file))


def interim_path(root: Path, name: str) -> Path:
    return root / f'data/interim/munibudget/{name}.json'


def read_interim(root: Path, name: str) -> dict:
    """A file that another script made in data/interim/munibudget/, without its `.json`."""
    return json.loads(interim_path(root, name).read_text())


@cache
def read_copied(kind: Kind) -> dict[str, dict]:
    """The debt or surplus statements that were copied by eye, by the name of the document they are from.

    New ones have the place of each figure (extractions.py). Older ones are in data/manual/.
    """
    older = json.loads((MANUAL / f'{kind}_statements.json').read_text())

    return {**older, **read_statements(kind)}


@dataclass(frozen=True)
class TownInputs:
    """One town's inputs. Those keyed by year have only the years that could be read."""

    # The folder that holds data/.
    root: Path

    town: CoveredTown
    documents: TownDocuments

    # The tax levy and its parts (64_levy_split.py).
    levies: dict[int, dict]

    # The town's part of its county's levy (69_county_share.py).
    county_shares: dict[int, dict]

    # Budgets, line by line (61_munibudget_build.py).
    budgets: dict[int, dict]

    # The Census's American Community Survey (63_acs_towns.py).
    census: dict

    # Condominium units in the tax list (66_condos_modiv.py).
    condominiums: dict

    # The school district's budget (65_school_munibudget.py).
    school: dict

    # The budget of the regional district that the town's older students go to, if they do.
    regional_school: dict | None


def by_year(values: dict[str, dict]) -> dict[int, dict]:
    """The parts of a file that are for one of LEVY_YEARS."""
    return {year: values[str(year)] for year in LEVY_YEARS if str(year) in values}


def read_inputs(root: Path, town: CoveredTown) -> TownInputs:
    """A town's inputs. Raises FileNotFoundError if a script that makes one of them has not been run."""
    documents = TOWN_DOCUMENTS.get(town.code, TownDocuments())
    levies = by_year(read_interim(root, f'levy_{town.code}'))
    county_shares = by_year(read_interim(root, f'county_{town.code}'))
    regional = f'school_{town.code}_regional'

    return TownInputs(
        root=root,
        town=town,
        documents=documents,
        levies=levies,
        county_shares={year: county_shares[year] for year in levies},
        budgets={year: read_interim(root, f'{document_name(town.place, year)}_lines') for year in documents.budgets},
        census=read_interim(root, f'acs_{town.code}'),
        condominiums=read_interim(root, f'condos_{town.code}'),
        school=read_interim(root, f'school_{town.code}'),
        regional_school=read_interim(root, regional) if interim_path(root, regional).exists() else None,
    )
