"""Validate v017 with the project Python environment after Blender and Godot.

Use --project after Build_Neighbours.py --quick to create Sightlines.csv.
Use --reopen-log Build/Resume17.log to verify a local Blender validation run.
Without flags the checks use checked-in artifacts only.
"""
from argparse import ArgumentParser
import csv
import hashlib
import math
from pathlib import Path

from PIL import Image
from Check_Science import read
from Engineering_Views import project


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "Documentation/Previews/v017"
SRC = ROOT / "Exports/Central/v017"
STOPS = {"StudentFront": "StudentMall", "ForwardFront": "ForwardMall",
         "MonasheeFront": "ResidenceMall", "SelkirkFront": "ResidenceMall"}
LEGS = {"ESC entry", "ESC stair", "ESC landing", "FORW approach", "FORW main",
        "FORW east", "THR2 main", "THR3 main", "THR3 court"}


def require(test, message):
    if not test:
        raise ValueError(str(message))


def stations(write=False):
    rows = list(project(SRC))
    require(len(rows) == 4 and {r[0]: r[1] for r in rows} == STOPS, "Unexpected camera group")
    fields = ("view module godot_x godot_y godot_z easting northing lat lon true_heading_deg "
              "pitch_deg hfov_deg origin nearest_pano_search").split()
    path = OUT / "Sightlines.csv"
    if write:
        with path.open("w", encoding="utf8", newline="") as f:
            csv.writer(f, lineterminator="\n").writerows([fields, *rows])
        print("Projected four viewpoints to", path)
    else:
        with path.open(encoding="utf-8-sig", newline="") as f:
            require(list(csv.reader(f)) == [fields] + [list(map(str, row)) for row in rows],
                    "Stale sightlines, rerun --project")


def reopen(log):
    for version in ("v014", "v017"):
        path = ROOT / f"Blender/UBC_Phase2_{version}.blend"
        with path.open("rb") as f:
            require(f.read(4) in (b"BLEN", bytes.fromhex("28b52ffd")), f"Missing Blender data {path}")
    if log:
        text = log.read_text(encoding="utf-8-sig", errors="replace")
        for token in ("Read blend:", "UBC_Phase2_v017.blend", "//UBC_Phase2_v014.blend",
                      "Validated 33313 objects, 4 new cameras.", "Blender quit",
                      *(key+" export " for key in set(STOPS.values()))):
            require(token in text, f"Missing Blender log entry {token}")
        require("Traceback" not in text, "Blender exception")
        print("Confirmed v017 reopen, linked v014 and three exports in", log)


def controller(path, revision, count, start):
    run = read(OUT / path)
    require(not run["errors"] and run["version"] == revision and run["hz"] == 60, path)
    cycle = run["camera_cycle"]
    require(cycle["start_index"] == cycle["return_index"] == start and cycle["total"] >= 43, cycle)
    walks = run["walks"]
    require(len(walks) == count, path)
    labels = LEGS if revision == "v017" else {k for k in walks if not k.endswith("_return")}
    require(set(walks) == labels | {k+"_return" for k in labels}, f"Missing return in {path}")
    for label, leg in walks.items():
        require(leg["grounded"] and leg["air_ticks"] == 0 and leg["support_probes"] > 0, label)
        require(leg["forward_m"] > 0 and abs(leg["forward_m"] - leg["expected_m"]) < .01, label)
    length = sum(w["forward_m"] for w in walks.values())
    require(abs(length - run["walked_m"]) < .001, f"Distance mismatch {path}")
    if revision == "v017":
        require(set(run["retired"]) == {"VBL10073", "ESC | Campus envelope", "FORW | Campus envelope",
                                        "THR2 | Campus envelope", "THR3 | Campus envelope"}, "Archive")
        for leg, rise in (("ESC stair", 3.772), ("FORW main", 1.24)):
            require(abs(walks[leg]["rise_m"] - rise) < .15 and
                    abs(walks[leg+"_return"]["rise_m"] + rise) < .15, leg)
    else:
        require(len(run["crossings"]) == 12 and len(run["cameras"]) == 13, "v016 coverage")
    print(path, count, "legs", round(length, 3), "m, no airborne ticks")
    return run


