"""The boundary of each of New Jersey's 564 municipalities, written to data/boundaries/municipalities.geojson.

  python3 -I scripts/74_boundaries.py

It reads the Census Bureau's cartographic boundary file of county subdivisions, at 1:500,000 and cut off at the
shoreline: https://www.census.gov/geographies/mapping-files/time-series/geo/cartographic-boundary.html
Each shape is matched to its municipality by its Census code. The shapes are not simplified, so that neighbors share
exactly the same border.

Longitudes and latitudes are in the file's own datum, NAD 83, which is within about two meters of the WGS 84 that
GeoJSON expects. That is less than the file's own detail.

Needs pyshp (`pip install pyshp`). Raises ValueError if a municipality has no shape, or a shape no municipality.
"""

import csv
import json
import sys
from pathlib import Path

import shapefile

ROOT = Path(__file__).parent.parent
BOUNDARIES = ROOT / 'data/raw/census_boundaries/2024/cb_2024_34_cousub_500k.zip'
MUNICIPALITIES = ROOT / 'data/tidy/municipalities.csv'
OUTPUT = ROOT / 'data/boundaries/municipalities.geojson'

# About one meter.
DECIMAL_PLACES = 5

# The parts of the coast that no municipality has, which the Census numbers 00000 within each county.
UNDEFINED_SUBDIVISION = '00000'


def rounded(coordinates: object) -> object:
    """A GeoJSON geometry's nested coordinates, each rounded."""
    if isinstance(coordinates, (int, float)):
        return round(coordinates, DECIMAL_PLACES)

    return [rounded(part) for part in coordinates]


def counterclockwise(polygon: list) -> list:
    """A polygon with every ring reversed. A shapefile's outlines run clockwise and its holes counterclockwise, the
    opposite of what GeoJSON asks for (https://www.rfc-editor.org/rfc/rfc7946#section-3.1.6)."""
    return [ring[::-1] for ring in polygon]


def to_geometry(shape: dict) -> dict:
    """One of the file's shapes as a GeoJSON geometry."""
    coordinates = rounded(shape['coordinates'])
    if shape['type'] == 'Polygon':
        return {'type': 'Polygon', 'coordinates': counterclockwise(coordinates)}

    return {'type': 'MultiPolygon', 'coordinates': [counterclockwise(polygon) for polygon in coordinates]}


def read_shapes(path: Path) -> dict[str, dict]:
    """Each county subdivision's shape as a GeoJSON geometry, by its Census code (state, county and subdivision)."""
    with shapefile.Reader(str(path)) as reader:
        return {
            entry.record['GEOID']: to_geometry(entry.shape.__geo_interface__)
            for entry in reader.iterShapeRecords()
            if entry.record['COUSUBFP'] != UNDEFINED_SUBDIVISION
        }

    return {
        code: {'type': shape['type'], 'coordinates': rounded(shape['coordinates'])} for code, shape in shapes.items()
    }


def main() -> None:
    with open(MUNICIPALITIES, newline='') as file:
        code_by_geoid = {row['census_geoid']: row['muni_code'] for row in csv.DictReader(file)}

    shapes = read_shapes(BOUNDARIES)
    if shapes.keys() != code_by_geoid.keys():
        raise ValueError(f'in only one of the two lists: {sorted(shapes.keys() ^ code_by_geoid.keys())}')

    features = [
        {'type': 'Feature', 'properties': {'muni_code': code}, 'geometry': shapes[geoid]}
        for geoid, code in sorted(code_by_geoid.items(), key=lambda pair: pair[1])
    ]

    # One municipality to a line, so that a change to one is a change to one line.
    lines = ',\n'.join(json.dumps(feature, separators=(',', ':')) for feature in features)
    OUTPUT.parent.mkdir(exist_ok=True)
    OUTPUT.write_text(f'{{"type":"FeatureCollection","features":[\n{lines}\n]}}\n')
    print(f'{len(features)} municipalities, {OUTPUT.stat().st_size / 1e6:.1f} MB')


if __name__ == '__main__':
    sys.exit(main())
