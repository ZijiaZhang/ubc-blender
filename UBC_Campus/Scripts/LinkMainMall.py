"""Link the tracked campus once, then attach independent local survey libraries.
Run in factory Blender 4.5 from UBC_Campus. No rendering is initiated."""
from pathlib import Path
import bpy,sys,math,json
from mathutils import Matrix
ROOT=Path(__file__).resolve().parents[1]
P=ROOT/'CINEMATIC'
B=ROOT/'Blender'
M=B/'Modules'
modular='--modular' in sys.argv
base=B/'UBC_Modular.blend' if modular else B/'UBC_Buildings.blend'
version='GardenLight_Modular' if modular else 'GardenLight_MainMall'
bpy.ops.wm.read_factory_settings(use_empty=True)
empty=bpy.context.scene
with bpy.data.libraries.load(str(base),link=True) as (src,dst):
    dst.scenes=['UBC Vancouver | Street Props']
original=dst.scenes[0]
assert original is not None
if modular:
    missing=[lib.filepath for lib in bpy.data.libraries if lib.is_missing]
    assert not missing,(len(missing),missing[:4])
    assert len(original.objects)==44735
    assert sum(bool(ob.get('uid')) and ob.type=='MESH' and ob.data.name.startswith('Shell VBL') for ob in original.objects)==434
s=original.copy()
assert not s.library
s.name='UBC Vancouver | Main Mall'
bpy.context.window.scene=s
bpy.data.scenes.remove(empty)
print('Linked base',len(s.objects),flush=True)

def attach():
    config=json.loads((M/'Replacements.json').read_bytes())
    mapping=config['objects']
    if modular:
        # The modular building already includes the street-survey glazing.
        assert s.get('modular_campus')
        mapping.pop('BOOK | VBL10065')
    def layer(module,key,meshes=()):
        with bpy.data.libraries.load(str(M/(module+'.blend')),link=True) as (src,dst):
            dst.collections=[key]
            dst.meshes=list(meshes)
        col=dst.collections[0]
        assert col and not col.is_missing
        s.collection.children.link(col)
        return len(col.all_objects),dst.meshes
    n,meshes=layer('BookstoreSurvey','Flight survey | East Mall to Library Garden',[v[0] for v in mapping.values()])
    # Copy only the branches containing changed objects. Sibling collections stay linked.
    repl={}
    for (label,(_,bounds)),mesh in zip(mapping.items(),meshes):
        ob=s.objects[label]
        new=ob.copy()
        assert mesh and not mesh.is_missing
        original_materials={m.name:m for m in ob.data.materials if m}
        new.data=mesh
        if modular:
            for slot in new.material_slots:slot.link='DATA'
        for index,key in config['materials'].get(label,{}).items():
            slot=new.material_slots[int(index)]
            slot.link='OBJECT'
            slot.material=original_materials[key]
        new['flight_bounds']=bounds
        repl[ob]=new
    affected=set()
    def flag(c):
        children=[flag(k) for k in c.children]
        if any(children) or any(o in repl for o in c.objects):
            affected.add(c)
            return True
        return False
    def update(c):
        for k in list(c.children):
            if k in affected:
                child=k.copy()
                c.children.unlink(k)
                c.children.link(child)
                update(child)
        for o in list(c.objects):
            if o in repl:
                c.objects.unlink(o)
                c.objects.link(repl[o])
    flag(s.collection)
    update(s.collection)
    members=set(s.objects)
    assert not (members & repl.keys()) and set(repl.values())<=members
    s['flight_survey']='East Mall / Orchard / Library Garden'
    s['transit_walk']=layer('TransitWalk','Transit walk | Bookstore to Exchange')[0]
    s['main_mall_walk']=layer('MainMallWalk','Main Mall survey | Flagpole to Stadium')[0]
    count=n+s['transit_walk']+s['main_mall_walk']
    assert len(s.objects)==len(original.objects)+count
    if 'site_count' in s:s['site_count']+=count
    bpy.context.view_layer.update()
    print('Assembled',len(s.objects),count,flush=True)

