"""Independent v019 check of six buildings, Martha Piper Fountain and Scarfe stairs.

From the working tree, run with the project's Python and optionally --write.
All plan coordinates are local UTM 10N metres. Indices are zero based.
"""
from argparse import ArgumentParser
import json
import math

import numpy as np
from shapely import transform
from shapely.geometry import LineString, Point, shape

from GeographicAudit_MainMall import (
    DOC, E0, EARTH, GIS, N0, ROOT, UTM, digest, garden_to_grid, inventory, local, read, require, rows,
)
from GeographicAudit_Crossroads import components, exported, nearest

REV = "v019"
OUT = DOC / "Research/GeographicAudit_Daylight.json"
GROUPS = dict(CIRS="CIRSMall", TAMK="TamarackMall", CHPH="ChemPhysMall",
              BUTO="BuchananTower", EOS="OceanMall", RCN="RecNorthMall")
OBSERVATIONS = (
    ("BUTO_E", "2026-09", 49.2688221, -123.2529608, 224.27, 14.06, "CIABIhBFd91qmTeplhrS8L-3fJiz"),
    ("BUTO_S", "2024-08", 49.2684484, -123.2528713, 300.29, 12.94, "VzJn45Nx_qDEgy7aZHcxOg"),
    ("TAMK_E", "2024-08", 49.2597599, -123.245729, 259.12, 17.71, "5eXci6KQKK9hgSQ-Crqq1A"),
    ("TAMK_N", "2024-08", 49.2597064, -123.2470317, 118.30, 8.09, "gPnR7lBMBFAuJ-8v5FAODA"),
)


def bearings(outlines, observations):
    """Report resolved camera positions separately from the requested review stations."""
    stations = {r["code"]+"_"+r["side"]: r for r in rows("Facade_Review.csv")}
    out = []
    for source, date, lat, lon, heading, pitch, pano in observations:
        xy = UTM.transform(lon, lat)
        end = EARTH.fwd(lon, lat, heading, 120)
        ray = LineString([xy, UTM.transform(*end[:2])])
        pt = Point(xy)
        hits = sorted((pt.distance(poly.intersection(ray)), key)
                      for key, poly in outlines.items() if poly.intersects(ray))
        shift = None
        if source in stations:
            station = stations[source]
            asked = UTM.transform(float(station["longitude"]), float(station["latitude"]))
            shift = round(math.dist(xy, asked), 3)
        link = (f"https://www.google.com/maps/@?api=1&map_action=pano&pano={pano}"
                f"&heading={heading}&pitch={pitch}&fov=84")
        out.append(dict(station=source, shift_to_review_m=shift, date=date, latitude=lat,
                        longitude=lon, heading_deg=heading, pitch_deg=pitch,
                        ray_hits_m=[(key, round(d, 3)) for d, key in hits], source=link))
    return out


def projected(f):
    return transform(shape(f["geometry"]), UTM.transform, interleaved=False)


def grid(xy):
    return Point(E0+xy[0], N0+xy[1])


def points(features, parents, study_codes):
    table = {v: dict(uid=k, controls={}) for k, v in study_codes.items()}
    for i, f in enumerate(features):
        p = f["properties"]
        uid = p["BLDG_UID"]
        code = study_codes.get(parents.get(uid, uid))
        if code and p["STATUS"] == "Current":
            table[code]["controls"][i] = dict(
                source_uid=uid, type=p["ENTRANCE_TYPE"], pin=local(*f["geometry"]["coordinates"]))
    return table


