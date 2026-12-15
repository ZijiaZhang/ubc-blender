"""Build v021 and publish its new modules in one session with --production."""
import importlib
import json
from pathlib import Path
import argparse
import sys

import bpy

SCRIPTS = Path(__file__).resolve().parent
sys.path.insert(0,str(SCRIPTS))
BASE = SCRIPTS.parent

from Build_Crossroads import module
import Export_Mall_South as export


PREV = BASE / "Blender/UBC_Phase2_v020.blend"
TARGET = BASE / "Blender/UBC_Phase2_v021.blend"
OUT = BASE / "Documentation/Previews/v021"
STORE = BASE / "Exports/Central/v021"
ARCHIVE = "129 | Survey · University Commons before v021"
STUDIES = (
    ("CivilMall","EastEngineering_Civil",("CivilFront","CivilCourt","CivilEast")),
    ("PlanningMall","WestStudies_Planning",("PlanningLane","PlanningWest")),
    ("LarkinMall","ThunderbirdHomes_Larkin",("GardeniaEntry","GardeniaLawn","AzaleaCorner","AzaleaLane")),
    ("AlumniMall","UniversityStudies_Alumni",("AlumniSouth","AlumniSquare")),
    ("BrockHall","NorthArts_Brock",("BrockFront",)),
    ("FoodMall","ScienceStudies_Food",("FoodFront","FoodAnnex")),
    ("MemorialMall","RecreationStudies_Memorial",("MemorialNorth","MemorialCourt")),
    ("FieldMall","RecreationStudies_MacInnes",("FieldNorth","FieldWest")),
    ("CommonsSouth","StreetStudies_Commons",("CommonsStage","MallCrossing")),
    ("AlumniBeds","LandscapeStudies_Alumni",("BlossomCourt","CherryReturn")),
)
MODULES = {tag: script for tag,script,_ in STUDIES}
MASSES = (
    ("CEME","VBL10329"),("CCP","VBL10332"),("GARD","VBL10224"),("AZAL","VBL10133"),
    ("ALUM","VBL10256"),("BRCK","VBL10331"),("FNH","VBL10082"),("MGYM","VBL10161"),
    ("ULOT","VBL10355"),
)
ENVELOPES = tuple(code for code,_ in MASSES if code!="ULOT")
VISUALS = ()


LIBRARY_REPLACEMENTS = {
    "Longhouse | Solid walls", "Longhouse | Xwi7xwa plaza",
    "Longhouse | Plaza rails", "Longhouse | Library timbers",
}

# Arrival supplies the guard collider. The other two original stair
# colliders were emitted implicitly by Export_Central_Architecture.
BARBER_TERRACE = (
    "IBLC | West terrace • fan stair and paving",
    "IBLC | West terrace • rails and lanterns",
    "Arrival | Green edged balustrade panels",
    "Arrival | Laminated edges and grips",
    "Arrival | Stainless standoffs",
    "Barber approach | Landing guard channels and grip",
)

PIPER_POSTS = tuple("Piper | Plaza light"+suffix for suffix in ("",".001",".002",".003"))
CHEMISTRY_D = "CLAN | Chemistry · Historic D"


def superseded(scene, masses=MASSES, envelopes=ENVELOPES, visuals=VISUALS, *, approach=False,
               remove_scarfe_bridge=False, wrap=False, piper=False, chem_d=False):
    """Keep the collider guard except for explicitly scoped geometry changes."""
    if approach and not LIBRARY_REPLACEMENTS.issubset(visuals):
        raise ValueError("Incomplete XwiApproach replacement list")
    if wrap and not set(BARBER_TERRACE).issubset(visuals):
        raise ValueError("Incomplete replacement for the Barber stair and guards")
    if piper and not set(PIPER_POSTS).issubset(visuals):
        raise ValueError("Incomplete replacement for the four Piper light posts")
    objects = [scene.objects[k+" | Campus envelope"] for k in envelopes]
    objects.extend(scene.objects[k] for k in visuals)
    for code,uid in masses:
        ob, = [o for o in scene.objects if o.name.startswith("BLD_"+code+"_") and o.get("uid")==uid]
        objects.append(ob)
    assert len(objects)==len(set(objects))
    for obj in objects:
        replace_both = approach and obj.name in LIBRARY_REPLACEMENTS
        outdated_bridge = remove_scarfe_bridge and obj.name=="Scarfe stream | Timber footbridge"
        old_stair = wrap and obj.name in BARBER_TERRACE[:3]
        if piper and obj.name in PIPER_POSTS:
            assert obj.type=="EMPTY" and obj.get("collider")=="box",obj.name
            continue
        old_wing = chem_d and obj.name==CHEMISTRY_D
        assert obj.type=="MESH" and (replace_both or old_stair or outdated_bridge
                                     or old_wing or not obj.get("collider")),obj.name
    return objects


def retire(scene, original, archive_name=ARCHIVE):
    """Preserve linked library data and all earlier archives."""
    children = scene.collection.children
    assert archive_name not in children
    archive = bpy.data.collections.new(archive_name)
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


