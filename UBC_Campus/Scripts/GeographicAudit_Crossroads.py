"""Measure v018 door and passage geometry against UBC GIS in local UTM metres.

Read-only by default. --write regenerates GeographicAudit_Crossroads.json.
Requires the v016 and v018 raw visual exports. No Blender or Godot session.
"""
from argparse import ArgumentParser
import json
import math

import numpy as np
from shapely import transform
from shapely.geometry import LineString, Point, shape

from GeographicAudit_MainMall import (
    DOC, E0, EARTH, GIS, N0, ROOT, UTM, digest, garden_to_grid,
    inventory, local, read, require, rows,
)

OUT = DOC / "Research/GeographicAudit_Crossroads.json"
STUDIES = dict(EDC="DesignMall", MCML="MacMillanMall", SCRF="ScarfeMall",
               FRWO="WoodMall", ALSC="LadhaMall", NINE="NineMall",
               **{f"THR{i}": "HomesMall" for i in range(1, 6)})


def exported(revision, tag):
    path = ROOT / "Exports/Central" / revision / tag
    model, payload = read(path / (tag+".json")), path / (tag+".bin")
    require(model["module"] == tag and model["source"] == f"UBC_Phase2_{revision}.blend", tag)
    require(digest(payload) == model["sha256"], f"Mesh digest mismatch in {tag}")
    return model, payload


