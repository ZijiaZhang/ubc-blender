"""Deck correction and Canadian flag at the GIS-mapped roundabout island."""
import bpy,math,json,struct
import numpy as np
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from Maquette import Form
from mathutils import Vector
from math import sin,cos,pi
BASE=Path(__file__).resolve().parents[1]
def build(scene):
    garage=next(o for o in scene.objects if o.name.startswith('BLD_PARR_'))
    # The old extrusion rises 13 m through the deck. Retain it for inventory,
    # exclude from exterior views. The measured landscape surface is the roof.
    garage.hide_render=garage.hide_viewport=True
    garage['underground']='Below Flag Pole Plaza, no public deck obstruction'
    frame=scene.objects['EPSG 32610 · Garden frame']
    col=bpy.data.collections.new('27 | Flag Pole Plaza · Crescent Road')
    scene.collection.children.link(col)
    mats=[]
    for key,c,r,metal in [
        ('Pale aggregate',(.222,.211,.19),.81,0),('Pole',(.55,.569,.58),.28,.45),
        ('Halyard',(.162,.151,.118),.54,.32),('Finial',(.35,.24,.09),.34,.64),
        ('Maple',(.591,.006,.009),.82,0),('Linen',(.754,.74,.687),.88,0)]:
        m=bpy.data.materials.new('Plaza | '+key);m.use_nodes=True
        m.diffuse_color=(*c,1)
        b=m.node_tree.nodes.get('Principled BSDF')
        b.inputs['Base Color'].default_value=(*c,1)
        b.inputs['Roughness'].default_value=r;b.inputs['Metallic'].default_value=metal
        if key in ('Maple','Linen'):b.inputs['Sheen Weight'].default_value=.23
        mats.append(m)
    obj=Form()
    for a,b,r0,r1,mid,n in [(-.32,.14,1.52,1.52,0,8),(.14,.32,1.22,1.22,0,8),
        (.31,1.32,.753,.607,0,8),(1.32,1.43,.673,.673,0,8),
        (1.43,1.51,.335,.335,2,24),(1.5,20.8,.182,.082,1,32),
        (20.795,20.89,.141,.141,3,20),(20.89,21.11,.141,.019,3,20)]:
        obj.stem((0,0,a),(0,0,b),r0,r1,mid,n)
    obj.stem((.22,-.032,1.5),(.153,-.032,20.76),.008,.008,2,8)
    for j in range(8):
        a=j*pi*.25
        obj.stem((.298*cos(a),.298*sin(a),1.501),(.298*cos(a),.298*sin(a),1.56),.022,.022,2,8)
    # Sewn panel, 2:1 with an eleven-point maple relief pattern on a folded sheet.
    side=[(0,.471),(.085,.309),(.172,.364),(.142,.108),(.245,.216),(.256,.139),
          (.437,.168),(.395,.035),(.464,.012),(.235,-.179),(.257,-.25),
          (.016,-.223),(.022,-.438)]
    leaf=side+[(-x,y) for x,y in reversed(side[1:])]
    def inside(x,y):
        return sum((a[1]>y)!=(b[1]>y) and x<(b[0]-a[0])*(y-a[1])/(b[1]-a[1])+a[0]
                   for a,b in zip(leaf,leaf[1:]+leaf[:1]))%2
    W,H=176,88
    off=len(obj.v)
    for i in range(W+1):
        u=i/W
        for j in range(H+1):
            v=j/H
            obj.v.append((.105+4.12*u-.14*u*v,
                  u*(.36*sin(9*u+2*v)+.14*sin(16*u-3*v)+.55),
                  20.69-2.21*v-.57*u+.153*sin(8*u-2*v)*u))
    for i in range(W):
        for j in range(H):
            a=off+i*(H+1)+j
            obj.f.append((a,a+1,a+H+2,a+H+1))
            x=2*(i+.5)/W-1
            obj.m.append(4 if abs(x)>.5 or inside(x,.5-(j+.5)/H) else 5)
    me=bpy.data.meshes.new('Crescent | Flag and plinth')
    me.from_pydata(obj.v,[],obj.f);me.update()
    for m in mats:me.materials.append(m)
    for face,index in zip(me.polygons,obj.m):
        face.material_index=index
        face.use_smooth=index in (4,5)
    flag=bpy.data.objects.new(me.name,me)
    col.objects.link(flag);flag.parent=frame
    flag.location=(-79.7492,240.30944,87.32752)
    flag['source']='UBC class 16 octagon centroid. Proportions estimated.'
    cam=bpy.data.cameras.new('FlagReturn')
    o=bpy.data.objects.new(cam.name,cam)
    col.objects.link(o);o.parent=frame;o.location=(-79.75,212.2,88.78)
    o.rotation_euler=(math.radians(88.1),0.,math.radians(-179.))
    cam.lens=26.;cam.clip_end=16000
    bpy.context.view_layer.update()
    # Export triangles in Godot world coordinates, retaining individual materials.
    me.calc_loop_triangles()
    P=np.array(flag.matrix_world);points=np.array([v.co[:] for v in me.vertices])@P[:3,:3].T+P[:3,3]
    points=points[:,[0,2,1]];points[:,2]*=-1
    path=BASE/'Exports/Central/v007'
    path.mkdir(exist_ok=True,parents=True)
    for i,mat in enumerate(mats):
        indices=np.array([t.vertices[:] for t in me.loop_triangles if t.material_index==i])
        points[indices].astype('<f4').tofile(path/('flag%d.bin'%i))
    (path/'pole.json').write_text(json.dumps([list(m.diffuse_color[:3]) for m in mats]))

if __name__=='__main__':
    s=bpy.context.scene
    assert s['ground_version']=='v007' and 'FlagReturn' not in s.objects
    assert not Path(bpy.data.filepath+'1').exists()
    build(s)
    bpy.context.preferences.filepaths.save_version=1
    bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath,compress=True)
