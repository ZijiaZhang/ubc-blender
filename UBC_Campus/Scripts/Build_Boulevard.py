"""Build v020 once from v019. Export or render from the reopened v020."""
import importlib
import json
from pathlib import Path
import runpy
import sys

import bpy

SCRIPTS = Path(__file__).resolve().parent
sys.path.insert(0,str(SCRIPTS))
from Street_Views import args, BASE
import Build_University as parent
from Build_Crossroads import module
import Export_Mall_South as export


PREV = parent.TARGET
TARGET = BASE / "Blender/UBC_Phase2_v020.blend"
OUT = BASE / "Documentation/Previews/v020"
STORE = BASE / "Exports/Central/v020"
ARCHIVE = "118 | Survey · University Boulevard before v020"
STUDIES = (
    ("BrimacombeMall","EastEngineering_Brimacombe",("BrimacombeFront","BrimacombeWest","EngineeringBridge")),
    ("StoresMall","WestStudies_Stores",("StoresGreenhouse","StoresAnnex","StoresLane")),
    ("HawthornMall","ThunderbirdHomes_Hawthorn",("CascaraLane","SumacWest","HawthornCourt")),
    ("BookstoreMall","UniversityStudies_Bookstore",("BookstoreNorth","BookstoreEast")),
    ("MusicMall","NorthArts_Music",("MusicFront",)),
    ("SmithMall","ScienceStudies_Smith",("SmithFront","SmithSouth")),
    ("SrcMall","RecreationStudies_SRC",("SrcNorth","SrcEntry")),
    ("PoolMall","RecreationStudies_Pool",("PoolNorth","PoolSouth")),
    ("StepPool","StreetStudies_StepPool",("UpperCrossing","LowerWeirs")),
    ("BoulevardBeds","LandscapeStudies_Boulevard",("PlaneWalk","DogwoodEdge")),
    ("KeevilMall","WestStudies_Keevil",("KeevilWest","KeevilEast")),
)
MODULES = {tag: script for tag,script,_ in STUDIES}
MASSES = (
    ("BRIM","VBL10066"),("HORT","VBL10362"),("STRX","VBL10124"),("WDL","VBL10285"),
    ("CSCA","VBL10347"),("SUMA","VBL10041"),("BOOK","VBL10065"),("MUSC","VBL10101"),
    ("MSL","VBL10221"),("SRC","VBL10125"),("AQUA","VBL10071"),("MINL","VBL10068"),
)
ENVELOPES = tuple(code for code,_ in MASSES if code!="MUSC")
VISUALS = ("MUSC | Distant bay study",)


def preflight():
    """Reject missing, shadowed or duplicate studies before any scene work."""
    assert len(MODULES)==len(set(MODULES.values()))==len(STUDIES)
    assert len(MASSES)==len(dict(MASSES))==len({uid for _,uid in MASSES})
    stations = [name for _,_,views in STUDIES for name in views]
    assert len(stations)==len(set(stations))
    for script in (*MODULES.values(),"Window_Parallax"):
        file = SCRIPTS/(script+".py")
        assert file.is_file(), file
        compile(file.read_bytes(),str(file),"exec")
    mods = {}
    for tag,script,_ in STUDIES:
        mod = importlib.import_module(script)
        assert Path(mod.__file__).resolve() == SCRIPTS/(script+".py")
        assert getattr(mod,"MODULE",tag)==tag and callable(mod.build), script
        export.SCANS.update(getattr(mod,"SCANS",{}))
        mods[tag] = mod
    return mods


def views(scene):
    stations = []
    for tag,_,expected in STUDIES:
        col = module(scene,tag)
        assert not col.library and not col.hide_render and not col.hide_viewport,tag
        active = [o for o in col.all_objects if not o.get("skip_godot") and not o.hide_render]
        cameras = [o.name for o in active if o.type=="CAMERA"]
        assert tuple(cameras)==expected, (tag,cameras,expected)
        assert any(o.type=="MESH" for o in active),tag
        stations.extend(cameras)
    assert len(stations)==len(set(stations))
    return stations


def superseded(scene):
    objects = [scene.objects[k+" | Campus envelope"] for k in ENVELOPES]
    objects.extend(scene.objects[k] for k in VISUALS)
    for code,uid in MASSES:
        ob, = [o for o in scene.objects if o.name.startswith("BLD_"+code+"_") and o.get("uid")==uid]
        objects.append(ob)
    assert len(objects)==len(set(objects))==len(MASSES)+len(ENVELOPES)+len(VISUALS)
    for obj in objects:
        assert obj.type=="MESH" and not obj.get("collider"),obj.name
    return objects