def components(module, label, materials):
    """Connect triangles by welded XYZ, including edges split for flat normals.

    The components sampled here are symmetrical cuboids, sometimes bevelled.
    Their bounding-box centres survive arbitrary rotation around the vertical.
    """
    model, payload = module
    obj, = (obj for obj in model["geometry"] if obj["label"] == label)
    xf = np.array(obj["xform"]).reshape(3, 4)
    with payload.open("rb") as f:
        for layer in obj["layers"]:
            if layer["mat"] not in materials:
                continue
            pos, size = layer["xyz"]
            f.seek(pos)
            xyz = np.fromfile(f, "<f4", size//4).reshape(-1, 3)
            xyz, inverse = np.unique(xyz, axis=0, return_inverse=True)
            xyz = xyz @ xf[:, :3].T + xf[:, 3]
            xyz = xyz[:, (0, 2, 1)] * (1, -1, 1)
            pos, size = layer["index"]
            f.seek(pos)
            tris = inverse.ravel()[np.fromfile(f, "<i4", size//4).reshape(-1, 3)]
            links = {}
            for tri in tris:
                for i in tri:
                    links.setdefault(i, set()).update(tri)
            while links:
                group, pending = set(), {next(iter(links))}
                while pending:
                    i = pending.pop()
                    group.add(i)
                    pending.update(links.pop(i) - group)
                points = xyz[list(group)]
                mid = (points.min(0) + points.max(0)) / 2
                yield mid, np.ptp(points[:, 2])


def box_center(model, label, adjustment=0):
    obj, = (box for box in model["boxes"] if box["label"] == label)
    xf = np.array(obj["xform"]).reshape(3, 4)
    x, h, z = xf @ np.array([*obj["offset"], 1]) + adjustment*xf[:, 0]
    return np.array([x, -z, h])


def nearest(controls, xy, count=1):
    controls.sort(key=lambda p: math.dist(p[:2], xy))
    require(len(controls) >= count, f"Missing control near {xy}")
    selected = controls[:count]
    del controls[:count]
    return np.mean(selected, axis=0)


def audit(codes, entrances, footprints):
    build = read(DOC / "Previews/v018/Build.json")
    exports = {tag: exported("v018", tag) for tag in sorted(set(STUDIES.values()))}
    old, _ = exported("v016", "WestGateMall")
    parents = {p["SBLDG_UID"]: p["PARENT_ID"]
               for rec in read(GIS/"ubcv_subbuildings.geojson")["features"] if (p := rec["properties"])}
    by_uid = {codes[code]: code for code in STUDIES}
    pins = {}
    checks = {}
    for code, module in STUDIES.items():
        meta = build[module] if module != "HomesMall" else build[module][code]
        require(meta["uid"] == codes[code], f"Wrong UBC building in {module}")
        checks[code] = dict(uid=codes[code], controls={})
    for index, f in enumerate(entrances):
        p = f["properties"]
        ref = p["BLDG_UID"]
        code = by_uid.get(parents.get(ref, ref))
        if not code or p["STATUS"] != "Current":
            continue
        x, y = pins[index] = local(*f["geometry"]["coordinates"])
        gap = footprints[code].boundary.distance(Point(E0+x, N0+y))
        checks[code]["controls"][index] = dict(source_uid=ref, type=p["ENTRANCE_TYPE"],
            gis_to_outline_m=round(gap, 4), gis_en_m=[round(x, 4), round(y, 4)])

    def measure(code, index, kind, mid, limit, anchor=None, projection=None):
        point = checks[code]["controls"][index]
        require("source" not in point, f"Duplicate match for {index}")
        delta = np.subtract(mid[:2], pins[index])
        gap = math.hypot(*delta)
        require(gap < limit, f"{code} entrance {index} moved by {gap:.4f} m")
        point.update(source=kind, delta_en_m=np.round(delta, 4).tolist(), offset_m=round(gap, 5))
        if anchor is not None:
            shift = math.dist(anchor, pins[index])
            residual = math.dist(mid[:2], anchor)
            require(abs(residual-projection) < .001, f"Mesh to build axis mismatch at {index}")
            point.update(axis_to_gis_m=round(shift, 5), mesh_to_axis_m=round(residual, 5))
        return point

    def solids(code, name, materials, height, number):
        parts = components(exports[STUDIES[code]], name, materials)
        result = [mid for mid, h in parts if abs(h-height) < .0005]
        require(len(result) == number, f"{code} {len(result)} {name} solids, expected {number}")
        return result

    # Count both leaves of the EDC main pair, and test the unnamed upper
    # opening against the build only. The latter has no matched UBC pin.
    panels = solids("EDC", "EDC | Thresholds and exterior doors", {"Parallax | Window 0"}, 2.294, 8)
    anchors = build["DesignMall"]["doors"]
    for index, key in [(442, "main"), (626, "west"), (1144, "workshop"), (1146, "deck"),
                       (1148, "north"), (1149, "north service"), (None, "upper")]:
        axis = garden_to_grid(*anchors[key])
        centre = nearest(panels, axis, 2 if key == "main" else 1)
        require(abs(centre[2] - anchors[key][2] - 1.147) < .001, key)
        if index is not None:
            measure("EDC", index, "glazing", centre, .18, axis, .094)
        else:
            require(abs(math.dist(axis, centre[:2])-.094) < .001, "EDC upper glazing")

    panels = solids("MCML", "MCML | Service doors and court entries",
                    {"MCML | Bronze enamel", "WestGate | Charcoal"}, 2.177, 19)
    for number, info in build["MacMillanMall"]["supplementary_doors"].items():
        index = int(number)-1  # This module uses one-based door numbers.
        axis = garden_to_grid(*info["garden_xyz_m"])
        centre = nearest(panels, axis, 2 if index in (1343, 374, 1353, 1354) else 1)
        p = measure("MCML", index, "door leaves", centre, .87, axis, 0)
        require(abs(p["offset_m"]-info["horizontal_error_m"]) < .001, f"MCML {index}")
    for i, name in [(151, "MCML street doors"), (618, "MCML court doors.001")]:
        measure("MCML", i, "v016 collider", box_center(old, "WestGate | "+name), 1.10)

    gaskets = {"Street | Black gasket"}
    panels = solids("SCRF", "Scarfe | Entrance metalwork", gaskets, 2.944, 9)
    for number, shift in build["ScarfeMall"]["door_offsets_m"].items():
        i = int(number)
        # Proxy extends 36 mm from the insertion axis. Dark panel is recessed 42 mm.
        axis = box_center(exports["ScarfeMall"][0], "Scarfe | Door "+number, -.036)[:2]
        p = measure("SCRF", i, "frame backing", nearest(panels, axis), 4.22, axis, .042)
        require(abs(p["axis_to_gis_m"]-shift) < .001, f"SCRF {i}")

    panels = [mid for mid, h in components(exports["WoodMall"], "FRWO | Doors and seals", gaskets)
              if 2.1 < h < 2.7]
    require(len(panels) == 15, "Frederic Wood door count")
    for i in (1265, 1322, 1323, 1324, 1266, 1273, 1275, 1276, 1278, 1279, 1320, 1321, 240):
        service = i not in (1265, 1322, 1323, 1324)
        measure("FRWO", i, "service seal" if service else "meeting stile",
                nearest(panels, pins[i]), 1.12 if service else 1.58)

    panels = solids("ALSC", "ALSC | Main and tertiary door groups", {"Parallax | Window 1"}, 2.27, 2)
    for i, door in [(762, "main"), (139, "east")]:
        axis = garden_to_grid(*build["LadhaMall"][door])
        measure("ALSC", i, "glazing", nearest(panels, axis), .026, axis, .024)
    panels = solids("NINE", "NINE | Bronze bars, Juliet rails and fall pipes", {"Nine | Bronze"}, 2.693, 9)
    # The nine door controls are already in the UTM grid, unlike the other modules.
    for j, door in enumerate(build["NineMall"]["doors"]):
        centre = nearest(panels, door[:2])
        require(abs(math.dist(centre[:2], door[:2])-.065) < .001, f"NINE door {j+1}")
        if j == 0:
            measure("NINE", 419, "bronze backing", centre, .41, door[:2], .065)
    panels = solids("THR3", "THR3 | Thresholds and lighting", gaskets, 2.34, 19)
    for i in (738, 869):
        measure("THR3", i, "frame backing", nearest(panels, pins[i]), 1.30)

    # The five courtyard pins are on passage axes, far from the street piers.
    # Recover the centreline independently from each pair of cast pier plinths.
    for j, i in enumerate((330, 690, 399, 600, 723), 1):
        code = f"THR{j}"
        a, b = solids(code, code+" | Columns and rails", {"Garden | Coping"}, .461, 2)
        v = b[:2]-a[:2]
        width = math.hypot(*v)
        require(abs(width-3.728) < .001, code+" pier spacing")
        mid = (a[:2]+b[:2])/2
        projected = pins[i] + np.dot(mid-pins[i], v)*v / (width*width)
        p = measure(code, i, "through-path axis", projected, .002)
        p["distance_along_path_to_piers_m"] = round(math.dist(mid, projected), 4)
        p["jamb_station_range_m"] = build["HomesMall"][code]["courtyard_edge_m"]

    skipped = {1145, 1147, 1346, 184, 1280, 1281, 1325, 863, 864}
    missing = {i for group in checks.values() for i, pt in group["controls"].items() if "source" not in pt}
    require(missing == skipped and len(pins) == 64, f"Changed entrance coverage {missing}")
    for group in checks.values():
        for i, pt in group["controls"].items():
            if i in skipped:
                pt["source"] = "unpaired"
    return checks


# Resolved stations from live Google Maps review on 13 December 2026. Keep
# the original ID for attribution where a viewpoint lookup selected a neighbour.
# Source station, date displayed, latitude, longitude, heading, panorama ID.
OBSERVATIONS = (
    ("F08", "2019-07", 49.2622161, -123.2480034, 333.71, "bv3zK1bXWrOreJEFT_gucg"),
    ("", "2019-07", 49.2620928, -123.2483607, 358, "2S_p44MEgpaWY6iEdQ539g"),
    ("", "2019-07", 49.2613729, -123.2515332, 108, "CIHM0ogKEICAgIDL0uWq0QE"),
    ("MCML_W", "2022-07", 49.2611819, -123.2515113, 80.92, "CIHM0ogKEICAgICu7KiZjAE"),
    ("MCML_S", "2022-07", 49.2606644, -123.2504695, 310, "CIHM0ogKEICAgICujMnr8wE"),
    ("F14", "2019-07", 49.2642626, -123.2523308, 232.1, "CIHM0ogKEICAgIDa_dLIuAE"),
    ("", "2019-07", 49.2641752, -123.2526421, 232.1, "CIHM0ogKEICAgIDavcTNEw"),
    ("SCRF_N", "2022-06", 49.2643766, -123.2538075, 148.74, "CIHM0ogKEICAgICOh8e3Rw"),
    ("SCRF_W", "2020-10", 49.2642094, -123.2541901, 103.85, "CIHM0ogKEICAgIDqvfiojgE"),
    ("SCRF_S", "2019-07", 49.2633865, -123.2526507, 352.15, "CIHM0ogKEICAgIDa_eLBZA"),
    ("R09", "2019-07", 49.2682028, -123.2565298, 246.33, "CIHM0ogKEICAgIDag7CmcA"),
    ("FRWO_N", "2019-07", 49.268408, -123.2573168, 147.32, "CIHM0ogKEICAgIDa3bnk0AE"),
    ("C13", "2022-06", 49.2662533, -123.2509368, 230, "CIHM0ogKEICAgICOh4fWzgE"),
    ("", "2022-06", 49.2661349, -123.2510841, 204.59, "CIHM0ogKEICAgICOh6eoeA"),
    ("ALSC_N", "2018-03", 49.2664505, -123.2511266, 197, "CIHM0ogKEICAgID4nrXymAE"),
    ("D13", "2024-08", 49.2597064, -123.2470317, 186.03, "gPnR7lBMBFAuJ-8v5FAODA"),
    ("T15", "2022-07", 49.2596279, -123.2516106, 84.19, "CIHM0ogKEICAgICu6u6pEw"),
    ("T15", "2022-07", 49.2596279, -123.2516106, 46, "CIHM0ogKEICAgICu6u6pEw"),
    ("T16", "2024-08", 49.258782, -123.2499402, 35.97, "2VmrnZJfoEydi8Y7w0swDQ"),
    ("EOS_N", "2022-07", 49.2630118, -123.2530274, 150.22, "CIHM0ogKEICAgICuvse0ZQ"),
    ("EOS_S", "2022-07", 49.2619577, -123.2520679, 320.67, "CIHM0ogKEICAgICu9MagRA"),
    ("EOS_W", "2020-10", 49.2620138, -123.2526015, 57.36, "CIHM0ogKEICAgIDqvfiongE"),
    ("CIRS_S", "2018-09", 49.2618212, -123.2529791, 329, "ykb86W-TC5WcqnLpymQk4w"),
    ("CIRS_W", "2022-07", 49.2618012, -123.2535191, 70, "CIHM0ogKEICAgICu6sWjSg"),
    ("CIRS_N", "2018-05", 49.2623614, -123.2537475, 120, "CIHM0ogKEICAgIDL0qmugwE"),
    ("CHPH_S", "2011-08", 49.2652774, -123.2517643, 353.7, "ix-piRi_YGiR5TEB4bkFEA"),
    ("CHPH_W", "2022-06", 49.2660541, -123.2525042, 89.3, "CIHM0ogKEICAgICOh8-i5AE"),
    ("CHPH_E", "2022-06", 49.2662554, -123.2509447, 202.29, "CIHM0ogKEICAgICOh8fkvQE"),
    ("", "2022-06", 49.2653232, -123.2510729, 325, "CIHM0ogKEICAgICOh_ejKg"),
    ("RCN_N", "2019-07", 49.268541, -123.2501939, 161.38, "CIHM0ogKEICAgIDag7jf6AE"),
    ("RCN_E", "2026-09", 49.268497, -123.2497225, 188, "CIABIhBFAYD-SElUIYOK4NCuNjun"),
    ("HORT_N", "2018-09", 49.2618212, -123.2529791, 161.79, "ykb86W-TC5WcqnLpymQk4w"),
    ("HORT_E", "2018-09", 49.2612811, -123.2523523, 286.16, "TgX11y2Lq6fxvHyONT52Rw"),
    ("WDL_W", "2018-09", 49.2612811, -123.2523523, 11.804, "TgX11y2Lq6fxvHyONT52Rw"),
    ("F15", "2019-07", 49.2651664, -123.2502945, 243, "CIHM0ogKEICAgIDa_Yj3jwE"),
    ("", "2019-07", 49.2653596, -123.2504815, 153.39, "CIHM0ogKEICAgIDa_cz5Fg"),
    ("", "2019-07", 49.2653596, -123.2504815, 224.53, "CIHM0ogKEICAgIDa_cz5Fg"),
    ("BOOK_S", "2024-08", 49.2641673, -123.250379, 336.15, "bp9KYMpesSgCWuP0f2te2g"),
    ("BOOK_W", "2016-08", 49.2649002, -123.2517014, 63.17, "CIHM0ogKEICAgIDq8_3HoQE"),
    ("F06", "2019-07", 49.2617795, -123.2487368, 88.95, "-biSScnfGnxpy4RITR_OGg"),
    ("", "2022-05", 49.2615441, -123.2485266, 11.52, "1cmQkviSZ3E4bhjXdvBmVg"),
    ("BRIM_N", "2019-07", 49.2620928, -123.2483607, 146.97, "2S_p44MEgpaWY6iEdQ539g"),
    ("", "2024-08", 49.2623194, -123.2476485, 236.26, "f_PRXTSMxUrbyA-hXCIY8Q"),
)


def bearings(footprints):
    """First horizontal footprint intersection, ignoring elevation and foliage."""
    stations = {r["id"]: r for r in rows("Campus_Observations.csv")}
    stations.update({r["code"]+"_"+r["side"]: r for r in rows("Facade_Review.csv")})
    results = []
    for source, date, lat, lon, heading, pano in OBSERVATIONS:
        xy = UTM.transform(lon, lat)
        end = EARTH.fwd(lon, lat, heading, 120)
        ray = LineString([xy, UTM.transform(*end[:2])])
        pt = Point(xy)
        hits = [(pt.distance(poly.intersection(ray)), key)
                for key, poly in footprints.items() if poly.intersects(ray)]
        distance, code = min(hits) if hits else (None, None)
        shift = None
        if source:
            station = stations[source]
            asked = UTM.transform(float(station["longitude"]), float(station["latitude"]))
            shift = round(math.dist(xy, asked), 3)
        link = f"https://www.google.com/maps/@?api=1&map_action=pano&pano={pano}&heading={heading}"
        results.append(dict(station=source or None, shift_m=shift, date=date, latitude=lat,
                            longitude=lon, heading_deg=heading, first_outline=code,
                            distance_m=round(distance, 3) if hits else None, source=link))
    return results


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    codes, doors, _ = inventory()
    footprints = {f["properties"]["BLDG_CODE"]:
                  transform(shape(f["geometry"]), UTM.transform, interleaved=False)
                  for f in read(GIS/"ubcv_buildings.geojson")["features"]}
    checks = audit(codes, doors, footprints)
    for code, group in checks.items():
        records = group["controls"]
        shifts = [p["offset_m"] for p in records.values() if "offset_m" in p]
        print(f"{code:5} {group['uid']} {len(shifts):2}/{len(records):2} max {max(shifts):.4f} m")
    views = bearings(footprints)
    print(f"{len(views)} registered bearings, {sum(r['shift_m'] is not None for r in views)} station comparisons")
    if args.write:
        report = dict(entrances=checks, observed_bearings=views)
        OUT.write_text(json.dumps(report, indent=2, allow_nan=False)+"\n", encoding="utf8")


if __name__ == "__main__":
    main()
