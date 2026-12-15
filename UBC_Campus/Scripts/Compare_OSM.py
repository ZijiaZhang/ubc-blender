"""Generate a separate ODbL comparison report. No model files are written."""
from __future__ import annotations

import csv
import json
import re
from collections import Counter
from pathlib import Path

import osmium
import pyproj
import shapely as shp


ROOT = Path(__file__).resolve().parents[1]
REF = ROOT / "References"
OSM = REF / "GIS/OSM"
DOC = ROOT / "Documentation"
TO_UTM = pyproj.Transformer.from_crs(4326, 32610, always_xy=True)
CORE = ("CLCK", "KLIB", "IBLC", "BUTO", "CHEM", "ANGU", "LIFE", "NEST", "BOOK", "AQUA")
MIN_COVER = 0.20
MIN_AREA = 200.0
NOTICE = "Map data © OpenStreetMap contributors | https://www.openstreetmap.org/copyright"
LICENSE = "https://opendatacommons.org/licenses/odbl/1-0/"


def projected(geom):
    g = shp.transform(geom, TO_UTM.transform, interleaved=False)
    return g if g.is_valid else shp.make_valid(g)


def geojson(name):
    for item in json.loads((REF / name).read_bytes())["features"]:
        yield projected(shp.geometry.shape(item["geometry"])), item["properties"]


def osm_buildings(boundary):
    encoder = osmium.geom.WKBFactory()
    for a in osmium.FileProcessor(OSM / "ubc.osm.pbf").with_locations().with_areas():
        if not a.is_area() or a.tags.get("building") in {None, "no"}:
            continue
        g = projected(shp.from_wkb(encoder.create_multipolygon(a)))
        if g.area <= 0 or not boundary.covers(g.representative_point()):
            continue
        obj = ("way/" if a.from_way() else "relation/") + str(a.orig_id())
        yield g, dict(a.tags), obj


def best_overlap(geom, index):
    # Account for UBC campuses where a single building ID covers several blocks.
    ids = index.query(geom, predicate="intersects")
    if len(ids):
        clips = shp.intersection(index.geometries[ids], geom)
        areas = shp.area(clips)
        top = areas.argmax()
        if areas[top] > 0:
            return ids[top], shp.union_all(clips).area / geom.area, areas[top] / geom.area
    return index.nearest(geom), 0., 0.


def metre_value(v):
    if v and re.fullmatch(r"\d+(\.\d+)?\s*m?", v):
        return float(v.rstrip("m"))
    return None


def rows_for(boundary, buildings):
    index = shp.STRtree([g for g, _ in buildings])
    for geom, tags, ref in osm_buildings(boundary):
        idx, cover, best = best_overlap(geom, index)
        match, p = buildings[idx]
        height = metre_value(tags.get("height"))
        offset = (height - p["BLDG_HEIGHT"]) if height and p["BLDG_HEIGHT"] and best >= .5 else None
        status = "matched"
        if cover < MIN_COVER:
            status = "review" if tags.get("name") or geom.area >= MIN_AREA else "minor"
        elif best < .5:
            status = "partial"
        yield dict(status=status, osm_ref=ref, osm_name=tags.get("name", ""),
                   osm_type=tags["building"], osm_area_m2=round(geom.area, 1),
                   ubc_cover_pct=round(cover*100, 2), best_cover_pct=round(best*100, 2),
                   distance_m=round(geom.distance(match), 2), ubc_near_or_best_uid=p["BLDG_UID"],
                   ubc_code=p["BLDG_CODE"], ubc_name=p["NAME"], ubc_status=p["CONSTR_STATUS"],
                   ubc_height_m=p["BLDG_HEIGHT"], osm_height=tags.get("height"),
                   osm_minus_ubc_m=round(offset, 3) if offset is not None else None,
                   ubc_total_floors=p["MAX_FLOORS"], osm_above_grade=tags.get("building:levels"),
                   osm_attribution=NOTICE, license=LICENSE)


def display(v):
    return "—" if v is None or v == "" else str(v).replace("|", " / ")


def link(row):
    ref = row["osm_ref"]
    return f"[{ref}](https://www.openstreetmap.org/{ref})"