def retire(scene, original):
    """Preserve linked library data, all earlier archives and every collider."""
    assert superseded(scene)==original
    children = scene.collection.children
    assert ARCHIVE not in children
    archive = bpy.data.collections.new(ARCHIVE)
    archive.hide_render = archive.hide_viewport = True
    children.link(archive)
    for obj in original:
        old, = [c for c in children if obj.name in c.objects]
        assert old != archive and not old.hide_render and not old.hide_viewport,(old.name,obj.name)
        if old.library:
            local = old.copy()
            children.unlink(old)
            children.link(local)
            old = local
        archive.objects.link(obj)
        old.objects.unlink(obj)
    bpy.context.view_layer.update()


def validate(scene):
    assert scene["ground_version"]=="v020"
    assert scene.unit_settings.scale_length==1. and (scene["Easting"],scene["Northing"])==(481536,5457152)
    assert len(bpy.data.libraries)==1 and bpy.data.libraries[0].filepath=="//UBC_Phase2_v014.blend"
    assert not bpy.data.libraries[0].is_missing and not any(o.is_missing for o in scene.objects)
    assert sum("tree_id" in o for o in scene.objects)==14887
    assert sum("sector_id" in o for o in scene.objects)==266
    assert sum("source_uid" in o and o.type=="CAMERA" for o in scene.objects)==1777
    assert sum("source_building" in o for o in scene.objects)==406
    assert sum("uid" in o and o.name.startswith("BLD_") for o in scene.objects)==446
    archive = scene.collection.children[ARCHIVE]
    assert archive.hide_render and archive.hide_viewport
    assert set(archive.objects)==set(superseded(scene))
    assert not any(o.name in c.objects for c in scene.collection.children if c!=archive for o in archive.objects)
    prior = scene.collection.children[parent.ARCHIVE]
    assert prior.hide_render and prior.hide_viewport and set(prior.objects)==set(parent.superseded(scene))
    assert parent.views(scene)==scene["university_views"].split(",")
    assert not [im.name for im in bpy.data.images if im.users and im.source=="FILE" and not im.packed_file]
    stations = views(scene)
    assert stations==scene["boulevard_views"].split(",")
    print("Validated",len(scene.objects),"objects,",len(stations),"new cameras:",",".join(stations),flush=True)
    return stations


def run():
    opts = args()
    scene = bpy.context.scene
    if opts.save:
        assert Path(bpy.data.filepath)==PREV and not TARGET.exists(),TARGET
        mods = preflight()
        parent.validate(scene)
        original = superseded(scene)
        assert not [key for _,_,names in STUDIES for key in names if key in scene.objects]
        stats = {}
        for tag,mod in mods.items():
            stats[tag] = mod.build(scene)
            print(tag,str(stats[tag])[:150],flush=True)
        stations = views(scene)
        retire(scene,original)
        import Window_Parallax
        stats["Glazing"] = Window_Parallax.apply(scene)
        bpy.context.view_layer.update()
        scene["boulevard_views"] = ",".join(stations)
        scene["ground_version"] = "v020"
        scene["Read me"] = "Documentation/Boulevard.md"
        scene.name = "UBC Vancouver | Main Mall · Boulevard"
        scene.render.filepath = "//../Documentation/Previews/v020/"
        scene.camera = scene.objects[stations[0]]
        validate(scene)
        OUT.mkdir(exist_ok=True,parents=True)
        data = json.dumps(stats,indent=2,default=str,allow_nan=False)+"\n"
        assert not TARGET.exists(),TARGET
        result = bpy.ops.wm.save_as_mainfile(filepath=str(TARGET),compress=True,relative_remap=True)
        assert "FINISHED" in result
        (OUT/"Build.json").write_text(data,encoding="utf8")
        return
    assert Path(bpy.data.filepath)==TARGET,bpy.data.filepath
    stations = validate(scene)
    if opts.quick:
        preflight()
        export.DEST = STORE
        dg = bpy.context.evaluated_depsgraph_get()
        exported = []
        for tag in MODULES:
            report = export.export_module(tag,module(scene,tag),dg)
            exported.extend(report["cameras"])
        assert exported==stations,exported
        registry=dict(studies=STUDIES,masses=MASSES,visuals=VISUALS,name="Boulevard",envelopes=ENVELOPES)
        (STORE/"Edition.json").write_text(json.dumps(registry,indent=2)+"\n",encoding="utf8")
        (STORE/"Modules.json").write_text(json.dumps(list(MODULES),indent=2)+"\n",encoding="utf8")
    if opts.views:
        runpy.run_path(str(SCRIPTS/"Preview_Overcast.py"),run_name="__main__")


if __name__ == "__main__":
    run()
