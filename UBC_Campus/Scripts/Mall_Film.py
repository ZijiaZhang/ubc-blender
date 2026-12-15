"""Camera animation for the v006 Blender study. Source snapshot remains read-only."""
from pathlib import Path
from types import SimpleNamespace
from math import radians, sin, cos, pi, tau
import sys,time,bpy
sys.path.insert(0,str(Path(__file__).resolve().parent))
from Garden_Render import BASE,setup
from mathutils import Vector
ROOT=BASE/'Build'/'MallFilm'
ROOT.mkdir(exist_ok=True,parents=True)
def pin_distribution(scene,ref):
    # Lock density to the shot centre to prevent popping when the camera moves.
    bpy.context.view_layer.update()
    for group in bpy.data.node_groups:
        for node in list(group.nodes):
            if node.bl_idname=='GeometryNodeInputActiveCamera':
                for edge in list(node.outputs[0].links):
                    slot=edge.to_socket
                    group.links.remove(edge)
                    slot.default_value=ref
                group.nodes.remove(node)
                print('Pinned',group.name,ref.name,flush=True)
def prepare(s,width,samples):
    setup(s,SimpleNamespace(width=width,samples=samples,cpu=False))
    s.render.resolution_y=width*9//16
    s.render.fps=24
    s.render.fps_base=1.
    s.render.image_settings.compression=12
    s.render.image_settings.color_depth='8'
    s.render.use_persistent_data=True
    s.render.use_motion_blur=False
    c=s.cycles
    c.use_adaptive_sampling=False
    c.use_animated_seed=False
    c.seed=38
    c.max_bounces=4
    c.diffuse_bounces=1
    c.glossy_bounces=2
    c.transmission_bounces=3
    c.sample_clamp_indirect=3
    c.use_light_tree=False
def timed():
    start=time.perf_counter()
    last=[start]
    def record(s,*args):
        now=time.perf_counter()
        print('Done',s.frame_current,'seconds %.2f, total %.2f'%(now-last[0],now-start),flush=True)
        last[0]=now
    bpy.app.handlers.render_write.append(record)
def crop(s,ref):
    """Cull distant blocks and small instances only in the in-memory animation copy."""
    bpy.context.view_layer.update()
    centre=ref.matrix_world.translation
    fwd=ref.matrix_world.to_quaternion() @ Vector((0.,0.,-1.))
    fwd.z=0.;fwd.normalize()
    count=0
    for o in s.objects:
        if o.type!='MESH' or o.hide_render:continue
        d=o.matrix_world.translation-centre
        if 'tree_id' in o or 'uid' in o or o.name.startswith('BLD_'):
            if d.length>285 or d.dot(fwd)<-60:
                o.hide_render=True;count+=1
        elif o.name.startswith(('Planting | ','Garden | ')) and o.parent and len(o.modifiers)==0 and o.location.z>65:
            if d.length>112 or d.dot(fwd)<-22:
                o.hide_render=True;count+=1
        elif 'sector_id' in o or o.name.startswith('Margins | Campus'):
            bounds=[o.matrix_world@Vector(v) for v in o.bound_box]
            if any(min(x[j] for x in bounds)>centre[j]+295 or max(x[j] for x in bounds)<centre[j]-295 for j in (0,1)):
                o.hide_render=True;count+=1
    for name in ['Lawn | Mown fescue','Planting | Shrubs and low planting','Planting | Fine grass']:
        ob=s.objects[name]
        t=ob.modifiers[0].node_group
        for n in list(t.nodes):
            if n.bl_idname!='GeometryNodeInstanceOnPoints':continue
            def new(key):
                return t.nodes.new(key)
            def plug(src,skt):
                if isinstance(src,bpy.types.NodeSocket): t.links.new(src,skt)
                else:skt.default_value=src
            old=n.inputs['Selection']
            loc=ob.matrix_world.inverted()@centre
            pos=new('GeometryNodeInputPosition')
            dist=new('ShaderNodeVectorMath');dist.operation='DISTANCE'
            plug(pos.outputs[0],dist.inputs[0]);plug(loc,dist.inputs[1])
            mask=new('ShaderNodeMath');mask.operation='LESS_THAN'
            plug(dist.outputs['Value'],mask.inputs[0]);mask.inputs[1].default_value=86 if 'Shrub' in name else 36
            sel=new('FunctionNodeBooleanMath');sel.operation='AND'
            plug(old.links[0].from_socket if old.links else old.default_value,sel.inputs[0])
            plug(mask.outputs[0],sel.inputs[1]);plug(sel.outputs[0],old)
    print('Hidden',count,flush=True)
# Garden frame, camera centre in metres, clockwise bearing and pitch in degrees.
SHOTS=[
    ('Threshold',108,16.4,(-81.,40.,90.69,133.,-.9),(-77.5,33.2,91.58,124.8,5.3)),
    ('Verge',84,25.,(-76.04,33.49,90.01,150.,-12.5),(-75.15,29.78,90.54,126.,-3.9)),
    ('South',96,15.5,(-78.6,-63.66,90.72,79.,-5.),(-72.7,-62.99,91.16,85.,2.)),
    ('Fountain',120,19.,(7.1,-9.15,87.84,137.,-2.5),(13.1,-9.86,88.51,167.,-5.)),
]
def apply_pose(cam,a,b,t):
    t=.68*t+.32*(.5-.5*cos(pi*t))
    x,y,z,az,el=[i+(j-i)*t for i,j in zip(a,b)]
    cam.location=(x,y,z)
    cam.rotation_euler=(radians(90+el),0.,radians(-az))
def linear(anim):
    for curve in anim.animation_data.action.fcurves:
        for p in curve.keyframe_points:p.interpolation='LINEAR'
def shoot(n):
    name,frames,lens,a,b=SHOTS[n]
    s=bpy.context.scene
    assert s['ground_version']=='v006'
    prepare(s,1280,9)
    group=bpy.data.collections.new('25 | Mall film')
    s.collection.children.link(group)
    cam=bpy.data.objects.new(name,bpy.data.cameras.new(name))
    cam.data.clip_end=4000;cam.data.lens=lens
    cam.parent=s.objects['EPSG 32610 · Garden frame']
    group.objects.link(cam)
    ref=cam.copy();ref.name='Density centre'
    group.objects.link(ref)
    apply_pose(ref,a,b,.5)
    pin_distribution(s,ref)
    crop(s,ref)
    s.camera=cam
    for f in range(1,frames+1):
        apply_pose(cam,a,b,(f-1)/(frames-1))
        for field in ['location','rotation_euler']:cam.keyframe_insert(field,frame=f)
    linear(cam)
    s.frame_start=1;s.frame_end=frames
    s.frame_set(1)
    s.render.filepath=str(ROOT/name/'f_')
    if name=='Fountain':
        from Mall_Water import animate
        animate(s,frames)
    s.render.use_overwrite=False
    s.render.use_placeholder=False
    timed()
    bpy.ops.render.render(animation=True)
if __name__=='__main__':shoot(int(sys.argv[-1]))

