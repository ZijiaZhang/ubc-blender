"""Build v016 in a freshly opened v015. Never save over an input."""
from pathlib import Path
import sys, importlib, json, runpy
import bpy

sys.path.insert(0,str(Path(__file__).resolve().parent))
from Street_Views import args,BASE
from Build_Science import validate as validate_parent
import Export_Mall_South as export

PREV=BASE/'Blender/UBC_Phase2_v015.blend'
TARGET=BASE/'Blender/UBC_Phase2_v016.blend'
OUT=BASE/'Documentation/Previews/v016'
STORE=BASE/'Exports/Central/v016'
MODULES={"EastGateMall":"Southeast","WestGateMall":"Southwest","SouthernWalk":"SouthernWalk","AnnexMall":"Annex","OldBarnMall":"OldBarn","ForestryMall":"Forestry"}
VIEWS=["WestGateFront","WestGatePath","MacMillanFront","EastGateFront","EastGatePath","ComputingFront","AnnexFront","ForestFront","ForestWalk","OldBarnFront","SouthernNorth","SouthernSouth","ThunderbirdWalk"]
ARCHIVE='77 | Survey · south before v016'
REPLACE=('BARN','ICCS','FSC','LAX','OBCC')


def retire(scene):
    # v015 made local membership lists for the two v014 survey collections.
    # Linked survey objects themselves remain untouched.
    archive=bpy.data.collections.new(ARCHIVE)
    archive.hide_render=archive.hide_viewport=True
    scene.collection.children.link(archive)
    for code in (*REPLACE,'MCLD'):
        labels=[code+' | Campus envelope']
        if code in REPLACE:
            block,=[o.name for o in scene.objects if o.name.startswith('BLD_'+code+'_')]
            labels.append(block)
        for name in labels:
            c,=[c for c in scene.collection.children if name in c.objects]
            assert not c.library
            obj=c.objects[name]
            archive.objects.link(obj)
            c.objects.unlink(obj)
    bpy.context.view_layer.update()


def validate(scene):
    assert scene['ground_version']=='v016'
    assert scene.unit_settings.scale_length==1. and scene['Easting']==481536 and scene['Northing']==5457152
    assert len(bpy.data.libraries)==1 and bpy.data.libraries[0].filepath=='//UBC_Phase2_v014.blend'
    assert not bpy.data.libraries[0].is_missing and not any(o.is_missing for o in scene.objects)
    assert sum('tree_id' in ob for ob in scene.objects)==14887
    assert sum('sector_id' in ob for ob in scene.objects)==266
    assert sum('source_uid' in ob and ob.type=='CAMERA' for ob in scene.objects)==1777
    assert sum('source_building' in ob for ob in scene.objects)==406
    assert sum('uid' in ob and ob.name.startswith('BLD_') for ob in scene.objects)==446
    assert len(scene.collection.children[ARCHIVE].objects)==2*len(REPLACE)+1
    assert scene.collection.children[ARCHIVE].hide_render
    assert all(scene.objects[name].type=='CAMERA' for name in VIEWS+['AquaticFront','BeatyFront','KaiserPath'])
    assert not [im.name for im in bpy.data.images if im.users and im.source=='FILE' and not im.packed_file]
    print('Validated',len(scene.objects),'objects,',len(VIEWS),'new cameras.',flush=True)


def run():
    opts=args()
    scene=bpy.context.scene
    mods={k:importlib.import_module('Mall_'+v) for k,v in MODULES.items()}
    for mod in mods.values():export.SCANS.update(getattr(mod,'SCANS',{}))
    if opts.save:
        assert Path(bpy.data.filepath)==PREV and not TARGET.exists()
        validate_parent(scene)
        stats={}
        for tag,mod in mods.items():
            stats[tag]=mod.build(scene)
            print(tag,str(stats[tag])[:132],flush=True)
        retire(scene)
        scene['ground_version']='v016'
        scene['Read me']='Documentation/Thunderbird.md'
        scene.name='UBC Vancouver | Main Mall · Thunderbird'
        scene.render.filepath='//../Documentation/Previews/v016/'
        scene.camera=scene.objects['ForestFront']
        validate(scene)
        OUT.mkdir(exist_ok=True,parents=True)
        bpy.ops.wm.save_as_mainfile(filepath=str(TARGET),compress=True,relative_remap=True)
        (OUT/'Build.json').write_text(json.dumps(stats,indent=2,default=str)+'\n',encoding='utf-8')
        return
    assert Path(bpy.data.filepath)==TARGET
    validate(scene)
    if opts.quick:
        export.DEST=STORE
        for tag in MODULES:
            col,=[c for c in scene.collection.children if c.get('godot_module')==tag]
            export.export_module(tag,col,bpy.context.evaluated_depsgraph_get())
        (STORE/'Modules.json').write_text(json.dumps(list(MODULES),indent=2)+'\n')
    if opts.views:runpy.run_path(str(BASE/'Scripts/Preview_Overcast.py'),run_name='__main__')

if __name__=='__main__':run()
