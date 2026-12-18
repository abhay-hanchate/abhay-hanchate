"""Builds the Marine Drive map from OpenStreetMap data (source/marine-drive.osm.json).

    python source/map.py

Prints GeoJSON for a ```geojson block. Road data (c) OpenStreetMap contributors, ODbL.
"""
import json
from pathlib import Path

osm = json.loads((Path(__file__).parent / "marine-drive.osm.json").read_text(encoding="utf-8"))
lines = [[[round(x, 5), round(y, 5)] for x, y in f["geometry"]["coordinates"]] for f in osm["features"] if f["geometry"]["type"] == "LineString"]
spot = min((p for l in lines for p in l), key=lambda p: abs(p[1] - 18.9505))   # on the promenade, by the sea
print(json.dumps({"type": "FeatureCollection", "features": [
    *({"type": "Feature", "properties": {"name": "The Queen's Necklace", "stroke": "#f0566a", "stroke-width": 6},
       "geometry": {"type": "LineString", "coordinates": l}} for l in lines),
    {"type": "Feature", "properties": {"name": "Sunset, Marine Drive", "note": "You pick the day. I'll bring the chai.", "marker-color": "#f0566a", "marker-symbol": "heart"},
     "geometry": {"type": "Point", "coordinates": spot}},
]}, separators=(",", ":")))