def save(path):
    if path.exists():raise FileExistsError(path)
    for lib in bpy.data.libraries:
        if not lib.parent:
            lib.filepath=bpy.path.relpath(bpy.path.abspath(lib.filepath),start=str(path.parent))
    bpy.context.preferences.filepaths.save_version=0
    assert 'FINISHED' in bpy.ops.wm.save_as_mainfile(filepath=str(path),relative_remap=False,compress=True)
    print('Saved',path,path.stat().st_size,flush=True)

def film():
    s.name='Garden Light | Main Mall'
    s.timeline_markers.clear()
    s.frame_start=1
    s.frame_end=576
    s.render.fps=24
    s.render.fps_base=1.
    g=s.objects['EPSG 32610 · Garden frame'].matrix_world.copy()
    coll=bpy.data.collections.new('FPV | GardenWide')
    s.collection.children.link(coll)
    frame=bpy.data.objects.new('Airframe | Ground path',None)
    cam=bpy.data.objects.new('FPV | 15.5 mm',bpy.data.cameras.new('FPV | wide'))
    coll.objects.link(frame)
    coll.objects.link(cam)
    cam.parent=frame
    cam.rotation_mode='QUATERNION'
    cam.data.lens=15.5
    cam.data.sensor_width=36
    cam.data.sensor_fit='HORIZONTAL'
    cam.data.clip_start=.065
    cam.data.clip_end=385
    s.camera=cam
    from mathutils import Quaternion
    prev=None
    rows=json.loads((P/'Edit/GardenWide/flight.json').read_bytes())
    assert len(rows)==576
    for i,row in enumerate(rows,1):
        frame.location=(g@Matrix(row['matrix'])).translation
        roll,pitch,yaw=row['ue'][-3:]
        q=(Quaternion((0,0,1),math.radians(-yaw)) @
           Quaternion((1,0,0),math.radians(90+pitch)) @
           Quaternion((0,0,1),math.radians(-roll))).normalized()
        if prev is not None and prev.dot(q)<0:q.negate()
        prev=q.copy()
        cam.rotation_quaternion=q
        frame.keyframe_insert('location',frame=i)
        cam.keyframe_insert('rotation_quaternion',frame=i)
    for ob in (frame,cam):
        for fc in ob.animation_data.action.fcurves:
            for k in fc.keyframe_points:
                k.interpolation='CONSTANT' if round(k.co.x) in (216,360) else 'LINEAR'
    for f,label in [(1,'Bookstore | Morning'),(99,'Glass corner'),(141,'Morning to daylight'),
                    (217,'Whip | Orchard Commons'),(253,'Clear day'),(294,'Tower ascent'),
                    (301,'Daylight to evening'),(361,'Sky | Library Garden'),(397,'Clock face'),
                    (439,'Garden turn'),(496,'Golden hour'),(543,'IKB | Wide')]:
        s.timeline_markers.new(label,frame=f)
    ns=dict(bpy=bpy,math=math,master=s,ROOT=ROOT)
    exec((P/'Scripts/GardenLightRig.py').read_bytes(),ns)
    ns['configure'](s)
    if ns['tex'].image.library is None:
        ns['tex'].image.filepath=bpy.path.relpath(ns['tex'].image.filepath,start=str(P))
    s.render.resolution_x=1280
    s.render.resolution_y=720
    s.eevee.taa_render_samples=12
    s.render.filepath=f'//Frames/{version}/####'
    audio=P/'Audio/CornerFlight/Mix.wav'
    if s.sequence_editor:s.sequence_editor_clear()
    sound=s.sequence_editor_create().strips.new_sound('GardenWide | Stereo',str(audio),1,1)
    sound.sound.filepath='//Audio/CornerFlight/Mix.wav'
    s.render.use_sequencer=False
    s.frame_set(1)
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type=='VIEW_3D':
                view=area.spaces.active
                view.region_3d.view_perspective='CAMERA'
                view.clip_end=1800
                view.overlay.show_overlays=False

attach()
save(B/'Modular/Campus.blend' if modular else B/'UBC_Buildings_MainMall.blend')
film()
save(P/(version+'.blend'))
