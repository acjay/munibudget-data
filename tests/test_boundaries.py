"""Tests of data/boundaries/municipalities.geojson, which 74_boundaries.py writes."""

import csv
import json
from pathlib import Path

ROOT = Path(__file__).parent.parent
COLLECTION = json.loads((ROOT / 'data/boundaries/municipalities.geojson').read_text())

# Most of Keansburg is water, and its point is in Raritan Bay, outside a shape that stops at the shore.
KEANSBURG = '1321'

Ring = list[list[float]]


def polygons(feature: dict) -> list[list[Ring]]:
    """The polygons of a municipality: each is its outline, then the outlines of any holes."""
    geometry = feature['geometry']

    return [geometry['coordinates']] if geometry['type'] == 'Polygon' else geometry['coordinates']


def is_inside(longitude: float, latitude: float, ring: Ring) -> bool:
    """Whether a point is inside a ring: a line east from it crosses the ring an odd number of times."""
    crossings = 0
    for (start_x, start_y), (end_x, end_y) in zip(ring, ring[1:], strict=False):
        if (start_y > latitude) != (end_y > latitude):
            crossings += longitude < start_x + (latitude - start_y) * (end_x - start_x) / (end_y - start_y)

    return crossings % 2 == 1


def signed_area(ring: Ring) -> float:
    """Twice a ring's area, above zero if it runs counterclockwise."""
    return sum(start[0] * end[1] - end[0] * start[1] for start, end in zip(ring, ring[1:], strict=False))


def test_every_municipality_appears_once() -> None:
    with open(ROOT / 'data/tidy/municipalities.csv', newline='') as file:
        codes = [row['muni_code'] for row in csv.DictReader(file)]

    assert [feature['properties'] for feature in COLLECTION['features']] == [
        {'muni_code': code} for code in sorted(codes)
    ]


def test_every_ring_is_closed_and_runs_the_way_geojson_asks() -> None:
    for feature in COLLECTION['features']:
        for outline, *holes in polygons(feature):
            assert signed_area(outline) > 0
            assert all(signed_area(hole) < 0 for hole in holes)
            assert all(ring[0] == ring[-1] for ring in [outline, *holes])


def test_each_municipality_s_point_is_in_its_own_shape_only() -> None:
    with open(ROOT / 'data/tidy/municipalities.csv', newline='') as file:
        points = {row['muni_code']: (float(row['longitude']), float(row['latitude'])) for row in csv.DictReader(file)}

    for code, point in points.items():
        holders = {
            feature['properties']['muni_code']
            for feature in COLLECTION['features']
            for outline, *holes in polygons(feature)
            if is_inside(*point, outline) and not any(is_inside(*point, hole) for hole in holes)
        }
        assert holders == (set() if code == KEANSBURG else {code})
