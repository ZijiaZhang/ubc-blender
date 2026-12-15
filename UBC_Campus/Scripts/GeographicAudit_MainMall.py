"""Independently check the inventory and v016–017 exterior registration offline.

Run with the workspace Python environment, optionally with --write for a JSON
report. The default reads the local GIS, manifests, preview logs and raw meshes.
All entrance indices refer to *zero-based* GeoJSON feature order, pinned by hash.
"""
from argparse import ArgumentParser
from collections import Counter
import csv
from hashlib import file_digest
import json
import math
from pathlib import Path

import numpy as np
from pyproj import Geod, Transformer
from shapely import transform
from shapely.geometry import shape


ROOT = Path(__file__).resolve().parents[1]
GIS = ROOT / "References/Buildings"
DOC = ROOT / "Documentation"
REPORT = DOC / "Research/GeographicAudit_MainMall.json"
E0, N0 = 481536, 5457152
UTM = Transformer.from_crs(4326, 32610, always_xy=True)
GPS = Transformer.from_crs(32610, 4326, always_xy=True)
EARTH = Geod(ellps="WGS84")


def require(ok, message):
    if not ok:
        raise ValueError(message)


def read(path):
    return json.loads(path.read_bytes())


def rows(name):
    with (DOC / name).open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def digest(path):
    with path.open("rb") as f:
        return file_digest(f, "sha256").hexdigest()


def local(lon, lat):
    e, n = UTM.transform(float(lon), float(lat))
    return e - E0, n - N0


def garden_to_grid(u, v, *_):
    c, s = math.cos(math.radians(28)), math.sin(math.radians(28))
    return 10.44009164 + c*u - s*v, 55.54872128 + s*u + c*v


def inventory():
    for source in read(GIS / "manifest.json"):
        file = GIS / source["path"]
        require(digest(file) == source["local_sha256"], f"Changed UBC data {file.name}")
    reference = read(DOC / "Georeference.json")
    require((reference["epsg"], reference["origin_easting_m"], reference["origin_northing_m"],
             reference["sector_m"]) == (32610, E0, N0, 256), "Changed survey frame")
    require(math.hypot(*local(*reference["origin_lon_lat"])) < .001, "Origin drift")
    table = rows("Building_Inventory.csv")
    by_uid = {r["uid"]: r for r in table}
    footprints = read(GIS / "ubcv_buildings.geojson")["features"]
    require(len(footprints) == len(by_uid) == len(table) == 449, "Inventory size or duplicate UID")
    sectors = rows("Sector_Inventory.csv")
    grid = {s["sector"]: (float(s["x"]), float(s["y"])) for s in sectors}
    expected = {f"SEC_{i:03}_{j:03}": ((i-5)*256, (j-13)*256)
                for i in range(14) for j in range(19)}
    require(grid == expected and len(sectors) == len(grid), "Incomplete or displaced sector grid")
    parents = {p["SBLDG_UID"]: p["PARENT_ID"] for f in read(GIS / "ubcv_subbuildings.geojson")["features"]
               if (p := f["properties"])}
    doors = read(GIS / "ubcv_building_entraces.geojson")["features"]
    counts, unresolved = Counter(), []
    for i, door in enumerate(doors):
        p = door["properties"]
        if p["STATUS"] != "Current":
            continue
        uid = parents.get(p.get("BLDG_UID"), p.get("BLDG_UID"))
        if uid in by_uid:
            counts[uid] += 1
        else:
            unresolved.append(dict(index=i, uid=uid))
    deltas, codes = [], {}
    for feature in footprints:
        attrs = feature["properties"]
        uid, code = attrs["BLDG_UID"], attrs["BLDG_CODE"]
        entry = by_uid[uid]
        require(code == entry["code"] and code not in codes, f"Invalid or duplicate code {code}")
        codes[code] = uid
        poly = transform(shape(feature["geometry"]), UTM.transform, interleaved=False)
        x, y = poly.centroid.x - E0, poly.centroid.y - N0
        x0, y0 = grid[entry["sector"]]
        require(x0 <= x < x0+256 and y0 <= y < y0+256, f"Wrong owner sector for {code}")
        require(counts[uid] == int(entry["entrance_points"]), f"Entrance count for {code}")
        recorded = float(entry["x_m"]), float(entry["y_m"])
        deltas.append((math.dist(recorded, (x, y)),
                       math.dist(recorded, local(entry["longitude"], entry["latitude"])),
                       abs(poly.area - float(entry["area_m2"]))))
    xy, wgs, area = np.max(deltas, axis=0)
    require(xy < .00008 and wgs < .0008 and area < .0051, "Inventory rounding bounds exceeded")
    sides = rows("Facade_Review.csv")
    require(len(sides) == len(table)*4 and {(s["uid"], s["side"]) for s in sides}
            == {(uid, side) for uid in by_uid for side in "NESW"}, "Missing or duplicate side rows")
    osm = Counter(r["status"] for r in rows("OSM_Comparison.csv"))
    return codes, doors, dict(buildings=len(table), sectors=len(sectors),
        linked_current_entrances=counts.total(), unresolved_current_entrances=unresolved,
        max_centroid_difference_m=round(xy, 8), max_wgs84_difference_m=round(wgs, 8),
        max_footprint_area_difference_m2=round(area, 8),
        historical_side_status=Counter(r["status"] for r in sides),
        historical_side_review=Counter(r["review"] for r in sides),
        historical_sides_without_camera=[r["camera"] for r in sides if r["status"] in {"blocked", "no_face"}],
        osm_outlines_to_review=osm["review"] + osm["minor"])


