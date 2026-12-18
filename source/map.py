"""Builds the Galesnjak map from OpenStreetMap data (source/galesnjak.osm.json).

Galesnjak, off the coast of Croatia, is the best-known heart-shaped island.

    python source/map.py

Prints GeoJSON for a ```geojson block. Island outline (c) OpenStreetMap contributors, ODbL.
"""
import json
from pathlib import Path

osm = json.loads((Path(__file__).parent / "galesnjak.osm.json").read_text(encoding="utf-8"))
ring = [[round(x, 6), round(y, 6)] for x, y in osm["features"][0]["geometry"]["coordinates"][0]]
cx = sum(p[0] for p in ring) / len(ring); cy = sum(p[1] for p in ring) / len(ring)
print(json.dumps({"type": "FeatureCollection", "features": [
    {"type": "Feature", "properties": {"name": "Galesnjak, Croatia", "shape": "a heart", "population": "0. Room for two.",
                                       "fill": "#f0566a", "fill-opacity": 0.55, "stroke": "#f0566a", "stroke-width": 3},
     "geometry": {"type": "Polygon", "coordinates": [ring]}},
    {"type": "Feature", "properties": {"name": "Us, someday", "marker-color": "#f0566a"},
     "geometry": {"type": "Point", "coordinates": [round(cx, 6), round(cy, 6)]}},
]}, ensure_ascii=False, separators=(",", ":")))
