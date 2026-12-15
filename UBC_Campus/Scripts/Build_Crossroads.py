"""Assemble v018 from an unmodified v017. Reopen v018 to export and render."""
import importlib
import json
from pathlib import Path
import runpy
import sys

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))
from Street_Views import args, BASE
from Build_Neighbours import validate as validate_parent, ARCHIVE as PRIOR_ARCHIVE
import Export_Mall_South as export


PREV = BASE / "Blender/UBC_Phase2_v017.blend"
TARGET = BASE / "Blender/UBC_Phase2_v018.blend"
OUT = BASE / "Documentation/Previews/v018"
STORE = BASE / "Exports/Central/v018"
MODULES = {
    "DesignMall": "EastEngineering_Design",
    "MacMillanMall": "WestStudies_MacMillan",
    "HomesMall": "ThunderbirdHomes_Blocks",
    "ScarfeMall": "UniversityStudies_Scarfe",
    "WoodMall": "NorthArts_Theatre",
    "LadhaMall": "ScienceStudies_Ladha",
    "NineMall": "RecreationStudies_Nine",
    "ThunderbirdKerbs": "StreetStudies_Thunderbird",
    "SouthernRoots": "LandscapeStudies_SouthernRoots",
}
ARCHIVE = "91 | Survey · crossroads before v018"
REPLACE = ("EDC", "THR1", "THR4", "THR5", "SCRF", "FRWO", "ALSC", "NINE")
MASSES = (*REPLACE, "THR2", "THR3")
ENVELOPES = (*REPLACE, "MCML")


def module(scene, tag):
    matches = [c for c in scene.collection.children if c.get("godot_module") == tag]
    assert len(matches) == 1, (tag, [c.name for c in matches])
    return matches[0]


def views(scene):
    names = []
    for tag in MODULES:
        col = module(scene, tag)
        assert not col.library and not col.hide_render and not col.hide_viewport, tag
        cameras = [o.name for o in col.all_objects if o.type == "CAMERA" and not o.get("skip_godot")]
        assert cameras and all(name.isalnum() and name.isascii() for name in cameras), (tag,cameras)
        names.extend(cameras)
    assert len(names) == len(set(names)) == 18, names
    return names


def retire(scene):
    """Keep the linked v014 library and all earlier survey archives unchanged."""
    children = scene.collection.children
    assert ARCHIVE not in children
    archive = bpy.data.collections.new(ARCHIVE)
    archive.hide_render = archive.hide_viewport = True
    children.link(archive)
    objects = [scene.objects[code+" | Campus envelope"] for code in ENVELOPES]
    for code in MASSES:
        block, = [o for o in scene.objects if o.name.startswith("BLD_"+code+"_") and "uid" in o]
        objects.append(block)
    for obj in objects:
        old, = [c for c in children if obj.name in c.objects]
        assert old != archive and not old.hide_render, (old.name,obj.name)
        # CentralSkin is still a linked collection in the v017 scene.
        # Copy just its membership list, retaining all v014 mesh references.
        if old.library:
            local = old.copy()
            children.unlink(old)
            children.link(local)
            old = local
        archive.objects.link(obj)
        old.objects.unlink(obj)
    residence = module(scene,"ResidenceMall")
    assert not residence.library
    residence.hide_render = residence.hide_viewport = True
    bpy.context.view_layer.update()


def validate(scene):
    assert scene["ground_version"] == "v018"
    assert scene.unit_settings.scale_length == 1. and (scene["Easting"],scene["Northing"]) == (481536,5457152)
    assert len(bpy.data.libraries) == 1 and bpy.data.libraries[0].filepath == "//UBC_Phase2_v014.blend"
    assert not bpy.data.libraries[0].is_missing and not any(o.is_missing for o in scene.objects)
    assert sum("tree_id" in o for o in scene.objects) == 14887
    assert sum("sector_id" in o for o in scene.objects) == 266
    assert sum("source_uid" in o and o.type == "CAMERA" for o in scene.objects) == 1777
    assert sum("source_building" in o for o in scene.objects) == 406
    assert sum("uid" in o and o.name.startswith("BLD_") for o in scene.objects) == 446
    archive = scene.collection.children[ARCHIVE]
    assert archive.hide_render and archive.hide_viewport
    assert len(archive.objects) == len(MASSES)+len(ENVELOPES)
    assert {o.name.split("_")[1] for o in archive.objects if o.name.startswith("BLD_")} == set(MASSES)
    assert all(code+" | Campus envelope" in archive.objects for code in ENVELOPES)
    prior = scene.collection.children[PRIOR_ARCHIVE]
    assert prior.hide_render and len(prior.objects) == 5
    assert all(code+" | Campus envelope" in prior.objects for code in ("THR2","THR3"))
    residence = module(scene,"ResidenceMall")
    assert residence.hide_render and residence.hide_viewport
    assert all(residence.objects[k].type == "CAMERA" for k in ("MonasheeFront","SelkirkFront"))
    assert all(scene.objects[k].type == "CAMERA" for k in ("StudentFront","ForwardFront","ForestFront","KaiserPath"))
    assert not [im.name for im in bpy.data.images if im.users and im.source == "FILE" and not im.packed_file]
    stations = views(scene)
    assert stations == scene["crossroads_views"].split(",")
    print("Validated",len(scene.objects),"objects,",len(stations),"new cameras:",",".join(stations),flush=True)
    return stations


def run():
    opts = args()
    scene = bpy.context.scene
    mods = {tag: importlib.import_module(name) for tag,name in MODULES.items()}
    for mod in mods.values():
        export.SCANS.update(getattr(mod,"SCANS",{}))
    if opts.save:
        assert Path(bpy.data.filepath) == PREV and not TARGET.exists(), TARGET
        validate_parent(scene)
        stats = {}
        for tag,mod in mods.items():
            stats[tag] = mod.build(scene)
            print(tag,str(stats[tag])[:150],flush=True)
        retire(scene)
        import Window_Parallax
        stats["Glazing"] = Window_Parallax.apply(scene)
        bpy.context.view_layer.update()
        stations = views(scene)
        scene["crossroads_views"] = ",".join(stations)
        scene["ground_version"] = "v018"
        scene["Read me"] = "Documentation/Crossroads.md"
        scene.name = "UBC Vancouver | Main Mall · Crossroads"
        scene.render.filepath = "//../Documentation/Previews/v018/"
        scene.camera = scene.objects[stations[0]]
        validate(scene)
        OUT.mkdir(exist_ok=True,parents=True)
        data = json.dumps(stats,indent=2,default=str,allow_nan=False)+"\n"
        assert not TARGET.exists(), TARGET
        result = bpy.ops.wm.save_as_mainfile(filepath=str(TARGET),compress=True,relative_remap=True)
        assert "FINISHED" in result
        (OUT/"Build.json").write_text(data,encoding="utf8")
        return
    assert Path(bpy.data.filepath) == TARGET, bpy.data.filepath
    stations = validate(scene)
    if opts.quick:
        import Window_Parallax
        Window_Parallax.previous(scene)
        export.DEST = STORE
        dg = bpy.context.evaluated_depsgraph_get()
        exported = []
        for tag in MODULES:
            report = export.export_module(tag,module(scene,tag),dg)
            exported.extend(report["cameras"])
        assert exported == stations, exported
        (STORE/"Modules.json").write_text(json.dumps(list(MODULES),indent=2)+"\n",encoding="utf8")
    if opts.views:
        runpy.run_path(str(BASE/"Scripts/Preview_Overcast.py"),run_name="__main__")


if __name__ == "__main__":
    run()