class Registration:
    """Connect the published GIS controls with visual solids from one Blender export."""

    def __init__(self, revision, groups):
        self.codes, doors, _ = inventory()
        self.parents = {p["SBLDG_UID"]: p["PARENT_ID"]
                        for rec in read(GIS/"ubcv_subbuildings.geojson")["features"]
                        if (p := rec["properties"])}
        self.outlines = {f["properties"]["BLDG_CODE"]: projected(f)
                         for f in read(GIS/"ubcv_buildings.geojson")["features"]}
        self.records = points(doors, self.parents, {self.codes[c]: c for c in groups})
        self.build = read(DOC / "Previews" / revision / "Build.json")
        self.models, self.meta = {}, {}
        for code, tag in groups.items():
            self.models[code] = exported(revision, tag)
            self.meta[code] = entry = self.build[tag]
            require(self.codes[code] == entry["uid"], f"{code} build UID")

    def parts(self, code, label, height, number):
        return solids(self.models[code], label, height, number)

    def check(self, code, indices, axis, mids, leaves, separation, limit, label="door glass"):
        """Pair an entry with its measured solid centres. Preserve shared pins independently."""
        target = garden_to_grid(*axis)
        center = nearest(mids, target, leaves)
        if len(axis) == 3:
            require(.96 < center[2]-axis[2] < 1.58, f"{code} {indices} sill height mismatch")
        error = math.dist(target, center[:2])
        require(abs(error-separation) < .0012, f"{code} {indices} mesh to axis {error:.4f} m")
        for i in indices:
            pt = self.records[code]["controls"][i]
            require("reference" not in pt, f"Duplicate match at {i}")
            delta = center[:2] - pt["pin"]
            gap = math.hypot(*delta)
            require(gap < limit, f"{code} {i} GIS discrepancy {gap:.4f} m")
            pt.update(reference=label, group_size=leaves, mesh_z_m=round(float(center[2]), 5),
                      delta_en_m=np.round(delta, 5).tolist(), offset_m=round(gap, 5),
                      mesh_to_axis_m=round(error, 5), axis_to_gis_m=round(math.dist(target, pt["pin"]), 5))

    def finalize(self, skipped, total):
        missing, count = set(), 0
        for code, data in self.records.items():
            gaps = []
            for i, pt in data["controls"].items():
                count += 1
                xy = pt.pop("pin")
                pt.update(gis_en_m=np.round(xy, 4).tolist(),
                          gis_to_outline_m=round(self.outlines[code].boundary.distance(grid(xy)), 4))
                if "reference" not in pt:
                    missing.add(i)
                    pt["reference"] = "unpaired"
                else:
                    gaps.append(pt["offset_m"])
            print(f"{code:5} {data['uid']} {len(gaps):2}/{len(data['controls']):2} max {max(gaps):.4f} m")
        require(missing == set(skipped) and count == total, f"Unexpected coverage {count} {missing}")
        return self.records


def object_in(module, label):
    model, _ = module
    obj, = (o for o in model["geometry"] if o["label"].endswith(label))
    return obj


def solids(module, label, height, number):
    obj = object_in(module, label)
    mats = {layer["mat"] for layer in obj["layers"]}
    mids = [mid for mid, h in components(module, obj["label"], mats) if abs(h-height) < .0005]
    require(len(mids) == number, f"{label}: {len(mids)} solids at {height} m, expected {number}")
    return mids


def doors(a):
    # CIRS labels use one-based GIS records, and RCN labels index a separate
    # six-element list. Both are converted before accessing the fixed dataset.
    mids = a.parts("CIRS", "Frames and operable lights", 2.209, 6)
    for ref, station in a.meta["CIRS"]["door_stations"].items():
        i = int(ref)-1
        a.check("CIRS", [i], station["xyz_m"], mids, 2 if i in (120, 121) else 1, .012, .84)
    mids = a.parts("RCN", "Six exterior thresholds", 2.37, 9)
    for ref, station in a.meta["RCN"]["door_fits"].items():
        i = (81, 85, 86, 87, 88, 111)[int(ref)]
        a.check("RCN", [i], station["garden"], mids, station["leaves"], .041, .063, "door leaves")
    mids = a.parts("EOS", "Museum, office and service doors", 2.353, 14)
    for ref, axis in a.meta["EOS"]["doors"].items():
        indices = [int(i) for i in ref.split("-")]
        a.check("EOS", indices, axis, mids, len(indices), .077, 1.04, "door leaves")
    mids = a.parts("BUTO", "Bronze windows", 1.952, 5)
    for i, x, y, n in [(733, 95.495, 113.7762, 2), (533, 55.195, 114.8405, 2),
                       (241, 84.276, 126.172, 1)]:
        a.check("BUTO", [i], (x, y), mids, n, .031, .21)
    mids = a.parts("TAMK", "Address wall and main entrance", 2.398, 1)
    a.check("TAMK", [781], a.meta["TAMK"]["entrance"], mids, 1, .078, .08, "glazed entry panel")
    mids = a.parts("CHPH", "Door group 482", 2.279, 2)
    a.check("CHPH", [482], (*a.meta["CHPH"]["door_xy"], a.meta["CHPH"]["threshold_m"]),
            mids, 2, .161, .163)
    return a.finalize((91, 1058), 31)


