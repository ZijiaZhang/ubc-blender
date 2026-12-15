"""Build v019 once from v018, then reopen v019 to export or render."""
import importlib
import json
from pathlib import Path
import runpy
import sys

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))
from Street_Views import args, BASE
import Build_Crossroads as parent
from Build_Crossroads import module
import Export_Mall_South as export


PREV = parent.TARGET
TARGET = BASE / "Blender/UBC_Phase2_v019.blend"
OUT = BASE / "Documentation/Previews/v019"
STORE = BASE / "Exports/Central/v019"
MODULES = {
    "CIRSMall": "WestStudies_CIRS",
    "ChemPhysMall": "UniversityStudies_ChemPhys",
    "TamarackMall": "ThunderbirdHomes_Tamarack",
    "BuchananTower": "NorthArts_Tower",
    "OceanMall": "ScienceStudies_Ocean",
    "EngineeringEntries": "EastEngineering_Entries",
    "EngineeringBeds": "LandscapeStudies_Engineering",
    "PiperPlaza": "StreetStudies_Piper",
    "MeadowMall": "LandscapeStudies_Meadow",
    "EaglesHedges": "RecreationStudies_Hedges",
    "RecNorthMall": "RecreationStudies_RecNorth",
    "GateDetailMall": "ThunderbirdHomes_Gates",
}
ARCHIVE = "104 | Survey · University Boulevard before v019"
MASSES = {
    "CIRS": "VBL10162", "CHPH": "VBL10327", "TAMK": "VBL10159",
    "BUTO": "VBL10324", "EOS": "VBL10001", "RCN": "VBL10441",
}
ENVELOPES = ("CIRS","CHPH","TAMK","EOS","RCN")
VISUALS = (
    "BUTO | Distant bay study", "Forward | Concrete approaches",
    "NINE | Hedge bodies", "NINE | Clipped hebe tips",
)


def views(scene):
    names = []
    for tag in MODULES:
        col = module(scene,tag)
        assert not col.library and not col.hide_render and not col.hide_viewport, tag
        cameras = [o.name for o in col.all_objects if o.type == "CAMERA" and not o.get("skip_godot")]
        assert cameras and all(k.isalnum() and k.isascii() for k in cameras), (tag,cameras)
        names.extend(cameras)
    assert len(names) == len(set(names)) == 22, names
    return names


def superseded(scene):
    labels = [code+" | Campus envelope" for code in ENVELOPES]+list(VISUALS)
    objects = [scene.objects[key] for key in labels]
    for code,uid in MASSES.items():
        ob, = [o for o in scene.objects if o.name.startswith("BLD_"+code+"_") and o.get("uid")==uid]
        objects.append(ob)
    assert len(objects) == 15 and not any(o.get("collider") for o in objects)
    return objects


def retire(scene):
    """Only superseded visuals move. Keep all parent module cameras and collision."""
    children = scene.collection.children
    assert ARCHIVE not in children
    archive = bpy.data.collections.new(ARCHIVE)
    archive.hide_render = archive.hide_viewport = True
    children.link(archive)
    for obj in superseded(scene):
        old, = [c for c in children if obj.name in c.objects]
        assert old != archive and not old.hide_render and not old.hide_viewport, (old.name,obj.name)
        if old.library:
            # Only localize collection membership, retaining linked v014 meshes.
            local = old.copy()
            children.unlink(old)
            children.link(local)
            old = local
        archive.objects.link(obj)
        old.objects.unlink(obj)
    bpy.context.view_layer.update()


def validate(scene):
    assert scene["ground_version"] == "v019"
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
    assert set(archive.objects) == set(superseded(scene))
    assert not any(o.name in c.objects for c in scene.collection.children if c != archive for o in archive.objects)
    prior = scene.collection.children[parent.ARCHIVE]
    assert prior.hide_render and prior.hide_viewport and len(prior.objects) == 19
    assert module(scene,"ResidenceMall").hide_render
    assert parent.views(scene) == scene["crossroads_views"].split(",")
    assert not [im.name for im in bpy.data.images if im.users and im.source == "FILE" and not im.packed_file]
    stations = views(scene)
    assert stations == scene["university_views"].split(",")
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
        parent.validate(scene)
        stats = {}
        for tag,mod in mods.items():
            stats[tag] = mod.build(scene)
            print(tag,str(stats[tag])[:150],flush=True)
        retire(scene)
        import Window_Parallax
        stats["Glazing"] = Window_Parallax.apply(scene)
        bpy.context.view_layer.update()
        stations = views(scene)
        scene["university_views"] = ",".join(stations)
        scene["ground_version"] = "v019"
        scene["Read me"] = "Documentation/University.md"
        scene.name = "UBC Vancouver | Main Mall · University Boulevard"
        scene.render.filepath = "//../Documentation/Previews/v019/"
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
        # The v018 PaneUV.bin lookup already describes the v015–v017 payload.
        # v019 meshes carry physical window coordinates in their own stream.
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
