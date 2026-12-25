"""Tier 3 towns whose budget documents the crawler did not reach: download only document URLs that a web search returned (no guessing or enumeration of URLs).
Chatham Township (1405): the finance pages list resolutions, not the budget files; its 2021-2023 budget PDFs sit in wp-content/uploads and were found by search.
Usage: python3 -I scripts/51_tier3_known_urls.py"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fetch_lib import fetch
URLS = {
 'town_chatham_township': ['https://chathamtownship.org/wp-content/uploads/1405_adopt_budget_2023.pdf',
    'https://chathamtownship.org/wp-content/uploads/2022_Adopted_User_Friendly_Budget_Chatham_Township.pdf',
    'https://chathamtownship.org/wp-content/uploads/2021_User_Friendly_Budget_INTRODUCED.pdf'],
}
for src, urls in URLS.items():
    for u in urls:
        rel = os.path.basename(u.split('?')[0]).replace('%20', '_').replace('+', '_')
        print(src, 'OK' if fetch(u, src, 'search_found/' + rel, 'URL returned by a web search; finance pages list resolutions only') else 'FAIL', rel)
