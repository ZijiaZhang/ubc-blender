"""v015. Keep the v014 geometry linked, with all new exteriors locally editable.
Build with -b --factory-startup -P Scripts/Build_Science.py -- --save --views=
Reopen the v015 file before using --quick or rendering any station.
"""
from pathlib import Path
import bpy
import csv
import importlib
import json
import math
import runpy
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from Street_Views import args, BASE
import Export_Mall_South as export

DOC = BASE / 'Documentation'
OUT = DOC / 'Previews/v015'
PREV = BASE / 'Blender/UBC_Phase2_v014.blend'
TARGET = BASE / 'Blender/UBC_Phase2_v015.blend'
STORE = BASE / 'Exports/Central/v015'
MODULES = {'AquaticMall':'Aquatic', 'BeatyMall':'Beaty', 'ScienceWalk':'Science'}
VIEWS = ["AquaticFront","AquaticPath","BeatyFront","BeatyPath","ScienceNorth","ScienceSouth"]
ARCHIVED = ('BLD_BETY_BeatyBiodiversityCentre_Blockout', 'BETY | Campus envelope')
ARCHIVE = '70 | Beaty · v014 survey and preliminary skin'


def link_base():
    assert not bpy.data.filepath, 'Build from a blank Blender process. Do not open v014 for writing.'
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scratch = bpy.context.scene
    with bpy.data.libraries.load(str(PREV), link=True) as (data, to):
        to.scenes = ['UBC Vancouver | Campus exteriors']
        to.worlds = [x for x in data.worlds if 'Main Mall | Summer cloud' in x]
    base = to.scenes[0]
    assert base['ground_version'] == 'v014' and len(base.objects) == 32681
    # Reuse the local startup scene, including its Window and Screen.
    # A copy of a linked scene can retain its source library on serialization.
    scene = scratch
    for name in base.keys():
        scene[name] = base[name]
    scene.unit_settings.system = base.unit_settings.system
    scene.unit_settings.scale_length = base.unit_settings.scale_length
    scene.view_settings.view_transform = base.view_settings.view_transform
    scene.render.engine = 'CYCLES'
    for obj in base.collection.objects:
        scene.collection.objects.link(obj)
    for child in base.collection.children:
        scene.collection.children.link(child)
    bpy.data.scenes.remove(base)
    assert bpy.context.scene == scene and len(bpy.data.scenes) == 1 and scene.library is None
    scene.name = 'UBC Vancouver | Main Mall · Science'
    scene.world = bpy.data.worlds[scene['cloud_world']]
    scene.view_settings.exposure = scene['cloud_ev'] + .42
    scene.view_settings.look = 'AgX - Medium High Contrast'
    bpy.context.view_layer.update()
    return scene


def move_survey(scene):
    # Linked collections are immutable. Localize only the two membership lists.
    hidden = bpy.data.collections.new(ARCHIVE)
    hidden.hide_render = hidden.hide_viewport = True
    children = scene.collection.children
    children.link(hidden)
    for key in ARCHIVED:
        obj = scene.objects[key]
        old, = [c for c in children if key in c.objects]
        local = old.copy()
        children.unlink(old)
        children.link(local)
        hidden.objects.link(obj)
        local.objects.unlink(obj)
    bpy.context.view_layer.update()


def validate(scene):
    assert scene['ground_version'] == 'v015'
    assert scene.unit_settings.scale_length == 1
    assert (scene['Easting'],scene['Northing']) == (481536,5457152)
    assert len(bpy.data.libraries) == 1
    lib = bpy.data.libraries[0]
    assert not lib.is_missing and Path(bpy.path.abspath(lib.filepath)).resolve() == PREV.resolve()
    assert all(not o.is_missing for o in scene.objects)
    assert sum('tree_id' in o for o in scene.objects) == 14887
    assert sum('sector_id' in o for o in scene.objects) == 266
    assert sum('source_uid' in o and o.type=='CAMERA' for o in scene.objects) == 1777
    assert sum('source_building' in o for o in scene.objects) == 406
    assert sum('uid' in o and o.name.startswith('BLD_') for o in scene.objects) == 446
    archive = scene.collection.children[ARCHIVE]
    assert archive.hide_render and archive.hide_viewport and set(archive.objects.keys()) == set(ARCHIVED)
    assert all(scene.objects[x].type=='CAMERA' and scene.objects[x].library is None for x in VIEWS)
    assert all(scene.objects[x].library == lib for x in ('KaiserPath','BiologyFront','EarthPath','HebbPath'))
    assert not [im.name for im in bpy.data.images if im.users and im.source=='FILE' and not im.packed_file]
    with (DOC/'Route_Projection.csv').open(encoding='utf-8-sig') as f:
        for row in csv.DictReader(f):
            p = scene.objects['GPS_'+row['id']].matrix_world.translation
            assert math.hypot(p.x-float(row['godot_x']),p.y+float(row['godot_z'])) < .0001
    print('Checked', len(scene.objects), 'objects. Library', lib.filepath, flush=True)


def run():
    opt = args()
    plugins = {k:importlib.import_module('Mall_'+name) for k,name in MODULES.items()}
    for plug in plugins.values():
        export.SCANS.update(getattr(plug,'SCANS',{}))
    if opt.save:
        assert not TARGET.exists(), TARGET
        scene = link_base()
        stats = {}
        for key, plug in plugins.items():
            stats[key] = plug.build(scene)
            print(key, stats[key], flush=True)
        move_survey(scene)
        scene['ground_version'] = 'v015'
        scene['Read me'] = 'Documentation/Science.md'
        scene.camera = scene.objects['ScienceSouth']
        scene.render.filepath = '//../Documentation/Previews/v015/'
        assert bpy.context.scene == scene and scene.library is None and scene.users > 0
        assert all(c.library is None for c in scene.collection.children if c.get('godot_module') in MODULES)
        validate(scene)
        OUT.mkdir(exist_ok=True,parents=True)
        bpy.ops.wm.save_as_mainfile(filepath=str(TARGET),compress=True,relative_remap=True)
        (OUT/'Build.json').write_text(json.dumps(stats,indent=2)+'\n',encoding='utf8')
        return
    scene = bpy.context.scene
    assert Path(bpy.data.filepath) == TARGET
    print("Active scene",scene.name,scene.get('ground_version'),len(scene.objects),flush=True)
    validate(scene)
    assert bpy.data.libraries[0].filepath.startswith('//')
    if opt.quick:
        export.DEST = STORE
        STORE.mkdir(exist_ok=True,parents=True)
        for tag in MODULES:
            group, = [c for c in scene.collection.children if c.get('godot_module')==tag]
            export.export_module(tag,group,bpy.context.evaluated_depsgraph_get())
        (STORE/'Modules.json').write_text(json.dumps(list(MODULES),indent=2)+'\n')
    if opt.views:
        runpy.run_path(str(BASE/'Scripts/Preview_Overcast.py'),run_name='__main__')


if __name__=='__main__':
    run()