def make_report(rows, buildings):
    counts = Counter(row["status"] for row in rows)
    stamp = json.loads((OSM / "provenance.json").read_bytes())["snapshot_utc"]
    lines = [
        "# UBC footprint and height review",
        "",
        f"Map data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), "
        f"{stamp[:10]}. The comparison tables and [CSV](OSM_Comparison.csv) are available "
        f"under the [Open Database License 1.0]({LICENSE}). "
        "[UBC Geospatial Open Data](https://github.com/UBCGeodata/ubc-geospatial-opendata) "
        "provides the building inventory and legal boundary under "
        "[PDDL 1.0](https://opendatacommons.org/licenses/pddl/1-0/). "
        "See [source and reuse notes](OSM.md).",
        "",
        f"The comparison covers **{len(rows)} OSM building areas** with a point on the "
        f"surface inside UBC’s legal polygon and **{len(buildings)} UBC building records** "
        "including planned, under-construction and multi-part footprints. "
        "The counts have different units. A UBC record can cover many OSM outlines.",
        "",
        "## Priority checks",
        "",
        f"**{counts['review']} named or large outlines** and **{counts['minor']} smaller unnamed outlines** "
        "have less than 20% of their mapped area covered by the combined UBC building polygons. "
        "Check these sites against dated survey or construction references. Differences can "
        "reflect demolition, relocation, sheds, covered walkways, classification or registration "
        "offsets. This report makes no edits to Blender or the building inventory.",
        "",
        "The table lists every flagged named feature and every flagged footprint at least "
        f"{MIN_AREA:g} m². The last column identifies the closest UBC footprint or the one with "
        "the largest overlap, solely as a location cue. Distances are measured edge to edge.",
        "",
        "| OSM feature | Source | m² | Covered | Gap (m) | Nearby UBC record |",
        "|---|---|---:|---:|---:|---|",
    ]
    for r in rows:
        if r["status"] == "review":
            label = r['osm_name'] or ("Unnamed building" if r['osm_type'] == 'yes' else r['osm_type'])
            lines.append(f"| {display(label)} | {link(r)} | "
                         f"{r['osm_area_m2']:,.0f} | {r['ubc_cover_pct']:.1f}% | "
                         f"{r['distance_m']:.1f} | {display(r['ubc_name'])} |")
    lines.extend([
        "",
        "## Central campus and explicit height tags",
        "",
        "The table includes the highest-overlap OSM outline by intersection area for each "
        "selected central campus record plus every other OSM building with a numeric height "
        "and at least 50% overlap with one UBC record. Δ is OSM minus UBC. A dash indicates "
        "an unavailable tag or an unpaired value.",
        "",
        "| UBC name | OSM outline | UBC m | OSM m | Δ m | UBC total floors | OSM above ground |",
        "|---|---|---:|---:|---:|---:|---:|",
    ])
    matched = [r for r in rows if r["status"] == "matched"]
    selected = []
    for code in CORE:
        choices = [r for r in matched if r["ubc_code"] == code]
        if choices:
            selected.append(max(choices, key=lambda r: r["best_cover_pct"] * r["osm_area_m2"]))
    selected += [r for r in matched if r not in selected and metre_value(r["osm_height"])]
    for r in selected:
        values = (display(r["ubc_name"]), link(r), display(r["ubc_height_m"]),
                  display(metre_value(r["osm_height"])), display(r["osm_minus_ubc_m"]),
                  display(r["ubc_total_floors"]), display(r["osm_above_grade"]))
        lines.append("| " + " | ".join(values) + " |")
    lines.extend([
        "",
        "**Orchard Commons warrants a separate tower check.** The "
        "[2013 design statement](https://planning.ubc.ca/sites/default/files/2019-12/DP13034-Description.pdf#page=5) "
        "places the residential roofs 51.15 m above Education Lane and the top of the mechanical "
        "structures at 53.75 m. The [revised 2014 sections](https://planning.ubc.ca/sites/default/files/2019-12/DP13034-Elev_0.pdf#page=7) "
        "show different north and south roof elevations. Verify as-built heights per wing before "
        "treating any single footprint-wide value as final. These drawings are cited for comparison only.",
        "",
        "Use the UBC grade-to-highest-roof dimension as a first estimate. Interpret the "
        "[UBC fields](../References/Buildings/ubcv_buildings_fields.csv) carefully. "
        "MAX_FLOORS counts floors below grade as well. OSM "
        "[building levels](https://wiki.openstreetmap.org/wiki/Key:building:levels) "
        "exclude underground and roof levels. [OSM height](https://wiki.openstreetmap.org/wiki/Key:height) "
        "uses the lowest point of contact with terrain. On slopes, two heights may use "
        "different ground references. Verify stepped wings and basements before detailing.",
        "",
        "## Audit method",
        "",
        "Run Scripts/Compare_OSM.py with the project GIS Python. It assembles OSM building "
        "multipolygons, excludes building parts without a building tag, projects both inputs "
        "to EPSG:32610, and measures the union of intersecting UBC polygons within each "
        "OSM outline. A representative point selects the area, and coverage uses the full outline. "
        "This checks footprint overlap, independent of name. The nearest candidate on a zero-overlap "
        "row must not be interpreted as an identity match.",
        "",
        f"The CSV marks {counts['matched']} rows matched at ≥50% coverage by one UBC record "
        f"and {counts['partial']} rows partial at ≥20% combined coverage with no such match. "
        "It also includes the review and minor rows counted above. Floor and height comparisons "
        "should only be made after visually confirming the same structure and construction date.",
        "",
    ])
    return "\n".join(lines)


def main():
    boundary = shp.union_all([g for g, _ in geojson("GIS/ubcv_legal_boundary.geojson")])
    buildings = list(geojson("Buildings/ubcv_buildings.geojson"))
    rows = sorted(rows_for(boundary, buildings), key=lambda r: (-r["osm_area_m2"], r["osm_ref"]))
    if not rows:
        raise ValueError("No OSM building areas inside the legal boundary")
    report = make_report(rows, buildings)
    DOC.mkdir(exist_ok=True, parents=True)
    with (DOC / "OSM_Comparison.csv").open("w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)
    (DOC / "OSM_Comparison.md").write_text(report, encoding="utf-8")
    print(len(rows), dict(Counter(r["status"] for r in rows)))


if __name__ == "__main__":
    main()
