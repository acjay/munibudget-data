"""Which of its own documents each covered town's file is made from: the table that the scripts which read them share.

Paths are relative to data/raw/. A town that is missing here, or lacks a kind of document, has only what the statewide
tables give; docs/gaps.md says why.
"""

import re
from dataclasses import dataclass, field
from enum import StrEnum
from typing import NamedTuple


class Scan(NamedTuple):
    """A budget that is a scan, so its text has to be read from the image (59_read_scanned_budget.py)."""

    path: str

    # The degrees to turn each page counterclockwise, for a document scanned sideways.
    turn: int = 0

    # Whether the table's cells have a grey background, which has to be cleared first.
    is_shaded: bool = False

    # Whether the form, made for legal-size pages, was printed smaller on letter-size ones, and is read better enlarged.
    # Two letter-size budgets that were read and corrected without this do not have it: Ridgewood's and South River's.
    is_reduced: bool = False

    # Pages, counting from 1, that are in the scan a second time by mistake, so their lines would be counted twice.
    repeated_pages: tuple[int, ...] = ()

    # Pages, counting from 1, that are the other way up from the rest, as when a stack was scanned with some sheets
    # reversed. They are turned round first (upright_scan.py), and then every page is turned by `turn`.
    upside_down_pages: tuple[int, ...] = ()


class RepeatedPages(NamedTuple):
    """A budget with text, some of whose pages are in the file twice, so their lines would be counted twice."""

    path: str

    # The pages to leave out, counting from 1.
    pages: tuple[int, ...]


class CopiedBudget(NamedTuple):
    """A scanned budget that software cannot read, so its lines were copied by eye (copied_budget.py)."""

    # The scan that they were copied from.
    path: str


class BudgetStage(StrEnum):
    """How far a budget had come when its document was made."""

    # Proposed to the public by the town's governing body, which can still change it.
    INTRODUCED = 'introduced'

    ADOPTED = 'adopted'


class Introduced(NamedTuple):
    """A budget as introduced, used where the adopted one is not available.

    Use one only if its property tax is the town's final levy to the cent, as the state published it. That shows that
    the tax was not changed before adoption, though lines could still have moved. A test checks it.
    """

    document: str | Scan | RepeatedPages | CopiedBudget


# In place of a path: the document could not be read by a script, so its figures were copied by eye into an extraction
# (extractions.py) or, for older ones, data/manual/surplus_statements.json or debt_statements.json. They name the document.
COPIED_BY_EYE = None


@dataclass(frozen=True)
class TownDocuments:
    """One town's documents, by the year that each is for."""

    # Adopted budgets, unless marked as Introduced. A plain path is a PDF with text, or the state's form as a workbook.
    budgets: dict[int, str | Scan | RepeatedPages | CopiedBudget | Introduced] = field(default_factory=dict)

    # The year-end surplus of the general budget, from an Annual Financial Statement or audit. The first is the one shown.
    surplus: dict[int, str | None] = field(default_factory=dict)

    # Annual Debt Statements, or a summary of one.
    debt_statements: dict[int, str | None] = field(default_factory=dict)

    def budget_stage(self, year: int) -> BudgetStage:
        return BudgetStage.INTRODUCED if isinstance(self.budgets[year], Introduced) else BudgetStage.ADOPTED

    def budget_document(self, year: int) -> str | Scan | RepeatedPages | CopiedBudget:
        """The document of one year's budget, whatever its stage."""
        budget = self.budgets[year]

        return budget.document if isinstance(budget, Introduced) else budget