def assemble(*, prev, target, out, store, archive, studies, masses, envelopes, visuals,
             version, key, title, document, updates=()):
    """One-pass production. --save and --quick also support split publication."""
    parser = argparse.ArgumentParser()
    modes = parser.add_mutually_exclusive_group(required=True)
    modes.add_argument("--production",action="store_true",help="Build, save, then export the new collections")
    modes.add_argument("--save",action="store_true",help="Build and save only")
    modes.add_argument("--quick",action="store_true",help="Export from an already saved scene only")
    opts = parser.parse_args(sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else [])
    scene = bpy.context.scene
    if opts.quick:
        assert Path(bpy.data.filepath)==target,bpy.data.filepath
    else:
        assert Path(bpy.data.filepath)==prev and not target.exists(),target
    mods = {}
    for tag,script,_ in studies:
        assert tag not in mods,tag
        mod = importlib.import_module(script)
        assert Path(mod.__file__).resolve()==SCRIPTS/(script+".py")
        export.SCANS.update(getattr(mod,"SCANS",{}))
        mods[tag] = mod
    if not opts.quick:
        import Window_Parallax
        original = superseded(scene,masses,envelopes,visuals,approach="XwiApproach" in mods,
                              remove_scarfe_bridge=version=="v066",wrap="BarberWrap" in mods,
                              piper="PiperCourt" in mods,chem_d="ChemGable" in mods)
        stats = {}
        stations = []
        from Campus_Access import Grade
        if "KennyPortals" in mods:
            import Kenny_Grade
            stats["Kenny grade"]=Kenny_Grade.apply(scene)
            bpy.context.view_layer.update()
        if version >= "v040":Grade.begin_batch(scene)
        try:
            for tag,mod in mods.items():
                stats[tag] = mod.build(scene)
                if version>="v034":
                    study=mod.__name__
                    if ((study.startswith("ThunderbirdHomes_") and tag not in {"KoernerCrown","NestCrown","BiologyDetail","OrchardBikes"})
                        or study.startswith("NorthArts_Vanier")
                        or study.startswith("RecreationStudies_Gage") or study.startswith("RecreationStudies_Saltwater")):
                        module(scene,tag)["residential_windows"]=True
                print(tag,str(stats[tag])[:150],flush=True)
                stations.extend(o.name for o in module(scene,tag).all_objects
                                if o.type=="CAMERA" and not o.get("skip_godot") and not o.hide_render)
        finally:
            if version >= "v040":Grade.end_batch()
        retire(scene,original,archive)
        if "XwiApproach" in mods:
            import Library_Grade
            stats["Library approach"] = Library_Grade.apply(scene)
        stats["Glazing"] = Window_Parallax.apply(scene)
        if version == "v071":
            import Academic_Roofs
            stats["Academic roofs"] = Academic_Roofs.apply(scene)
            import Braeburn_Landing, Orchard_Terraces, Spruce_Passage
            if not scene.objects.get(Braeburn_Landing.NAME) and not scene.objects.get(Orchard_Terraces.NAME):
                Orchard_Terraces.apply(scene)
            Spruce_Passage.apply(scene)
            Braeburn_Landing.apply(scene)
            bpy.context.view_layer.update()
            import Correct_Campus
            stats["Exterior survey"] = Correct_Campus.apply(scene, target.stem)
            if "--export-survey" in sys.argv:
                Correct_Campus.export()
        # Reuse the last settled group of meshes without tying subsequent
        # versions to a copy of the scene, its cameras or its lighting rig.
        if version=="v028" or (version=="v029" and not any(lib.filepath.endswith("v026.blend") for lib in bpy.data.libraries)):
            from Exterior_Library import reuse
            stats["Static library"]=reuse(scene,26)
        if version=="v036":
            from Exterior_Library import reuse
            stats["Static library"]=reuse(scene,34)
        if version=="v046":
            from Exterior_Library import reuse
            stats["Static library"]=reuse(scene,44)
        if version=="v056":
            from Exterior_Library import reuse
            stats["Static library"]=reuse(scene,54)
        bpy.context.view_layer.update()
        scene[key] = ",".join(stations)
        scene["ground_version"] = version
        scene["Read me"] = document
        scene["Testing"] = "Pending user testing"
        scene.name = title
        scene.camera = scene.objects[stations[0]]
        out.mkdir(exist_ok=True,parents=True)
        data = json.dumps(stats,indent=2,default=str,allow_nan=False)+"\n"
        assert not target.exists(),target
        result = bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True,relative_remap=True)
        if "FINISHED" not in result:
            raise RuntimeError("Could not save "+str(target))
        (out/"Build.json").write_text(data,encoding="utf8")
        if opts.save:
            return
    export.DEST = store
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    if "XwiApproach" in mods:
        import Library_Grade
        Library_Grade.export(scene,dg,store)
    if "KennyPortals" in mods:
        import Kenny_Grade
        Kenny_Grade.export(scene,store)
    # STUDIES documents intended viewpoints. Register actual, active cameras
    # in the export order, including any Blender disambiguation suffix.
    published = []
    for tag,script,_ in studies:
        result = export.export_module(tag,module(scene,tag),dg)
        published.append((tag,script,list(result["cameras"])))
    (store/"Modules.json").write_text(json.dumps(list(mods),indent=2)+"\n",encoding="utf8")
    edition = dict(studies=published,masses=masses,envelopes=envelopes,visuals=visuals,
                   name=Path(document).stem)
    if updates:edition['updates']=list(dict.fromkeys(updates))
    (store/"Edition.json").write_text(json.dumps(edition,indent=2)+"\n",encoding="utf8")


def run():
    assemble(prev=PREV,target=TARGET,out=OUT,store=STORE,archive=ARCHIVE,studies=STUDIES,
             masses=MASSES,envelopes=ENVELOPES,visuals=VISUALS,version="v021",key="commons_views",
             title="UBC Vancouver | Main Mall · University Commons",document="Documentation/Commons.md")


if __name__ == "__main__":
    run()
