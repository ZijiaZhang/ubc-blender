"""Verify UBC's open building snapshot and compile a comparison register.

Run with Python 3.11+ and requests. Missing inputs come from the pinned revision.
Existing snapshots are checked against SHA-256. No Blender files are touched.
"""
from collections import Counter
import csv
import hashlib
import io
import json
from pathlib import Path

import requests


BASE = Path(__file__).resolve().parents[1] / "References" / "Buildings"
REV = "885732d332a20a59143f655c83fb15e1367ebe4d"
ROOT = f"https://raw.githubusercontent.com/UBCGeodata/ubc-geospatial-opendata/{REV}/ubcv/locations/"
ENTRANCES = "geojson/ubcv_building_entraces.geojson"  # Source spelling
SOURCES = {
    "README.md": "3fcbff8b8ce4495ab673b3d458f9c313d69fe147832654049be651f467ecd00d",
    "metadata/ubcv_buildings_fields.csv": "c741cc35ae768571f1ffb34ce1b797cfebccc32ae7ee7f688845e4f188f628d5",
    "csv/ubcv_buildings.csv": "b5db66095291e6612373e3cd0a334d7771f142f27d841c8ed31369027fed2513",
    "geojson/ubcv_buildings.geojson": "57433e92b67bf4b6bac7841963d388c6ad2559373155eae07f6287316c011d2e",
    "geojson/ubcv_subbuildings.geojson": "5357f845de44b31392d088fe1c0f01f1cd0e28bd756f3e09ae20305eb62288ed",
    ENTRANCES: "02f7ae55c2a72665954e3de60f63b472f7cab3aa0f04d811ee2733327853bf07",
}
PUBLIC_ENTRANCES_DIGEST = "e1f1043b94e4327797cf480508c1c84dea50984519a3cf56bbeaa864abfad2c7"


def trim_entrances(raw):
    """Only keep placement and historical fields used for exterior review."""
    data = json.loads(raw)
    keys = ("BLDG_UID", "ENTRANCE_TYPE", "STATUS", "ROT", "NUM_DOORS", "LAST_EDITED_DATE")
    for feature in data["features"]:
        attrs = feature["properties"]
        feature["properties"] = {k: attrs[k] for k in keys if k in attrs}
    return json.dumps(data, separators=(",", ":"), ensure_ascii=False).encode()


def checked(raw, expected, path):
    if hashlib.sha256(raw).hexdigest() != expected:
        raise RuntimeError(f"Unexpected source digest for {path}. Compare with revision {REV}.")
    return raw


def snapshot():
    BASE.mkdir(parents=True, exist_ok=True)
    manifest = []
    for key, source_digest in SOURCES.items():
        path = BASE / Path(key).name
        url = ROOT + key
        digest = PUBLIC_ENTRANCES_DIGEST if key == ENTRANCES else source_digest
        if path.exists():
            checked(path.read_bytes(), digest, path)
        else:
            response = requests.get(url, timeout=60)
            response.raise_for_status()
            raw = checked(response.content, source_digest, url)
            if key == ENTRANCES:
                raw = trim_entrances(raw)
            path.write_bytes(checked(raw, digest, path))
        manifest.append(dict(path=path.name, url=url, source_sha256=source_digest, local_sha256=digest))
    return manifest


def records(name):
    return json.loads((BASE / name).read_bytes())["features"]


def compile_register():
    footprints = records("ubcv_buildings.geojson")
    children = [f["properties"] for f in records("ubcv_subbuildings.geojson")]
    parent = {p["SBLDG_UID"]: p["PARENT_ID"] for p in children}
    sections = Counter(parent.values())
    by_uid = {}
    with (BASE / "ubcv_buildings.csv").open(encoding="utf-8-sig", newline="") as stream:
        for row in csv.DictReader(stream):
            uid = row["BLDG_UID"]
            if uid in by_uid:
                raise ValueError(f"Duplicate building UID {uid}")
            by_uid[uid] = row
    if len(footprints) != len(by_uid) or {f["properties"]["BLDG_UID"] for f in footprints} != by_uid.keys():
        raise ValueError("UBC footprint IDs and building table disagree")
    entrances = Counter()
    unresolved = 0
    for f in records(Path(ENTRANCES).name):
        p = f["properties"]
        if p.get("STATUS") != "Current":
            continue
        key = p.get("BLDG_UID")
        uid = parent.get(key, key)
        if uid in by_uid:
            entrances[uid] += 1
        else:
            unresolved += 1

    result = []
    for feature in footprints:
        attrs, geom = feature["properties"], feature["geometry"]
        uid = attrs["BLDG_UID"]
        item = by_uid[uid]
        if any(str(attrs[k]) != item[k] for k in ("NAME", "BLDG_CODE", "CONSTR_STATUS")):
            raise ValueError(f"Official building metadata disagreement for {uid}")
        parts = 1 if geom["type"] == "Polygon" else len(geom["coordinates"])
        height, floors = attrs.get("BLDG_HEIGHT"), attrs.get("MAX_FLOORS")
        flags = []
        if height is None:
            flags.append("no GIS height")
        elif height < 2:
            flags.append("height below 2 m")
        elif floors and height < 2 * floors:
            flags.append("verify floor count and grade")
        if attrs["CONSTR_STATUS"] != "Complete":
            flags.append("construction status")
        # Keep source values. Centroids can lie outside a concave footprint.
        result.append({
            **{k: v for k, v in attrs.items() if k not in ("CREATED_USER", "LAST_EDITED_USER")},
            "LAT": item["LAT"], "LONG": item["LONG"], "PARTS": parts,
            "SUBBUILDING_RECORDS": sections[uid], "CURRENT_ENTRANCE_POINTS": entrances[uid],
            "REVIEW": " | ".join(flags),
        })
    print(f"{len(result)} official IDs, {sum(x['PARTS'] for x in result)} footprint parts, "
          f"{entrances.total()} linked current entrance points, {unresolved} unresolved")
    cols = list(dict.fromkeys(k for r in result for k in r))
    stream = io.StringIO(newline="")
    writer = csv.DictWriter(stream, fieldnames=cols)
    writer.writeheader()
    writer.writerows(sorted(result, key=lambda x: x["BLDG_CODE"]))
    return stream.getvalue().encode("utf-8-sig")


def save_once(name, data):
    path = BASE / name
    if path.exists():
        if path.read_bytes() != data:
            raise RuntimeError(f"Existing {path} differs. Preserve manual edits before refreshing.")
    else:
        path.write_bytes(data)


if __name__ == "__main__":
    files = snapshot()
    save_once("official.csv", compile_register())
    save_once("manifest.json", json.dumps(files, indent=2).encode())