TOWN_DOCUMENTS = {
    # Ridgewood
    '0251': TownDocuments(
        budgets={
            2025: Scan('town_ridgewood/2025/Archive.aspx__2025_Adopted_Municipal_Budget_PDF.pdf'),
        },
        surplus={
            2025: COPIED_BY_EYE,
        },
        debt_statements={
            2025: COPIED_BY_EYE,
        },
    ),
    # Evesham
    '0313': TownDocuments(
        budgets={
            2024: 'town_evesham/2024/2024_Adopted_Budget.pdf',
            2025: Scan('town_evesham/2025/2025_Adopted_Budget.pdf'),
            2026: 'town_evesham/2026/2026_Adopted_Budget_Certified.pdf',
        },
        surplus={
            2025: 'town_evesham/2025/2025_Annual_Financial_Statement.pdf',
        },
        debt_statements={
            2025: 'town_evesham/2025/2025_Annual_Debt_Statement.pdf',
        },
    ),
    # Medford
    '0320': TownDocuments(
        budgets={
            2024: 'town_medford/2024/2024-Adopted-Budget-pdf-1.pdf',
            2025: 'town_medford/2025/2025-Approved-Budget.pdf',
            2026: 'town_medford/2026/0320_adoptbudget_2026.pdf',
        },
        surplus={
            2025: 'town_medford/2025/0320_afs_2025.pdf',
        },
        debt_statements={
            2025: 'town_medford/2025/0320_ads_filed_2025.pdf',
        },
    ),
    # Moorestown
    '0322': TownDocuments(
        budgets={
            2025: 'town_moorestown/2025/2025-State-Budget-Document.pdf',
            2026: 'town_moorestown/2026/2026-Adopted-Budget.pdf',
        },
        surplus={
            2025: 'town_moorestown/2025/2025-Annual-Financial-Statement.pdf',
        },
        debt_statements={
            2025: 'town_moorestown/2025/2025-Annual-Debt-Statement.pdf',
        },
    ),
    # Mount Laurel
    '0324': TownDocuments(
        budgets={
            2024: 'town_mount_laurel/2024/0324_certifiedadoptbudget_2024.pdf',
            2025: 'town_mount_laurel/2025/0324_certifiedadoptbudget_2025.pdf',
            2026: 'town_mount_laurel/2026/0324_certifiedadoptbudget_2026.pdf',
        },
        surplus={
            2025: 'town_mount_laurel/2025/2025_Mount_Laurel_AFS1.pdf',
        },
        debt_statements={
            2025: 'town_mount_laurel/2025/printed_2025_ads.pdf',
        },
    ),
    # Cherry Hill
    '0409': TownDocuments(
        budgets={
            2025: 'town_cherry_hill/2025/FY-2025-Adopted-Budget.pdf',
            2026: 'town_cherry_hill/2026/FY-2026-Adopted-Budget-DLGS.pdf',
        },
        surplus={
            2025: 'town_cherry_hill/2025/FY-2025-AFS.pdf',
        },
        debt_statements={
            2025: 'town_cherry_hill/2025/FY-2025-Annual-Debt-Statement.pdf',
            2026: 'town_cherry_hill/2026/FY-2026-Annual-Debt-Statement.pdf',
        },
    ),
    # Collingswood
    '0412': TownDocuments(
        budgets={
            2026: 'town_collingswood/2026/2026_Adopted_budget.pdf',
        },
        surplus={
            2025: COPIED_BY_EYE,
        },
        debt_statements={
            2025: 'town_collingswood/2025/2025_Annual_Debt_Statement.pdf',
        },
    ),
    # Voorhees
    '0434': TownDocuments(
        budgets={
            2024: 'saved/54/2024-Adopted-Budget.pdf',
            2025: 'saved/54/2025-Adopted-Budget.pdf',
            2026: 'saved/54/2026-Adopted-Budget.pdf',
        },
        surplus={
            2025: 'saved/54/2025-Annual-Financial-Statement.pdf',
        },
        debt_statements={
            2025: COPIED_BY_EYE,
        },
    ),
    # Haddonfield
    '0417': TownDocuments(
        budgets={
            2024: 'town_haddonfield/2024/2024_Haddonfield_Budget_-_Adopted_06-24-2024.pdf',
            2025: 'town_haddonfield/2025/0417_adoptbudget_2025_-_Adopted.pdf',
            2026: 'town_haddonfield/2026/2026_Haddonfield_Adopted_Budget.pdf',
        },
        surplus={
            2025: 'town_haddonfield/2025/2025_Haddonfield_AFS.pdf',
        },
        debt_statements={
            2025: 'town_haddonfield/2025/2025_Haddonfield_ADS.pdf',
        },
    ),
    # Haddon Heights
    '0418': TownDocuments(
        budgets={
            2024: Scan('town_haddon_heights/2024/2024-Adopted-Budget.pdf'),
            2025: 'town_haddon_heights/2025/2025-Adopted-Budget.pdf',
        },
        surplus={
            2025: 'town_haddon_heights/2025/2025-Annual-Financial-Statement.pdf',
        },
        debt_statements={
            2025: 'town_haddon_heights/2025/2025-Annual-Debt-Statement.pdf',
        },
    ),
    # Glen Ridge
    '0708': TownDocuments(
        budgets={
            2024: 'town_glen_ridge/2025/2024GlenRidgeAdoptedBudget-municode0708.pdf',
            2025: 'town_glen_ridge/2025/2025GlenRidgeAdoptedBudget-municode0708.pdf',
            2026: 'town_glen_ridge/2026/2026-GlenRidge-Adopted-Budget-municode0708.pdf',
        },
        surplus={
            2025: 'town_glen_ridge/2026/GlenRidge-Annual-Financial-Statement-2025ua.pdf',
        },
        debt_statements={
            2025: COPIED_BY_EYE,
        },
    ),
    # Livingston
    '0710': TownDocuments(
        budgets={
            2025: 'town_livingston/2025/Archive.aspx__Adopted_Budget_2025_PDF.pdf',
            2026: 'town_livingston/2026/Archive.aspx__Adopted_Budget_2026_PDF.pdf',
        },
        surplus={
            2025: 'town_livingston/2025/Archive.aspx__Annual_Financial_Statement_2025_PDF.pdf',
        },
        debt_statements={
            2025: COPIED_BY_EYE,
        },
    ),
    # Maplewood
    '0711': TownDocuments(
        budgets={
            2024: 'saved/36/Maplewood/2024 Municipal Budget.pdf',
            2025: 'saved/36/Maplewood/2025 Municipal Budget.pdf',
        },
        surplus={
            2025: 'saved/36/Maplewood/2025 Annual Financial Statement.pdf',
        },
        debt_statements={
            2025: 'saved/36/Maplewood/2025 Annual Debt Statement.pdf',
        },
    ),
    # Millburn. Its budget has text, but in a font that does not say which letters its shapes are.
    '0712': TownDocuments(
        budgets={
            2025: Scan('saved/36/Millburn/2025 Adopted Budget.pdf'),
        },
        surplus={
            2025: 'saved/36/Millburn/0712_AFS_2025.pdf',
        },
        debt_statements={
            2025: 'saved/36/Millburn/2025 Annual Debt Statement.pdf',
        },
    ),
    # Montclair
    '0713': TownDocuments(
        budgets={
            2024: 'saved/36/Montclair/0713_certifiedadoptbudget_2024.pdf',
            2025: 'saved/36/Montclair/2025-adopted-budget.pdf',
        },
        surplus={
            2025: 'saved/36/Montclair/2025-afs-montclair.pdf',
        },
        debt_statements={
            2025: 'saved/36/Montclair/2025-annual-debt-statement.pdf',
        },
    ),
    # South Orange
    '0719': TownDocuments(
        budgets={
            2024: 'town_south_orange/2024/2024-Certified-Adopted-Budget-PDF__2024_Certified_Adopted_Budget_PDF.pdf',
            2025: 'town_south_orange/2025/Certified-Adopted-Budget-2025-PDF__Certified_Adopted_Budget_2025_PDF.pdf',
            2026: 'town_south_orange/2026/Certified-Adopted-Budget-2026-PDF__Certified_Adopted_Budget_2026_PDF.pdf',
        },
        surplus={
            2025: 'town_south_orange/2025/2025-Audited-Financial-Statements-PDF__2025_Audited_Financial_Statements_PDF.pdf',
        },
        debt_statements={
            2025: 'town_south_orange/2025/2025-Audited-Debt-Statement-PDF__2025_Audited_Debt_Statement_PDF.pdf',
        },
    ),
    # Harrison
    '0808': TownDocuments(
        budgets={
            2024: 'town_harrison_township/2024/Harrison-Township-2024-Budget.pdf',
            2025: 'town_harrison_township/2025/0808_adoptbudget_2025.pdf',
            2026: 'town_harrison_township/2026/0808_adoptbudget_2026.pdf',
        },
        surplus={
            2025: 'town_harrison_township/2025/Annual-Financial-Statement-2025.pdf',
        },
        debt_statements={
            2025: 'town_harrison_township/2025/annual-debt-statement-2025.pdf',
        },
    ),
    # Washington
    '0818': TownDocuments(
        budgets={
            2024: 'town_washington_township_gloucester/2024/0818_adoptedbudget_2024.pdf',
            2025: 'town_washington_township_gloucester/2025/0818_certifiedadoptbudget_2025.pdf',
            2026: 'town_washington_township_gloucester/2026/2026_Adopted_Budget.pdf',
        },
        surplus={
            2025: 'town_washington_township_gloucester/2025/0818_afs_2025_PDF.pdf',
        },
        debt_statements={
            2025: COPIED_BY_EYE,
        },
    ),
    # West Windsor
    '1016': TownDocuments(
        budgets={
            2024: 'saved/submitted/Kingwood - 2024 adopted budget.pdf',
            2025: 'saved/submitted/Kingwood - 2025 adopted budget.pdf',
            2026: 'saved/submitted/Kingwood - 2026 adopted budget.pdf',
        },
        surplus={
            2024: 'saved/submitted/Kingwood - 2024 annual financial statement.pdf',
        },
        debt_statements={
            2024: 'saved/submitted/Kingwood - 2024 annual debt statement.pdf',
            2025: 'saved/submitted/Kingwood - 2025 annual debt statement.pdf',
        },
    ),
    '1113': TownDocuments(
        budgets={
            2025: Scan('town_west_windsor/2025/2025-Adopted-Budget.pdf'),
        },
        surplus={
            2025: COPIED_BY_EYE,
        },
        debt_statements={
            2025: COPIED_BY_EYE,
        },
    ),
    # Princeton
    '1114': TownDocuments(
        budgets={
            2025: 'town_princeton/2025/2025-Adopted-Budget-PDF__2025_Adopted_Budget_PDF.pdf',
            2026: 'town_princeton/2026/Adopted-Budget-2026-PDF__Adopted_Budget_2026_PDF.pdf',
        },
        surplus={
            2025: 'town_princeton/2025/2025-Annual-Financial-Statement-PDF__2025_Annual_Financial_Statement_PDF.pdf',
        },
        debt_statements={
            2025: 'town_princeton/2025/2025-Annual-Debt-Statement-PDF__2025_Annual_Debt_Statement_PDF.pdf',
        },
    ),
    # Carteret
    '1201': TownDocuments(
        debt_statements={
            2025: COPIED_BY_EYE,
        },
    ),
    # Cranbury
    '1202': TownDocuments(
        budgets={
            2024: 'town_cranbury/2024/Municipal-Budget-2024__2024_Municipal_Budget.pdf',
            2025: 'town_cranbury/2025/2025-Municipal-Budget__2025_Municipal_Budget.pdf',
        },
        surplus={
            2025: 'town_cranbury/2025/2025-Afs__2025_Annual_Financial_Statement.pdf',
        },
        debt_statements={
            2025: COPIED_BY_EYE,
        },
    ),
    # Dunellen
    '1203': TownDocuments(
        budgets={
            2025: 'town_dunellen/2025/2025_Adopted_Budget.pdf',
            2026: 'town_dunellen/2026/2026_Adopted_Municipal_Budget.pdf',
        },
        surplus={
            2025: COPIED_BY_EYE,
        },
        debt_statements={
            2024: 'town_dunellen/2024/2024_Annual_Debt_Statement.pdf',
        },
    ),
    # East Brunswick
    '1204': TownDocuments(
        budgets={
            2024: 'town_east_brunswick/2024/Archive.aspx__2024_Budget_Adopted_PDF.pdf',
            2025: 'town_east_brunswick/2025/Archive.aspx__2025_Budget_Adopted_PDF.pdf',
            2026: 'town_east_brunswick/2026/Archive.aspx__2026_Budget_Adopted_PDF.pdf',
        },
        surplus={
            2025: 'town_east_brunswick/2025/Archive.aspx__2025_Annual_Financial_Statement_PDF.pdf',
        },
        debt_statements={
            2025: 'town_east_brunswick/2025/Archive.aspx__2025_Annual_Debt_Statement_PDF.pdf',
        },
    ),
    # Edison
    '1205': TownDocuments(
        budgets={
            2024: 'town_edison/1205_certifiedadoptbudget_2024.pdf',
            2025: 'town_edison/1205_certifiedadoptbudget_2025.pdf',
            2026: 'town_edison/1205_certifiedadoptbudget_2026.pdf',
        },
        surplus={
            2025: 'town_edison/1205_afs_2025.pdf',
        },
        debt_statements={
            2024: 'town_edison/1205_ads_2024_filed.pdf',
            2025: 'town_edison/1205_ads_2025_filed.pdf',
        },
    ),
    # Helmetta
    '1206': TownDocuments(
        budgets={
            2025: 'town_helmetta/2025/2025_Adopted_Budget.pdf',
        },
        surplus={
            2025: 'town_helmetta/search_found/AFS_2025.pdf',
        },
        debt_statements={
            2024: 'town_helmetta/2024/1206_ads_2024_filed.pdf',
        },
    ),
    # Highland Park
    '1207': TownDocuments(
        budgets={
            2024: Scan('town_highland_park/2024/2024_Municipal_Budget_Adopted.pdf'),
            2025: Scan('town_highland_park/2025/2025_Municipal_Budget_Adopted.pdf'),
            2026: Scan('town_highland_park/2026/2026_Municipal_Budget_Adopted.pdf'),
        },
        surplus={
            2025: COPIED_BY_EYE,
        },
        debt_statements={
            2025: 'town_highland_park/2025/2025_Annual_Debt_Statement.pdf',
        },
    ),
    # Jamesburg
    '1208': TownDocuments(
        budgets={
            2024: 'town_jamesburg/2024/Signed_2024_Municipal_Budget.pdf',
            2025: 'town_jamesburg/2025/2025_Municipal_Budget_Template10102025.pdf',
            2026: 'town_jamesburg/2026/1208_certifiedadoptbudget_2026.pdf',
        },
        surplus={
            2025: 'town_jamesburg/2025/1208_afs_2025.pdf',
        },
        debt_statements={
            2024: 'town_jamesburg/2025/Annual_Debt_Statement_January_2025.pdf',
        },
    ),
    # Old Bridge
    '1209': TownDocuments(
        budgets={
            2025: 'saved/12/Old Bridge - 2025_Adopted_Budget.pdf',
            2026: 'saved/12/Old Bridge - 2026-Adopted-Budget.pdf',
        },
        debt_statements={
            2025: 'saved/12/Old Bridge 1209_ADS_2025.pdf',
        },
    ),
    # Metuchen
    '1210': TownDocuments(
        budgets={
            2024: 'town_metuchen/2024/400-2024-adopted-budget__pdf_2024_Adopted_Budget__pdf_1.01_MB.pdf',
            2025: 'town_metuchen/2025/1308-2025-adopted-budget__pdf_2025_Adopted_Budget__pdf_1.16_MB.pdf',
            2026: 'town_metuchen/2026/1786-2026-adopted-budget__pdf_2026_Adopted_Budget__pdf_1.20_MB.pdf',
        },
        surplus={
            2025: 'town_metuchen/2025/1625-annual-financial-statement-2025__pdf_Annual_Financial_Statement_2025__pdf_572_KB.pdf',
            2024: 'town_metuchen/2024/1224-2024-annual-financial-statement__pdf_2024_Annual_Financial_Statement__pdf_1.23_MB.pdf',
        },
        debt_statements={
            2024: 'town_metuchen/2024/1315-2024-annual-debt-statement__pdf_2024_Annual_Debt_Statement__pdf_121_KB.pdf',
        },
    ),
    # Middlesex
    '1211': TownDocuments(
        budgets={
            2025: 'town_middlesex/2025/2025-Adopted-Budget.pdf',
        },
        surplus={
            2025: COPIED_BY_EYE,
        },
        debt_statements={
            2025: COPIED_BY_EYE,
        },
    ),
    # Milltown
    '1212': TownDocuments(
        budgets={
            2025: Scan(
                'town_milltown/2025/2025-Adopted-Budget---Milltown__2025_Adopted_Budget_-_Milltown.pdf', turn=90
            ),
            2026: 'town_milltown/2026/2026-Adopted-Budget---Milltown__2026_Adopted_Budget_-_Milltown.pdf',
        },
        surplus={
            2025: COPIED_BY_EYE,
        },
        debt_statements={
            2025: COPIED_BY_EYE,
        },
    ),
    # Monroe
    '1213': TownDocuments(
        budgets={
            2025: 'town_monroe/2025/1213_certifiedadoptbudget_2025.pdf',
        },
        surplus={
            2025: 'town_monroe/search_found/2025_AFS.pdf',
        },
        debt_statements={
            2023: COPIED_BY_EYE,
        },
    ),
    # New Brunswick
    '1214': TownDocuments(
        budgets={
            2025: Scan('town_new_brunswick/2025/2025_Adopted_Budget.pdf'),
        },
        surplus={
            2025: COPIED_BY_EYE,
        },
        debt_statements={
            2024: 'town_new_brunswick/2024/2024_Annual_Debt_Statement_REV.pdf',
            2025: 'town_new_brunswick/2025/2025_Annual_Debt_Statement.pdf',
        },
    ),
    # North Brunswick
    '1215': TownDocuments(
        budgets={
            2025: 'town_north_brunswick/2025/Archive.aspx__2025_Adopted_Budget.pdf',
            2026: 'town_north_brunswick/2026/Archive.aspx__2026_Adopted_Budget.pdf',
        },
        surplus={
            2025: COPIED_BY_EYE,
        },
        debt_statements={
            2024: 'town_north_brunswick/2024/Archive.aspx__2024_Annual_Debt_Statement_PDF.pdf',
            2025: 'town_north_brunswick/2025/Archive.aspx__2025_Annual_Debt_Statement_PDF.pdf',
        },
    ),
    # Perth Amboy
    '1216': TownDocuments(
        budgets={
            2025: 'town_perth_amboy/2025/01._Perth_Amboy_2025_Budget_State_Format.pdf',
        },
        debt_statements={
            2025: 'saved/12/Perth Amboy - 1216_ads_filed_2025.pdf',
        },
    ),
    # Piscataway
    '1217': TownDocuments(
        budgets={
            2026: 'town_piscataway/2026_municipal_budget_certified.pdf',
        },
        surplus={
            2025: 'town_piscataway/2025_Financial_Statement.pdf',
        },
        debt_statements={
            2024: 'town_piscataway/2024_Annual_Debt_Statement.pdf',
            2025: 'town_piscataway/2025_annual_debt_statement.pdf',
        },
    ),
    # Plainsboro
    '1218': TownDocuments(
        budgets={
            2025: Scan('town_plainsboro/2025/Archive.aspx__2025_Adopted_Budget.pdf'),
        },
        surplus={
            2025: COPIED_BY_EYE,
        },
        debt_statements={
            2025: COPIED_BY_EYE,
        },
    ),
    # Sayreville
    '1219': TownDocuments(
        budgets={
            2025: 'town_sayreville/2025/1219_adoptbudget_2025.pdf',
        },
        surplus={
            2025: 'town_sayreville/2025/1219_afs_2025_1.pdf',
        },
        debt_statements={
            2024: 'town_sayreville/2024/1219_ads_2024_filed.pdf',
            2025: 'town_sayreville/2025/1219_ads_filed_2025.pdf',
        },
    ),
    # South Amboy
    '1220': TownDocuments(
        budgets={
            2025: Scan('town_south_amboy/2025/2025-Adopted-Budget.pdf'),
        },
        surplus={
            2025: COPIED_BY_EYE,
        },
        debt_statements={
            2024: COPIED_BY_EYE,
            2025: COPIED_BY_EYE,
        },
    ),
    # South Brunswick
    '1221': TownDocuments(
        budgets={
            2025: 'town_south_brunswick/2026/1221_certifiedadoptbudget_2025.pdf',
            2026: 'town_south_brunswick/2026/1221_adoptbudget_2026.pdf',
        },
        surplus={
            2025: 'town_south_brunswick/2026/2025-AFS-PDF.pdf',
        },
        debt_statements={
            2024: 'town_south_brunswick/2025/2024-ADS.pdf',
            2025: 'town_south_brunswick/2026/Copy-of-1221_ads_filed_2025.pdf',
        },
    ),
    # South Plainfield
    '1222': TownDocuments(
        budgets={
            2024: 'town_south_plainfield/2024/2024_Signed_Adopted_Budget.pdf',
            2025: 'town_south_plainfield/2025/2025_Municipal_Budget_Adoption.unsigned.pdf',
            2026: 'town_south_plainfield/2026/2026_Municipal_Budget.pdf',
        },
        surplus={
            2025: 'town_south_plainfield/2026/2025_Annual_Financial_Statement_.pdf',
        },
        debt_statements={
            2024: 'town_south_plainfield/2025/2024_Annual_Debt_Statement.pdf',
        },
    ),
    # South River
    '1223': TownDocuments(
        budgets={
            2025: Scan('town_south_river/2025/Archive.aspx__2025_Adopted_Municipal_Budget.pdf'),
        },
        debt_statements={
            2025: COPIED_BY_EYE,
        },
    ),
    # Spotswood
    '1224': TownDocuments(
        budgets={
            2025: Introduced(Scan('saved/12/2025 Budget Data Sheet.pdf', turn=90, is_shaded=True)),
        },
        debt_statements={
            2024: COPIED_BY_EYE,
        },
    ),
    # Woodbridge
    '1225': TownDocuments(
        budgets={
            2024: Scan('town_woodbridge/ADID356__Fiscal_Year_2024_Adopted_Budget_PDF.pdf'),
            2025: Scan('town_woodbridge/ADID362__Fiscal_Year_2025_Adopted_Budget_PDF.pdf'),
            2026: Scan('town_woodbridge/ADID374__Fiscal_Year_2026_Adopted_Budget_PDF.pdf', turn=90),
        },
        surplus={
            2025: 'town_woodbridge/ADID370__Audit_Report_Fiscal_Year_2025.pdf',
        },
        debt_statements={
            2025: COPIED_BY_EYE,
        },
    ),
    # Chatham Borough
    '1404': TownDocuments(
        budgets={
            2025: 'town_chatham_borough/2025/file__pdf_2025_Adopted_Budget.pdf',
            2026: 'town_chatham_borough/2026/file__pdf_2026_Adopted_Budget.pdf',
        },
        surplus={
            2025: 'town_chatham_borough/2025/file__pdf_2025_AFS_Chatham_Borough.pdf',
        },
        debt_statements={
            2025: COPIED_BY_EYE,
        },
    ),
    # Chatham Township
    '1405': TownDocuments(
        budgets={
            2024: 'town_chatham_township/2024/1405_certifiedadoptbudget_2024.pdf',
            2025: 'town_chatham_township/2025/1405_adoptbudget_2025.pdf',
            2026: Scan('town_chatham_township/2026/1405_certifiedadoptbudget_2026.pdf'),
        },
        surplus={
            2025: 'town_chatham_township/2025/1405_afs_2025.pdf',
        },
        debt_statements={
            2025: 'town_chatham_township/2025/1405_ads_filed_2025.pdf',
        },
    ),
    # Madison
    '1413': TownDocuments(
        budgets={
            2024: 'saved/submitted/Harding - 2024 adopted budget.pdf',
            2025: 'saved/submitted/Harding - 2025 adopted budget.pdf',
            2026: 'saved/submitted/Harding - 2026 adopted budget.pdf',
        },
        surplus={
            2025: 'saved/submitted/Harding - 2025 annual financial statement.pdf',
        },
        debt_statements={
            2024: 'saved/submitted/Harding - 2024 annual debt statement.pdf',
            2025: 'saved/submitted/Harding - 2025 annual debt statement.pdf',
        },
    ),
    '1417': TownDocuments(
        budgets={
            2025: 'town_madison/2025/Archive.aspx__2025_Municipal_Budget.pdf',
            2026: 'town_madison/2026/Archive.aspx__2026_Municipal_Budget.pdf',
        },
        surplus={
            2025: 'town_madison/2025/Archive.aspx__2025_Unaudited_Annual_Financial_Statement.pdf',
        },
        debt_statements={
            2025: 'town_madison/2025/Archive.aspx__2025_Annual_Debt_Statement.pdf',
        },
    ),
    # Bridgewater
    '1806': TownDocuments(
        budgets={
            2025: 'town_bridgewater/2025/file__pdf_2025_Budget_Adopted.pdf',
            2026: Scan('town_bridgewater/2026/file__pdf_2026_Budget_Adopted.pdf'),
        },
        surplus={
            2025: 'town_bridgewater/2025/file__pdf_Annual_Financial_Statement_2025.pdf',
        },
        debt_statements={
            2025: 'town_bridgewater/2025/file__pdf_2025_Bridgewater_Annual_Debt_Statement.pdf',
        },
    ),
    # Berkeley Heights
    '2001': TownDocuments(
        budgets={
            2024: 'town_berkeley_heights/2024/Archive.aspx__2024_Adopted_Budget.pdf',
            2025: 'town_berkeley_heights/2025/Archive.aspx__2025_Adopted_Budget.pdf',
            2026: 'town_berkeley_heights/2026/Archive.aspx__2026_Adopted_Budget.pdf',
        },
        surplus={
            2025: COPIED_BY_EYE,
        },
        debt_statements={
            2025: 'town_berkeley_heights/2025/Archive.aspx__2025_Annual_Debt_Statement.pdf',
        },
    ),
    # Cranford
    '2003': TownDocuments(
        budgets={
            2025: 'town_cranford/2025/2025-Adopted-Budget__2025_Adopted_Budget.pdf',
            2026: 'town_cranford/2026/2026-Adopted-Budget__2026_Adopted_Budget.pdf',
        },
        surplus={
            2025: 'town_cranford/2025/2025-Annual-Financial-Statement__2025_Annual_Financial_Statement.pdf',
        },
        debt_statements={
            2025: 'town_cranford/2025/2025-Annual-Debt-Statement__2025_Annual_Debt_Statement.pdf',
        },
    ),
    # New Providence
    '2011': TownDocuments(
        budgets={
            2025: 'town_new_providence/2025/2025-Municipal-Budget-Adopted__2025_Municipal_Budget_Adopted.pdf',
            2026: 'town_new_providence/2026/2026-Municipal-Budget-Adopted__2026_Municipal_Budget_Adopted.pdf',
        },
        surplus={
            2025: COPIED_BY_EYE,
        },
        debt_statements={
            2025: 'town_new_providence/2025/Archive.aspx__2025_Annual_Debt_Statement_PDF.pdf',
        },
    ),
    # Scotch Plains. Its debt and surplus are in workbooks.
    '2016': TownDocuments(
        budgets={
            2024: 'saved/36/Scotch Plains/2016_certifiedadoptbudget_2024.pdf',
            2025: 'saved/36/Scotch Plains/2025_Municipal_Budget_Template.xlsm',
            2026: 'saved/36/Scotch Plains/2026_Municipal_Budget_Template.xlsm',
        },
        surplus={
            2025: COPIED_BY_EYE,
        },
        debt_statements={
            2025: COPIED_BY_EYE,
        },
    ),
    # Summit
    '2018': TownDocuments(
        budgets={
            2025: Scan('town_summit/2025/Archive.aspx__2025_Adopted_Budget.pdf'),
        },
        surplus={
            2025: 'town_summit/2025/2025-Annual-Financial-Statement__2025_Annual_Financial_Statement.pdf',
        },
        debt_statements={
            2025: COPIED_BY_EYE,
        },
    ),
    # Westfield
    '2020': TownDocuments(
        budgets={
            2025: Introduced(
                'town_westfield/2025/2025-Introduced-Budget__2025_Introduced_Budget_PDF.pdf',
            ),
        },
        surplus={
            2025: COPIED_BY_EYE,
        },
        debt_statements={
            2025: COPIED_BY_EYE,
        },
    ),
    # Camden
    '0408': TownDocuments(
        budgets={
            2025: 'town_camden/2025/2025_Adopted_Budget.pdf',
            2026: 'town_camden/2026/2026_Adopted_Budget.pdf',
        },
        surplus={
            2025: COPIED_BY_EYE,
        },
        debt_statements={
            2025: COPIED_BY_EYE,
        },
    ),
    # East Orange
    '0705': TownDocuments(
        budgets={
            2024: 'town_east_orange/2024/2024_Adopted_Budget.pdf',
            2025: 'town_east_orange/2025/2025_Adopted_Budget.pdf',
            2026: 'town_east_orange/2026/2026_Adopted_Budget.pdf',
        },
        surplus={
            2025: 'town_east_orange/2025/2025_Annual_Financial_Statement.pdf',
        },
        debt_statements={
            2025: 'town_east_orange/2025/2025_Annual_Debt_Statement.pdf',
        },
    ),
    # Bayonne
    '0901': TownDocuments(
        budgets={
            2025: CopiedBudget('town_bayonne/2025/2025_Adopted_Budget.pdf'),
        },
        surplus={
            2025: COPIED_BY_EYE,
        },
        debt_statements={
            2025: COPIED_BY_EYE,
        },
    ),
    # Jersey City
    '0906': TownDocuments(
        budgets={
            2024: 'town_jersey_city/2024/2024_Adopted_Budget.pdf',
            2025: 'town_jersey_city/2025/2025_Adopted_Budget.pdf',
            2026: 'town_jersey_city/2026/2026_Adopted_Budget.pdf',
        },
        surplus={
            2025: 'town_jersey_city/2025/2025_Annual_Financial_Statement.pdf',
        },
        debt_statements={
            2025: 'town_jersey_city/2025/2025_Annual_Debt_Statement.pdf',
        },
    ),
    # Trenton
    '1111': TownDocuments(
        budgets={
            2024: Scan('town_trenton/2024/2024_Adopted_Budget.pdf'),
            2025: Scan('town_trenton/2025/2025_Adopted_Budget.pdf'),
            2026: 'town_trenton/2026/2026_Adopted_Budget.pdf',
        },
        surplus={
            2024: COPIED_BY_EYE,
        },
        debt_statements={
            2024: COPIED_BY_EYE,
        },
    ),
    # Middletown
    '1331': TownDocuments(
        budgets={
            2024: Scan('town_middletown/2024/2024_Adopted_Budget.pdf'),
            2025: Scan('town_middletown/2025/2025_Adopted_Budget.pdf', is_reduced=True),
            2026: 'town_middletown/2026/2026_Adopted_Budget.pdf',
        },
        surplus={
            2025: 'town_middletown/2025/2025_Annual_Financial_Statement.pdf',
        },
        debt_statements={
            2025: 'town_middletown/2025/2025_Annual_Debt_Statement.pdf',
        },
    ),
    # Brick
    '1506': TownDocuments(
        budgets={
            2024: Scan('town_brick/2024/2024_Adopted_Budget.pdf', is_shaded=True),
            2025: Scan('town_brick/2025/2025_Adopted_Budget.pdf', is_shaded=True),
            2026: 'town_brick/2026/2026_Adopted_Budget.pdf',
        },
        surplus={
            2025: 'town_brick/2025/2025_Annual_Financial_Statement.pdf',
        },
        debt_statements={
            2025: 'town_brick/2025/2025_Annual_Debt_Statement.pdf',
        },
    ),
    # Toms River
    '1507': TownDocuments(
        budgets={
            2024: 'town_toms_river/2024/2024_Adopted_Budget.pdf',
            2025: Scan('town_toms_river/2025/2025_Adopted_Budget.pdf'),
            2026: Scan('town_toms_river/2026/2026_Adopted_Budget.pdf'),
        },
        surplus={
            2025: 'town_toms_river/2025/2025_Annual_Financial_Statement.pdf',
        },
        debt_statements={
            2025: COPIED_BY_EYE,
        },
    ),
    # Lakewood
    '1514': TownDocuments(
        budgets={
            2025: 'town_lakewood/2025/2025_Adopted_Budget.pdf',
            2026: 'town_lakewood/2026/2026_Adopted_Budget.pdf',
        },
        surplus={
            2025: 'town_lakewood/2025/2025_Annual_Financial_Statement.pdf',
        },
        debt_statements={
            2025: 'town_lakewood/2025/2025_Annual_Debt_Statement.pdf',
        },
    ),
    # Clifton
    '1602': TownDocuments(
        budgets={
            2024: Scan('town_clifton/2024/2024_Adopted_Budget.pdf', turn=270, is_reduced=True),
            2025: 'town_clifton/2025/2025_Adopted_Budget.pdf',
            2026: Scan('town_clifton/2026/2026_Adopted_Budget.pdf'),
        },
        surplus={
            2025: 'town_clifton/2025/2025_Annual_Financial_Statement.pdf',
        },
        debt_statements={
            2025: 'town_clifton/2025/2025_Annual_Debt_Statement.pdf',
        },
    ),
    # Passaic
    '1607': TownDocuments(
        budgets={
            2024: 'town_passaic/2024/2024_Adopted_Budget.pdf',
            2025: 'town_passaic/2025/2025_Adopted_Budget.pdf',
            2026: 'town_passaic/2026/2026_Adopted_Budget.pdf',
        },
        surplus={
            2025: COPIED_BY_EYE,
        },
        debt_statements={
            2025: COPIED_BY_EYE,
        },
    ),
    # Paterson
    '1608': TownDocuments(
        budgets={
            2024: 'town_paterson/2024/2024_Adopted_Budget.pdf',
            2025: 'town_paterson/2025/2025_Adopted_Budget.pdf',
        },
        surplus={
            2024: COPIED_BY_EYE,
        },
        debt_statements={
            2024: COPIED_BY_EYE,
        },
    ),
    # Franklin, Somerset County
    '1808': TownDocuments(
        budgets={
            2024: 'town_franklin_somerset/2024/2024_Adopted_Budget.pdf',
            2025: 'town_franklin_somerset/2025/2025_Adopted_Budget.pdf',
            2026: 'town_franklin_somerset/2026/2026_Adopted_Budget.pdf',
        },
        surplus={
            2025: 'town_franklin_somerset/2025/2025_Annual_Financial_Statement.pdf',
        },
        debt_statements={
            2025: 'town_franklin_somerset/2025/2025_Annual_Debt_Statement.pdf',
        },
    ),
    # Elizabeth
    '2004': TownDocuments(
        budgets={
            2025: 'town_elizabeth/2025/2025_Adopted_Budget.pdf',
            2026: Scan('town_elizabeth/2026/2026_Adopted_Budget.pdf', is_shaded=True),
        },
        surplus={
            2025: COPIED_BY_EYE,
        },
        debt_statements={
            2025: COPIED_BY_EYE,
        },
    ),
    # Pleasantville
    '0119': TownDocuments(
        budgets={
            2024: 'town_pleasantville/2024/2024_Adopted_Budget.pdf',
            2026: 'town_pleasantville/2026/2026_Adopted_Budget.pdf',
        },
        surplus={
            2025: COPIED_BY_EYE,
        },
        debt_statements={
            2025: COPIED_BY_EYE,
        },
    ),
    # Haworth
    '0226': TownDocuments(
        budgets={
            2024: 'town_haworth/2024/2024_Adopted_Budget.pdf',
            2025: 'town_haworth/2025/2025_Adopted_Budget.pdf',
            2026: 'town_haworth/2026/2026_Adopted_Budget.pdf',
        },
        surplus={
            2025: COPIED_BY_EYE,
        },
    ),
    # Rockleigh
    '0255': TownDocuments(
        budgets={
            2024: Scan('town_rockleigh/2024/2024_Adopted_Budget.pdf'),
            2025: 'town_rockleigh/2025/2025_Adopted_Budget.pdf',
            2026: 'town_rockleigh/2026/2026_Adopted_Budget.pdf',
        },
        surplus={
            2025: 'town_rockleigh/2025/2025_Annual_Financial_Statement.pdf',
        },
        debt_statements={
            2025: COPIED_BY_EYE,
        },
    ),
    # Teterboro
    '0262': TownDocuments(
        budgets={
            2024: 'town_teterboro/2024/2024_Adopted_Budget.pdf',
            2025: 'town_teterboro/2025/2025_Adopted_Budget.pdf',
            2026: 'town_teterboro/2026/2026_Adopted_Budget.pdf',
        },
        surplus={
            2025: 'saved/68/Teterboro - 2025 annual financial statement.pdf',
        },
        debt_statements={
            2025: 'town_teterboro/2025/2025_Annual_Debt_Statement.pdf',
        },
    ),
    # Lindenwold
    '0422': TownDocuments(
        budgets={
            2024: 'town_lindenwold/2024/2024_Adopted_Budget.pdf',
            2025: 'town_lindenwold/2025/2025_Adopted_Budget.pdf',
            2026: 'town_lindenwold/2026/2026_Adopted_Budget.pdf',
        },
        surplus={
            2025: 'town_lindenwold/2025/2025_Annual_Financial_Statement.pdf',
        },
        debt_statements={
            2025: 'town_lindenwold/2025/2025_Annual_Debt_Statement.pdf',
        },
    ),
    # Tavistock
    '0433': TownDocuments(
        budgets={
            2024: Introduced('town_tavistock/2024/2024_Introduced_Budget.pdf'),
            2025: 'town_tavistock/2025/2025_Adopted_Budget.pdf',
            2026: Introduced('town_tavistock/2026/2026_Introduced_Budget.pdf'),
        },
        surplus={
            2025: COPIED_BY_EYE,
        },
    ),
    # Avalon
    '0501': TownDocuments(
        budgets={
            2024: 'town_avalon/2024/2024_Adopted_Budget.pdf',
            2025: 'town_avalon/2025/2025_Adopted_Budget.pdf',
            2026: 'town_avalon/2026/2026_Adopted_Budget.pdf',
        },
        surplus={
            2025: 'town_avalon/2025/2025_Annual_Financial_Statement.pdf',
        },
        debt_statements={
            2025: 'town_avalon/2025/2025_Annual_Debt_Statement.pdf',
        },
    ),
    # Cape May
    '0502': TownDocuments(
        budgets={
            2024: 'town_cape_may/2024/2024_Adopted_Budget.pdf',
            2025: 'town_cape_may/2025/2025_Adopted_Budget.pdf',
        },
        surplus={
            2025: 'town_cape_may/2025/2025_Annual_Financial_Statement.pdf',
        },
        debt_statements={
            2025: 'town_cape_may/2025/2025_Annual_Debt_Statement.pdf',
        },
    ),
    # Lower
    '0505': TownDocuments(
        budgets={
            2024: Scan('town_lower/2024/2024_Adopted_Budget.pdf'),
            2025: 'town_lower/2025/2025_Adopted_Budget.pdf',
            2026: 'town_lower/2026/2026_Adopted_Budget.pdf',
        },
        surplus={
            2025: 'town_lower/2025/2025_Annual_Financial_Statement.pdf',
        },
        debt_statements={
            2025: 'town_lower/2025/2025_Annual_Debt_Statement.pdf',
        },
    ),
    # Ocean City
    '0508': TownDocuments(
        budgets={
            2024: 'town_ocean_city/2024/2024_Adopted_Budget.pdf',
            2025: 'town_ocean_city/2025/2025_Adopted_Budget.pdf',
            2026: 'town_ocean_city/2026/2026_Adopted_Budget.pdf',
        },
        surplus={
            2025: 'town_ocean_city/2025/2025_Annual_Financial_Statement.pdf',
        },
        debt_statements={
            2025: 'town_ocean_city/2025/2025_Annual_Debt_Statement.pdf',
        },
    ),
    # Upper
    '0511': TownDocuments(
        budgets={
            2024: Scan('town_upper/2024/2024_Adopted_Budget.pdf'),
            2025: 'town_upper/2025/2025_Adopted_Budget.pdf',
            2026: 'town_upper/2026/2026_Adopted_Budget.pdf',
        },
        surplus={
            2025: 'town_upper/2025/2025_Annual_Financial_Statement.pdf',
        },
        debt_statements={
            2025: 'town_upper/2025/2025_Annual_Debt_Statement.pdf',
        },
    ),
    # Wildwood
    '0514': TownDocuments(
        budgets={
            2024: 'town_wildwood/2024/2024_Adopted_Budget.pdf',
            2025: 'town_wildwood/2025/2025_Adopted_Budget.pdf',
            2026: 'town_wildwood/2026/2026_Adopted_Budget.pdf',
        },
        surplus={
            2025: 'town_wildwood/2025/2025_Annual_Financial_Statement.pdf',
        },
        debt_statements={
            2025: COPIED_BY_EYE,
        },
    ),
    # Wildwood Crest
    '0515': TownDocuments(
        budgets={
            2024: 'town_wildwood_crest/2024/2024_Adopted_Budget.pdf',
            2025: 'town_wildwood_crest/2025/2025_Adopted_Budget.pdf',
            2026: 'town_wildwood_crest/2026/2026_Adopted_Budget.pdf',
        },
        surplus={
            2025: 'town_wildwood_crest/2025/2025_Annual_Financial_Statement.pdf',
        },
        debt_statements={
            2025: 'town_wildwood_crest/2025/2025_Annual_Debt_Statement.pdf',
        },
    ),
    # Woodbine
    '0516': TownDocuments(
        budgets={
            2026: Introduced('town_woodbine/2026/2026_Introduced_Budget.pdf'),
        },
    ),
    # Bridgeton
    '0601': TownDocuments(
        budgets={
            2024: Introduced('town_bridgeton/2024/2024_Introduced_Budget.pdf'),
            2026: 'town_bridgeton/2026/2026_Adopted_Budget.pdf',
        },
    ),
    # Commercial
    '0602': TownDocuments(
        budgets={
            2024: Scan('town_commercial/2024/2024_Adopted_Budget.pdf'),
            2025: 'town_commercial/2025/2025_Adopted_Budget.pdf',
            2026: 'town_commercial/2026/2026_Adopted_Budget.pdf',
        },
        surplus={
            2025: 'town_commercial/2025/2025_Annual_Financial_Statement.pdf',
        },
        debt_statements={
            2025: 'town_commercial/2025/2025_Annual_Debt_Statement.pdf',
        },
    ),
    # Essex Fells
    '0706': TownDocuments(
        budgets={
            2024: 'town_essex_fells/2024/2024_Adopted_Budget.pdf',
            2025: 'town_essex_fells/2025/2025_Adopted_Budget.pdf',
            2026: Scan('town_essex_fells/2026/2026_Adopted_Budget.pdf'),
        },
        surplus={
            2025: 'town_essex_fells/2025/2025_Annual_Financial_Statement.pdf',
        },
        debt_statements={
            2025: 'town_essex_fells/2025/2025_Annual_Debt_Statement.pdf',
        },
    ),
    # Orange
    '0717': TownDocuments(
        budgets={
            2024: 'town_orange/2024/2024_Adopted_Budget.pdf',
            2025: 'town_orange/2025/2025_Adopted_Budget.pdf',
            2026: 'town_orange/2026/2026_Adopted_Budget.pdf',
        },
        surplus={
            2025: 'town_orange/2025/2025_Annual_Financial_Statement.pdf',
        },
        debt_statements={
            2025: 'town_orange/2025/2025_Annual_Debt_Statement.pdf',
        },
    ),
    # Stockton
    '1023': TownDocuments(
        budgets={
            2024: 'town_stockton/2024/2024_Adopted_Budget.pdf',
            2025: 'town_stockton/2025/2025_Adopted_Budget.pdf',
            2026: 'town_stockton/2026/2026_Adopted_Budget.pdf',
        },
    ),
    # Belmar
    '1306': TownDocuments(
        budgets={
            2024: 'saved/68/Belmar - 2024 adopted budget.pdf',
            2025: 'town_belmar/2025/2025_Adopted_Budget.pdf',
            2026: 'saved/68/Belmar - 2026 adopted budget.pdf',
        },
        surplus={
            2025: 'saved/68/Belmar - 2025 annual financial statement.pdf',
        },
        debt_statements={
            2025: 'saved/68/Belmar - 2025 annual debt statement.pdf',
        },
    ),
    # Little Silver
    '1323': TownDocuments(
        budgets={
            2024: 'town_little_silver/2024/2024_Adopted_Budget.pdf',
            2025: 'town_little_silver/2025/2025_Adopted_Budget.pdf',
            2026: 'town_little_silver/2026/2026_Adopted_Budget.pdf',
        },
        surplus={
            2025: 'town_little_silver/2025/2025_Annual_Financial_Statement.pdf',
        },
        debt_statements={
            2025: COPIED_BY_EYE,
        },
    ),
    # Rumson
    '1342': TownDocuments(
        budgets={
            2024: 'town_rumson/2024/2024_Adopted_Budget.pdf',
            2025: 'town_rumson/2025/2025_Adopted_Budget.pdf',
            2026: 'town_rumson/2026/2026_Adopted_Budget.pdf',
        },
        surplus={
            2025: 'town_rumson/2025/2025_Annual_Financial_Statement.pdf',
        },
        debt_statements={
            2025: 'town_rumson/2025/2025_Annual_Debt_Statement.pdf',
        },
    ),
    # Sea Girt
    '1344': TownDocuments(
        budgets={
            2024: 'town_sea_girt/2024/2024_Adopted_Budget.pdf',
            2025: 'town_sea_girt/2025/2025_Adopted_Budget.pdf',
            2026: 'town_sea_girt/2026/2026_Adopted_Budget.pdf',
        },
        surplus={
            2025: COPIED_BY_EYE,
        },
        debt_statements={
            2025: 'town_sea_girt/2025/2025_Annual_Debt_Statement.pdf',
        },
    ),
    # Lake Como
    '1347': TownDocuments(
        budgets={
            2024: 'town_lake_como/2024/2024_Adopted_Budget.pdf',
            2025: 'town_lake_como/2025/2025_Adopted_Budget.pdf',
            2026: 'town_lake_como/2026/2026_Adopted_Budget.pdf',
        },
        surplus={
            2025: COPIED_BY_EYE,
        },
        debt_statements={
            2025: 'town_lake_como/2025/2025_Annual_Debt_Statement.pdf',
        },
    ),
    # Spring Lake
    '1348': TownDocuments(
        budgets={
            2024: 'town_spring_lake/2024/2024_Adopted_Budget.pdf',
            2025: 'saved/68/Spring Lake - 2025 adopted budget.pdf',
            2026: 'saved/68/Spring Lake - 2026 adopted budget.pdf',
        },
        surplus={
            2025: 'saved/68/Spring Lake - 2025 annual financial statement.pdf',
        },
        debt_statements={
            2025: 'saved/68/Spring Lake - 2025 annual debt statement.pdf',
        },
    ),
    # Mendham
    '1419': TownDocuments(
        budgets={
            2024: 'town_mendham_township/2024/2024_Adopted_Budget.pdf',
            2025: 'town_mendham_township/2025/2025_Adopted_Budget.pdf',
            2026: 'town_mendham_township/2026/2026_Adopted_Budget.pdf',
        },
        surplus={
            2025: 'town_mendham_township/2025/2025_Annual_Financial_Statement.pdf',
        },
        debt_statements={
            2025: 'town_mendham_township/2025/2025_Annual_Debt_Statement.pdf',
        },
    ),
    # Berkeley
    '1505': TownDocuments(
        budgets={
            2024: 'town_berkeley/2024/2024_Adopted_Budget.pdf',
            2025: 'town_berkeley/2025/2025_Adopted_Budget.pdf',
            2026: 'town_berkeley/2026/2026_Adopted_Budget.pdf',
        },
        surplus={
            2025: 'town_berkeley/2025/2025_Annual_Financial_Statement.pdf',
        },
        debt_statements={
            2025: 'town_berkeley/2025/2025_Annual_Debt_Statement.pdf',
        },
    ),
    # Lavallette
    '1515': TownDocuments(
        budgets={
            2024: 'town_lavallette/2024/2024_Adopted_Budget.pdf',
            2025: 'town_lavallette/2025/2025_Adopted_Budget.pdf',
            2026: Scan('town_lavallette/2026/2026_Adopted_Budget.pdf', turn=90),
        },
        surplus={
            2025: 'town_lavallette/2025/2025_Annual_Financial_Statement.pdf',
        },
        debt_statements={
            2025: 'town_lavallette/2025/2025_Annual_Debt_Statement.pdf',
        },
    ),
    # Millstone
    '1812': TownDocuments(
        budgets={
            2024: 'town_millstone_borough/2024/2024_Adopted_Budget.pdf',
            2025: 'town_millstone_borough/2025/2025_Adopted_Budget.pdf',
            2026: 'town_millstone_borough/2026/2026_Adopted_Budget.pdf',
        },
        surplus={
            2025: 'town_millstone_borough/2025/2025_Annual_Financial_Statement.pdf',
        },
        debt_statements={
            2025: COPIED_BY_EYE,
        },
    ),
    # Absecon
    '0101': TownDocuments(
        budgets={
            2024: 'town_absecon/2024/2024_Adopted_Budget.pdf',
            2025: 'town_absecon/2025/2025_Adopted_Budget.pdf',
        },
        surplus={
            2025: 'town_absecon/2025/2025_Annual_Financial_Statement.pdf',
        },
        debt_statements={
            2025: 'town_absecon/2025/2025_Annual_Debt_Statement.pdf',
        },
    ),
    # Linwood
    '0114': TownDocuments(
        budgets={
            2024: 'town_linwood/2024/2024_Adopted_Budget.pdf',
            2025: 'town_linwood/2025/2025_Adopted_Budget.pdf',
            2026: Scan('town_linwood/2026/2026_Adopted_Budget.pdf', turn=270, is_reduced=True),
        },
        surplus={
            2025: 'town_linwood/2025/2025_Annual_Financial_Statement.pdf',
        },
        debt_statements={
            2025: COPIED_BY_EYE,
        },
    ),
    # Northfield
    '0118': TownDocuments(
        budgets={
            2024: 'town_northfield/2024/2024_Adopted_Budget.pdf',
            2025: 'town_northfield/2025/2025_Adopted_Budget.pdf',
            2026: 'town_northfield/2026/2026_Adopted_Budget.pdf',
        },
        surplus={
            2025: 'town_northfield/2025/2025_Annual_Financial_Statement.pdf',
        },
        debt_statements={
            2025: 'town_northfield/2025/2025_Annual_Debt_Statement.pdf',
        },
    ),
    # Port Republic
    '0120': TownDocuments(
        budgets={
            2024: 'town_port_republic/2024/2024_Adopted_Budget.pdf',
            2025: 'town_port_republic/2025/2025_Adopted_Budget.pdf',
            2026: 'town_port_republic/2026/2026_Adopted_Budget.pdf',
        },
        surplus={
            2025: COPIED_BY_EYE,
        },
        debt_statements={
            2025: 'town_port_republic/2025/2025_Annual_Debt_Statement.pdf',
        },
    ),
    # Somers Point
    '0121': TownDocuments(
        budgets={
            2024: Scan('town_somers_point/2024/2024_Adopted_Budget.pdf', is_shaded=True, is_reduced=True),
            2025: 'town_somers_point/2025/2025_Adopted_Budget.pdf',
            2026: 'town_somers_point/2026/2026_Adopted_Budget.pdf',
        },
        surplus={
            2025: 'town_somers_point/2025/2025_Annual_Financial_Statement.pdf',
        },
        debt_statements={
            2025: 'town_somers_point/2025/2025_Annual_Debt_Statement.pdf',
        },
    ),
    # Allendale
    '0201': TownDocuments(
        budgets={
            2024: 'town_allendale/2024/2024_Adopted_Budget.pdf',
            2025: 'town_allendale/2025/2025_Adopted_Budget.pdf',
            2026: 'town_allendale/2026/2026_Adopted_Budget.pdf',
        },
        surplus={
            2025: 'town_allendale/2025/2025_Annual_Financial_Statement.pdf',
        },
        debt_statements={
            2025: 'town_allendale/2025/2025_Annual_Debt_Statement.pdf',
        },
    ),
    # Carlstadt
    '0205': TownDocuments(
        budgets={
            2024: 'town_carlstadt/2024/2024_Adopted_Budget.pdf',
            2025: 'town_carlstadt/2025/2025_Adopted_Budget.pdf',
            2026: 'town_carlstadt/2026/2026_Adopted_Budget.pdf',
        },
        surplus={
            2025: 'town_carlstadt/2025/2025_Annual_Financial_Statement.pdf',
        },
        debt_statements={
            2025: 'town_carlstadt/2025/2025_Annual_Debt_Statement.pdf',
        },
    ),
    # Cliffside Park
    '0206': TownDocuments(
        budgets={
            2024: 'town_cliffside_park/2024/2024_Adopted_Budget.pdf',
            2025: 'town_cliffside_park/2025/2025_Adopted_Budget.pdf',
            2026: 'town_cliffside_park/2026/2026_Adopted_Budget.pdf',
        },
        surplus={
            2025: 'town_cliffside_park/2025/2025_Annual_Financial_Statement.pdf',
        },
        debt_statements={
            2025: COPIED_BY_EYE,
        },
    ),
    # Cresskill
    '0208': TownDocuments(
        budgets={
            2024: 'town_cresskill/2024/2024_Adopted_Budget.pdf',
            2025: 'saved/72/Cresskill - 2025 adopted budget.pdf',
            2026: 'saved/72/Cresskill - 2026 adopted budget.pdf',
        },
        surplus={
            2025: 'saved/72/Cresskill - 2025 annual financial statement.pdf',
        },
        debt_statements={
            2025: 'saved/72/Cresskill - 2025 annual debt statement.pdf',
        },
    ),
    # Englewood
    '0215': TownDocuments(
        budgets={
            2024: 'town_englewood/2024/2024_Adopted_Budget.pdf',
            2025: 'town_englewood/2025/2025_Adopted_Budget.pdf',
        },
        surplus={
            2025: COPIED_BY_EYE,
        },
        debt_statements={
            2024: COPIED_BY_EYE,
        },
    ),
    # Fort Lee
    '0219': TownDocuments(
        budgets={
            2024: 'town_fort_lee/2024/2024_Adopted_Budget.pdf',
            2025: 'town_fort_lee/2025/2025_Adopted_Budget.pdf',
            2026: 'town_fort_lee/2026/2026_Adopted_Budget.pdf',
        },
        surplus={
            2025: COPIED_BY_EYE,
        },
    ),
    # Garfield
    '0221': TownDocuments(
        budgets={
            2024: 'town_garfield/2024/2024_Adopted_Budget.pdf',
            2025: 'town_garfield/2025/2025_Adopted_Budget.pdf',
            2026: 'town_garfield/2026/2026_Adopted_Budget.pdf',
        },
        surplus={
            2025: 'town_garfield/2025/2025_Annual_Financial_Statement.pdf',
        },
        debt_statements={
            2025: 'town_garfield/2025/2025_Annual_Debt_Statement.pdf',
        },
    ),
    # Glen Rock
    '0222': TownDocuments(
        budgets={
            2025: CopiedBudget('town_glen_rock/2025/2025_Adopted_Budget.pdf'),
        },
        debt_statements={
            2025: 'town_glen_rock/2025/2025_Annual_Debt_Statement.pdf',
        },
    ),
    # Hasbrouck Heights
    '0225': TownDocuments(
        budgets={
            2024: 'town_hasbrouck_heights/2024/2024_Adopted_Budget.pdf',
            2025: 'town_hasbrouck_heights/2025/2025_Adopted_Budget.pdf',
            2026: 'town_hasbrouck_heights/2026/2026_Adopted_Budget.pdf',
        },
        surplus={
            2025: 'town_hasbrouck_heights/2025/2025_Annual_Financial_Statement.pdf',
        },
        debt_statements={
            2025: 'town_hasbrouck_heights/2025/2025_Annual_Debt_Statement.pdf',
        },
    ),
    # Little Ferry
    '0230': TownDocuments(
        budgets={
            2024: CopiedBudget('saved/72/Little Ferry - 2024 adopted budget.pdf'),
            2025: 'town_little_ferry/2025/2025_Adopted_Budget.pdf',
            2026: 'saved/72/Little Ferry - 2026 adopted budget.pdf',
        },
        surplus={
            2025: 'saved/72/Little Ferry - 2025 annual financial statement.pdf',
        },
        debt_statements={
            2025: 'saved/72/Little Ferry - 2025 annual debt statement.pdf',
        },
    ),
    # Lyndhurst
    '0232': TownDocuments(
        budgets={
            2024: 'town_lyndhurst/2024/2024_Adopted_Budget.pdf',
            2025: 'town_lyndhurst/2025/2025_Adopted_Budget.pdf',
            2026: 'town_lyndhurst/2026/2026_Adopted_Budget.pdf',
        },
        surplus={
            2025: 'town_lyndhurst/2025/2025_Annual_Financial_Statement.pdf',
        },
        debt_statements={
            2025: COPIED_BY_EYE,
        },
    ),
    # Mahwah
    '0233': TownDocuments(
        budgets={
            2025: 'town_mahwah/2025/2025_Adopted_Budget.pdf',
            2026: 'town_mahwah/2026/2026_Adopted_Budget.pdf',
        },
        surplus={
            2025: COPIED_BY_EYE,
        },
        debt_statements={
            2025: 'town_mahwah/2025/2025_Annual_Debt_Statement.pdf',
        },
    ),
    # Midland Park
    '0235': TownDocuments(
        budgets={
            2024: 'town_midland_park/2024/2024_Adopted_Budget.pdf',
            2025: 'town_midland_park/2025/2025_Adopted_Budget.pdf',
            2026: 'town_midland_park/2026/2026_Adopted_Budget.pdf',
        },
        surplus={
            2025: 'town_midland_park/2025/2025_Annual_Financial_Statement.pdf',
        },
        debt_statements={
            2025: COPIED_BY_EYE,
        },
    ),
    # Moonachie
    '0237': TownDocuments(
        budgets={
            2024: 'town_moonachie/2024/2024_Adopted_Budget.pdf',
            2025: 'town_moonachie/2025/2025_Adopted_Budget.pdf',
            2026: 'town_moonachie/2026/2026_Adopted_Budget.pdf',
        },
        surplus={
            2025: COPIED_BY_EYE,
        },
        debt_statements={
            2025: COPIED_BY_EYE,
        },
    ),
    # Northvale
    '0240': TownDocuments(
        budgets={
            2024: Scan('town_northvale/2024/2024_Adopted_Budget.pdf', repeated_pages=(72,)),
            2025: 'town_northvale/2025/2025_Adopted_Budget.pdf',
            2026: 'town_northvale/2026/2026_Adopted_Budget.pdf',
        },
        surplus={
            2025: COPIED_BY_EYE,
        },
    ),
    # Palisades Park
    '0245': TownDocuments(
        budgets={
            2024: Scan('town_palisades_park/2024/2024_Adopted_Budget.pdf', is_shaded=True),
            2025: 'town_palisades_park/2025/2025_Adopted_Budget.pdf',
            2026: Scan('town_palisades_park/2026/2026_Adopted_Budget.pdf'),
        },
        surplus={
            2025: COPIED_BY_EYE,
        },
        debt_statements={
            2025: COPIED_BY_EYE,
        },
    ),
    # Paramus
    '0246': TownDocuments(
        budgets={
            2024: Scan('town_paramus/2024/2024_Adopted_Budget.pdf'),
            2025: 'town_paramus/2025/2025_Adopted_Budget.pdf',
            2026: 'town_paramus/2026/2026_Adopted_Budget.pdf',
        },
        surplus={
            2024: 'town_paramus/2024/2024_Annual_Financial_Statement.pdf',
        },
        debt_statements={
            2024: 'town_paramus/2024/2024_Annual_Debt_Statement.pdf',
        },
    ),
    # Ramsey
    '0248': TownDocuments(
        budgets={
            2024: Introduced(Scan('town_ramsey/2024/2024_Introduced_Budget.pdf', is_shaded=True, is_reduced=True)),
            2025: 'town_ramsey/2025/2025_Adopted_Budget.pdf',
            2026: 'town_ramsey/2026/2026_Adopted_Budget.pdf',
        },
        surplus={
            2025: COPIED_BY_EYE,
        },
        debt_statements={
            2025: 'town_ramsey/2025/2025_Annual_Debt_Statement.pdf',
        },
    ),
    # Ridgefield
    '0249': TownDocuments(
        budgets={
            2024: Scan('town_ridgefield/2024/2024_Adopted_Budget.pdf'),
            2025: 'town_ridgefield/2025/2025_Adopted_Budget.pdf',
            2026: 'town_ridgefield/2026/2026_Adopted_Budget.pdf',
        },
        surplus={
            2025: 'town_ridgefield/2025/2025_Annual_Financial_Statement.pdf',
        },
        debt_statements={
            2025: 'town_ridgefield/2025/2025_Annual_Debt_Statement.pdf',
        },
    ),
    # River Edge
    '0252': TownDocuments(
        budgets={
            2024: 'town_river_edge/2024/2024_Adopted_Budget.pdf',
            2025: 'town_river_edge/2025/2025_Adopted_Budget.pdf',
            2026: 'town_river_edge/2026/2026_Adopted_Budget.pdf',
        },
        surplus={
            2025: 'town_river_edge/2025/2025_Annual_Financial_Statement.pdf',
        },
        debt_statements={
            2025: 'town_river_edge/2025/2025_Annual_Debt_Statement.pdf',
        },
    ),
    # River Vale
    '0253': TownDocuments(
        budgets={
            2024: 'town_river_vale/2024/2024_Adopted_Budget.pdf',
            2025: 'town_river_vale/2025/2025_Adopted_Budget.pdf',
            2026: 'town_river_vale/2026/2026_Adopted_Budget.pdf',
        },
        surplus={
            2025: 'town_river_vale/2025/2025_Annual_Financial_Statement.pdf',
        },
        debt_statements={
            2025: COPIED_BY_EYE,
        },
    ),
    # Seaside Park
    '1527': TownDocuments(
        budgets={
            2024: 'town_seaside_park/2024/2024_Adopted_Budget.pdf',
            2025: 'town_seaside_park/2025/2025_Adopted_Budget.pdf',
            2026: 'town_seaside_park/2026/2026_Adopted_Budget.pdf',
        },
        surplus={
            2025: 'town_seaside_park/2025/2025_Annual_Financial_Statement.pdf',
        },
        debt_statements={
            2025: 'town_seaside_park/2025/2025_Annual_Debt_Statement.pdf',
        },
    ),
    # Prospect Park
    '1610': TownDocuments(
        budgets={
            2024: 'town_prospect_park/2024/2024_Adopted_Budget.pdf',
            2025: Introduced('town_prospect_park/2025/2025_Introduced_Budget.pdf'),
            2026: 'town_prospect_park/2026/2026_Adopted_Budget.pdf',
        },
        surplus={
            2024: COPIED_BY_EYE,
        },
        debt_statements={
            2024: 'town_prospect_park/2024/2024_Annual_Debt_Statement.pdf',
        },
    ),
    # Rocky Hill
    '1817': TownDocuments(
        budgets={
            2026: 'town_rocky_hill/2026/2026_Adopted_Budget.pdf',
        },
    ),
    # Andover Borough
    '1901': TownDocuments(
        budgets={
            2024: 'town_andover_borough/2024/2024_Adopted_Budget.pdf',
            2025: Introduced('town_andover_borough/2025/2025_Introduced_Budget.pdf'),
            2026: Introduced('town_andover_borough/2026/2026_Introduced_Budget.pdf'),
        },
        surplus={
            2025: 'town_andover_borough/2025/2025_Annual_Financial_Statement.pdf',
        },
        debt_statements={
            2024: COPIED_BY_EYE,
        },
    ),
    # Rochelle Park
    '0254': TownDocuments(
        budgets={
            2024: Scan('town_rochelle_park/2024/2024_Adopted_Budget.pdf'),
            2025: 'town_rochelle_park/2025/2025_Adopted_Budget.pdf',
            2026: 'town_rochelle_park/2026/2026_Adopted_Budget.pdf',
        },
        surplus={
            2025: 'town_rochelle_park/2025/2025_Annual_Financial_Statement.pdf',
        },
    ),
    # Saddle River
    '0258': TownDocuments(
        budgets={
            2024: 'town_saddle_river/2024/2024_Adopted_Budget.pdf',
            2025: 'town_saddle_river/2025/2025_Adopted_Budget.pdf',
            2026: 'town_saddle_river/2026/2026_Adopted_Budget.pdf',
        },
        surplus={
            2025: 'town_saddle_river/2025/2025_Annual_Financial_Statement.pdf',
        },
        debt_statements={
            2025: 'town_saddle_river/2025/2025_Annual_Debt_Statement.pdf',
        },
    ),
    # Tenafly
    '0261': TownDocuments(
        budgets={
            2024: 'town_tenafly/2024/2024_Adopted_Budget.pdf',
            2025: 'town_tenafly/2025/2025_Adopted_Budget.pdf',
        },
        surplus={
            2025: 'town_tenafly/2025/2025_Annual_Financial_Statement.pdf',
        },
        debt_statements={
            2025: COPIED_BY_EYE,
        },
    ),
    # Wallington
    '0265': TownDocuments(
        budgets={
            2024: Scan('town_wallington/2024/2024_Adopted_Budget.pdf'),
            2025: 'town_wallington/2025/2025_Adopted_Budget.pdf',
            2026: 'town_wallington/2026/2026_Adopted_Budget.pdf',
        },
        surplus={
            2025: 'town_wallington/2025/2025_Annual_Financial_Statement.pdf',
        },
        debt_statements={
            2025: 'town_wallington/2025/2025_Annual_Debt_Statement.pdf',
        },
    ),
    # Westwood
    '0267': TownDocuments(
        budgets={
            2024: 'town_westwood/2024/2024_Adopted_Budget.pdf',
            2025: 'town_westwood/2025/2025_Adopted_Budget.pdf',
            2026: 'town_westwood/2026/2026_Adopted_Budget.pdf',
        },
        surplus={
            2025: COPIED_BY_EYE,
        },
        debt_statements={
            2025: COPIED_BY_EYE,
        },
    ),
    # Edgewater Park
    '0312': TownDocuments(
        budgets={
            2024: 'town_edgewater_park/2024/2024_Adopted_Budget.pdf',
            2025: 'town_edgewater_park/2025/2025_Adopted_Budget.pdf',
            2026: 'town_edgewater_park/2026/2026_Adopted_Budget.pdf',
        },
        surplus={
            2025: 'town_edgewater_park/2025/2025_Annual_Financial_Statement.pdf',
        },
        debt_statements={
            2025: 'town_edgewater_park/2025/2025_Annual_Debt_Statement.pdf',
        },
    ),
    # Florence
    '0315': TownDocuments(
        budgets={
            2024: 'town_florence/2024/2024_Adopted_Budget.pdf',
            2025: 'town_florence/2025/2025_Adopted_Budget.pdf',
            2026: 'town_florence/2026/2026_Adopted_Budget.pdf',
        },
        surplus={
            2025: 'town_florence/2025/2025_Annual_Financial_Statement.pdf',
        },
        debt_statements={
            2025: 'town_florence/2025/2025_Annual_Debt_Statement.pdf',
        },
    ),
    # Mansfield Burlington
    '0318': TownDocuments(
        budgets={
            2024: 'town_mansfield_burlington/2024/2024_Adopted_Budget.pdf',
            2025: 'town_mansfield_burlington/2025/2025_Adopted_Budget.pdf',
            2026: 'town_mansfield_burlington/2026/2026_Adopted_Budget.pdf',
        },
        surplus={
            2025: 'town_mansfield_burlington/2025/2025_Annual_Financial_Statement.pdf',
        },
        debt_statements={
            2025: 'town_mansfield_burlington/2025/2025_Annual_Debt_Statement.pdf',
        },
    ),
    # Maple Shade
    '0319': TownDocuments(
        budgets={
            2024: 'town_maple_shade/2024/2024_Adopted_Budget.pdf',
            2025: 'town_maple_shade/2025/2025_Adopted_Budget.pdf',
            2026: 'town_maple_shade/2026/2026_Adopted_Budget.pdf',
        },
        surplus={
            2025: 'town_maple_shade/2025/2025_Annual_Financial_Statement.pdf',
        },
        debt_statements={
            2025: 'town_maple_shade/2025/2025_Annual_Debt_Statement.pdf',
        },
    ),
    # New Hanover
    '0325': TownDocuments(
        budgets={
            2024: 'town_new_hanover/2024/2024_Adopted_Budget.pdf',
            2025: 'town_new_hanover/2025/2025_Adopted_Budget.pdf',
            2026: 'town_new_hanover/2026/2026_Adopted_Budget.pdf',
        },
        surplus={
            2025: 'town_new_hanover/2025/2025_Annual_Financial_Statement.pdf',
        },
        debt_statements={
            2025: COPIED_BY_EYE,
        },
    ),
    # Palmyra
    '0327': TownDocuments(
        budgets={
            2024: 'town_palmyra/2024/2024_Adopted_Budget.pdf',
            2025: Scan('town_palmyra/2025/2025_Adopted_Budget.pdf'),
            2026: 'town_palmyra/2026/2026_Adopted_Budget.pdf',
        },
        surplus={
            2025: COPIED_BY_EYE,
        },
        debt_statements={
            2024: 'town_palmyra/2024/2024_Annual_Debt_Statement.pdf',
            2025: COPIED_BY_EYE,
        },
    ),
    # Pemberton Borough
    '0328': TownDocuments(
        budgets={
            2025: 'town_pemberton_borough/2025/2025_Adopted_Budget.pdf',
        },
    ),
    # Shamong
    '0332': TownDocuments(
        budgets={
            2024: 'town_shamong/2024/2024_Adopted_Budget.pdf',
            2025: 'town_shamong/2025/2025_Adopted_Budget.pdf',
            2026: 'town_shamong/2026/2026_Adopted_Budget.pdf',
        },
        surplus={
            2025: 'town_shamong/2025/2025_Annual_Financial_Statement.pdf',
        },
        debt_statements={
            2025: 'town_shamong/2025/2025_Annual_Debt_Statement.pdf',
        },
    ),
    # Southampton
    '0333': TownDocuments(
        budgets={
            2024: 'town_southampton/2024/2024_Adopted_Budget.pdf',
            2025: 'town_southampton/2025/2025_Adopted_Budget.pdf',
            2026: 'town_southampton/2026/2026_Adopted_Budget.pdf',
        },
        surplus={
            2025: 'town_southampton/2025/2025_Annual_Financial_Statement.pdf',
        },
        debt_statements={
            2025: 'town_southampton/2025/2025_Annual_Debt_Statement.pdf',
        },
    ),
    # Woodland
    '0339': TownDocuments(
        budgets={
            2024: 'town_woodland/2024/2024_Adopted_Budget.pdf',
            2025: 'town_woodland/2025/2025_Adopted_Budget.pdf',
            2026: 'town_woodland/2026/2026_Adopted_Budget.pdf',
        },
        surplus={
            2025: 'town_woodland/2025/2025_Annual_Financial_Statement.pdf',
        },
        debt_statements={
            2025: 'town_woodland/2025/2025_Annual_Debt_Statement.pdf',
        },
    ),
    # Barrington
    '0403': TownDocuments(
        budgets={
            2024: Scan('town_barrington/2024/2024_Adopted_Budget.pdf', is_reduced=True),
            2025: 'town_barrington/2025/2025_Adopted_Budget.pdf',
            2026: 'town_barrington/2026/2026_Adopted_Budget.pdf',
        },
        surplus={
            2025: COPIED_BY_EYE,
        },
        debt_statements={
            2025: COPIED_BY_EYE,
        },
    ),
    # Berlin Borough
    '0405': TownDocuments(
        budgets={
            2024: 'town_berlin_borough/2024/2024_Adopted_Budget.pdf',
            2025: 'town_berlin_borough/2025/2025_Adopted_Budget.pdf',
            2026: 'town_berlin_borough/2026/2026_Adopted_Budget.pdf',
        },
        surplus={
            2025: 'town_berlin_borough/2025/2025_Annual_Financial_Statement.pdf',
        },
        debt_statements={
            2025: 'town_berlin_borough/2025/2025_Annual_Debt_Statement.pdf',
        },
    ),
    # Berlin Township
    '0406': TownDocuments(
        budgets={
            2024: 'town_berlin_township/2024/2024_Adopted_Budget.pdf',
            2025: 'town_berlin_township/2025/2025_Adopted_Budget.pdf',
            2026: 'town_berlin_township/2026/2026_Adopted_Budget.pdf',
        },
        surplus={
            2025: 'town_berlin_township/2025/2025_Annual_Financial_Statement.pdf',
        },
        debt_statements={
            2025: 'town_berlin_township/2025/2025_Annual_Debt_Statement.pdf',
        },
    ),
    # Chesilhurst
    '0410': TownDocuments(
        budgets={
            2024: 'town_chesilhurst/2024/2024_Adopted_Budget.pdf',
            2025: 'town_chesilhurst/2025/2025_Adopted_Budget.pdf',
            2026: Introduced('town_chesilhurst/2026/2026_Introduced_Budget.pdf'),
        },
    ),
    # Gibbsboro
    '0413': TownDocuments(
        budgets={
            2024: 'town_gibbsboro/2024/2024_Adopted_Budget.pdf',
            2025: 'town_gibbsboro/2025/2025_Adopted_Budget.pdf',
            2026: Introduced('town_gibbsboro/2026/2026_Introduced_Budget.pdf'),
        },
        surplus={
            2025: 'town_gibbsboro/2025/2025_Annual_Financial_Statement.pdf',
        },
    ),
    # Laurel Springs
    '0420': TownDocuments(
        budgets={
            2024: 'town_laurel_springs/2024/2024_Adopted_Budget.pdf',
            2025: 'town_laurel_springs/2025/2025_Adopted_Budget.pdf',
        },
        surplus={
            2025: 'town_laurel_springs/2025/2025_Annual_Financial_Statement.pdf',
        },
        debt_statements={
            2025: 'town_laurel_springs/2025/2025_Annual_Debt_Statement.pdf',
        },
    ),
    # Somerdale
    '0431': TownDocuments(
        budgets={
            2024: 'town_somerdale/2024/2024_Adopted_Budget.pdf',
            2025: 'town_somerdale/2025/2025_Adopted_Budget.pdf',
        },
        surplus={
            2025: COPIED_BY_EYE,
        },
        debt_statements={
            2025: COPIED_BY_EYE,
        },
    ),
    # Winslow
    '0436': TownDocuments(
        budgets={
            2024: 'town_winslow/2024/2024_Adopted_Budget.pdf',
            2025: 'town_winslow/2025/2025_Adopted_Budget.pdf',
        },
        surplus={
            2024: COPIED_BY_EYE,
        },
        debt_statements={
            2024: COPIED_BY_EYE,
        },
    ),
    # Dennis
    '0504': TownDocuments(
        budgets={
            2024: 'town_dennis/2024/2024_Adopted_Budget.pdf',
            2025: 'town_dennis/2025/2025_Adopted_Budget.pdf',
            2026: 'town_dennis/2026/2026_Adopted_Budget.pdf',
        },
        surplus={
            2025: COPIED_BY_EYE,
        },
        debt_statements={
            2025: 'town_dennis/2025/2025_Annual_Debt_Statement.pdf',
        },
    ),
    # Middle
    '0506': TownDocuments(
        budgets={
            2024: 'town_middle/2024/2024_Adopted_Budget.pdf',
            2025: 'town_middle/2025/2025_Adopted_Budget.pdf',
            2026: 'town_middle/2026/2026_Adopted_Budget.pdf',
        },
        surplus={
            2025: 'town_middle/2025/2025_Annual_Financial_Statement.pdf',
        },
        debt_statements={
            2025: COPIED_BY_EYE,
        },
    ),
    # Downe
    '0604': TownDocuments(
        budgets={
            2024: 'town_downe/2024/2024_Adopted_Budget.pdf',
            2025: 'town_downe/2025/2025_Adopted_Budget.pdf',
            2026: Introduced('town_downe/2026/2026_Introduced_Budget.pdf'),
        },
        surplus={
            2024: COPIED_BY_EYE,
        },
        debt_statements={
            2024: COPIED_BY_EYE,
        },
    ),
    # Vineland
    '0614': TownDocuments(
        budgets={
            2024: 'town_vineland/2024/2024_Adopted_Budget.pdf',
            2025: 'town_vineland/2025/2025_Adopted_Budget.pdf',
            2026: 'town_vineland/2026/2026_Adopted_Budget.pdf',
        },
        surplus={
            2025: 'town_vineland/2025/2025_Annual_Financial_Statement.pdf',
        },
        debt_statements={
            2024: 'town_vineland/2024/2024_Annual_Debt_Statement.pdf',
            2025: COPIED_BY_EYE,
        },
    ),
    # Bloomfield
    '0702': TownDocuments(
        budgets={
            2025: 'town_bloomfield/2025/2025_Adopted_Budget.pdf',
            2026: 'town_bloomfield/2026/2026_Adopted_Budget.pdf',
        },
        surplus={
            2025: 'town_bloomfield/2025/2025_Annual_Financial_Statement.pdf',
        },
        debt_statements={
            2024: 'town_bloomfield/2024/2024_Annual_Debt_Statement.pdf',
            2025: COPIED_BY_EYE,
        },
    ),
    # Nutley
    '0716': TownDocuments(
        budgets={
            2024: 'town_nutley/2024/2024_Adopted_Budget.pdf',
            2025: 'town_nutley/2025/2025_Adopted_Budget.pdf',
            2026: 'town_nutley/2026/2026_Adopted_Budget.pdf',
        },
        surplus={
            2025: 'town_nutley/2025/2025_Annual_Financial_Statement.pdf',
        },
        debt_statements={
            2025: 'town_nutley/2025/2025_Annual_Debt_Statement.pdf',
        },
    ),
    # Verona
    '0720': TownDocuments(
        budgets={
            2025: 'town_verona/2025/2025_Adopted_Budget.pdf',
            2026: 'town_verona/2026/2026_Adopted_Budget.pdf',
        },
        surplus={
            2025: COPIED_BY_EYE,
        },
        debt_statements={
            2025: 'town_verona/2025/2025_Annual_Debt_Statement.pdf',
        },
    ),
    # West Caldwell
    '0721': TownDocuments(
        budgets={
            2024: 'town_west_caldwell/2024/2024_Adopted_Budget.pdf',
            2025: 'town_west_caldwell/2025/2025_Adopted_Budget.pdf',
            2026: 'town_west_caldwell/2026/2026_Adopted_Budget.pdf',
        },
        surplus={
            2025: 'town_west_caldwell/2025/2025_Annual_Financial_Statement.pdf',
        },
        debt_statements={
            2025: COPIED_BY_EYE,
        },
    ),
    # Clayton
    '0801': TownDocuments(
        budgets={
            2024: 'town_clayton/2024/2024_Adopted_Budget.pdf',
            2025: 'town_clayton/2025/2025_Adopted_Budget.pdf',
            2026: Scan('town_clayton/2026/2026_Adopted_Budget.pdf', turn=270, is_shaded=True, is_reduced=True),
        },
        surplus={
            2025: 'town_clayton/2025/2025_Annual_Financial_Statement.pdf',
        },
        debt_statements={
            2025: COPIED_BY_EYE,
        },
    ),
    # Deptford
    '0802': TownDocuments(
        budgets={
            2024: 'town_deptford/2024/2024_Adopted_Budget.pdf',
            2025: 'town_deptford/2025/2025_Adopted_Budget.pdf',
            2026: 'town_deptford/2026/2026_Adopted_Budget.pdf',
        },
        surplus={
            2025: 'town_deptford/2025/2025_Annual_Financial_Statement.pdf',
        },
        debt_statements={
            2025: COPIED_BY_EYE,
        },
    ),
    # East Greenwich
    '0803': TownDocuments(
        budgets={
            2024: 'town_east_greenwich/2024/2024_Adopted_Budget.pdf',
            2025: 'town_east_greenwich/2025/2025_Adopted_Budget.pdf',
            2026: 'town_east_greenwich/2026/2026_Adopted_Budget.pdf',
        },
        surplus={
            2025: 'town_east_greenwich/2025/2025_Annual_Financial_Statement.pdf',
        },
        debt_statements={
            2025: 'town_east_greenwich/2025/2025_Annual_Debt_Statement.pdf',
        },
    ),
    # Franklin Gloucester
    '0805': TownDocuments(
        budgets={
            2024: 'town_franklin_gloucester/2024/2024_Adopted_Budget.pdf',
            2025: 'town_franklin_gloucester/2025/2025_Adopted_Budget.pdf',
            2026: 'town_franklin_gloucester/2026/2026_Adopted_Budget.pdf',
        },
        surplus={
            2025: COPIED_BY_EYE,
        },
        debt_statements={
            2025: COPIED_BY_EYE,
        },
    ),
    # Paulsboro
    '0814': TownDocuments(
        budgets={
            2024: 'town_paulsboro/2024/2024_Adopted_Budget.pdf',
            2025: 'town_paulsboro/2025/2025_Adopted_Budget.pdf',
            2026: Scan('town_paulsboro/2026/2026_Adopted_Budget.pdf', is_reduced=True),
        },
        surplus={
            2025: 'town_paulsboro/2025/2025_Annual_Financial_Statement.pdf',
        },
        debt_statements={
            2025: 'town_paulsboro/2025/2025_Annual_Debt_Statement.pdf',
        },
    ),
    # Westville
    '0821': TownDocuments(
        budgets={
            2024: 'town_westville/2024/2024_Adopted_Budget.pdf',
            2025: 'town_westville/2025/2025_Adopted_Budget.pdf',
            2026: 'town_westville/2026/2026_Adopted_Budget.pdf',
        },
        surplus={
            2025: COPIED_BY_EYE,
        },
        debt_statements={
            2025: COPIED_BY_EYE,
        },
    ),
    # Woodbury
    '0822': TownDocuments(
        budgets={
            2024: 'town_woodbury/2024/2024_Adopted_Budget.pdf',
            2025: 'town_woodbury/2025/2025_Adopted_Budget.pdf',
            2026: 'town_woodbury/2026/2026_Adopted_Budget.pdf',
        },
        surplus={
            2025: 'town_woodbury/2025/2025_Annual_Financial_Statement.pdf',
        },
        debt_statements={
            2025: 'town_woodbury/2025/2025_Annual_Debt_Statement.pdf',
        },
    ),
    # Woodbury Heights
    '0823': TownDocuments(
        budgets={
            2024: 'town_woodbury_heights/2024/2024_Adopted_Budget.pdf',
            2025: 'town_woodbury_heights/2025/2025_Adopted_Budget.pdf',
            2026: 'town_woodbury_heights/2026/2026_Adopted_Budget.pdf',
        },
        surplus={
            2025: 'town_woodbury_heights/2025/2025_Annual_Financial_Statement.pdf',
        },
        debt_statements={
            2025: COPIED_BY_EYE,
        },
    ),
    # Kearny
    '0907': TownDocuments(
        budgets={
            2024: Introduced('town_kearny/2024/2024_Introduced_Budget.pdf'),
            2025: 'town_kearny/2025/2025_Adopted_Budget.pdf',
        },
        surplus={
            2025: 'town_kearny/2025/2025_Annual_Financial_Statement.pdf',
        },
        debt_statements={
            2024: 'town_kearny/2024/2024_Annual_Debt_Statement.pdf',
        },
    ),
    # Union City
    '0910': TownDocuments(
        budgets={
            2024: 'town_union_city/2024/2024_Adopted_Budget.pdf',
            2025: 'town_union_city/2025/2025_Adopted_Budget.pdf',
            2026: 'town_union_city/2026/2026_Adopted_Budget.pdf',
        },
        surplus={
            2025: COPIED_BY_EYE,
        },
        debt_statements={
            2025: 'town_union_city/2025/2025_Annual_Debt_Statement.pdf',
        },
    ),
    # East Amwell
    '1008': TownDocuments(
        budgets={
            2024: 'town_east_amwell/2024/2024_Adopted_Budget.pdf',
            2025: 'town_east_amwell/2025/2025_Adopted_Budget.pdf',
        },
        surplus={
            2024: COPIED_BY_EYE,
        },
        debt_statements={
            2025: COPIED_BY_EYE,
        },
    ),
    # Frenchtown
    '1011': TownDocuments(
        budgets={
            2024: 'town_frenchtown/2024/2024_Adopted_Budget.pdf',
            2025: 'town_frenchtown/2025/2025_Adopted_Budget.pdf',
            2026: 'town_frenchtown/2026/2026_Adopted_Budget.pdf',
        },
        surplus={
            2025: 'town_frenchtown/2025/2025_Annual_Financial_Statement.pdf',
        },
        debt_statements={
            2025: 'town_frenchtown/2025/2025_Annual_Debt_Statement.pdf',
        },
    ),
    # Holland
    '1015': TownDocuments(
        budgets={
            2024: 'town_holland/2024/2024_Adopted_Budget.pdf',
            2025: 'town_holland/2025/2025_Adopted_Budget.pdf',
            2026: 'town_holland/2026/2026_Adopted_Budget.pdf',
        },
        surplus={
            2025: 'town_holland/2025/2025_Annual_Financial_Statement.pdf',
        },
        debt_statements={
            2025: 'town_holland/2025/2025_Annual_Debt_Statement.pdf',
        },
    ),
    # Lebanon Township
    '1019': TownDocuments(
        budgets={
            2024: 'town_lebanon_township/2024/2024_Adopted_Budget.pdf',
            2025: 'town_lebanon_township/2025/2025_Adopted_Budget.pdf',
            2026: 'town_lebanon_township/2026/2026_Adopted_Budget.pdf',
        },
        surplus={
            2025: COPIED_BY_EYE,
        },
        debt_statements={
            2025: 'town_lebanon_township/2025/2025_Annual_Debt_Statement.pdf',
        },
    ),
    # Lawrence Mercer
    '1107': TownDocuments(
        budgets={
            2024: 'town_lawrence_mercer/2024/2024_Adopted_Budget.pdf',
            2025: 'town_lawrence_mercer/2025/2025_Adopted_Budget.pdf',
            2026: Scan('town_lawrence_mercer/2026/2026_Adopted_Budget.pdf'),
        },
        surplus={
            2025: 'town_lawrence_mercer/2025/2025_Annual_Financial_Statement.pdf',
        },
        debt_statements={
            2025: 'town_lawrence_mercer/2025/2025_Annual_Debt_Statement.pdf',
        },
    ),
    # Pennington
    '1108': TownDocuments(
        budgets={
            2024: 'town_pennington/2024/2024_Adopted_Budget.pdf',
            2025: 'town_pennington/2025/2025_Adopted_Budget.pdf',
            2026: 'town_pennington/2026/2026_Adopted_Budget.pdf',
        },
        surplus={
            2025: 'town_pennington/2025/2025_Annual_Financial_Statement.pdf',
        },
        debt_statements={
            2025: COPIED_BY_EYE,
        },
    ),
    # Brielle
    '1308': TownDocuments(
        budgets={
            2024: Scan('town_brielle/2024/2024_Adopted_Budget.pdf', is_reduced=True),
            2025: 'town_brielle/2025/2025_Adopted_Budget.pdf',
            2026: 'town_brielle/2026/2026_Adopted_Budget.pdf',
        },
        surplus={
            2025: COPIED_BY_EYE,
        },
        debt_statements={
            2025: COPIED_BY_EYE,
        },
    ),
    # Colts Neck
    '1309': TownDocuments(
        budgets={
            2024: Scan('town_colts_neck/2024/2024_Adopted_Budget.pdf'),
            2025: 'town_colts_neck/2025/2025_Adopted_Budget.pdf',
            2026: 'town_colts_neck/2026/2026_Adopted_Budget.pdf',
        },
        surplus={
            2025: COPIED_BY_EYE,
        },
        debt_statements={
            2025: COPIED_BY_EYE,
        },
    ),
    # Englishtown
    '1312': TownDocuments(
        budgets={
            2024: 'town_englishtown/2024/2024_Adopted_Budget.pdf',
            2025: 'town_englishtown/2025/2025_Adopted_Budget.pdf',
            2026: 'town_englishtown/2026/2026_Adopted_Budget.pdf',
        },
        surplus={
            2024: COPIED_BY_EYE,
        },
        debt_statements={
            2024: COPIED_BY_EYE,
        },
    ),
    # Farmingdale
    '1314': TownDocuments(
        budgets={
            2024: 'town_farmingdale/2024/2024_Adopted_Budget.pdf',
            2025: 'town_farmingdale/2025/2025_Adopted_Budget.pdf',
            2026: 'town_farmingdale/2026/2026_Adopted_Budget.pdf',
        },
        surplus={
            2025: 'town_farmingdale/2025/2025_Annual_Financial_Statement.pdf',
        },
        debt_statements={
            2025: 'town_farmingdale/2025/2025_Annual_Debt_Statement.pdf',
        },
    ),
    # Howell
    '1319': TownDocuments(
        budgets={
            2024: 'town_howell/2024/2024_Adopted_Budget.pdf',
            2025: 'town_howell/2025/2025_Adopted_Budget.pdf',
            2026: 'town_howell/2026/2026_Adopted_Budget.pdf',
        },
        surplus={
            2025: COPIED_BY_EYE,
        },
        debt_statements={
            2025: 'town_howell/2025/2025_Annual_Debt_Statement.pdf',
        },
    ),
    # Manalapan
    '1326': TownDocuments(
        budgets={
            2024: Scan('town_manalapan/2024/2024_Adopted_Budget.pdf'),
            2025: 'town_manalapan/2025/2025_Adopted_Budget.pdf',
            2026: Scan('town_manalapan/2026/2026_Adopted_Budget.pdf'),
        },
        surplus={
            2025: 'town_manalapan/2025/2025_Annual_Financial_Statement.pdf',
        },
        debt_statements={
            2025: 'town_manalapan/2025/2025_Annual_Debt_Statement.pdf',
        },
    ),
    # Marlboro
    '1328': TownDocuments(
        budgets={
            2024: 'town_marlboro/2024/2024_Adopted_Budget.pdf',
            2025: 'town_marlboro/2025/2025_Adopted_Budget.pdf',
            2026: 'town_marlboro/2026/2026_Adopted_Budget.pdf',
        },
        surplus={
            2025: 'town_marlboro/2025/2025_Annual_Financial_Statement.pdf',
        },
        debt_statements={
            2025: 'town_marlboro/2025/2025_Annual_Debt_Statement.pdf',
        },
    ),
    # Matawan
    '1329': TownDocuments(
        budgets={
            2024: 'town_matawan/2024/2024_Adopted_Budget.pdf',
            2025: 'town_matawan/2025/2025_Adopted_Budget.pdf',
            2026: Scan('town_matawan/2026/2026_Adopted_Budget.pdf', is_reduced=True),
        },
        surplus={
            2025: 'town_matawan/2025/2025_Annual_Financial_Statement.pdf',
        },
        debt_statements={
            2025: 'town_matawan/2025/2025_Annual_Debt_Statement.pdf',
        },
    ),
    # Aberdeen
    '1330': TownDocuments(
        budgets={
            2024: 'town_aberdeen/2024/2024_Adopted_Budget.pdf',
            2025: 'town_aberdeen/2025/2025_Adopted_Budget.pdf',
            2026: 'town_aberdeen/2026/2026_Adopted_Budget.pdf',
        },
        surplus={
            2025: COPIED_BY_EYE,
        },
        debt_statements={
            2025: 'town_aberdeen/2025/2025_Annual_Debt_Statement.pdf',
        },
    ),
    # Hazlet
    '1339': TownDocuments(
        budgets={
            2024: 'town_hazlet/2024/2024_Adopted_Budget.pdf',
            2025: 'town_hazlet/2025/2025_Adopted_Budget.pdf',
        },
        surplus={
            2024: 'town_hazlet/2024/2024_Annual_Financial_Statement.pdf',
        },
        debt_statements={
            2024: 'town_hazlet/2024/2024_Annual_Debt_Statement.pdf',
        },
    ),
    # Red Bank
    '1340': TownDocuments(
        budgets={
            2024: 'town_red_bank/2024/2024_Adopted_Budget.pdf',
            2025: 'town_red_bank/2025/2025_Adopted_Budget.pdf',
            2026: 'town_red_bank/2026/2026_Adopted_Budget.pdf',
        },
        surplus={
            2025: COPIED_BY_EYE,
        },
        debt_statements={
            2025: COPIED_BY_EYE,
        },
    ),
    # Roosevelt
    '1341': TownDocuments(
        budgets={
            2024: 'town_roosevelt/2024/2024_Adopted_Budget.pdf',
            2025: 'town_roosevelt/2025/2025_Adopted_Budget.pdf',
            2026: 'town_roosevelt/2026/2026_Adopted_Budget.pdf',
        },
        surplus={
            2025: 'town_roosevelt/2025/2025_Annual_Financial_Statement.pdf',
        },
        debt_statements={
            2025: 'town_roosevelt/2025/2025_Annual_Debt_Statement.pdf',
        },
    ),
    # Shrewsbury
    '1345': TownDocuments(
        budgets={
            2024: 'town_shrewsbury/2024/2024_Adopted_Budget.pdf',
            2025: 'town_shrewsbury/2025/2025_Adopted_Budget.pdf',
            2026: 'town_shrewsbury/2026/2026_Adopted_Budget.pdf',
        },
        surplus={
            2025: COPIED_BY_EYE,
        },
        debt_statements={
            2024: 'town_shrewsbury/2024/2024_Annual_Debt_Statement.pdf',
        },
    ),
    # Shrewsbury Township
    '1346': TownDocuments(
        budgets={
            2024: 'town_shrewsbury_township/2024/2024_Adopted_Budget.pdf',
            2025: 'town_shrewsbury_township/2025/2025_Adopted_Budget.pdf',
            2026: 'town_shrewsbury_township/2026/2026_Adopted_Budget.pdf',
        },
        surplus={
            2025: COPIED_BY_EYE,
        },
        debt_statements={
            2025: COPIED_BY_EYE,
        },
    ),
    # West Long Branch
    '1353': TownDocuments(
        budgets={
            2024: 'town_west_long_branch/2024/2024_Adopted_Budget.pdf',
            2025: 'town_west_long_branch/2025/2025_Adopted_Budget.pdf',
            2026: 'town_west_long_branch/2026/2026_Adopted_Budget.pdf',
        },
    ),
    # Boonton
    '1401': TownDocuments(
        budgets={
            2024: 'town_boonton/2024/2024_Adopted_Budget.pdf',
            2025: 'town_boonton/2025/2025_Adopted_Budget.pdf',
            2026: 'town_boonton/2026/2026_Adopted_Budget.pdf',
        },
        surplus={
            2025: COPIED_BY_EYE,
        },
        debt_statements={
            2025: 'town_boonton/2025/2025_Annual_Debt_Statement.pdf',
        },
    ),
    # Boonton Township
    '1402': TownDocuments(
        budgets={
            2024: 'town_boonton_township/2024/2024_Adopted_Budget.pdf',
            2025: 'town_boonton_township/2025/2025_Adopted_Budget.pdf',
            2026: 'town_boonton_township/2026/2026_Adopted_Budget.pdf',
        },
    ),
    # Butler
    '1403': TownDocuments(
        budgets={
            2025: 'town_butler/2025/2025_Adopted_Budget.pdf',
            2026: 'town_butler/2026/2026_Adopted_Budget.pdf',
        },
        surplus={
            2025: COPIED_BY_EYE,
        },
        debt_statements={
            2025: 'town_butler/2025/2025_Annual_Debt_Statement.pdf',
        },
    ),
    # Florham Park
    '1411': TownDocuments(
        budgets={
            2024: 'town_florham_park/2024/2024_Adopted_Budget.pdf',
            2025: 'town_florham_park/2025/2025_Adopted_Budget.pdf',
            2026: 'town_florham_park/2026/2026_Adopted_Budget.pdf',
        },
        surplus={
            2025: COPIED_BY_EYE,
        },
        debt_statements={
            2025: COPIED_BY_EYE,
        },
    ),
    # Kinnelon
    '1415': TownDocuments(
        budgets={
            2024: 'town_kinnelon/2024/2024_Adopted_Budget.pdf',
            2025: 'town_kinnelon/2025/2025_Adopted_Budget.pdf',
            2026: 'town_kinnelon/2026/2026_Adopted_Budget.pdf',
        },
        surplus={
            2025: COPIED_BY_EYE,
        },
        debt_statements={
            2025: 'town_kinnelon/2025/2025_Annual_Debt_Statement.pdf',
        },
    ),
    # Lincoln Park
    '1416': TownDocuments(
        budgets={
            2024: 'town_lincoln_park/2024/2024_Adopted_Budget.pdf',
            2025: 'town_lincoln_park/2025/2025_Adopted_Budget.pdf',
            2026: 'town_lincoln_park/2026/2026_Adopted_Budget.pdf',
        },
        surplus={
            2025: 'town_lincoln_park/2025/2025_Annual_Financial_Statement.pdf',
        },
        debt_statements={
            2025: 'town_lincoln_park/2025/2025_Annual_Debt_Statement.pdf',
        },
    ),
    # Montville
    '1421': TownDocuments(
        budgets={
            2024: 'town_montville/2024/2024_Adopted_Budget.pdf',
            2025: 'town_montville/2025/2025_Adopted_Budget.pdf',
            2026: 'town_montville/2026/2026_Adopted_Budget.pdf',
        },
        surplus={
            2025: 'town_montville/2025/2025_Annual_Financial_Statement.pdf',
        },
        debt_statements={
            2025: 'town_montville/2025/2025_Annual_Debt_Statement.pdf',
        },
    ),
    # Morris Township
    '1422': TownDocuments(
        budgets={
            2024: Scan('town_morris_township/2024/2024_Adopted_Budget.pdf'),
            2025: 'town_morris_township/2025/2025_Adopted_Budget.pdf',
            2026: 'town_morris_township/2026/2026_Adopted_Budget.pdf',
        },
        surplus={
            2025: COPIED_BY_EYE,
        },
        debt_statements={
            2025: COPIED_BY_EYE,
        },
    ),
    # Long Hill
    '1430': TownDocuments(
        budgets={
            2024: 'town_long_hill/2024/2024_Adopted_Budget.pdf',
            2025: 'town_long_hill/2025/2025_Adopted_Budget.pdf',
            2026: 'town_long_hill/2026/2026_Adopted_Budget.pdf',
        },
        surplus={
            2025: COPIED_BY_EYE,
        },
        debt_statements={
            2025: 'town_long_hill/2025/2025_Annual_Debt_Statement.pdf',
        },
    ),
    # Pequannock
    '1431': TownDocuments(
        budgets={
            2024: 'town_pequannock/2024/2024_Adopted_Budget.pdf',
            2025: 'town_pequannock/2025/2025_Adopted_Budget.pdf',
            2026: 'town_pequannock/2026/2026_Adopted_Budget.pdf',
        },
        surplus={
            2025: COPIED_BY_EYE,
        },
        debt_statements={
            2025: COPIED_BY_EYE,
        },
    ),
    # Riverdale
    '1433': TownDocuments(
        budgets={
            2025: 'town_riverdale/2025/2025_Adopted_Budget.pdf',
        },
        surplus={
            2025: 'town_riverdale/2025/2025_Annual_Financial_Statement.pdf',
        },
        debt_statements={
            2025: 'town_riverdale/2025/2025_Annual_Debt_Statement.pdf',
        },
    ),
    # Roxbury
    '1436': TownDocuments(
        budgets={
            2024: 'town_roxbury/2024/2024_Adopted_Budget.pdf',
            2025: 'town_roxbury/2025/2025_Adopted_Budget.pdf',
            2026: 'town_roxbury/2026/2026_Adopted_Budget.pdf',
        },
        surplus={
            2024: 'town_roxbury/2024/2024_Annual_Financial_Statement.pdf',
        },
    ),
    # Washington Morris
    '1438': TownDocuments(
        budgets={
            2024: 'town_washington_morris/2024/2024_Adopted_Budget.pdf',
            2025: 'town_washington_morris/2025/2025_Adopted_Budget.pdf',
            2026: 'town_washington_morris/2026/2026_Adopted_Budget.pdf',
        },
        surplus={
            2025: COPIED_BY_EYE,
        },
        debt_statements={
            2025: COPIED_BY_EYE,
        },
    ),
    # Beachwood
    '1504': TownDocuments(
        budgets={
            2024: 'town_beachwood/2024/2024_Adopted_Budget.pdf',
            2025: 'town_beachwood/2025/2025_Adopted_Budget.pdf',
        },
        surplus={
            2024: 'town_beachwood/2024/2024_Annual_Financial_Statement.pdf',
        },
        debt_statements={
            2024: 'town_beachwood/2024/2024_Annual_Debt_Statement.pdf',
        },
    ),
    # Island Heights
    '1510': TownDocuments(
        budgets={
            2024: 'town_island_heights/2024/2024_Adopted_Budget.pdf',
            2025: 'town_island_heights/2025/2025_Adopted_Budget.pdf',
            # The last sheet of its water and sewer budget is there twice. The first leaves out a deficit of $7,189.68.
            2026: RepeatedPages('town_island_heights/2026/2026_Adopted_Budget.pdf', pages=(51,)),
        },
        surplus={
            2025: COPIED_BY_EYE,
        },
        debt_statements={
            2025: COPIED_BY_EYE,
        },
    ),
    # Jackson
    '1511': TownDocuments(
        budgets={
            2024: Scan('town_jackson/2024/2024_Adopted_Budget.pdf'),
            2025: 'town_jackson/2025/2025_Adopted_Budget.pdf',
            2026: Scan('town_jackson/2026/2026_Adopted_Budget.pdf'),
        },
        surplus={
            2025: 'town_jackson/2025/2025_Annual_Financial_Statement.pdf',
        },
        debt_statements={
            2025: 'town_jackson/2025/2025_Annual_Debt_Statement.pdf',
        },
    ),
    # Little Egg Harbor
    '1516': TownDocuments(
        budgets={
            2024: 'town_little_egg_harbor/2024/2024_Adopted_Budget.pdf',
            2025: 'town_little_egg_harbor/2025/2025_Adopted_Budget.pdf',
            2026: Introduced('town_little_egg_harbor/2026/2026_Introduced_Budget.pdf'),
        },
        surplus={
            2025: COPIED_BY_EYE,
        },
        debt_statements={
            2025: COPIED_BY_EYE,
        },
    ),
    # Manchester
    '1518': TownDocuments(
        budgets={
            2024: Scan('town_manchester/2024/2024_Adopted_Budget.pdf', is_shaded=True),
            2025: 'town_manchester/2025/2025_Adopted_Budget.pdf',
            2026: 'town_manchester/2026/2026_Adopted_Budget.pdf',
        },
        surplus={
            2025: 'town_manchester/2025/2025_Annual_Financial_Statement.pdf',
        },
        debt_statements={
            2025: 'town_manchester/2025/2025_Annual_Debt_Statement.pdf',
        },
    ),
    # Ocean Ocean
    '1520': TownDocuments(
        budgets={
            2024: 'town_ocean_ocean/2024/2024_Adopted_Budget.pdf',
            2025: 'town_ocean_ocean/2025/2025_Adopted_Budget.pdf',
            2026: Scan('town_ocean_ocean/2026/2026_Adopted_Budget.pdf', turn=270),
        },
        surplus={
            2025: COPIED_BY_EYE,
        },
        debt_statements={
            2025: 'town_ocean_ocean/2025/2025_Annual_Debt_Statement.pdf',
        },
    ),
    # Plumsted
    '1523': TownDocuments(
        budgets={
            2024: 'town_plumsted/2024/2024_Adopted_Budget.pdf',
            2025: 'town_plumsted/2025/2025_Adopted_Budget.pdf',
            2026: Scan('town_plumsted/2026/2026_Adopted_Budget.pdf', turn=270),
        },
        surplus={
            2025: COPIED_BY_EYE,
        },
        debt_statements={
            2025: COPIED_BY_EYE,
        },
    ),
    # Point Pleasant
    '1524': TownDocuments(
        budgets={
            2024: 'town_point_pleasant/2024/2024_Adopted_Budget.pdf',
            2025: 'town_point_pleasant/2025/2025_Adopted_Budget.pdf',
            2026: 'town_point_pleasant/2026/2026_Adopted_Budget.pdf',
        },
        surplus={
            2025: COPIED_BY_EYE,
        },
        debt_statements={
            2025: 'town_point_pleasant/2025/2025_Annual_Debt_Statement.pdf',
        },
    ),
    # South Toms River
    '1529': TownDocuments(
        budgets={
            2024: 'town_south_toms_river/2024/2024_Adopted_Budget.pdf',
            2025: 'town_south_toms_river/2025/2025_Adopted_Budget.pdf',
            2026: 'town_south_toms_river/2026/2026_Adopted_Budget.pdf',
        },
        surplus={
            2025: 'town_south_toms_river/2025/2025_Annual_Financial_Statement.pdf',
        },
        debt_statements={
            2025: 'town_south_toms_river/2025/2025_Annual_Debt_Statement.pdf',
        },
    ),
    # Rutherford
    '0256': TownDocuments(
        budgets={
            2024: 'saved/74/Rutherford - 2024 adopted budget.pdf',
            2025: 'saved/74/Rutherford - 2025 adopted budget.pdf',
            2026: 'saved/74/Rutherford - 2026 adopted budget.pdf',
        },
        surplus={
            2025: 'saved/74/Rutherford - 2025 annual financial statement.pdf',
        },
        debt_statements={
            2025: 'saved/74/Rutherford - 2025 annual debt statement.pdf',
        },
    ),
    # North Hanover
    '0326': TownDocuments(
        budgets={
            2024: 'saved/74/North Hanover - 2024 adopted budget.pdf',
            2025: 'saved/74/North Hanover - 2025 adopted budget.pdf',
            2026: 'saved/74/North Hanover - 2026 adopted budget.pdf',
        },
        surplus={
            2025: 'saved/74/North Hanover - 2025 annual financial statement.pdf',
        },
        debt_statements={
            2025: 'saved/74/North Hanover - 2025 annual debt statement.pdf',
        },
    ),
    # Secaucus
    '0909': TownDocuments(
        budgets={
            2024: CopiedBudget('saved/77/Secaucus - 2024 adopted budget.pdf'),
            2025: CopiedBudget('saved/77/Secaucus - 2025 adopted budget.pdf'),
            2026: 'saved/77/Secaucus - 2026 adopted budget.pdf',
        },
        surplus={
            2024: COPIED_BY_EYE,
            2025: COPIED_BY_EYE,
        },
        debt_statements={
            2024: COPIED_BY_EYE,
            2025: COPIED_BY_EYE,
        },
    ),
    # Alexandria
    '1001': TownDocuments(
        budgets={
            2024: 'saved/77/Alexandria - 2024 adopted budget.pdf',
            2025: 'saved/77/Alexandria - 2025 adopted budget.pdf',
        },
        surplus={
            2025: 'saved/77/Alexandria - 2025 annual financial statement.pdf',
        },
        debt_statements={
            2025: 'saved/77/Alexandria - 2025 annual debt statement.pdf',
        },
    ),
    # Lambertville
    '1017': TownDocuments(
        budgets={
            2024: 'saved/77/Lambertville - 2024 adopted budget.pdf',
            2025: 'saved/77/Lambertville - 2025 adopted budget.pdf',
            2026: 'saved/77/Lambertville - 2026 adopted budget.pdf',
        },
        surplus={
            2025: COPIED_BY_EYE,
        },
        debt_statements={
            2025: 'saved/77/Lambertville - 2025 annual debt statement.pdf',
        },
    ),
    # Chester Borough
    '1406': TownDocuments(
        budgets={
            2024: 'saved/80/Chester Borough - 2024 adopted budget.pdf',
            2025: 'saved/80/Chester Borough - 2025 adopted budget.pdf',
            2026: 'saved/80/Chester Borough - 2026 adopted budget.pdf',
        },
        surplus={
            2025: COPIED_BY_EYE,
        },
        debt_statements={
            2025: COPIED_BY_EYE,
        },
    ),
    # Bernardsville
    '1803': TownDocuments(
        budgets={
            2024: 'saved/68/Bernardsville - 2024 adopted budget.pdf',
            2025: 'saved/68/Bernardsville - 2025 adopted budget.pdf',
            2026: 'saved/68/Bernardsville - 2026 adopted budget.pdf',
        },
        surplus={
            2025: 'saved/68/Bernardsville - 2025 annual financial statement.pdf',
        },
        debt_statements={
            2025: 'saved/68/Bernardsville - 2025 annual debt statement.pdf',
        },
    ),
    # Newark
    '0714': TownDocuments(
        budgets={
            2024: 'saved/62/2024 City of Newark Adopted Budget 09272024 (XLSM).xlsm',
            2025: 'saved/62/P21957974.pdf',
        },
        surplus={
            2025: 'saved/62/P21995946.pdf',
        },
        debt_statements={
            2025: 'saved/62/P22005652.pdf',
        },
    ),
    # Hamilton Township, in Mercer County. Its debt statement leaves out a note of $55,000,000 that its audit lists.
    '1103': TownDocuments(
        budgets={
            2024: Scan('saved/62/Hamilton Twp -Mercer - 2024 Budget.pdf'),
            2025: 'saved/62/2025 Adopted Budget (PDF).pdf',
            2026: Scan('saved/62/Hamilton - 2026 adopted budget.pdf'),
        },
        surplus={
            2025: COPIED_BY_EYE,
        },
        debt_statements={
            2025: COPIED_BY_EYE,
        },
    ),
    # Stafford
    '1530': TownDocuments(
        budgets={
            2024: Scan('town_stafford/2024/2024_Adopted_Budget.pdf'),
            2025: 'town_stafford/2025/2025_Adopted_Budget.pdf',
            2026: Scan('town_stafford/2026/2026_Adopted_Budget.pdf'),
        },
        surplus={
            2025: COPIED_BY_EYE,
        },
        debt_statements={
            2025: 'town_stafford/2025/2025_Annual_Debt_Statement.pdf',
        },
    ),
    # Bloomingdale
    '1601': TownDocuments(
        budgets={
            2024: 'town_bloomingdale/2024/2024_Adopted_Budget.pdf',
            2025: 'town_bloomingdale/2025/2025_Adopted_Budget.pdf',
            2026: 'town_bloomingdale/2026/2026_Adopted_Budget.pdf',
        },
        surplus={
            2025: COPIED_BY_EYE,
        },
        debt_statements={
            2025: 'town_bloomingdale/2025/2025_Annual_Debt_Statement.pdf',
        },
    ),
    # North Haledon
    '1606': TownDocuments(
        budgets={
            2024: 'town_north_haledon/2024/2024_Adopted_Budget.pdf',
            2025: 'town_north_haledon/2025/2025_Adopted_Budget.pdf',
            2026: 'town_north_haledon/2026/2026_Adopted_Budget.pdf',
        },
        surplus={
            2025: COPIED_BY_EYE,
        },
        debt_statements={
            2025: COPIED_BY_EYE,
        },
    ),
    # Pompton Lakes
    '1609': TownDocuments(
        budgets={
            2024: 'town_pompton_lakes/2024/2024_Adopted_Budget.pdf',
            2025: 'town_pompton_lakes/2025/2025_Adopted_Budget.pdf',
            2026: 'town_pompton_lakes/2026/2026_Adopted_Budget.pdf',
        },
        surplus={
            2025: COPIED_BY_EYE,
        },
        debt_statements={
            2025: 'town_pompton_lakes/2025/2025_Annual_Debt_Statement.pdf',
        },
    ),
    # West Milford
    '1615': TownDocuments(
        budgets={
            2024: 'town_west_milford/2024/2024_Adopted_Budget.pdf',
            2025: 'town_west_milford/2025/2025_Adopted_Budget.pdf',
            2026: 'town_west_milford/2026/2026_Adopted_Budget.pdf',
        },
        surplus={
            2025: COPIED_BY_EYE,
        },
        debt_statements={
            2025: COPIED_BY_EYE,
        },
    ),
    # Mannington
    '1705': TownDocuments(
        budgets={
            2024: 'town_mannington/2024/2024_Adopted_Budget.pdf',
            2025: 'town_mannington/2025/2025_Adopted_Budget.pdf',
        },
        surplus={
            2025: 'town_mannington/2025/2025_Annual_Financial_Statement.pdf',
        },
        debt_statements={
            2025: 'town_mannington/2025/2025_Annual_Debt_Statement.pdf',
        },
    ),
    # Pilesgrove
    '1709': TownDocuments(
        budgets={
            2024: 'town_pilesgrove/2024/2024_Adopted_Budget.pdf',
            2025: 'town_pilesgrove/2025/2025_Adopted_Budget.pdf',
            2026: 'town_pilesgrove/2026/2026_Adopted_Budget.pdf',
        },
        surplus={
            2025: COPIED_BY_EYE,
        },
        debt_statements={
            2025: COPIED_BY_EYE,
        },
    ),
    # Pittsgrove
    '1710': TownDocuments(
        budgets={
            2024: 'town_pittsgrove/2024/2024_Adopted_Budget.pdf',
            2025: 'town_pittsgrove/2025/2025_Adopted_Budget.pdf',
            2026: 'town_pittsgrove/2026/2026_Adopted_Budget.pdf',
        },
        surplus={
            2025: COPIED_BY_EYE,
        },
        debt_statements={
            2025: COPIED_BY_EYE,
        },
    ),
    # Woodstown
    '1715': TownDocuments(
        budgets={
            2024: 'town_woodstown/2024/2024_Adopted_Budget.pdf',
            2025: 'town_woodstown/2025/2025_Adopted_Budget.pdf',
            2026: 'town_woodstown/2026/2026_Adopted_Budget.pdf',
        },
        surplus={
            2024: COPIED_BY_EYE,
        },
        debt_statements={
            2024: COPIED_BY_EYE,
        },
    ),
    # Manville
    '1811': TownDocuments(
        budgets={
            2024: 'town_manville/2024/2024_Adopted_Budget.pdf',
            2025: 'town_manville/2025/2025_Adopted_Budget.pdf',
            2026: 'town_manville/2026/2026_Adopted_Budget.pdf',
        },
        surplus={
            2025: COPIED_BY_EYE,
        },
        debt_statements={
            2025: 'town_manville/2025/2025_Annual_Debt_Statement.pdf',
        },
    ),
    # Raritan Borough
    '1816': TownDocuments(
        budgets={
            2024: 'town_raritan_borough/2024/2024_Adopted_Budget.pdf',
            2025: 'town_raritan_borough/2025/2025_Adopted_Budget.pdf',
            2026: Introduced('town_raritan_borough/2026/2026_Introduced_Budget.pdf'),
        },
        surplus={
            2025: COPIED_BY_EYE,
        },
        debt_statements={
            2025: 'town_raritan_borough/2025/2025_Annual_Debt_Statement.pdf',
        },
    ),
    # South Bound Brook
    '1819': TownDocuments(
        budgets={
            2024: 'town_south_bound_brook/2024/2024_Adopted_Budget.pdf',
            2025: 'town_south_bound_brook/2025/2025_Adopted_Budget.pdf',
            2026: 'town_south_bound_brook/2026/2026_Adopted_Budget.pdf',
        },
        surplus={
            2025: COPIED_BY_EYE,
        },
        debt_statements={
            2025: 'town_south_bound_brook/2025/2025_Annual_Debt_Statement.pdf',
        },
    ),
    # Branchville
    '1903': TownDocuments(
        budgets={
            2025: Scan('town_branchville/2025/2025_Adopted_Budget.pdf'),
        },
        surplus={
            2025: COPIED_BY_EYE,
        },
        debt_statements={
            2025: COPIED_BY_EYE,
        },
    ),
    # Byram
    '1904': TownDocuments(
        budgets={
            2024: 'town_byram/2024/2024_Adopted_Budget.pdf',
            2025: Introduced('town_byram/2025/2025_Introduced_Budget.pdf'),
            2026: 'town_byram/2026/2026_Adopted_Budget.pdf',
        },
        surplus={
            2025: 'town_byram/2025/2025_Annual_Financial_Statement.pdf',
        },
        debt_statements={
            2025: 'town_byram/2025/2025_Annual_Debt_Statement.pdf',
        },
    ),
    # Frankford
    '1905': TownDocuments(
        budgets={
            2024: 'town_frankford/2024/2024_Adopted_Budget.pdf',
            2025: 'town_frankford/2025/2025_Adopted_Budget.pdf',
            2026: 'town_frankford/2026/2026_Adopted_Budget.xlsm',
        },
        surplus={
            2025: COPIED_BY_EYE,
        },
        debt_statements={
            2025: COPIED_BY_EYE,
        },
    ),
    # Franklin Borough
    '1906': TownDocuments(
        budgets={
            2024: 'town_franklin_borough/2024/2024_Adopted_Budget.pdf',
            2025: 'town_franklin_borough/2025/2025_Adopted_Budget.pdf',
            2026: 'town_franklin_borough/2026/2026_Adopted_Budget.pdf',
        },
        surplus={
            2025: COPIED_BY_EYE,
        },
        debt_statements={
            2025: COPIED_BY_EYE,
        },
    ),
    # Hamburg
    '1909': TownDocuments(
        budgets={
            2024: Scan('town_hamburg/2024/2024_Adopted_Budget.pdf', turn=90),
            2025: 'town_hamburg/2025/2025_Adopted_Budget.pdf',
            2026: 'town_hamburg/2026/2026_Adopted_Budget.pdf',
        },
        surplus={
            2025: COPIED_BY_EYE,
        },
        debt_statements={
            2025: COPIED_BY_EYE,
        },
    ),
    # Hardyston
    '1911': TownDocuments(
        budgets={
            2024: 'town_hardyston/2024/2024_Adopted_Budget.pdf',
            2025: 'town_hardyston/2025/2025_Adopted_Budget.pdf',
            2026: 'town_hardyston/2026/2026_Adopted_Budget.pdf',
        },
        surplus={
            2025: COPIED_BY_EYE,
        },
        debt_statements={
            2025: COPIED_BY_EYE,
        },
    ),
    # Newton
    '1915': TownDocuments(
        budgets={
            2024: Scan('town_newton/2024/2024_Adopted_Budget.pdf'),
            2025: 'town_newton/2025/2025_Adopted_Budget.pdf',
            2026: 'town_newton/2026/2026_Adopted_Budget.pdf',
        },
        surplus={
            2025: COPIED_BY_EYE,
        },
        debt_statements={
            2025: 'town_newton/2025/2025_Annual_Debt_Statement.pdf',
        },
    ),
    # Ogdensburg
    '1916': TownDocuments(
        budgets={
            2024: 'town_ogdensburg/2024/2024_Adopted_Budget.pdf',
            2025: 'town_ogdensburg/2025/2025_Adopted_Budget.pdf',
            2026: 'town_ogdensburg/2026/2026_Adopted_Budget.pdf',
        },
        surplus={
            2025: COPIED_BY_EYE,
        },
        debt_statements={
            2025: 'town_ogdensburg/2025/2025_Annual_Debt_Statement.pdf',
        },
    ),
    # Sparta
    '1918': TownDocuments(
        budgets={
            2024: 'town_sparta/2024/2024_Adopted_Budget.pdf',
            2025: 'town_sparta/2025/2025_Adopted_Budget.pdf',
            2026: 'town_sparta/2026/2026_Adopted_Budget.pdf',
        },
        surplus={
            2025: 'town_sparta/2025/2025_Annual_Financial_Statement.pdf',
        },
        debt_statements={
            2025: 'town_sparta/2025/2025_Annual_Debt_Statement.pdf',
        },
    ),
    # Stanhope
    '1919': TownDocuments(
        budgets={
            2024: Introduced('town_stanhope/2024/2024_Introduced_Budget.pdf'),
            2025: 'town_stanhope/2025/2025_Adopted_Budget.pdf',
            2026: Introduced('town_stanhope/2026/2026_Introduced_Budget.pdf'),
        },
        surplus={
            2025: 'town_stanhope/2025/2025_Annual_Financial_Statement.pdf',
        },
        debt_statements={
            2025: 'town_stanhope/2025/2025_Annual_Debt_Statement.pdf',
        },
    ),
    # Sussex
    '1921': TownDocuments(
        budgets={
            2024: 'town_sussex/2024/2024_Adopted_Budget.pdf',
            2025: 'town_sussex/2025/2025_Adopted_Budget.pdf',
            2026: Scan('town_sussex/2026/2026_Adopted_Budget.pdf'),
        },
        surplus={
            2025: COPIED_BY_EYE,
        },
        debt_statements={
            2025: 'town_sussex/2025/2025_Annual_Debt_Statement.pdf',
        },
    ),
    # Vernon
    '1922': TownDocuments(
        budgets={
            2024: 'town_vernon/2024/2024_Adopted_Budget.pdf',
            2025: 'town_vernon/2025/2025_Adopted_Budget.pdf',
            2026: Scan('town_vernon/2026/2026_Adopted_Budget.pdf'),
        },
        surplus={
            2025: COPIED_BY_EYE,
        },
        debt_statements={
            2025: COPIED_BY_EYE,
        },
    ),
    # Wantage
    '1924': TownDocuments(
        budgets={
            2024: 'town_wantage/2024/2024_Adopted_Budget.pdf',
            2025: 'town_wantage/2025/2025_Adopted_Budget.pdf',
            2026: 'town_wantage/2026/2026_Adopted_Budget.pdf',
        },
        surplus={
            2025: 'town_wantage/2025/2025_Annual_Financial_Statement.pdf',
        },
        debt_statements={
            2024: COPIED_BY_EYE,
        },
    ),
    # Clark
    '2002': TownDocuments(
        budgets={
            2024: 'town_clark/2024/2024_Adopted_Budget.pdf',
            2025: 'town_clark/2025/2025_Adopted_Budget.pdf',
            2026: 'town_clark/2026/2026_Adopted_Budget.pdf',
        },
        surplus={
            2025: 'town_clark/2025/2025_Annual_Financial_Statement.pdf',
        },
        debt_statements={
            2025: 'town_clark/2025/2025_Annual_Debt_Statement.pdf',
        },
    ),
    # Fanwood
    '2005': TownDocuments(
        budgets={
            2024: Scan('town_fanwood/2024/2024_Adopted_Budget.pdf'),
            2025: 'town_fanwood/2025/2025_Adopted_Budget.pdf',
            2026: 'town_fanwood/2026/2026_Adopted_Budget.pdf',
        },
        surplus={
            2025: COPIED_BY_EYE,
        },
        debt_statements={
            2025: COPIED_BY_EYE,
        },
    ),
    # Kenilworth
    '2008': TownDocuments(
        budgets={
            2024: 'town_kenilworth/2024/2024_Adopted_Budget.pdf',
            2025: 'town_kenilworth/2025/2025_Adopted_Budget.pdf',
            2026: Scan('town_kenilworth/2026/2026_Adopted_Budget.pdf', is_shaded=True),
        },
        surplus={
            2025: 'town_kenilworth/2025/2025_Annual_Financial_Statement.pdf',
        },
        debt_statements={
            2025: 'town_kenilworth/2025/2025_Annual_Debt_Statement.pdf',
        },
    ),
    # Egg Harbor Township
    '0108': TownDocuments(
        budgets={
            2024: 'town_egg_harbor_township/2024/2024_Adopted_Budget.pdf',
            2025: Scan('town_egg_harbor_township/2025/2025_Adopted_Budget.pdf'),
            2026: Introduced('town_egg_harbor_township/2026/2026_Introduced_Budget.pdf'),
        },
        surplus={
            2025: 'town_egg_harbor_township/2025/2025_Annual_Financial_Statement.pdf',
        },
        debt_statements={
            2025: COPIED_BY_EYE,
        },
    ),
    # Folsom
    '0110': TownDocuments(
        budgets={
            2024: 'town_folsom/2024/2024_Adopted_Budget.pdf',
            2025: Introduced('town_folsom/2025/2025_Introduced_Budget.pdf'),
            2026: 'town_folsom/2026/2026_Adopted_Budget.pdf',
        },
        surplus={
            2025: 'town_folsom/2025/2025_Annual_Financial_Statement.pdf',
        },
        debt_statements={
            2025: 'town_folsom/2025/2025_Annual_Debt_Statement.pdf',
        },
    ),
    # Mullica
    '0117': TownDocuments(
        budgets={
            2024: 'town_mullica/2024/2024_Adopted_Budget.pdf',
            2025: Introduced('town_mullica/2025/2025_Introduced_Budget.pdf'),
            2026: 'town_mullica/2026/2026_Adopted_Budget.pdf',
        },
        surplus={
            2025: 'town_mullica/2025/2025_Annual_Financial_Statement.pdf',
        },
        debt_statements={
            2025: 'town_mullica/2025/2025_Annual_Debt_Statement.pdf',
        },
    ),
    # Weymouth
    '0123': TownDocuments(
        budgets={
            2024: Introduced('town_weymouth/2024/2024_Introduced_Budget.pdf'),
            2025: Introduced('town_weymouth/2025/2025_Introduced_Budget.pdf'),
            2026: 'town_weymouth/2026/2026_Adopted_Budget.pdf',
        },
        surplus={
            2025: 'town_weymouth/2025/2025_Annual_Financial_Statement.pdf',
        },
        debt_statements={
            2025: 'town_weymouth/2025/2025_Annual_Debt_Statement.pdf',
        },
    ),
    # Elmwood Park
    '0211': TownDocuments(
        budgets={
            2026: Introduced('town_elmwood_park/2026/2026_Introduced_Budget.pdf'),
        },
        surplus={
            2024: COPIED_BY_EYE,
        },
        debt_statements={
            2024: COPIED_BY_EYE,
        },
    ),
    # Emerson
    '0214': TownDocuments(
        budgets={
            2024: 'town_emerson/2024/2024_Adopted_Budget.pdf',
            2025: 'town_emerson/2025/2025_Adopted_Budget.xlsm',
            2026: Scan('town_emerson/2026/2026_Adopted_Budget.pdf', turn=270, is_shaded=True, is_reduced=True),
        },
    ),
    # Norwood
    '0241': TownDocuments(
        budgets={
            2024: Scan('town_norwood/2024/2024_Adopted_Budget.pdf', turn=90),
            2025: Introduced('town_norwood/2025/2025_Introduced_Budget.pdf'),
            2026: 'town_norwood/2026/2026_Adopted_Budget.pdf',
        },
        debt_statements={
            2024: 'town_norwood/2024/2024_Annual_Debt_Statement.pdf',
        },
    ),
    # Park Ridge
    '0247': TownDocuments(
        budgets={
            2024: 'saved/88/Park Ridge - 2024 adopted budget.pdf',
            2025: 'saved/88/Park Ridge - 2025 adopted budget.pdf',
            2026: 'saved/88/Park Ridge - 2026 adopted budget.pdf',
        },
        surplus={
            2025: COPIED_BY_EYE,
        },
        debt_statements={
            2025: 'saved/88/Park Ridge - 2025 annual debt statement.pdf',
        },
    ),
    # Teaneck
    '0260': TownDocuments(
        budgets={
            2024: 'town_teaneck/2024/2024_Adopted_Budget.pdf',
            2025: Introduced('town_teaneck/2025/2025_Introduced_Budget.pdf'),
        },
        surplus={
            2025: COPIED_BY_EYE,
        },
        debt_statements={
            2025: 'town_teaneck/2025/2025_Annual_Debt_Statement.pdf',
        },
    ),
    # Burlington Township
    '0306': TownDocuments(
        budgets={
            2024: Introduced('town_burlington_township/2024/2024_Introduced_Budget.pdf'),
            2025: Introduced('town_burlington_township/2025/2025_Introduced_Budget.pdf'),
            2026: 'town_burlington_township/2026/2026_Adopted_Budget.pdf',
        },
        surplus={
            2025: COPIED_BY_EYE,
        },
        debt_statements={
            2025: 'town_burlington_township/2025/2025_Annual_Debt_Statement.pdf',
        },
    ),
    # Cinnaminson
    '0308': TownDocuments(
        budgets={
            2024: 'town_cinnaminson/2024/2024_Adopted_Budget.pdf',
            2025: 'town_cinnaminson/2025/2025_Adopted_Budget.pdf',
            2026: 'town_cinnaminson/2026/2026_Adopted_Budget.pdf',
        },
        surplus={
            2025: 'town_cinnaminson/2025/2025_Annual_Financial_Statement.pdf',
        },
        debt_statements={
            2025: COPIED_BY_EYE,
        },
    ),
    # Delanco
    '0309': TownDocuments(
        budgets={
            2026: 'town_delanco/2026/2026_Adopted_Budget.pdf',
        },
        surplus={
            2025: COPIED_BY_EYE,
        },
        debt_statements={
            2025: COPIED_BY_EYE,
        },
    ),
    # Delran
    '0310': TownDocuments(
        budgets={
            2024: 'town_delran/2024/2024_Adopted_Budget.pdf',
            2025: Introduced('town_delran/2025/2025_Introduced_Budget.pdf'),
            2026: 'town_delran/2026/2026_Adopted_Budget.pdf',
        },
        surplus={
            2025: COPIED_BY_EYE,
        },
        debt_statements={
            2025: 'town_delran/2025/2025_Annual_Debt_Statement.pdf',
        },
    ),
    # Medford Lakes
    '0321': TownDocuments(
        budgets={
            2024: 'town_medford_lakes/2024/2024_Adopted_Budget.pdf',
        },
        surplus={
            2025: COPIED_BY_EYE,
        },
        debt_statements={
            2025: COPIED_BY_EYE,
        },
    ),
    # Clementon
    '0411': TownDocuments(
        budgets={
            2024: 'town_clementon/2024/2024_Adopted_Budget.pdf',
            2026: Introduced('town_clementon/2026/2026_Introduced_Budget.pdf'),
        },
        surplus={
            2025: COPIED_BY_EYE,
        },
        debt_statements={
            2025: COPIED_BY_EYE,
        },
    ),
    # Hi-Nella
    '0419': TownDocuments(
        budgets={
            2026: Introduced('town_hi_nella/2026/2026_Introduced_Budget.pdf'),
        },
    ),
    # Millville
    '0610': TownDocuments(
        budgets={
            2024: 'town_millville/2024/2024_Adopted_Budget.pdf',
            2025: Scan('town_millville/2025/2025_Adopted_Budget.pdf', turn=270, is_shaded=True, is_reduced=True),
            2026: 'town_millville/2026/2026_Adopted_Budget.pdf',
        },
        surplus={
            2024: COPIED_BY_EYE,
        },
        debt_statements={
            2024: 'town_millville/2024/2024_Annual_Debt_Statement.pdf',
        },
    ),
    # North Caldwell
    '0715': TownDocuments(
        budgets={
            2024: 'town_north_caldwell/2024/2024_Adopted_Budget.pdf',
            2025: Introduced('town_north_caldwell/2025/2025_Introduced_Budget.pdf'),
            2026: 'town_north_caldwell/2026/2026_Adopted_Budget.pdf',
        },
        surplus={
            2025: 'town_north_caldwell/2025/2025_Annual_Financial_Statement.pdf',
        },
        debt_statements={
            2025: COPIED_BY_EYE,
        },
    ),
    # Roseland
    '0718': TownDocuments(
        budgets={
            2024: 'town_roseland/2024/2024_Adopted_Budget.pdf',
            2025: Introduced('town_roseland/2025/2025_Introduced_Budget.pdf'),
            2026: 'town_roseland/2026/2026_Adopted_Budget.pdf',
        },
        surplus={
            2025: COPIED_BY_EYE,
        },
        debt_statements={
            2025: COPIED_BY_EYE,
        },
    ),
    # National Park
    '0812': TownDocuments(
        budgets={
            2024: 'town_national_park/2024/2024_Adopted_Budget.pdf',
            2026: 'town_national_park/2026/2026_Adopted_Budget.pdf',
        },
    ),
    # South Harrison
    '0816': TownDocuments(
        budgets={
            2024: 'town_south_harrison/2024/2024_Adopted_Budget.pdf',
            2025: Introduced('town_south_harrison/2025/2025_Introduced_Budget.pdf'),
            2026: 'town_south_harrison/2026/2026_Adopted_Budget.pdf',
        },
        surplus={
            2025: COPIED_BY_EYE,
        },
        debt_statements={
            2025: COPIED_BY_EYE,
        },
    ),
    # Mountainside
    '2010': TownDocuments(
        budgets={
            2024: 'town_mountainside/2024/2024_Adopted_Budget.pdf',
            2025: 'town_mountainside/2025/2025_Adopted_Budget.pdf',
            2026: 'town_mountainside/2026/2026_Adopted_Budget.pdf',
        },
        surplus={
            2025: 'town_mountainside/2025/2025_Annual_Financial_Statement.pdf',
        },
        debt_statements={
            2025: 'town_mountainside/2025/2025_Annual_Debt_Statement.pdf',
        },
    ),
    # Plainfield
    '2012': TownDocuments(
        budgets={
            2024: 'town_plainfield/2024/2024_Adopted_Budget.pdf',
            2025: 'town_plainfield/2025/2025_Adopted_Budget.pdf',
            2026: 'town_plainfield/2026/2026_Adopted_Budget.pdf',
        },
        surplus={
            2025: COPIED_BY_EYE,
        },
        debt_statements={
            2025: 'town_plainfield/2025/2025_Annual_Debt_Statement.pdf',
        },
    ),
    # Winfield
    '2021': TownDocuments(
        budgets={
            2024: 'town_winfield/2024/2024_Adopted_Budget.pdf',
            2025: 'town_winfield/2025/2025_Adopted_Budget.pdf',
        },
    ),
    # Allamuchy
    '2101': TownDocuments(
        budgets={
            2024: Introduced('town_allamuchy/2024/2024_Introduced_Budget.pdf'),
            2025: 'town_allamuchy/2025/2025_Adopted_Budget.pdf',
            2026: 'town_allamuchy/2026/2026_Adopted_Budget.pdf',
        },
        surplus={
            2025: 'town_allamuchy/2025/2025_Annual_Financial_Statement.pdf',
        },
        debt_statements={
            2025: COPIED_BY_EYE,
        },
    ),
    # Hope
    '2111': TownDocuments(
        budgets={
            2024: 'town_hope/2024/2024_Adopted_Budget.pdf',
            2025: 'town_hope/2025/2025_Adopted_Budget.pdf',
            2026: 'town_hope/2026/2026_Adopted_Budget.pdf',
        },
        surplus={
            2025: COPIED_BY_EYE,
        },
        debt_statements={
            2025: COPIED_BY_EYE,
        },
    ),
    # Phillipsburg
    '2119': TownDocuments(
        budgets={
            2024: 'town_phillipsburg/2024/2024_Adopted_Budget.pdf',
            2025: 'town_phillipsburg/2025/2025_Adopted_Budget.pdf',
            2026: Scan('town_phillipsburg/2026/2026_Adopted_Budget.pdf'),
        },
        surplus={
            2024: COPIED_BY_EYE,
        },
        debt_statements={
            2024: 'town_phillipsburg/2024/2024_Annual_Debt_Statement.pdf',
        },
    ),
    # Pohatcong
    '2120': TownDocuments(
        budgets={
            2024: 'town_pohatcong/2024/2024_Adopted_Budget.pdf',
            2025: Scan('town_pohatcong/2025/2025_Adopted_Budget.pdf'),
            2026: Introduced('town_pohatcong/2026/2026_Introduced_Budget.pdf'),
        },
        surplus={
            2024: COPIED_BY_EYE,
        },
        debt_statements={
            2025: 'town_pohatcong/2025/2025_Annual_Debt_Statement.pdf',
        },
    ),
    # Washington Township, in Warren County
    '2122': TownDocuments(
        budgets={
            2024: 'town_washington_warren/2024/2024_Adopted_Budget.pdf',
            2025: 'town_washington_warren/2025/2025_Adopted_Budget.pdf',
            2026: Scan('town_washington_warren/2026/2026_Adopted_Budget.pdf'),
        },
        surplus={
            2025: COPIED_BY_EYE,
        },
        debt_statements={
            2025: COPIED_BY_EYE,
        },
    ),
    # White
    '2123': TownDocuments(
        budgets={
            2024: 'town_white/2024/2024_Adopted_Budget.pdf',
            2025: 'town_white/2025/2025_Adopted_Budget.pdf',
            2026: 'town_white/2026/2026_Adopted_Budget.pdf',
        },
        surplus={
            2025: COPIED_BY_EYE,
        },
        debt_statements={
            2025: COPIED_BY_EYE,
        },
    ),
    # Watchung
    '1821': TownDocuments(
        budgets={
            2024: 'saved/84/Watchung - 2024 adopted budget.pdf',
            2025: 'saved/84/Watchung - 2025 adopted budget.pdf',
            2026: 'saved/84/Watchung - 2026 adopted budget.pdf',
        },
        surplus={
            2025: COPIED_BY_EYE,
        },
        debt_statements={
            2025: 'saved/84/Watchung - 2025 annual debt statement.pdf',
        },
    ),
    # Tuckerton
    '1532': TownDocuments(
        budgets={
            2024: 'saved/84/Tuckerton - 2024 adopted budget.pdf',
            2025: 'saved/84/Tuckerton - 2025 adopted budget.pdf',
            2026: 'saved/84/Tuckerton - 2026 adopted budget.pdf',
        },
        surplus={
            2025: COPIED_BY_EYE,
        },
        debt_statements={
            2025: 'saved/84/Tuckerton - 2025 annual debt statement.pdf',
        },
    ),
    # Atlantic City
    '0102': TownDocuments(
        budgets={
            2024: 'town_atlantic_city/2024/2024_Adopted_Budget.pdf',
            2025: Scan('town_atlantic_city/2025/2025_Adopted_Budget.pdf'),
            2026: 'town_atlantic_city/2026/2026_Adopted_Budget.pdf',
        },
        surplus={
            2025: COPIED_BY_EYE,
        },
        debt_statements={
            2025: 'town_atlantic_city/2025/2025_Annual_Debt_Statement.pdf',
        },
    ),
    # Longport
    '0115': TownDocuments(
        budgets={
            2024: 'town_longport/2024/2024_Adopted_Budget.pdf',
            2025: CopiedBudget('town_longport/2025/2025_Adopted_Budget.pdf'),
            2026: 'town_longport/2026/2026_Adopted_Budget.pdf',
        },
        surplus={
            2025: 'town_longport/2025/2025_Annual_Financial_Statement.pdf',
        },
        debt_statements={
            2024: 'town_longport/2024/2024_Annual_Debt_Statement.pdf',
            2025: 'town_longport/2025/2025_Annual_Debt_Statement.pdf',
        },
    ),
    # Woolwich
    '0824': TownDocuments(
        budgets={
            2024: Introduced('town_woolwich/2024/2024_Introduced_Budget.pdf'),
            2025: Introduced('town_woolwich/2025/2025_Introduced_Budget.pdf'),
            2026: Introduced('town_woolwich/2026/2026_Introduced_Budget.pdf'),
        },
        surplus={
            2024: 'town_woolwich/2024/2024_Annual_Financial_Statement.pdf',
            2025: COPIED_BY_EYE,
        },
        debt_statements={
            2024: 'town_woolwich/2024/2024_Annual_Debt_Statement.pdf',
            2025: COPIED_BY_EYE,
        },
    ),
    # Flemington
    '1009': TownDocuments(
        budgets={
            2024: 'town_flemington/2024/2024_Adopted_Budget.pdf',
        },
        debt_statements={
            2024: 'town_flemington/2024/2024_Annual_Debt_Statement.pdf',
        },
    ),
    # Hampton
    '1013': TownDocuments(
        budgets={
            2024: 'town_hampton/2024/2024_Adopted_Budget.pdf',
        },
    ),
    # Union Township, in Hunterdon County
    '1025': TownDocuments(
        budgets={
            2024: Scan('town_union_hunterdon/2024/2024_Adopted_Budget.pdf', turn=270, is_reduced=True),
            2025: 'town_union_hunterdon/2025/2025_Adopted_Budget.xlsm',
            2026: 'town_union_hunterdon/2026/2026_Adopted_Budget.pdf',
        },
        surplus={
            2025: COPIED_BY_EYE,
        },
        debt_statements={
            2024: 'town_union_hunterdon/2024/2024_Annual_Debt_Statement.pdf',
            2025: COPIED_BY_EYE,
        },
    ),
    # West Amwell
    '1026': TownDocuments(
        budgets={
            2024: Scan('town_west_amwell/2024/2024_Adopted_Budget.pdf'),
            2025: 'town_west_amwell/2025/2025_Adopted_Budget.pdf',
            2026: 'town_west_amwell/2026/2026_Adopted_Budget.pdf',
        },
        surplus={
            2025: COPIED_BY_EYE,
        },
        debt_statements={
            2025: COPIED_BY_EYE,
        },
    ),
    # Robbinsville
    '1112': TownDocuments(
        budgets={
            2026: 'town_robbinsville/2026/2026_Adopted_Budget.pdf',
        },
        surplus={
            2025: 'town_robbinsville/2025/2025_Annual_Financial_Statement.pdf',
        },
        debt_statements={
            2025: 'town_robbinsville/2025/2025_Annual_Debt_Statement.pdf',
        },
    ),
    # Highlands
    '1317': TownDocuments(
        budgets={
            2024: Scan('town_highlands/2024/2024_Adopted_Budget.pdf'),
            2025: Introduced(Scan('town_highlands/2025/2025_Introduced_Budget.pdf')),
            2026: Scan('town_highlands/2026/2026_Adopted_Budget.pdf'),
        },
        surplus={
            2025: COPIED_BY_EYE,
        },
        debt_statements={
            2025: COPIED_BY_EYE,
        },
    ),
    # Keansburg
    '1321': TownDocuments(
        budgets={
            2024: Scan('town_keansburg/2024/2024_Adopted_Budget.pdf'),
            2025: Introduced(Scan('town_keansburg/2025/2025_Introduced_Budget.pdf')),
        },
        surplus={
            2025: COPIED_BY_EYE,
        },
        debt_statements={
            2025: COPIED_BY_EYE,
        },
    ),
    # Dover
    '1409': TownDocuments(
        budgets={
            2024: 'town_dover/2024/2024_Adopted_Budget.pdf',
            2025: Introduced('town_dover/2025/2025_Introduced_Budget.pdf'),
        },
        surplus={
            2025: COPIED_BY_EYE,
        },
        debt_statements={
            2025: 'town_dover/2025/2025_Annual_Debt_Statement.pdf',
        },
    ),
    # Mendham Borough
    '1418': TownDocuments(
        budgets={
            2024: 'town_mendham_borough/2024/2024_Adopted_Budget.pdf',
            2025: 'town_mendham_borough/2025/2025_Adopted_Budget.pdf',
            2026: Scan('town_mendham_borough/2026/2026_Adopted_Budget.pdf'),
        },
        surplus={
            2025: COPIED_BY_EYE,
        },
        debt_statements={
            2025: COPIED_BY_EYE,
        },
    ),
    # Morris Plains
    '1423': TownDocuments(
        budgets={
            2024: CopiedBudget('town_morris_plains/2024/2024_Adopted_Budget.pdf'),
            2025: 'town_morris_plains/2025/2025_Adopted_Budget.pdf',
            2026: Introduced('town_morris_plains/2026/2026_Introduced_Budget.pdf'),
        },
        surplus={
            2025: COPIED_BY_EYE,
        },
        debt_statements={
            2025: COPIED_BY_EYE,
        },
    ),
    # Wharton
    '1439': TownDocuments(
        budgets={
            2024: 'town_wharton/2024/2024_Adopted_Budget.pdf',
            2025: Introduced('town_wharton/2025/2025_Introduced_Budget.pdf'),
            2026: Introduced('town_wharton/2026/2026_Introduced_Budget.pdf'),
        },
        surplus={
            2024: 'town_wharton/2024/2024_Annual_Financial_Statement.pdf',
            2025: COPIED_BY_EYE,
        },
        debt_statements={
            2024: 'town_wharton/2024/2024_Annual_Debt_Statement.pdf',
            2025: 'town_wharton/2025/2025_Annual_Debt_Statement.pdf',
        },
    ),
    # Barnegat
    '1533': TownDocuments(
        budgets={
            2024: Scan('town_barnegat/2024/2024_Adopted_Budget.pdf', is_reduced=True),
            2025: 'town_barnegat/2025/2025_Adopted_Budget.pdf',
            2026: 'town_barnegat/2026/2026_Adopted_Budget.pdf',
        },
        surplus={
            2025: COPIED_BY_EYE,
        },
        debt_statements={
            2025: COPIED_BY_EYE,
        },
    ),
    # Haledon
    '1603': TownDocuments(
        budgets={
            2026: 'town_haledon/2026/2026_Adopted_Budget.pdf',
        },
        surplus={
            2024: COPIED_BY_EYE,
        },
        debt_statements={
            2024: COPIED_BY_EYE,
        },
    ),
    # Totowa
    '1612': TownDocuments(
        budgets={
            2024: 'town_totowa/2024/2024_Adopted_Budget.pdf',
            2025: 'town_totowa/2025/2025_Adopted_Budget.pdf',
            2026: 'town_totowa/2026/2026_Adopted_Budget.pdf',
        },
        surplus={
            2025: COPIED_BY_EYE,
        },
        debt_statements={
            2025: COPIED_BY_EYE,
        },
    ),
    # Wayne
    '1614': TownDocuments(
        budgets={
            2024: 'town_wayne/2024/2024_Adopted_Budget.pdf',
            2025: 'town_wayne/2025/2025_Adopted_Budget.pdf',
            2026: 'town_wayne/2026/2026_Adopted_Budget.pdf',
        },
        debt_statements={
            2025: 'town_wayne/2025/2025_Annual_Debt_Statement.pdf',
        },
    ),
    # Elsinboro
    '1703': TownDocuments(
        budgets={
            2024: 'town_elsinboro/2024/2024_Adopted_Budget.pdf',
            2025: Introduced('town_elsinboro/2025/2025_Introduced_Budget.pdf'),
            2026: Introduced('town_elsinboro/2026/2026_Introduced_Budget.pdf'),
        },
        surplus={
            2025: COPIED_BY_EYE,
        },
        debt_statements={
            2025: COPIED_BY_EYE,
        },
    ),
    # Bernards
    '1802': TownDocuments(
        budgets={
            2024: Introduced('town_bernards/2024/2024_Introduced_Budget.pdf'),
            2025: Introduced('town_bernards/2025/2025_Introduced_Budget.pdf'),
        },
        debt_statements={
            2025: 'town_bernards/2025/2025_Annual_Debt_Statement.pdf',
        },
    ),
    # Lafayette
    '1913': TownDocuments(
        budgets={
            2024: 'town_lafayette/2024/2024_Adopted_Budget.pdf',
        },
        surplus={
            2025: 'town_lafayette/2025/2025_Annual_Financial_Statement.pdf',
        },
        debt_statements={
            2025: 'town_lafayette/2025/2025_Annual_Debt_Statement.pdf',
        },
    ),
    # Stillwater
    '1920': TownDocuments(
        budgets={
            2024: Introduced('town_stillwater/2024/2024_Introduced_Budget.pdf'),
            2025: Introduced('town_stillwater/2025/2025_Introduced_Budget.pdf'),
            2026: Scan('town_stillwater/2026/2026_Adopted_Budget.pdf', is_reduced=True),
        },
        surplus={
            2025: COPIED_BY_EYE,
        },
        debt_statements={
            2025: COPIED_BY_EYE,
        },
    ),
    # Springfield, in Union County
    '2017': TownDocuments(
        budgets={
            2024: Scan('town_springfield_union/2024/2024_Adopted_Budget.pdf', turn=270, is_reduced=True),
            2025: 'town_springfield_union/2025/2025_Adopted_Budget.pdf',
            2026: CopiedBudget('town_springfield_union/2026/2026_Adopted_Budget.pdf'),
        },
        surplus={
            2025: 'town_springfield_union/2025/2025_Annual_Financial_Statement.pdf',
        },
        debt_statements={
            2025: 'town_springfield_union/2025/2025_Annual_Debt_Statement.pdf',
        },
    ),
    # Alpha
    '2102': TownDocuments(
        budgets={
            2026: 'town_alpha/2026/2026_Adopted_Budget.pdf',
        },
    ),
    # Hardwick
    '2109': TownDocuments(
        budgets={
            2024: 'town_hardwick/2024/2024_Adopted_Budget.pdf',
            2026: 'town_hardwick/2026/2026_Adopted_Budget.pdf',
        },
    ),
    # Harmony
    '2110': TownDocuments(
        budgets={
            2025: Introduced('town_harmony/2025/2025_Introduced_Budget.pdf'),
        },
        surplus={
            2025: COPIED_BY_EYE,
        },
        debt_statements={
            2025: COPIED_BY_EYE,
        },
    ),
    # Independence
    '2112': TownDocuments(
        budgets={
            2024: 'town_independence/2024/2024_Adopted_Budget.pdf',
            2025: Introduced('town_independence/2025/2025_Introduced_Budget.pdf'),
            2026: 'town_independence/2026/2026_Adopted_Budget.pdf',
        },
        surplus={
            2024: 'town_independence/2024/2024_Annual_Financial_Statement.pdf',
        },
    ),
    # Buena Vista Township
    '0105': TownDocuments(
        budgets={
            2024: 'town_buena_vista_township/2024/2024_Adopted_Budget.pdf',
            2025: 'town_buena_vista_township/2025/2025_Adopted_Budget.pdf',
            2026: 'town_buena_vista_township/2026/2026_Adopted_Budget.pdf',
        },
        surplus={
            2025: 'town_buena_vista_township/2025/2025_Annual_Financial_Statement.pdf',
        },
        debt_statements={
            2025: 'town_buena_vista_township/2025/2025_Annual_Debt_Statement.pdf',
        },
    ),
    # Hamilton Atlantic
    '0112': TownDocuments(),
    # Hammonton
    '0113': TownDocuments(
        budgets={
            2024: Scan('town_hammonton/2024/2024_Adopted_Budget.pdf'),
            2025: Scan('town_hammonton/2025/2025_Adopted_Budget.pdf', is_shaded=True),
            2026: Scan('town_hammonton/2026/2026_Adopted_Budget.pdf', is_shaded=True),
        },
        surplus={
            2025: COPIED_BY_EYE,
        },
        debt_statements={
            2025: COPIED_BY_EYE,
        },
    ),
    # Bergenfield
    '0203': TownDocuments(
        budgets={
            2024: 'town_bergenfield/2024/2024_Adopted_Budget.pdf',
            2025: CopiedBudget('town_bergenfield/2025/2025_Adopted_Budget.pdf'),
            2026: CopiedBudget('town_bergenfield/2026/2026_Adopted_Budget.pdf'),
        },
        surplus={
            2025: COPIED_BY_EYE,
        },
        debt_statements={
            2025: COPIED_BY_EYE,
        },
    ),
    # East Rutherford
    '0212': TownDocuments(
        budgets={
            2024: Scan('town_east_rutherford/2024/2024_Adopted_Budget.pdf'),
            2025: Scan('town_east_rutherford/2025/2025_Adopted_Budget.pdf'),
            2026: 'town_east_rutherford/2026/2026_Adopted_Budget.pdf',
        },
        surplus={
            2025: COPIED_BY_EYE,
        },
        debt_statements={
            2025: 'town_east_rutherford/2025/2025_Annual_Debt_Statement.pdf',
        },
    ),
    # Fair Lawn
    '0217': TownDocuments(
        budgets={
            2024: Scan('town_fair_lawn/2024/2024_Adopted_Budget.pdf', turn=90, is_reduced=True),
            2025: Scan('town_fair_lawn/2025/2025_Adopted_Budget.pdf'),
            2026: 'town_fair_lawn/2026/2026_Adopted_Budget.pdf',
        },
        surplus={
            2025: COPIED_BY_EYE,
        },
        debt_statements={
            2025: COPIED_BY_EYE,
        },
    ),
    # Hackensack
    '0223': TownDocuments(
        budgets={
            2025: Scan('town_hackensack/2025/2025_Adopted_Budget.pdf'),
            2026: Scan('town_hackensack/2026/2026_Adopted_Budget.pdf'),
        },
        surplus={
            2025: COPIED_BY_EYE,
        },
        debt_statements={
            2025: COPIED_BY_EYE,
        },
    ),
    # Hillsdale
    '0227': TownDocuments(
        budgets={
            2024: 'town_hillsdale/2024/2024_Adopted_Budget.pdf',
            2025: Scan('town_hillsdale/2025/2025_Adopted_Budget.pdf'),
            2026: 'town_hillsdale/2026/2026_Adopted_Budget.pdf',
        },
        surplus={
            2025: COPIED_BY_EYE,
        },
        debt_statements={
            2025: COPIED_BY_EYE,
        },
    ),
    # Ho Ho Kus
    '0228': TownDocuments(
        budgets={
            2024: Scan('town_ho_ho_kus/2024/2024_Adopted_Budget.pdf', is_reduced=True),
            2025: Scan('town_ho_ho_kus/2025/2025_Adopted_Budget.pdf', turn=90, is_reduced=True),
            2026: 'town_ho_ho_kus/2026/2026_Adopted_Budget.pdf',
        },
        surplus={
            2025: 'town_ho_ho_kus/2025/2025_Annual_Financial_Statement.pdf',
        },
        debt_statements={
            2025: 'town_ho_ho_kus/2025/2025_Annual_Debt_Statement.pdf',
        },
    ),
    # Maywood
    '0234': TownDocuments(
        budgets={
            2024: Scan('town_maywood/2024/2024_Adopted_Budget.pdf'),
            2025: Scan('town_maywood/2025/2025_Adopted_Budget.pdf'),
            2026: 'town_maywood/2026/2026_Adopted_Budget.pdf',
        },
        surplus={
            2025: COPIED_BY_EYE,
        },
        debt_statements={
            2025: COPIED_BY_EYE,
        },
    ),
    # New Milford
    '0238': TownDocuments(
        budgets={
            2024: Scan('town_new_milford/2024/2024_Adopted_Budget.pdf'),
            2025: 'town_new_milford/2025/2025_Adopted_Budget.pdf',
            2026: 'town_new_milford/2026/2026_Adopted_Budget.pdf',
        },
        surplus={
            2025: COPIED_BY_EYE,
        },
        debt_statements={
            2025: 'town_new_milford/2025/2025_Annual_Debt_Statement.pdf',
        },
    ),
    # North Arlington
    '0239': TownDocuments(
        budgets={
            2024: Scan('town_north_arlington/2024/2024_Adopted_Budget.pdf', is_reduced=True),
            2025: Scan('town_north_arlington/2025/2025_Adopted_Budget.pdf'),
            2026: 'town_north_arlington/2026/2026_Adopted_Budget.pdf',
        },
        surplus={
            2025: 'town_north_arlington/2025/2025_Annual_Financial_Statement.pdf',
        },
        debt_statements={
            2025: COPIED_BY_EYE,
        },
    ),
    # Oakland
    '0242': TownDocuments(
        budgets={
            2024: 'town_oakland/2024/2024_Adopted_Budget.pdf',
            2025: Scan('town_oakland/2025/2025_Adopted_Budget.pdf', repeated_pages=(34, *range(77, 117))),
            2026: Scan('town_oakland/2026/2026_Adopted_Budget.pdf'),
        },
        surplus={
            2025: COPIED_BY_EYE,
        },
        debt_statements={
            2025: COPIED_BY_EYE,
        },
    ),
    # Oradell
    '0244': TownDocuments(
        budgets={
            2024: CopiedBudget('town_oradell/2024/2024_Adopted_Budget.pdf'),
            2025: CopiedBudget('town_oradell/2025/2025_Adopted_Budget.pdf'),
            2026: CopiedBudget('town_oradell/2026/2026_Adopted_Budget.pdf'),
        },
        surplus={
            2025: COPIED_BY_EYE,
        },
        debt_statements={
            2025: COPIED_BY_EYE,
        },
    ),
    # Upper Saddle River
    '0263': TownDocuments(
        budgets={
            2024: 'town_upper_saddle_river/2024/2024_Adopted_Budget.pdf',
            2025: Scan('town_upper_saddle_river/2025/2025_Adopted_Budget.pdf'),
            2026: Scan('town_upper_saddle_river/2026/2026_Adopted_Budget.pdf'),
        },
        surplus={
            2025: COPIED_BY_EYE,
        },
        debt_statements={
            2025: 'town_upper_saddle_river/2025/2025_Annual_Debt_Statement.pdf',
        },
    ),
    # Waldwick
    '0264': TownDocuments(
        budgets={
            2024: 'town_waldwick/2024/2024_Adopted_Budget.pdf',
            2025: CopiedBudget('town_waldwick/2025/2025_Adopted_Budget.pdf'),
            2026: CopiedBudget('town_waldwick/2026/2026_Adopted_Budget.pdf'),
        },
        surplus={
            2025: 'town_waldwick/2025/2025_Annual_Financial_Statement.pdf',
        },
        debt_statements={
            2025: COPIED_BY_EYE,
        },
    ),
    # Wood Ridge
    '0269': TownDocuments(
        budgets={
            2024: CopiedBudget('town_wood_ridge/2024/2024_Adopted_Budget.pdf'),
            2025: CopiedBudget('town_wood_ridge/2025/2025_Adopted_Budget.pdf'),
            2026: 'town_wood_ridge/2026/2026_Adopted_Budget.pdf',
        },
        surplus={
            2025: COPIED_BY_EYE,
        },
        debt_statements={
            2025: COPIED_BY_EYE,
        },
    ),
    # Wyckoff
    '0270': TownDocuments(
        budgets={
            2025: Scan('town_wyckoff/2025/2025_Adopted_Budget.pdf', is_reduced=True),
            2026: 'town_wyckoff/2026/2026_Adopted_Budget.pdf',
        },
        surplus={
            2025: 'town_wyckoff/2025/2025_Annual_Financial_Statement.pdf',
        },
        debt_statements={
            2025: 'town_wyckoff/2025/2025_Annual_Debt_Statement.pdf',
        },
    ),
    # Bordentown City
    '0303': TownDocuments(),
    # Washington Burlington
    '0336': TownDocuments(
        budgets={
            2024: 'town_washington_burlington/2024/2024_Adopted_Budget.pdf',
            2025: Scan('town_washington_burlington/2025/2025_Adopted_Budget.pdf', turn=90),
            2026: Scan('town_washington_burlington/2026/2026_Adopted_Budget.pdf'),
        },
        surplus={
            2025: 'town_washington_burlington/2025/2025_Annual_Financial_Statement.pdf',
        },
        debt_statements={
            2025: COPIED_BY_EYE,
        },
    ),
    # Wrightstown
    '0340': TownDocuments(
        budgets={
            2024: 'town_wrightstown/2024/2024_Adopted_Budget.pdf',
            2025: CopiedBudget('town_wrightstown/2025/2025_Adopted_Budget.pdf'),
            2026: 'town_wrightstown/2026/2026_Adopted_Budget.pdf',
        },
    ),
    # North Wildwood
    '0507': TownDocuments(
        budgets={
            2025: Scan('town_north_wildwood/2025/2025_Adopted_Budget.pdf'),
            2026: 'town_north_wildwood/2026/2026_Adopted_Budget.pdf',
        },
        surplus={
            2025: 'town_north_wildwood/2025/2025_Annual_Financial_Statement.pdf',
        },
        debt_statements={
            2025: 'town_north_wildwood/2025/2025_Annual_Debt_Statement.pdf',
        },
    ),
    # Sea Isle City
    '0509': TownDocuments(
        budgets={
            2024: 'town_sea_isle_city/2024/2024_Adopted_Budget.pdf',
            2025: Scan('town_sea_isle_city/2025/2025_Adopted_Budget.pdf'),
            2026: 'town_sea_isle_city/2026/2026_Adopted_Budget.pdf',
        },
        surplus={
            2025: COPIED_BY_EYE,
        },
        debt_statements={
            2025: COPIED_BY_EYE,
        },
    ),
    # Stone Harbor
    '0510': TownDocuments(
        budgets={
            2024: 'town_stone_harbor/2024/2024_Adopted_Budget.pdf',
            2025: Scan('town_stone_harbor/2025/2025_Adopted_Budget.pdf'),
            2026: 'town_stone_harbor/2026/2026_Adopted_Budget.pdf',
        },
        surplus={
            2025: COPIED_BY_EYE,
        },
        debt_statements={
            2025: COPIED_BY_EYE,
        },
    ),
    # East Newark
    '0902': TownDocuments(
        budgets={
            2024: 'town_east_newark/2024/2024_Adopted_Budget.pdf',
            2025: Scan('town_east_newark/2025/2025_Adopted_Budget.pdf'),
            2026: Introduced('town_east_newark/2026/2026_Introduced_Budget.pdf'),
        },
        surplus={
            2025: COPIED_BY_EYE,
        },
        debt_statements={
            2025: COPIED_BY_EYE,
        },
    ),
    # Allenhurst
    '1301': TownDocuments(
        budgets={
            2024: Scan('town_allenhurst/2024/2024_Adopted_Budget.pdf'),
            2025: Introduced(Scan('town_allenhurst/2025/2025_Introduced_Budget.pdf', turn=90)),
            2026: 'town_allenhurst/2026/2026_Adopted_Budget.pdf',
        },
        surplus={
            2025: COPIED_BY_EYE,
        },
        debt_statements={
            2025: 'town_allenhurst/2025/2025_Annual_Debt_Statement.pdf',
        },
    ),
    # Asbury Park
    '1303': TownDocuments(
        budgets={
            2025: Scan('town_asbury_park/2025/2025_Adopted_Budget.pdf'),
            2026: Scan('town_asbury_park/2026/2026_Adopted_Budget.pdf'),
        },
        surplus={
            2025: COPIED_BY_EYE,
        },
        debt_statements={
            2025: COPIED_BY_EYE,
        },
    ),
    # Sea Bright
    '1343': TownDocuments(
        budgets={
            2024: Scan('town_sea_bright/2024/2024_Adopted_Budget.pdf', turn=90),
            2025: Scan('town_sea_bright/2025/2025_Adopted_Budget.pdf'),
            2026: 'town_sea_bright/2026/2026_Adopted_Budget.pdf',
        },
        surplus={
            2025: COPIED_BY_EYE,
        },
        debt_statements={
            2025: COPIED_BY_EYE,
        },
    ),
    # Chester Township
    '1407': TownDocuments(
        budgets={
            2024: 'town_chester_township/2024/2024_Adopted_Budget.pdf',
            2025: 'town_chester_township/2025/2025_Adopted_Budget.pdf',
            2026: 'town_chester_township/2026/2026_Adopted_Budget.pdf',
        },
        surplus={
            2025: 'town_chester_township/2025/2025_Annual_Financial_Statement.pdf',
        },
        debt_statements={
            2025: 'town_chester_township/2025/2025_Annual_Debt_Statement.pdf',
        },
    ),
    # Mountain Lakes
    '1425': TownDocuments(
        budgets={
            2024: Scan('town_mountain_lakes/2024/2024_Adopted_Budget.pdf'),
            2025: Scan('town_mountain_lakes/2025/2025_Adopted_Budget.pdf'),
            2026: 'town_mountain_lakes/2026/2026_Adopted_Budget.pdf',
        },
        surplus={
            2025: COPIED_BY_EYE,
        },
        debt_statements={
            2025: 'town_mountain_lakes/2025/2025_Annual_Debt_Statement.pdf',
        },
    ),
    # Bordentown Township
    '0304': TownDocuments(
        budgets={
            2026: Introduced('town_bordentown_township/2026/2026_Introduced_Budget.pdf'),
        },
    ),
    # Hainesport
    '0316': TownDocuments(
        budgets={
            2024: 'town_hainesport/2024/2024_Adopted_Budget.pdf',
            2025: Scan('town_hainesport/2025/2025_Adopted_Budget.pdf', is_shaded=True, is_reduced=True),
            2026: 'town_hainesport/2026/2026_Adopted_Budget.pdf',
        },
        debt_statements={
            2025: COPIED_BY_EYE,
        },
        surplus={
            2025: COPIED_BY_EYE,
        },
    ),
    # Pemberton Township
    '0329': TownDocuments(
        budgets={
            2024: 'town_pemberton_township/2024/2024_Adopted_Budget.pdf',
            2025: 'town_pemberton_township/2025/2025_Adopted_Budget.pdf',
            2026: Scan('town_pemberton_township/2026/2026_Adopted_Budget.pdf', is_shaded=True, is_reduced=True),
        },
        surplus={
            2025: 'town_pemberton_township/2025/2025_Annual_Financial_Statement.pdf',
        },
        debt_statements={
            2025: 'town_pemberton_township/2025/2025_Annual_Debt_Statement.pdf',
        },
    ),
    # Riverside
    '0330': TownDocuments(
        budgets={
            2024: Introduced('town_riverside/2024/2024_Introduced_Budget.pdf'),
            2025: Scan('town_riverside/2025/2025_Adopted_Budget.pdf', turn=270, is_reduced=True),
            2026: 'town_riverside/2026/2026_Adopted_Budget.pdf',
        },
        surplus={
            2025: COPIED_BY_EYE,
        },
        debt_statements={
            2025: COPIED_BY_EYE,
        },
    ),
    # Riverton
    '0331': TownDocuments(
        budgets={
            2024: 'town_riverton/2024/2024_Adopted_Budget.pdf',
            2025: Scan('town_riverton/2025/2025_Adopted_Budget.pdf', is_shaded=True, is_reduced=True),
            2026: 'town_riverton/2026/2026_Adopted_Budget.pdf',
        },
        surplus={
            2025: COPIED_BY_EYE,
        },
        debt_statements={
            2025: COPIED_BY_EYE,
        },
    ),
    # Tabernacle
    '0335': TownDocuments(
        budgets={
            2024: 'town_tabernacle/2024/2024_Adopted_Budget.pdf',
            2025: Scan('town_tabernacle/2025/2025_Adopted_Budget.pdf'),
            2026: 'town_tabernacle/2026/2026_Adopted_Budget.pdf',
        },
        surplus={
            2025: COPIED_BY_EYE,
        },
        debt_statements={
            2025: COPIED_BY_EYE,
        },
    ),
    # Bellmawr
    '0404': TownDocuments(
        budgets={
            2024: 'town_bellmawr/2024/2024_Adopted_Budget.pdf',
            2025: 'town_bellmawr/2025/2025_Adopted_Budget.pdf',
            2026: Scan('town_bellmawr/2026/2026_Adopted_Budget.pdf', is_shaded=True, is_reduced=True),
        },
        surplus={
            2024: COPIED_BY_EYE,
        },
        debt_statements={
            2024: COPIED_BY_EYE,
        },
    ),
    # Brooklawn
    '0407': TownDocuments(
        budgets={
            2026: Introduced('town_brooklawn/2026/2026_Introduced_Budget.xlsx'),
        },
    ),
    # Pine Hill
    '0428': TownDocuments(
        budgets={
            2024: 'town_pine_hill/2024/2024_Adopted_Budget.pdf',
            2025: Scan('town_pine_hill/2025/2025_Adopted_Budget.pdf'),
            2026: Scan('town_pine_hill/2026/2026_Adopted_Budget.pdf'),
        },
        surplus={
            2025: COPIED_BY_EYE,
        },
        debt_statements={
            2025: COPIED_BY_EYE,
        },
    ),
    # Stratford
    '0432': TownDocuments(
        budgets={
            2024: 'town_stratford/2024/2024_Adopted_Budget.pdf',
            2025: 'town_stratford/2025/2025_Adopted_Budget.pdf',
            2026: 'town_stratford/2026/2026_Adopted_Budget.pdf',
        },
        surplus={
            2025: 'town_stratford/2025/2025_Annual_Financial_Statement.pdf',
        },
        debt_statements={
            2025: COPIED_BY_EYE,
        },
    ),
    # Fairfield Essex
    '0707': TownDocuments(
        budgets={
            2024: 'town_fairfield_essex/2024/2024_Adopted_Budget.pdf',
        },
        surplus={
            2024: COPIED_BY_EYE,
        },
        debt_statements={
            2024: COPIED_BY_EYE,
        },
    ),
    # Glassboro
    '0806': TownDocuments(
        budgets={
            2024: 'town_glassboro/2024/2024_Adopted_Budget.pdf',
            2025: 'town_glassboro/2025/2025_Adopted_Budget.pdf',
            2026: Introduced('town_glassboro/2026/2026_Introduced_Budget.pdf'),
        },
        debt_statements={
            2025: 'town_glassboro/2025/2025_Annual_Debt_Statement.pdf',
        },
        surplus={
            2025: COPIED_BY_EYE,
        },
    ),
    # Mantua
    '0810': TownDocuments(
        budgets={
            2024: 'town_mantua/2024/2024_Adopted_Budget.pdf',
            2025: Scan('town_mantua/2025/2025_Adopted_Budget.pdf', is_shaded=True, turn=90, is_reduced=True),
            2026: 'town_mantua/2026/2026_Adopted_Budget.pdf',
        },
        debt_statements={
            2025: 'town_mantua/2025/2025_Annual_Debt_Statement.pdf',
        },
        surplus={
            2025: COPIED_BY_EYE,
        },
    ),
    # Newfield
    '0813': TownDocuments(
        budgets={
            2024: Scan('town_newfield/2024/2024_Adopted_Budget.pdf'),
            2025: Scan('town_newfield/2025/2025_Adopted_Budget.pdf', is_shaded=True),
            2026: Scan('town_newfield/2026/2026_Adopted_Budget.pdf', is_shaded=True),
        },
    ),
    # Wenonah
    '0819': TownDocuments(
        budgets={
            2024: Scan('town_wenonah/2024/2024_Adopted_Budget.pdf'),
            2025: Scan('town_wenonah/2025/2025_Adopted_Budget.pdf', is_shaded=True),
            2026: Scan('town_wenonah/2026/2026_Adopted_Budget.pdf', is_shaded=True),
        },
        debt_statements={
            2024: 'town_wenonah/2024/2024_Annual_Debt_Statement.pdf',
        },
        surplus={
            2024: COPIED_BY_EYE,
        },
    ),
    # North Bergen
    '0908': TownDocuments(
        budgets={
            2024: Scan('town_north_bergen/2024/2024_Adopted_Budget.pdf'),
            2025: Scan('town_north_bergen/2025/2025_Adopted_Budget.pdf', turn=270),
            2026: Scan('town_north_bergen/2026/2026_Adopted_Budget.pdf'),
        },
        surplus={
            2025: 'town_north_bergen/2025/2025_Annual_Financial_Statement.pdf',
        },
        debt_statements={
            2025: COPIED_BY_EYE,
        },
    ),
    # Bethlehem
    '1002': TownDocuments(
        budgets={
            2024: Scan('town_bethlehem/2024/2024_Adopted_Budget.pdf'),
            2025: Scan('town_bethlehem/2025/2025_Adopted_Budget.pdf'),
            2026: Scan('town_bethlehem/2026/2026_Adopted_Budget.pdf'),
        },
        surplus={
            2024: COPIED_BY_EYE,
        },
        debt_statements={
            2024: COPIED_BY_EYE,
        },
    ),
    # Clinton Town
    '1005': TownDocuments(
        budgets={
            2024: 'town_clinton_town/2024/2024_Adopted_Budget.pdf',
            2025: Scan('town_clinton_town/2025/2025_Adopted_Budget.pdf', turn=270, is_shaded=True, is_reduced=True),
            2026: 'town_clinton_town/2026/2026_Adopted_Budget.pdf',
        },
        surplus={
            2025: COPIED_BY_EYE,
        },
        debt_statements={
            2025: COPIED_BY_EYE,
        },
    ),
    # Lebanon Borough
    '1018': TownDocuments(
        budgets={
            2024: Scan('town_lebanon_borough/2024/2024_Adopted_Budget.pdf', is_reduced=True),
            2025: Scan('town_lebanon_borough/2025/2025_Adopted_Budget.pdf', turn=270, is_reduced=True),
            2026: Scan('town_lebanon_borough/2026/2026_Adopted_Budget.pdf', is_shaded=True, is_reduced=True),
        },
        surplus={
            2025: COPIED_BY_EYE,
        },
        debt_statements={
            2025: COPIED_BY_EYE,
        },
    ),
    # Hightstown
    '1104': TownDocuments(
        budgets={
            2025: Scan('town_hightstown/2025/2025_Adopted_Budget.pdf', turn=270, is_shaded=True, is_reduced=True),
            2026: Introduced('town_hightstown/2026/2026_Introduced_Budget.pdf'),
        },
        surplus={
            2025: 'town_hightstown/2025/2025_Annual_Financial_Statement.pdf',
        },
        debt_statements={
            2025: 'town_hightstown/2025/2025_Annual_Debt_Statement.pdf',
        },
    ),
    # Hopewell Mercer
    '1106': TownDocuments(
        budgets={
            2024: 'town_hopewell_mercer/2024/2024_Adopted_Budget.pdf',
            2025: 'town_hopewell_mercer/2025/2025_Adopted_Budget.pdf',
            2026: Scan('town_hopewell_mercer/2026/2026_Adopted_Budget.pdf', is_reduced=True),
        },
        surplus={
            2025: 'town_hopewell_mercer/2025/2025_Annual_Financial_Statement.pdf',
        },
        debt_statements={
            2025: 'town_hopewell_mercer/2025/2025_Annual_Debt_Statement.pdf',
        },
    ),
    # Allentown
    '1302': TownDocuments(
        budgets={
            2024: 'town_allentown/2024/2024_Adopted_Budget.pdf',
            2025: Scan('town_allentown/2025/2025_Adopted_Budget.pdf'),
        },
        surplus={
            2025: 'town_allentown/2025/2025_Annual_Financial_Statement.pdf',
        },
        debt_statements={
            2025: 'town_allentown/2025/2025_Annual_Debt_Statement.pdf',
        },
    ),
    # Atlantic Highlands
    '1304': TownDocuments(
        budgets={
            2024: 'town_atlantic_highlands/2024/2024_Adopted_Budget.pdf',
            2025: Scan('town_atlantic_highlands/2025/2025_Adopted_Budget.pdf', is_reduced=True),
            2026: Scan('town_atlantic_highlands/2026/2026_Adopted_Budget.pdf'),
        },
    ),
    # Eatontown
    '1311': TownDocuments(
        budgets={
            2024: 'town_eatontown/2024/2024_Adopted_Budget.pdf',
            2025: Scan('town_eatontown/2025/2025_Adopted_Budget.pdf', turn=270, is_shaded=True, is_reduced=True),
            2026: 'town_eatontown/2026/2026_Adopted_Budget.pdf',
        },
        debt_statements={
            2025: 'town_eatontown/2025/2025_Annual_Debt_Statement.pdf',
        },
        surplus={
            2024: COPIED_BY_EYE,
        },
    ),
    # Holmdel
    '1318': TownDocuments(
        budgets={
            2024: Scan('town_holmdel/2024/2024_Adopted_Budget.pdf'),
            2025: Scan('town_holmdel/2025/2025_Adopted_Budget.pdf'),
        },
        surplus={
            2025: 'town_holmdel/2025/2025_Annual_Financial_Statement.pdf',
        },
        debt_statements={
            2025: 'town_holmdel/2025/2025_Annual_Debt_Statement.pdf',
        },
    ),
    # Interlaken
    '1320': TownDocuments(
        budgets={
            2025: Scan('town_interlaken/2025/2025_Adopted_Budget.pdf', is_reduced=True),
            2026: Scan(
                'town_interlaken/2026/2026_Adopted_Budget.pdf',
                is_reduced=True,
                upside_down_pages=tuple(range(2, 81, 2)),
            ),
        },
        surplus={
            2025: COPIED_BY_EYE,
        },
        debt_statements={
            2025: COPIED_BY_EYE,
        },
    ),
    # Neptune City
    '1335': TownDocuments(
        budgets={
            2024: Scan('town_neptune_city/2024/2024_Adopted_Budget.pdf'),
            2025: Scan('town_neptune_city/2025/2025_Adopted_Budget.pdf'),
            2026: 'town_neptune_city/2026/2026_Adopted_Budget.pdf',
        },
        surplus={
            2025: COPIED_BY_EYE,
        },
        debt_statements={
            2025: 'town_neptune_city/2025/2025_Annual_Debt_Statement.pdf',
        },
    ),
    # Union Beach
    '1350': TownDocuments(
        budgets={
            2024: 'town_union_beach/2024/2024_Adopted_Budget.pdf',
            2025: Scan('town_union_beach/2025/2025_Adopted_Budget.pdf'),
            2026: 'town_union_beach/2026/2026_Adopted_Budget.pdf',
        },
        surplus={
            2025: COPIED_BY_EYE,
        },
        debt_statements={
            2025: COPIED_BY_EYE,
        },
    ),
    # Wall
    '1352': TownDocuments(
        budgets={
            2025: Scan('town_wall/2025/2025_Adopted_Budget.pdf', turn=90),
            2026: Scan('town_wall/2026/2026_Adopted_Budget.pdf'),
        },
        surplus={
            2025: COPIED_BY_EYE,
        },
        debt_statements={
            2025: COPIED_BY_EYE,
        },
    ),
    # East Hanover
    '1410': TownDocuments(
        budgets={
            2024: 'town_east_hanover/2024/2024_Adopted_Budget.pdf',
            2026: 'town_east_hanover/2026/2026_Adopted_Budget.pdf',
        },
        surplus={
            2025: 'town_east_hanover/2025/2025_Annual_Financial_Statement.pdf',
        },
        debt_statements={
            2025: 'town_east_hanover/2025/2025_Annual_Debt_Statement.pdf',
        },
    ),
    # Hanover
    '1412': TownDocuments(
        budgets={
            2024: Scan('town_hanover/2024/2024_Adopted_Budget.pdf'),
            2025: Scan('town_hanover/2025/2025_Adopted_Budget.pdf'),
            2026: Scan('town_hanover/2026/2026_Adopted_Budget.pdf', is_shaded=True),
        },
        surplus={
            2025: 'town_hanover/2025/2025_Annual_Financial_Statement.pdf',
        },
        debt_statements={
            2025: 'town_hanover/2025/2025_Annual_Debt_Statement.pdf',
        },
    ),
    # Morristown
    '1424': TownDocuments(
        budgets={
            2024: 'town_morristown/2024/2024_Adopted_Budget.pdf',
            2025: Scan('town_morristown/2025/2025_Adopted_Budget.pdf', turn=270, is_shaded=True, is_reduced=True),
            2026: 'town_morristown/2026/2026_Adopted_Budget.pdf',
        },
        surplus={
            2024: 'town_morristown/2024/2024_Annual_Financial_Statement.pdf',
        },
        debt_statements={
            2024: 'town_morristown/2024/2024_Annual_Debt_Statement.pdf',
        },
    ),
    # Mount Arlington
    '1426': TownDocuments(
        budgets={
            2024: 'town_mount_arlington/2024/2024_Adopted_Budget.pdf',
            2025: Scan('town_mount_arlington/2025/2025_Adopted_Budget.pdf', turn=270, is_shaded=True),
            2026: Introduced('town_mount_arlington/2026/2026_Introduced_Budget.pdf'),
        },
        surplus={
            2025: 'town_mount_arlington/2025/2025_Annual_Financial_Statement.pdf',
        },
    ),
    # Mount Olive
    '1427': TownDocuments(
        budgets={
            2024: Scan('town_mount_olive/2024/2024_Adopted_Budget.pdf'),
            2025: Scan('town_mount_olive/2025/2025_Adopted_Budget.pdf'),
            2026: Introduced(Scan('town_mount_olive/2026/2026_Introduced_Budget.pdf')),
        },
        surplus={
            2025: COPIED_BY_EYE,
        },
        debt_statements={
            2025: COPIED_BY_EYE,
        },
    ),
    # Randolph
    '1432': TownDocuments(
        budgets={
            2024: 'town_randolph/2024/2024_Adopted_Budget.pdf',
            2025: Scan('town_randolph/2025/2025_Adopted_Budget.pdf', is_shaded=True, is_reduced=True),
            2026: 'town_randolph/2026/2026_Adopted_Budget.pdf',
        },
        surplus={
            2025: 'town_randolph/2025/2025_Annual_Financial_Statement.pdf',
        },
        debt_statements={
            2025: 'town_randolph/2025/2025_Annual_Debt_Statement.pdf',
        },
    ),
    # Rockaway Borough
    '1434': TownDocuments(
        budgets={
            2024: Scan('town_rockaway_borough/2024/2024_Adopted_Budget.pdf'),
            2025: Scan('town_rockaway_borough/2025/2025_Adopted_Budget.pdf'),
        },
        surplus={
            2024: COPIED_BY_EYE,
        },
        debt_statements={
            2024: COPIED_BY_EYE,
        },
    ),
    # Rockaway Township
    '1435': TownDocuments(
        budgets={
            2024: 'town_rockaway_township/2024/2024_Adopted_Budget.pdf',
            2025: Scan('town_rockaway_township/2025/2025_Adopted_Budget.pdf'),
            2026: Scan('town_rockaway_township/2026/2026_Adopted_Budget.pdf'),
        },
        surplus={
            2025: 'town_rockaway_township/2025/2025_Annual_Financial_Statement.pdf',
        },
        debt_statements={
            2025: 'town_rockaway_township/2025/2025_Annual_Debt_Statement.pdf',
        },
    ),
    # Lacey
    '1512': TownDocuments(
        budgets={
            2024: Introduced('town_lacey/2024/2024_Introduced_Budget.pdf'),
            2025: Scan('town_lacey/2025/2025_Adopted_Budget.pdf', is_reduced=True),
            2026: Scan('town_lacey/2026/2026_Adopted_Budget.pdf', is_shaded=True, is_reduced=True),
        },
        surplus={
            2025: COPIED_BY_EYE,
        },
        debt_statements={
            2025: COPIED_BY_EYE,
        },
    ),
    # Lakehurst
    '1513': TownDocuments(
        budgets={
            2024: Scan('town_lakehurst/2024/2024_Adopted_Budget.pdf'),
            2025: Scan('town_lakehurst/2025/2025_Adopted_Budget.pdf'),
            2026: 'town_lakehurst/2026/2026_Adopted_Budget.pdf',
        },
        surplus={
            2025: COPIED_BY_EYE,
        },
        debt_statements={
            2025: 'town_lakehurst/2025/2025_Annual_Debt_Statement.pdf',
        },
    ),
    # Wanaque
    '1613': TownDocuments(
        budgets={
            2024: Scan('town_wanaque/2024/2024_Adopted_Budget.pdf', turn=270, is_reduced=True),
            2025: Scan('town_wanaque/2025/2025_Adopted_Budget.pdf'),
            2026: 'town_wanaque/2026/2026_Adopted_Budget.pdf',
        },
        surplus={
            2025: COPIED_BY_EYE,
        },
        debt_statements={
            2025: COPIED_BY_EYE,
        },
    ),
    # Alloway
    '1701': TownDocuments(
        budgets={
            2024: Scan('town_alloway/2024/2024_Adopted_Budget.pdf'),
            2025: Scan('town_alloway/2025/2025_Adopted_Budget.pdf'),
            2026: 'town_alloway/2026/2026_Adopted_Budget.pdf',
        },
        surplus={
            2025: 'town_alloway/2025/2025_Annual_Financial_Statement.pdf',
        },
        debt_statements={
            2025: 'town_alloway/2025/2025_Annual_Debt_Statement.pdf',
        },
    ),
    # Branchburg
    '1805': TownDocuments(
        budgets={
            2024: Scan('town_branchburg/2024/2024_Adopted_Budget.pdf', is_shaded=True, is_reduced=True),
            2025: Scan('town_branchburg/2025/2025_Adopted_Budget.pdf', is_shaded=True, is_reduced=True),
            2026: Scan('town_branchburg/2026/2026_Adopted_Budget.pdf'),
        },
        surplus={
            2025: COPIED_BY_EYE,
        },
        debt_statements={
            2025: 'town_branchburg/2025/2025_Annual_Debt_Statement.pdf',
        },
    ),
    # Warren
    '1820': TownDocuments(
        budgets={
            2024: 'town_warren/2024/2024_Adopted_Budget.pdf',
            2025: 'town_warren/2025/2025_Adopted_Budget.pdf',
            2026: 'town_warren/2026/2026_Adopted_Budget.pdf',
        },
        surplus={
            2025: 'town_warren/2025/2025_Annual_Financial_Statement.pdf',
        },
        debt_statements={
            2025: 'town_warren/2025/2025_Annual_Debt_Statement.pdf',
        },
    ),
    # Fredon
    '1907': TownDocuments(
        budgets={
            2024: Scan('town_fredon/2024/2024_Adopted_Budget.pdf', is_reduced=True),
            2025: Scan('town_fredon/2025/2025_Adopted_Budget.pdf', turn=180, upside_down_pages=(18,)),
            2026: 'town_fredon/2026/2026_Adopted_Budget.pdf',
        },
        surplus={
            2025: COPIED_BY_EYE,
        },
        debt_statements={
            2025: COPIED_BY_EYE,
        },
    ),
    # Hopatcong
    '1912': TownDocuments(
        budgets={
            2024: 'town_hopatcong/2024/2024_Adopted_Budget.pdf',
            2025: Scan('town_hopatcong/2025/2025_Adopted_Budget.pdf'),
            2026: Scan('town_hopatcong/2026/2026_Adopted_Budget.pdf'),
        },
        debt_statements={
            2024: 'town_hopatcong/2024/2024_Annual_Debt_Statement.pdf',
        },
    ),
    # Garwood
    '2006': TownDocuments(
        budgets={
            2025: Scan('town_garwood/2025/2025_Adopted_Budget.pdf', is_reduced=True),
            2026: Scan('town_garwood/2026/2026_Adopted_Budget.pdf'),
        },
        surplus={
            2025: COPIED_BY_EYE,
        },
        debt_statements={
            2025: 'town_garwood/2025/2025_Annual_Debt_Statement.pdf',
        },
    ),
    # Linden
    '2009': TownDocuments(
        budgets={
            2024: 'town_linden/2024/2024_Adopted_Budget.pdf',
            2025: Scan('town_linden/2025/2025_Adopted_Budget.pdf'),
            2026: 'town_linden/2026/2026_Adopted_Budget.pdf',
        },
        surplus={
            2025: COPIED_BY_EYE,
        },
        debt_statements={
            2025: COPIED_BY_EYE,
        },
    ),
    # Roselle
    '2014': TownDocuments(
        budgets={
            2024: 'town_roselle/2024/2024_Adopted_Budget.pdf',
            2025: Scan('town_roselle/2025/2025_Adopted_Budget.pdf', turn=270, is_reduced=True),
        },
        surplus={
            2024: 'town_roselle/2024/2024_Annual_Financial_Statement.pdf',
        },
        debt_statements={
            2024: 'town_roselle/2024/2024_Annual_Debt_Statement.pdf',
        },
    ),
}


def document_name(place: str, year: int) -> str:
    """The name of a town's document in the files made from it, e.g. "southorange_2025"."""
    letters = re.sub('[^a-z]', '', place.lower())

    return f'{letters}_{year}'