def gis_features(name):
    ref, = (row for row in read(ROOT/"References/GIS/UBC_manifest.json")
            if row["path"] == "GIS/ubcv_"+name+".geojson")
    path = ROOT / "References" / ref["path"]
    require(digest(path) == ref["sha256"], f"Stale {name} controls")
    return read(path)["features"]


def vertices(module, label):
    obj = object_in(module, label)
    points = []
    with module[1].open("rb") as f:
        for layer in obj["layers"]:
            offset, count = layer["xyz"]
            f.seek(offset)
            points.append(np.fromfile(f, "<f4", count//4).reshape(-1, 3))
    xf = np.array(obj["xform"]).reshape(3, 4)
    xyz = np.vstack(points) @ xf[:, :3].T + xf[:, 3]
    return np.unique(xyz[:, (0, 2, 1)] * (1, -1, 1), axis=0)


def piper(a):
    study = a.build["PiperPlaza"]
    model = exported(REV, "PiperPlaza")
    source, = (f for f in gis_features("municipal_waterfeatures")
               if f["properties"]["ASSET_UID"] == study["water_asset"] == "VWF10057")
    ring = projected(source)
    center = np.array(ring.centroid.coords[0]) - [E0, N0]
    surveyed = np.linalg.norm(np.asarray(ring.exterior.coords) - [E0, N0] - center, axis=1)
    vertices_xyz = vertices(model, "Basin water")
    rim = vertices_xyz[np.linalg.norm(vertices_xyz[:, :2]-center, axis=1) > 9]
    require(len(rim) == 224, "Piper mesh rim changed")
    modeled = np.linalg.norm(rim[:, :2]-center, axis=1)
    center_error = math.dist(center, np.mean(rim[:, :2], axis=0))
    require(center_error < .001 and max(abs(modeled-study["radius_m"]-.015)) < .001
            and max(abs(rim[:, 2]-study["water_level_m"])) < .001, "Piper water moved")
    route = gis_features("routes")[4173]
    require(route["properties"]["STAIRS"] == "Y", "Scarfe approach changed")
    line = projected(route)
    steps = solids(model, "Scarfe stair flight", .302, 6)
    offsets = []
    for x, y, z in study["stairs"]:
        anchor = garden_to_grid(x, y)
        step = nearest(steps, anchor)
        require(math.dist(step, (*anchor, z-.151)) < .001, "Scarfe stairs moved")
        offsets.append(round(line.distance(grid(step)), 5))
    require(max(offsets) < .055, "Stair flight diverges from route 4173")
    print(f"Fountain centre error {center_error:.5f} m, largest Scarfe stair shift {max(offsets):.4f} m")
    return dict(uid=study["water_asset"], centre_to_gis_m=round(center_error, 6),
                radius_gis_m=[round(float(v), 5) for v in (min(surveyed), max(surveyed))],
                radius_export_m=[round(float(v), 5) for v in (min(modeled), max(modeled))],
                scarfe_stairs_offset_from_route_4173_m=offsets)


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    a = Registration(REV, GROUPS)
    report = dict(revision=REV, buildings=doors(a), fountain=piper(a),
                  observed_bearings=bearings(a.outlines, OBSERVATIONS))
    if args.write:
        OUT.write_text(json.dumps(report, indent=2, allow_nan=False)+"\n", encoding="utf8")


if __name__ == "__main__":
    main()