def mesh_distance(folder, obj, anchor, height):
    """Minimum plan distance to actual exported doorway triangles at handle height."""
    xf = np.array(obj["xform"]).reshape(3, 4)
    origin = np.array((anchor[0], height, -anchor[1]))
    minimum = math.inf
    with (folder / (folder.name + ".bin")).open("rb") as stream:
        for layer in obj["layers"]:
            offset, size = layer["xyz"]
            stream.seek(offset)
            xyz = np.fromfile(stream, "<f4", size // 4).reshape(-1, 3)
            xyz = xyz @ xf[:, :3].T + xf[:, 3] - origin
            offset, size = layer["index"]
            stream.seek(offset)
            triangles = xyz[np.fromfile(stream, "<i4", size // 4).reshape(-1, 3)]
            start = triangles
            end = triangles[:, (1, 2, 0)]
            crosses = (start[:, :, 1] < 0) != (end[:, :, 1] < 0)
            p, q = start[crosses], end[crosses]
            if not len(p):
                continue
            line = p + (q-p) * (p[:, 1] / (p[:, 1] - q[:, 1]))[:, None]
            a, b = line[::2], line[1::2]
            d = b - a
            t = np.clip(-np.sum(a*d, axis=1) / np.maximum(np.sum(d*d, axis=1), 1e-18), 0, 1)
            minimum = min(minimum, np.linalg.norm(a + t[:, None]*d, axis=1).min())
    return float(minimum)


def check_doors(codes, doors, builds, modules):
    checks = []

    def measure(code, index, tag, label, limit, axis=None):
        source = doors[index]
        p = source["properties"]
        require(p["BLDG_UID"] == codes[code] and p["STATUS"] == "Current", f"GIS ID {code} {index}")
        target = local(*source["geometry"]["coordinates"])
        folder, model = modules[tag]
        if axis is None:
            box, = (b for b in model["boxes"] if b["label"] == label)
            xf = np.array(box["xform"]).reshape(3, 4)
            x, _, south = xf @ np.array([*box["offset"], 1.0])
            center = float(x), -float(south)
            extra = dict(source="exported box centre")
        else:
            center = garden_to_grid(*axis)
            obj, = (o for o in model["geometry"] if o["label"] == label)
            gap = mesh_distance(folder, obj, center, axis[2] + 1.10)
            require(gap < .12, f"Exported portal detached from axis {code} {gap:.4f} m")
            extra = dict(source="build axis", mesh_section_distance_m=round(gap, 5))
        offset = math.dist(center, target)
        require(offset < limit, f"Shifted {code} {index} by {offset:.3f} m")
        checks.append(dict(uid=codes[code], code=code, feature_index=index, entrance=p["ENTRANCE_TYPE"],
                           model_xy_m=[round(v, 4) for v in center],
                           model_minus_gis_m=[round(c-t, 4) for c,t in zip(center, target)],
                           offset_m=round(offset, 5), **extra))

    for i, (code, idx, bound) in enumerate([("MCLD", 617, 1.24), ("ICCS", 703, .95)]):
        measure(code, idx, "EastGateMall", code+" | Main entrance leaves", bound,
                builds["EastGateMall"]["doors"][i])
    for code, idx, label, bound in [("BARN",769,"Barn door",.07), ("MCML",151,"MCML street doors",1.10),
                                     ("MCML",618,"MCML court doors.001",.72)]:
        measure(code, idx, "WestGateMall", "WestGate | "+label, bound)
    for i, idx in enumerate([620, 573, 1337]):
        measure("LAX", idx, "AnnexMall", "LAX | Blue doors and west vestibules", .002,
                builds["AnnexMall"]["doors"][i])
    for idx, label in [(647,"Main doors · 648"), (233,"Link door · 234"), (553,"Cafe pair · 554")]:
        measure("OBCC", idx, "OldBarnMall", "Old Barn | "+label, .06)
    measure("FSC", 702, "ForestryMall", "FSC | Main doors", .12)
    measure("ESC", 479, "StudentMall", "ESC | Public and service doors", .002,
            builds["StudentMall"]["main_door"])
    for idx, label, bound in [(1271,"Main pair 1272",.20), (376,"Accessible 377",.18),
                              (132,"Service 133",.68), (133,"Service 134",.56)]:
        measure("FORW", idx, "ForwardMall", "Forward | "+label, bound)
    for code, idx, label, bound in [("THR2",690,"Monashee",.24), ("THR3",738,"Selkirk",1.49),
                                    ("THR3",869,"Selkirk outer",.33)]:
        measure(code, idx, "ResidenceMall", code+" | Lobbies and nameplates", bound,
                builds["ResidenceMall"]["entries"][label])
    return checks


# Historical station searches resolved in Maps on 13 December 2026. Differences
# measure station selection only. They cannot verify physical camera accuracy.
SNAPS = {
    "C13": (49.2662533,-123.2509368), "F08": (49.2622161,-123.2480034),
    "F14": (49.2642626,-123.2523308), "F19": (49.2619622,-123.2520553),
    "D13": (49.2597064,-123.2470317), "MCML_N": (49.2617967,-123.2505158),
    "MCML_W": (49.2611819,-123.2515113), "MCML_S": (49.2606644,-123.2504695),
    "ALSC_N": (49.2664505,-123.2511266), "ALSC_S": (49.2661293,-123.2510803),
    "SCRF_N": (49.2643766,-123.2538075), "SCRF_W": (49.2642094,-123.2541901),
    "SCRF_S": (49.2633865,-123.2526507),
}


def stations():
    ref = {r["id"]: r for r in rows("Campus_Observations.csv")}
    ref.update({r["code"]+"_"+r["side"]: r for r in rows("Facade_Review.csv")})
    return {key: round(math.dist(local(lon, lat), local(ref[key]["longitude"], ref[key]["latitude"])), 3)
            for key, (lat, lon) in SNAPS.items()}


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="write the checked research JSON")
    args = parser.parse_args()
    codes, doors, totals = inventory()
    modules, builds, views = {}, {}, {}
    for rev, count in [("v016", 13), ("v017", 4)]:
        out = DOC / "Previews" / rev
        src = ROOT / "Exports/Central" / rev
        builds.update(read(out/"Build.json"))
        captures = read(out/"GodotAfter/Capture.json")
        cameras = {}
        for tag in read(src/"Modules.json"):
            folder = src / tag
            model = read(folder/(tag+".json"))
            require(model["source"] == f"UBC_Phase2_{rev}.blend" and model["module"] == tag, tag)
            require(digest(folder/(tag+".bin")) == model["sha256"], f"Stale export {tag}")
            modules[tag] = folder, model
            cameras.update(model["cameras"])
        require(len(cameras) == count and cameras.keys() == captures.keys(), f"Camera set for {rev}")
        for key, (eye, axis, _) in cameras.items():
            x, _, z = eye
            dx, _, dz = axis
            pose = captures[key]["pose"]
            error = math.dist(eye, pose["origin_m"])
            require(error < .001 and math.dist(axis, [-v for v in pose["z"]]) < .0001, key)
            lon, lat = GPS.transform(E0+x, N0-z)
            ahead = GPS.transform(E0+x+30*dx, N0-z-30*dz)
            heading = EARTH.inv(lon, lat, *ahead)[0] % 360
            require(math.dist(local(round(lon, 8), round(lat, 8)), (x, -z)) < .001, key)
            views[key] = dict(latitude=round(lat, 8), longitude=round(lon, 8),
                              heading_deg=round(heading, 4), capture_difference_m=round(error, 7))
    checks = check_doors(codes, doors, builds, modules)
    report = dict(inventory=totals, door_anchors=checks, cameras=views, map_station_shift_m=stations())
    if args.write:
        REPORT.parent.mkdir(exist_ok=True, parents=True)
        REPORT.write_text(json.dumps(report, indent=2, allow_nan=False)+"\n", encoding="utf8")
    print(f"{totals['buildings']} GIS records, {totals['sectors']} sectors, {len(views)} matched cameras")
    for entry in checks:
        print(f"{entry['code']:5} {entry['feature_index']:4} {entry['entrance']:15} {entry['offset_m']:.4f} m")
    print("Map station shifts in metres", report["map_station_shift_m"])


if __name__ == "__main__":
    main()
