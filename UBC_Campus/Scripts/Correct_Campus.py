"""Apply the exterior survey after Academic_Roofs on the assembled campus."""
import importlib
import json
from pathlib import Path
import sys
import traceback

import bpy

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT / "Scripts") not in sys.path:
    sys.path.insert(0, str(ROOT / "Scripts"))
from Corrections import common as C

MODULES = ("Barber", "East", "Core", "Buchanan", "Science", "Housing", "Arts",
           "South", "Ancillary", "Construction")
LOG = ROOT / "Build/Post/Corrections"


def apply(scene, stem=None):
    if scene.get("exterior_survey"):
        raise ValueError("Exterior survey already installed")
    if C.results and getattr(C, "source_id", None) != scene.session_uid:
        raise RuntimeError("Run each scene in a fresh Blender process")
    C.source_id = scene.session_uid
    errors = []
    for name in MODULES:
        if name in C.results:
            continue
        print("Begin", name, flush=True)
        C.start(scene, name)
        try:
            module = importlib.reload(importlib.import_module("Corrections." + name))
            result = module.apply(scene)
            bpy.context.view_layer.update()
            C.results[name] = result
            print("Applied", name, len(C.records), flush=True)
        except Exception:
            traceback.print_exc()
            errors.append(name)
            C.rollback()
    if errors:
        raise ValueError("Incomplete corrections " + str(errors))
    check(scene, stem)
    scene["exterior_survey"] = ", ".join(MODULES)
    return dict(C.results)


def check(scene, stem=None):
    for name, row in C.records.items():
        obj = row["obj"]
        if scene.objects.get(obj.name) != obj or (row["action"] == "hide" and not obj.hide_render):
            raise ValueError("Incorrect object state " + name)
    LOG.mkdir(parents=True, exist_ok=True)
    stem = stem or Path(bpy.data.filepath).stem
    data = {"modules": C.results, "changes": {n: [r["action"], r["module"]]
            for n, r in C.records.items()}}
    (LOG / (stem + ".json")).write_text(json.dumps(data, ensure_ascii=False,
        indent=2, default=str), encoding="utf-8")
    print("Survey", stem, len(C.results), len(C.records), flush=True)


def export():
    import Survey_Export
    Survey_Export.write(C.records, ROOT / "Godot/World/Street")


def stage(scene):
    if set(C.results) != set(MODULES):
        raise RuntimeError("Incomplete survey")
    path = Path(bpy.data.filepath)
    target = path.with_name(path.stem + "_Corrected.blend")
    if target.exists():
        raise FileExistsError(target)
    saved = bpy.ops.wm.save_as_mainfile(filepath=str(target), copy=True,
                                       compress=True, relative_remap=False)
    if "FINISHED" not in saved:
        raise RuntimeError("Cannot save " + target.name)


if __name__ == "__main__":
    source = Path(bpy.data.filepath)
    if source.stem not in {"UBC_Phase2_v071" + suffix for suffix in ("", "_Ultra", "_Weather")}:
        raise RuntimeError("Select a v071 campus assembly")
    if source.with_name(source.stem + "_Corrected.blend").exists():
        raise FileExistsError("Corrected sibling already present")
    apply(bpy.context.scene)
    if "--export-survey" in sys.argv:
        export()
    stage(bpy.context.scene)
