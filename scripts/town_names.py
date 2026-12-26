"""Matching towns by name, for sources that do not give a code this repository knows.

Each source writes the names its own way: "Hi-nella Borough", "HI NELLA BORO". `match_towns` finds the entry of a source
for each town, always within the town's county, because several counties have a town of the same name.
"""

import difflib
import re
from collections import Counter
from collections.abc import Callable, Sequence
from typing import NamedTuple

# New Jersey's counties, in the order of the first two digits of a town's code: Atlantic's towns are 01xx.
COUNTIES = (
    'Atlantic',
    'Bergen',
    'Burlington',
    'Camden',
    'Cape May',
    'Cumberland',
    'Essex',
    'Gloucester',
    'Hudson',
    'Hunterdon',
    'Mercer',
    'Middlesex',
    'Monmouth',
    'Morris',
    'Ocean',
    'Passaic',
    'Salem',
    'Somerset',
    'Sussex',
    'Union',
    'Warren',
)

# The kinds of municipality.
KIND = r'(?:city|borough|township|town|village)'

ABBREVIATIONS = {'boro': 'borough', 'twp': 'township', 'st': 'saint', 'mt': 'mount'}


class NamedPlace(NamedTuple):
    """A town in some source. `key` is what the source knows it by."""

    key: str
    county: str
    name: str


def normalize_name(name: str) -> str:
    """A name in lower case, without punctuation or abbreviations: "MT. HOLLY TWP" gives "mount holly township"."""
    words = name.lower().replace('.', '').replace('-', ' ').split()
    whole = ' '.join(ABBREVIATIONS.get(word, word) for word in words)

    # Some lists add the kind to a name that has it already, such as "Ocean City City".
    return re.sub(rf'\b(?P<kind>{KIND})\s+(?P=kind)$', r'\g<kind>', whole)


def strip_kind(name: str) -> str:
    """A normalized name without its kind: "Metuchen Boro" gives "metuchen"."""
    return re.sub(rf'\s+{KIND}$', '', normalize_name(name))


def match_towns(
    towns: Sequence[NamedPlace], entries: Sequence[NamedPlace], least_similarity: float
) -> tuple[dict[str, str], list[str]]:
    """The key of each town's entry in a source, by the town's key, and a note on each match that was a guess.

    An entry matches if its normalized name is the same or, failing that, if it is the only one in the county that has
    the same name without its kind. The towns left over get the most similar name in their county that no other town
    has, if its similarity, from 0 to 1, is high enough. Towns without a match are left out.
    """
    matches: dict[str, str] = {}

    def index_entries(simplify: Callable[[str], str]) -> dict[tuple[str, str], str]:
        """Entries by county and simplified name. Of two that are the same, the first."""
        return {(entry.county, simplify(entry.name)): entry.key for entry in reversed(entries)}

    whole_names = index_entries(normalize_name)
    for town in towns:
        if key := whole_names.get((town.county, normalize_name(town.name))):
            matches[town.key] = key

    short_names = index_entries(strip_kind)
    counts = Counter((entry.county, strip_kind(entry.name)) for entry in entries)
    for town in towns:
        short_name = (town.county, strip_kind(town.name))
        if town.key not in matches and counts[short_name] == 1:
            matches[town.key] = short_names[short_name]

    guesses = []
    taken = set(matches.values())
    for town in towns:
        if town.key in matches:
            continue

        candidates = {
            normalize_name(entry.name): entry
            for entry in entries
            if entry.county == town.county and entry.key not in taken
        }
        similar = difflib.get_close_matches(normalize_name(town.name), candidates, n=1, cutoff=least_similarity)
        if similar:
            entry = candidates[similar[0]]
            matches[town.key] = entry.key
            taken.add(entry.key)
            guesses.append(f'{town.county}: {town.name!r} is taken to be {entry.name!r}')

    return matches, guesses
