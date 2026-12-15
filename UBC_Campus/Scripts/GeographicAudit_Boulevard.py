"""Verify v020 exported entrances, terrace water and pedestrian deck against UBC GIS.

Run offline from the worktree using its Python environment. --write updates the
associated research JSON. Entrance indices refer to zero-based GIS records.
"""
from argparse import ArgumentParser
from ast import literal_eval
import json
import math

import numpy as np
from shapely import affinity, union_all
from shapely.geometry import Point, Polygon

from GeographicAudit_MainMall import DOC, E0, GIS, N0, garden_to_grid, inventory, read, require
from GeographicAudit_Crossroads import exported, nearest
from GeographicAudit_Daylight import (
    Registration, bearings, gis_features, grid, object_in, points, projected, vertices,
)


REV = "v020"
OUT = DOC / "Research/GeographicAudit_Boulevard.json"
GROUPS = dict(BRIM="BrimacombeMall", HORT="StoresMall", STRX="StoresMall",
              WDL="StoresMall", CSCA="HawthornMall", SUMA="HawthornMall",
              BOOK="BookstoreMall", MUSC="MusicMall", MSL="SmithMall",
              SRC="SrcMall", AQUA="PoolMall", MINL="KeevilMall")


class Boulevard(Registration):
    def __init__(self):
        self.codes, doors, _ = inventory()
        parents = {p["SBLDG_UID"]: p["PARENT_ID"]
                   for rec in read(GIS/"ubcv_subbuildings.geojson")["features"]
                   if (p := rec["properties"])}
        self.outlines = {f["properties"]["BLDG_CODE"]: projected(f)
                         for f in read(GIS/"ubcv_buildings.geojson")["features"]}
        self.records = points(doors, parents, {self.codes[c]: c for c in GROUPS})
        self.build = read(DOC / "Previews" / REV / "Build.json")
        exports = {tag: exported(REV, tag) for tag in set(GROUPS.values())}
        self.meta, self.models = {}, {}
        for code, tag in GROUPS.items():
            self.models[code] = exports[tag]
            group = self.build[tag]
            self.meta[code] = meta = group.get(code, group)
            require(self.codes[code] in meta.get("uids", [meta.get("uid")]), f"{code} build UID")


def recreation(a, code, glass_count, metal_count, doubles, metal):
    """The two recreation studies publish distances to wall, before applied frames."""
    glass = a.parts(code, "Glazing", 2.019, glass_count)
    panels = a.parts(code, "Door leaves and frames", 2.258, metal_count)
    control = a.records[code]["controls"]
    axes = {literal_eval(key): d for key, d in a.meta[code]["door_fits"].items()}
    require(len(axes) == len(control), f"{code} door count")
    for i, pt in control.items():
        xy = min(axes, key=lambda xy: math.dist(garden_to_grid(*xy), pt["pin"]))
        fit = axes.pop(xy)
        require(math.dist(garden_to_grid(*xy), pt["pin"]) < .001, f"{code} shifted plan {i}")
        leaves = 2 if i in doubles else 1
        solid = i in metal
        mid = nearest(panels if solid else glass, pt["pin"], leaves)
        offset = (.202 if i in (1355, 1356, 1385) else .128) + (.012 if solid else .011)
        # A control can fall on either side of a wall. Identify which using the
        # measured leaf. The implied wall displacement must match the build log.
        sep = math.dist(mid[:2], garden_to_grid(*xy))
        sep = min((offset+fit, abs(offset-fit)), key=lambda val: abs(val-sep))
        a.check(code, [i], xy, [mid], 1, sep, fit+offset+.002,
                "metal leaf" if solid else "door glass")
        pt.update(group_size=leaves, wall_to_axis_m=fit)
    require(not (glass or panels or axes), f"Unused {code} doors")


