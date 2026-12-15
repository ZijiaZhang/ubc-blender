"""Build the Main Mall frontages and campus studies from v011, then the western lane from v012 (--west). Reopen for export and Cycles."""
from pathlib import Path
import sys,math,json,runpy,csv,importlib,bpy
west='--west' in sys.argv
if west:sys.argv.remove('--west')
sys.path.insert(0,str(Path(__file__).resolve().parent))
from Street_Views import args,BASE
import Export_Mall_South as export
DOC=BASE/'Documentation'
VERSION='v013' if west else 'v012'
SOURCE='v012' if west else 'v011'
OUT=DOC/'Previews'/VERSION
TARGET=BASE/'Blender'/('UBC_Phase2_'+VERSION+'.blend')
STORE=BASE/'Exports/Central'/VERSION
import Campus_Envelopes as skins
packs=[('AdminMall','Admin'),('MathMall','Math'),('TheatreMall','Auditorium')] if west else [('ArtsMall','Arts'),('ChemMall','Chem'),('BusinessMall','Business')]
PLUGINS={k:importlib.import_module('Mall_'+name) for k,name in packs}
MODULES=list(PLUGINS) if west else [*PLUGINS,'CentralSkin','CampusSkin']
export.SCANS.update(skins.SCANS)
for plug in PLUGINS.values():export.SCANS.update(getattr(plug,'SCANS',{}))
S=bpy.context.scene
def read(filename):
    with (DOC/filename).open(encoding='utf-8-sig') as f:return list(csv.DictReader(f))
def module(tag):
    return next(c for c in S.collection.children if c.get('godot_module')==tag)
def run():
    opt=args()
    assert S.unit_settings.scale_length==1 and (S['Easting'],S['Northing'])==(481536,5457152)
    OUT.mkdir(exist_ok=True,parents=True)
    if S['ground_version']==SOURCE:
        if opt.save:assert not TARGET.exists()
        stats={}
        for key,p in PLUGINS.items():
            stats[key]=p.build(S)
            print('Built',key,stats[key],flush=True)
        bpy.context.view_layer.update()
        if not west:stats['Envelope']=skins.build(S)
        stats['perimeter']=sum('source_uid' in o and o.type=='CAMERA' for o in S.objects)
        assert stats['perimeter']==1777
        bpy.context.view_layer.update()
        S['ground_version']=VERSION
        S['Read me']='Documentation/Main_Mall.md'
        S.camera=S.objects['TheatreFront' if west else 'ChemFront']
        S.render.filepath='//../Documentation/Previews/'+VERSION+'/'
        if opt.save:
            bpy.ops.wm.save_as_mainfile(filepath=str(TARGET),compress=True,relative_remap=True)
            (OUT/'Build.json').write_text(json.dumps(stats,indent=2))
    else:
        assert S['ground_version']==VERSION and Path(bpy.data.filepath)==TARGET
        stats=json.loads((OUT/'Build.json').read_text())
        assert sum('tree_id' in o for o in S.objects)==14887
        assert sum('sector_id' in o for o in S.objects)==266
        assert sum('source_uid' in o and o.type=='CAMERA' for o in S.objects)==stats['perimeter']
        assert sum('source_building' in o for o in S.objects)==406
        assert sum('uid' in o and o.name.startswith('BLD_') for o in S.objects)==446
        assert all(S.objects[x].type=='CAMERA' for x in ('ChemFront','ChemPath','ArtsFront','ArtsPath','BizFront','BizPath'))
        if west:assert all(S.objects[x].type=='CAMERA' for x in ["AdminFront","AdminPath","MathFront","MathPath","TheatreFront","TheatrePath"])
        assert not bpy.data.libraries
        assert all(im.packed_file for im in bpy.data.images if im.users and im.source=='FILE')
        for r in read('Route_Projection.csv'):
            p=S.objects['GPS_'+r['id']].matrix_world.translation
            assert math.hypot(p.x-float(r['godot_x']),p.y+float(r['godot_z']))<.0001
        print('Reopen OK',stats['perimeter'],flush=True)
    if opt.quick:
        export.DEST=STORE;STORE.mkdir(exist_ok=True,parents=True)
        for tag in MODULES:export.export_module(tag,module(tag),bpy.context.evaluated_depsgraph_get())
        (STORE/'Modules.json').write_text(json.dumps(MODULES,indent=2))
    if opt.override_light:
        S.world=bpy.data.worlds[S['cloud_world']]
        S.view_settings.exposure=S['cloud_ev']+.42
        S.view_settings.look='AgX - Medium High Contrast'
        print('Overcast',S.world.name,S.view_settings.exposure,flush=True)
    if opt.views:runpy.run_path(str(BASE/'Scripts/Preview_Overcast.py'),run_name='__main__')
if __name__=='__main__':run()