def modules(run):
    cameras = {}
    triangles = 0
    tags = read(SRC / "Modules.json")
    require(len(tags) == 3 and set(tags) == set(STOPS.values()) == set(run["modules"]), "Module list")
    for tag in tags:
        folder = SRC / tag
        model = read(folder / (tag+".json"))
        test = read(folder / "Validation.json")
        require(model["source"] == "UBC_Phase2_v017.blend" and model["module"] == tag, tag)
        with (folder / (tag+".bin")).open("rb") as f:
            require(hashlib.file_digest(f, "sha256").hexdigest() == model["sha256"] == test["sha256"],
                    f"Digest mismatch {tag}")
        require(not test["errors"] and model["meshes"] == len(model["geometry"]), tag)
        total = sum(layer["triangles"] for obj in model["geometry"] for layer in obj["layers"])
        require(total == model["triangles"] and total > 0, tag)
        triangles += total
        for metric in ("triangles", "meshes", "colliders"):
            runtime = "bodies" if metric == "colliders" else metric
            require(model[metric] == test["totals"][metric] == run["modules"][tag][runtime],
                    f"{tag} {metric}")
        for name, (eye, axis, lens) in model["cameras"].items():
            info = run["cameras"][name]
            require(STOPS[name] == tag == info["owner"] and info["sightline"]["range_m"] > 0, name)
            require(math.dist(eye, info["eye"]) < .001 and math.dist(axis, info["axis"]) < .0001, name)
            require(abs(lens-info["lens_mm"]) < .001, name)
        cameras.update(model["cameras"])
    require(set(cameras) == set(run["cameras"]) == set(STOPS), "Camera inventory")
    print(triangles, "triangles across", len(tags), "modules")
    return cameras


def png(path, size):
    with Image.open(path) as im:
        require(im.format == "PNG" and im.size == size, path)
        im.verify()
    with Image.open(path) as im:
        im.load()
        require(any(hi-lo > 10 for lo, hi in im.convert("RGB").getextrema()), f"Flat frame {path}")
        return hashlib.sha256(im.tobytes()).digest()


def frames(cameras):
    images = {png(OUT/(name+".png"), (1200, 681)) for name in cameras}
    for group, names in [("GodotAfter", set(cameras)), ("Sun", {"StudentFront","ForwardFront"}),
                         ("Dusk", {"MonasheeFront","SelkirkFront"})]:
        path = OUT / group
        shots = read(path / ("Capture.json" if group == "GodotAfter" else "SelectionCapture.json"))
        require(set(shots) == names, group)
        for name, shot in shots.items():
            eye, axis, lens = cameras[name]
            require(math.dist(eye, shot["pose"]["origin_m"]) < .001, name)
            require(math.dist(axis, [-v for v in shot["pose"]["z"]]) < .0001, name)
            require(abs(math.degrees(2*math.atan(18/lens)) - shot["fov_deg"]) < .001, name)
            require((shot["width"], shot["height"]) == (1920,1090), name)
            lighting = shot["lighting"]
            if group == "Dusk":
                require(lighting["sun_energy"] == 0 and lighting["elevation_deg"] < 0, name)
            else:
                require(lighting["sun_energy"] > 0 and
                        (lighting["overcast"] > .9 if group == "GodotAfter" else lighting["overcast"] < .1),
                        name)
            images.add(png(path/(name+".png"), (1920,1090)))
    require(len(images) == 12, "Duplicate or missing captures")
    print("Four Cycles and eight Godot PNGs decoded, camera and lighting checks passed")


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--project", action="store_true")
    parser.add_argument("--reopen-log", type=Path)
    args = parser.parse_args()
    stations(args.project)
    if not args.project:
        reopen(args.reopen_log)
        frames(modules(controller("Walks.json", "v017", 18, 39)))
        controller("Walks_v016_recheck.json", "v016", 78, 26)