def entrances(a):
    mids = a.parts("BRIM", "Entrance solids", 2.314, 11)
    for key, xyz in a.meta["BRIM"]["doors"].items():
        a.check("BRIM", [int(key)], xyz, mids, 1, .026, .57, "door panel")
    # The Stores and Keevil modules key their entrances with one-based IDs.
    mids = a.parts("HORT", "Exterior glazing", 2.33, 11)
    for key, xyz in a.meta["HORT"]["doors"].items():
        i = int(key)-1
        code, = (c for c in ("HORT", "WDL", "STRX") if i in a.records[c]["controls"])
        a.check(code, [i], xyz[:3], mids, 2 if i in (185,186,766,767) else 1, .029, .76,
                "timber leaf" if i == 614 else "door glass")
    require(not mids, "Unpaired Stores leaves")
    mids = a.parts("MINL", "Windows", 2.21, 7)
    for key, xyz in a.meta["MINL"]["doors"].items():
        a.check("MINL", [int(key)-1], xyz[:3], mids, 1, .041, .80, "door panel")
    for code, i in (("CSCA",753), ("SUMA",754)):
        mids = a.parts(code, code+" | Glazed entrance", 2.334, 1)
        a.check(code, [i], a.meta[code]["entry"], mids, 1, .081, .083)

    mids = a.parts("BOOK", "Entry metal", 2.544, 12)
    for i, x, y, n in ((526,96.733,-330.278,2), (258,67.873,-308.324,1),
                       (75,88.379,-355.59,2), (76,93.188,-351.605,1),
                       (291,48.236,-332.133,1), (73,97.229,-335.669,2)):
        a.check("BOOK", [i], (x,y), mids, n, .128, .30)
    for x, n in ((84.412,1), (91.108,2)):
        xy = garden_to_grid(x,-312.371)
        require(abs(math.dist(nearest(mids, xy, n)[:2], xy)-.128)<.001, "BOOK north doors")

    label = "Fins and double doors"
    mids = a.parts("MUSC", label, 2.119, 2)
    a.check("MUSC", [707], (-188.709,93.272), mids, 2, .279, .49, "metal leaf")
    mids = a.parts("MUSC", label, 2.127, 6)
    for i, x, y in ((1318,-210.271,101.475), (1319,-180.619,99.479),
                    (1314,-182.415,139.653), (1315,-184.805,139.653),
                    (1316,-195.264,139.653), (1317,-200.8,139.653)):
        a.check("MUSC", [i], (x,y), mids, 1, .125, 1.52, "metal leaf")

    mids = a.parts("MSL", "Main and service doors", 2.345, 4)
    for i, n in ((230,1), (676,2)):
        a.check("MSL", [i], a.meta["MSL"]["doors"][str(i)], mids, n, .126, .127)
    xy = garden_to_grid(*a.meta["MSL"]["doors"]["west companion"])
    require(abs(math.dist(mids[0][:2], xy)-.126)<.001, "MSL unindexed west door")
    recreation(a, "SRC", 19, 6, {243,244,787,1399,1400,1401,1402,1405,1406,1408},
               {236,1401,1402,1434})
    recreation(a, "AQUA", 3, 7, set(), {41,69,1355,1356,1357,1359,1385})
    return a.finalize((290,601,1134),70)


def plan_mesh(module, label):
    """Union actual projected triangles while ignoring thickness side faces."""
    obj = object_in(module, label)
    xf = np.asarray(obj["xform"]).reshape(3,4)
    pieces = []
    with module[1].open("rb") as f:
        for layer in obj["layers"]:
            pos, size = layer["xyz"]
            f.seek(pos)
            xyz = np.fromfile(f, "<f4", size//4).reshape(-1,3) @ xf[:, :3].T + xf[:, 3]
            pos, size = layer["index"]
            f.seek(pos)
            idx = np.fromfile(f, "<i4", size//4).reshape(-1,3)
            for tri in (xyz[:, (0,2)] * (1,-1))[idx]:
                poly = Polygon(tri)
                if poly.area > 1.e-8:
                    pieces.append(poly)
    return union_all(pieces)


def terraces(a):
    group = a.build["StepPool"]
    model = exported(REV, "StepPool")
    site, = (f for f in gis_features("municipal_waterfeatures")
             if f["properties"]["ASSET_UID"] == group["water_asset"] == "VWF10004")
    water = affinity.translate(projected(site), -E0, -N0)
    label = "Terrace water levels"
    mesh = plan_mesh(model, label)
    levels = np.unique(vertices(model, label)[:, 2].round(3))[::-1].tolist()
    require(levels == group["levels_m"] and len(levels)==10, "Water levels")
    missing = water.difference(mesh).area
    extra = mesh.difference(water).area
    deck = plan_mesh(model, "Route 5914 footbridge")
    route = projected(gis_features("routes")[5914])
    stations = [garden_to_grid(x,y) for x,y,z in group["bridge_profile"]]
    covered = [deck.boundary.distance(Point(p)) if deck.covers(Point(p)) else -deck.distance(Point(p))
               for p in stations]
    offsets = [route.distance(grid(p)) for p in stations]
    print(f"Terrace water GIS {water.area:.3f} / export {mesh.area:.3f} m2, "
          f"missing {missing:.3f}, excess {extra:.3f}, bridge offsets {max(offsets):.4f} m")
    require(min(covered) > -.001 and len(stations)==7, "Deck profile off mesh")
    return dict(uid=group["water_asset"], gis_area_m2=round(water.area,4), export_area_m2=round(mesh.area,4),
                gis_only_m2=round(missing,4), mesh_only_m2=round(extra,4), water_levels_m=levels,
                deck_profile_to_route_5914_m=np.round(offsets,5).tolist(),
                deck_profile_to_edge_m=np.round(covered,5).tolist())


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    a = Boulevard()
    report = dict(revision=REV, buildings=entrances(a), terraces=terraces(a))
    if args.write:
        OUT.write_text(json.dumps(report, indent=2, allow_nan=False)+"\n", encoding="utf8")


if __name__ == "__main__":
    main()
