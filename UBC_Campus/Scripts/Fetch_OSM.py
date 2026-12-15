"""Download BBBike's licensed Vancouver OpenStreetMap PBF and extract UBC.

Run with the project GIS Python, not bpy. By default reuse and verify the
cached Vancouver snapshot. --refresh replaces the cache with the latest
published extract. See Documentation/OSM.md for provenance and ODbL terms.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from collections import Counter
from pathlib import Path

import osmium as osm
import requests

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / "Build/OSM"
OUTPUT = ROOT / "References/GIS/OSM"
URL = "https://download.bbbike.org/osm/bbbike/Vancouver/"
SOURCE = CACHE / "Vancouver.osm.pbf"
BBOX = (-123.277, 49.228, -123.206, 49.282)
NOTICE = "Map data © OpenStreetMap contributors, https://www.openstreetmap.org/copyright"
LICENCE = "https://opendatacommons.org/licenses/odbl/1-0/"


def digest(path: Path, algorithm="sha256"):
    with path.open("rb") as f:
        return hashlib.file_digest(f, algorithm).hexdigest()


def fetch(refresh):
    CACHE.mkdir(exist_ok=True, parents=True)
    checks = CACHE / "CHECKSUM.txt"
    if refresh or not checks.exists() or not SOURCE.exists():
        r = requests.get(URL + checks.name, timeout=45)
        r.raise_for_status()
        manifest = r.text
    else:
        manifest = checks.read_text(encoding="utf-8")
    expected = next(row.split()[0] for row in manifest.splitlines()
                    if row.split()[-1:] == [SOURCE.name])
    if not SOURCE.exists() or digest(SOURCE, "md5") != expected:
        tmp = SOURCE.with_suffix(".download")
        with requests.get(URL + SOURCE.name, timeout=90, stream=True) as r:
            r.raise_for_status()
            with tmp.open("wb") as f:
                for data in r.iter_content(1024 * 1024):
                    f.write(data)
        if digest(tmp, "md5") != expected:
            raise ValueError("Source checksum mismatch. Recheck BBBike before refreshing.")
        tmp.replace(SOURCE)
    checks.write_text(manifest, encoding="utf-8")
    return expected


def extract(path):
    """Take entire ways and local relations for a slightly padded box.

    The selected geometries can extend beyond the bbox. Clip in metric GIS.
    Avoid pulling in metro-wide transit routes, ocean and political boundaries.
    """
    west, south, east, north = BBOX
    box = osm.osm.Box(west - .003, south - .002, east + .003, north + .002)
    fp = osm.FileProcessor(SOURCE, osm.osm.NODE)
    region = fp.header.box()
    if not (region.contains(box.bottom_left) and region.contains(box.top_right)):
        raise ValueError("Upstream PBF no longer covers the requested area")
    stamp = fp.header.get("osmosis_replication_timestamp")
    ids = osm.IdTracker()
    for node in fp:
        if box.contains(node.location):
            ids.add_node(node.id)
    for way in osm.FileProcessor(SOURCE, osm.osm.WAY).with_filter(ids.contains_filter()):
        ids.add_way(way.id)
    for rel in osm.FileProcessor(SOURCE, osm.osm.RELATION).with_filter(ids.contains_filter()):
        kind = rel.tags.get("type")
        if kind == "route" or rel.tags.get("natural") in {"bay", "strait"}:
            continue
        if kind == "boundary" and rel.id != 11678160:
            continue
        if (len(rel.members) > 64 and "building" not in rel.tags
                and rel.tags.get("amenity") != "university"):
            continue
        ids.add_relation(rel.id)
    ids.complete_backward_references(SOURCE, relation_depth=3)
    header = osm.io.Header()
    header.add_box(box)
    header.set("generator", "UBC Phase 1 / pyosmium / BBBike.org / OpenStreetMap")
    header.set("osmosis_replication_timestamp", stamp)
    with osm.SimpleWriter(path, header=header, overwrite=True) as writer:
        for obj in osm.FileProcessor(SOURCE).with_filter(ids.id_filter()):
            writer.add(obj)
    return {"snapshot_utc": stamp, "source_bounds": str(region), "selection_bounds": str(box)}


def audit(path):
    objs = {"n": set(), "w": set(), "r": set()}
    counts = Counter()
    box = osm.osm.Box(*BBOX)
    missing = []
    members = []
    for item in osm.FileProcessor(path):
        objs[item.type_str()].add(item.id)
        tags = item.tags
        if item.is_node():
            if box.contains(item.location):
                counts["nodes_in_bbox"] += 1
                counts["tree_nodes_in_bbox"] += tags.get("natural") == "tree"
            continue
        if item.is_way():
            if any(n.ref not in objs["n"] for n in item.nodes):
                missing.append(f"w{item.id}")
            counts["highway_ways"] += "highway" in tags
            counts["coastline_ways"] += tags.get("natural") == "coastline"
        else:
            members.extend((item.id, m.type, m.ref) for m in item.members)
        if "building" in tags:
            counts["building_tags"] += 1
            counts["building_height_tags"] += "height" in tags
            counts["building_level_tags"] += "building:levels" in tags
    missing.extend(f"r{rel}/{kind}{ref}" for rel, kind, ref in members if ref not in objs[kind])
    if missing:
        raise ValueError(f"Missing references ({len(missing)}) in extract: {missing[:20]}")
    if 1424987 not in objs["r"] or not counts["building_tags"]:
        raise ValueError("Expected campus relation or buildings unavailable. Check source.")
    counts.update(nodes=len(objs["n"]), ways=len(objs["w"]), relations=len(objs["r"]),
                  dangling_references=0)
    return dict(counts)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--refresh", action="store_true")
    args = parser.parse_args()
    checksum = fetch(args.refresh)
    OUTPUT.mkdir(exist_ok=True, parents=True)
    tmp = CACHE / "ubc.staging.osm.pbf"
    metadata = {"attribution": NOTICE, "license": LICENCE, "source": URL + SOURCE.name,
                "publisher_md5": checksum, "source_sha256": digest(SOURCE),
                "target_bbox_wsen": BBOX, **extract(tmp), "counts": audit(tmp),
                "extract_sha256": digest(tmp)}
    tmp.replace(OUTPUT / "ubc.osm.pbf")
    content = json.dumps(metadata, indent=2, ensure_ascii=False)
    (OUTPUT / "provenance.json").write_text(content + "\n", encoding="utf-8")
    print(content)


if __name__ == "__main__":
    main()
