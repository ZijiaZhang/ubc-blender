"""Download the pinned, PDDL-dedicated UBC planning/landscape/context data."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
import requests
import time

PIN = "885732d332a20a59143f655c83fb15e1367ebe4d"
URL = f"https://raw.githubusercontent.com/UBCGeodata/ubc-geospatial-opendata/{PIN}/ubcv/"
ROOT = Path(__file__).resolve().parents[1] / "References"
LAYERS = {
    "planning": "legal_boundary neighbourhoods landuse",
    "landscape": "campus_trees landscape_hard landscape_soft municipal_waterfeatures",
    "context": "psrp psrp_trail water beach coastline uel",
    "transportation": "routes roads_simple bollards",
}

def acquire(item):
    group, name = item
    rel = f"{group}/" + ("README.md" if not name else f"geojson/ubcv_{name}.geojson")
    dest = ROOT / (f"GIS/ubcv_{name}.geojson" if name else f"Source_Licenses/UBC_{group}.md")
    dest.parent.mkdir(exist_ok=True, parents=True)
    if not dest.exists():
        for attempt in range(4):
            try:
                res = requests.get(URL + rel, timeout=60)
                res.raise_for_status()
                if name:
                    assert res.json()["type"] == "FeatureCollection"
                else:
                    assert "pddl" in res.text.lower()
                dest.write_bytes(res.content)
                break
            except (ValueError, requests.RequestException):
                if attempt == 3:
                    raise
                time.sleep(2 ** attempt)
    data = dest.read_bytes()
    return dict(path=dest.relative_to(ROOT).as_posix(), url=URL + rel,
                size=len(data), sha256=hashlib.sha256(data).hexdigest())

if __name__ == "__main__":
    with ThreadPoolExecutor(5) as pool:
        for items in ([(k, None) for k in LAYERS], [(k, n) for k,v in LAYERS.items() for n in v.split()]):
            rows = list(pool.map(acquire, items))
            f = ROOT / ("GIS/UBC_manifest.json" if items[0][1] else "Source_Licenses/UBC_manifest.json")
            if f.exists() and json.loads(f.read_text()) != rows:
                raise RuntimeError(f"Cached inputs differ from {f}. Inspect before regenerating.")
            f.write_text(json.dumps(rows, indent=2))
            print("Checked", len(rows), "files", f)
