"""Tier 2 towns whose site could not be crawled (bot-challenge pages, JavaScript navigation, hung crawl): download only document URLs that a web search returned.
No guessing or enumeration of URLs. Each file is a normal GET that returned the document (no challenge page); anything else is logged by fetch_lib.
Usage: python3 -I scripts/41_tier2_known_urls.py"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fetch_lib import fetch
URLS = {
 'town_monroe': ['https://monroetwp.com/images/Monroe%202025%20Audit%20Final.pdf', 'https://monroetwp.com/images/pdfs/2025%20Audit%20Synopsis.pdf',
    'https://monroetwp.com/images/Monroe_Township_Audit_12.31.24.pdf', 'https://monroetwp.com/images/pdfs/Monroe_2020_Audit.pdf',
    'https://monroetwp.com/images/pdfs/2019_Monroe_audit.pdf', 'https://www.monroetwp.com/images/pdfs/23_Monroe_Audit_Final.pdf',
    'https://monroetwp.com/images/Monroe_2022_Audit_Report-compressed.pdf', 'https://monroetwp.com/images/2025_AFS.pdf',
    'https://monroetwp.com/images/Monroe_Township_2022_Annual_Financial_Statement.pdf', 'https://monroetwp.com/images/pdfs/AFS18.pdf',
    'https://monroetwp.com/images/pdfs/2020_AFS_MONROE.pdf'],
 'town_south_amboy': ['https://www.southamboynj.gov/_Content/pdf/budgets/2024-Audit.pdf'],
 'town_helmetta': ['https://www.helmettaboro.com/uppages/AFS%202025.pdf'],
 'town_middlesex': ['https://static1.squarespace.com/static/5ee8c28c4123db0c8d74ece8/t/6642baa689e60f1bbc941522/1715649191075/2024+Middlesex+Borough+NJ-Intro+Budget.pdf'],
}
for src, urls in URLS.items():
    for u in urls:
        rel = os.path.basename(u.split('?')[0]).replace('%20', '_').replace('+', '_')
        print(src, 'OK' if fetch(u, src, 'search_found/' + rel, 'URL returned by a web search; site HTML pages not crawled') else 'FAIL', rel)
