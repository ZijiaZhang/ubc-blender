"""Build three exterior modules on a copy of v010. Reopen for export and Cycles."""
from pathlib import Path
import sys,math,json,runpy,csv,importlib,bpy
from mathutils import Vector
sys.path.insert(0,str(Path(__file__).resolve().parent))
from Campus_Access import camera,group,Grade
from Street_Views import args,BASE
import Export_Mall_South as export
DOC=BASE/'Documentation'
OUT=DOC/'Previews/v011'
TARGET=BASE/'Blender/UBC_Phase2_v011.blend'
STORE=BASE/'Exports/Central/v011'
PLUGINS={k:importlib.import_module('Walk_'+name) for k,name in [('BuchWalk','Buchanan'),('HennWalk','Hennings'),('LassWalk','Lasserre')]}
for plug in PLUGINS.values():export.SCANS.update(getattr(plug,'SCANS',{}))
S=bpy.context.scene
def read(filename):
    with (DOC/filename).open(encoding='utf-8-sig') as f:return list(csv.DictReader(f))
def module(tag):
    return next(c for c in S.collection.children if c.get('godot_module')==tag)
def perimeter():
    bank=group(S,'54 | All campus · perimeter cameras')
    bank.hide_viewport=True
    sub={}
    count=0
    for r in read('Facade_Routes.csv'):
        if not r['x']:continue
        area=r['district']
        if area not in sub:
            sub[area]=bpy.data.collections.new('Perimeter | '+area)
            bank.children.link(sub[area])
        eye=tuple(float(r[k]) for k in ('x','y','eye_z'))
        target=tuple(float(r[k]) for k in ('aim_x','aim_y','aim_z'))
        cam=camera(sub[area],r['camera'],eye,target,18/math.tan(math.radians(float(r['fov'])/2)))
        cam['source_uid']=r['uid'];cam['station']=r['station'];cam['status']=r['status']
        cam['reference']=r['url'];cam.data.display_size=.35
        assert cam.name==r['camera']
        count+=1
    return count
def stations():
    # Photo eye position is not a survey fix. The independent framing layer uses
    # the front door, centre of each walk, or axis through the Wyman arcs.
    fit={'B01':(35.1,87.72,359.),'B02':(26.82,68.13,358.8),'B03':(10.5,84.55,0.),
         'H01':(44.3,-99.11,172.95),'H02':(28.6,-100.1,90.),'H03':(99.03,-137.31,270.),
         'L01':(-79.5,75.7,0.),'L02':(-79.65,37.78,0.),'L03':(-69.8,109.55,270.)}
    frame=S.objects['EPSG 32610 · Garden frame']
    g=Grade(S);mat=frame.matrix_world
    log=[]
    for r in read('Route_Projection.csv'):
        i=r['id']
        col=module(dict(B='BuchWalk',L='LassWalk',H='HennWalk')[i[0]])
        x,y,b=map(float,[r['garden_x'],r['garden_y'],r['garden_heading_deg']])
        u,v,a=fit[i]
        heights=[]
        for prefix,X,Y,head in [('GPS_',x,y,b),('Frame_',u,v,a)]:
            z=g(*(mat@Vector((X,Y,0))).xy)+1.62
            angle=math.radians(head)
            q=(X+math.sin(angle),Y+math.cos(angle),z+math.tan(math.radians(float(r['pitch']))))
            c=camera(col,prefix+i,(X,Y,z),q,18/math.tan(math.radians(float(r['fov'])/2)))
            c.parent=frame;c['reference']=r['url'];c['xy_basis']=prefix[:-1];heights.append(round(z,5))
        log.append(dict(id=i,raw_xy=[x,y],model_xy=[u,v],dx_m=round(u-x,4),dy_m=round(v-y,4),
              shift_m=round(math.hypot(u-x,v-y),4),raw_bearing=b,model_bearing=a,eye_height=heights))
    assert len(log)==len(fit)
    return log
def run():
    opt=args()
    assert S.unit_settings.scale_length==1 and (S['Easting'],S['Northing'])==(481536,5457152)
    OUT.mkdir(exist_ok=True,parents=True)
    if S['ground_version']=='v010':
        if opt.save:assert not TARGET.exists()
        stats={}
        for key,p in PLUGINS.items():
            stats[key]=p.build(S)
            print('Built',key,stats[key],flush=True)
        bpy.context.view_layer.update()
        stats['stations']=stations()
        stats['perimeter']=perimeter()
        bpy.context.view_layer.update()
        S['ground_version']='v011'
        S['Read me']='Documentation/Routes.md'
        S.camera=S.objects['HennTurn']
        S.render.filepath='//../Documentation/Previews/v011/'
        if opt.save:
            bpy.ops.wm.save_as_mainfile(filepath=str(TARGET),compress=True,relative_remap=True)
            (OUT/'Build.json').write_text(json.dumps(stats,indent=2))
    else:
        assert S['ground_version']=='v011' and Path(bpy.data.filepath)==TARGET
        stats=json.loads((OUT/'Build.json').read_text())
        assert sum('tree_id' in o for o in S.objects)==14887
        assert sum('sector_id' in o for o in S.objects)==266
        assert sum('source_uid' in o and o.type=='CAMERA' for o in S.objects)==stats['perimeter']
        assert not bpy.data.libraries
        assert all(im.packed_file for im in bpy.data.images if im.users and im.source=='FILE')
        for r in read('Route_Projection.csv'):
            p=S.objects['GPS_'+r['id']].matrix_world.translation
            assert math.hypot(p.x-float(r['godot_x']),p.y+float(r['godot_z']))<.0001
        print('Reopen OK',stats['perimeter'],flush=True)
    if opt.quick:
        export.DEST=STORE;STORE.mkdir(exist_ok=True,parents=True)
        for tag in PLUGINS:export.export_module(tag,module(tag),bpy.context.evaluated_depsgraph_get())
        (STORE/'Modules.json').write_text(json.dumps(list(PLUGINS),indent=2))
        import Export_Context_Bays
        Export_Context_Bays.run()
        (STORE/'Modules.json').write_text(json.dumps([*PLUGINS,'Backdrop'],indent=2))
    if opt.override_light:
        S.world=bpy.data.worlds[S['cloud_world']]
        S.view_settings.exposure=S['cloud_ev']+.42
        S.view_settings.look='AgX - Medium High Contrast'
        print('Overcast',S.world.name,S.view_settings.exposure,flush=True)
    if opt.views:runpy.run_path(str(BASE/'Scripts/Preview_Overcast.py'),run_name='__main__')
if __name__=='__main__':run()
