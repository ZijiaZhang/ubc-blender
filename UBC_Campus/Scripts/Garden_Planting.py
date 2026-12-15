"""Ground dressing. Source locations of tree stems are in Garden_GIS, groundcover is illustrative."""
import bpy, random
import numpy as np
from math import sin,cos,tau
from mathutils import Vector
from Garden_Materials import LIB,asset,Form,materials
def maples(trees):
    # Each Japanese maple at the library keeps the census dimensions and trunk.
    for obj in trees:
        if obj['tree_id'] not in {'2373','821','2374','820'}:continue
        for slot in obj.material_slots:
            if not slot.material or '_leaves' not in slot.material.name:continue
            mat=slot.material.copy()
            slot.link='OBJECT'
            slot.material=mat
            t=mat.node_tree
            for node in t.nodes:
                if node.type!='GROUP' or 'Hue' not in node.inputs:continue
                for link in list(node.inputs['Hue'].links):t.links.remove(link)
                node.inputs['Hue'].default_value=.246 if obj['tree_id'] in {'2373','820'} else .289
def plant(col,data):
    rng=random.Random(313)
    bank={}
    for i,key in enumerate(['shrub_02','fern_02','grass_medium_02','shrub_03','periwinkle_plant','rock_moss_set_01']):
        path=LIB/key/(key+'.gltf')
        bpy.ops.import_scene.gltf(filepath=str(path),import_pack_images=False)
        objs=sorted(list(bpy.context.selected_objects),key=lambda ob:ob.name)
        bank[i]=[]
        for o in objs:
            if o.type=='MESH':
                m=o.data
                m.transform(o.matrix_world.to_3x3().to_4x4())
                m.name='Planting | '+o.name
                bank[i].append(m)
            bpy.data.objects.remove(o,do_unlink=True)
    def add(index,pt,s,squash=1.):
        x,y,z=pt
        me=rng.choice(bank[index]);o=bpy.data.objects.new(me.name,me)
        col.objects.link(o)
        o.location=x,y,z-(.028 if index!=5 else s*.24)
        o.scale=s,s*rng.uniform(.87,1.04),s*squash
        o.rotation_euler=(rng.uniform(-.12,.12),rng.uniform(-.12,.12),rng.uniform(0,tau))
    for x,y,z in data['bush']:
        if -49<x<-38 and -21<y<-11:continue
        index=0 if rng.random()<.73 else 1
        h=.81+.21*sin(x*.73+y*.17)+rng.uniform(-.17,.17)
        if -42<x<20 and abs(y+13)<12:h*=.75
        add(index,(x,y,z),rng.uniform(1.,1.6),h if index==0 else 1.)
    for xyz in data['distant']:add(0,xyz,rng.uniform(1.,1.68),.78)
    for x,y,z in data['low']:
        if (x>19 or y>18 or y<-28) and rng.random()>.21:continue
        if -49<x<-38 and -21<y<-11:continue
        w=sin(x*.83-y*.4)+sin(y*.92)
        i=rng.choice([1,2,2,4]) if w<.3 else rng.choice([2,2,3,3,4])
        add(i,(x,y,z),rng.uniform(.83,1.82))
    for x,y,z in data['drifts']:
        w=sin(x*1.96+y*.48)-cos(y*1.73)
        i=rng.choice([1,1,2,2,4]) if w<.4 else rng.choice([1,2,3,4])
        add(i,(x,y,z),rng.uniform(1.26,2.26) if i!=1 else rng.uniform(1.08,1.77),rng.uniform(.78,1.18))
    for x,y,z in data['rocks']:
        s=rng.uniform(.16,.51)
        add(5,(x,y,z+.23*s),s)
    for _ in range(24):
        x=rng.uniform(-45.9,-38.6)
        y=rng.choice([-11.83,-20.03])+rng.uniform(-.17,.17)
        add(5,(x,y,80.58),rng.uniform(.084,.36))
    for _ in range(95):
        x=rng.uniform(-45.9,-38.6);y=rng.uniform(-11.99,-11.51)
        add(2,(x,y,80.52),rng.uniform(.9,2.1),1.41)
def accents(col,data):
    rng=random.Random(746)
    f=Form()
    for x,y,z in data['litter']:
        a=rng.uniform(0,tau);w=rng.uniform(.042,.114)
        u=Vector((cos(a),sin(a),.037))*w*.5
        v=Vector((-sin(a),cos(a),.012))*w*.26
        p=Vector((x,y,z+.009))
        f.add([p-u,p-v,p+u,p+v,p+Vector((0,0,.008))],[(0,1,4),(1,2,4),(2,3,4),(3,0,4)],'Fall'+str(rng.randrange(4)))
    asset(col,'Early leaf fall',f)
def blades(col,data):
    # Non-instanced turf grouped by planting quadrant. Reproducible, isolated from export.
    rng=np.random.default_rng(46122)
    grass=data['grass']
    for k,points in enumerate(np.array_split(grass,6)):
        p=np.repeat(points,9,axis=0)
        n=len(p);p[:,:2]+=rng.normal(0,.059,(n,2));p[:,2]-=.014
        a=rng.random(n)*tau;w=rng.uniform(.003,.008,n);h=rng.uniform(.047,.108,n)
        sideways=np.column_stack([-np.sin(a)*w,np.cos(a)*w,np.zeros(n)])
        vec=np.column_stack([np.cos(a)*h*.73+.013,np.sin(a)*h*.73,h])
        verts=np.stack((p-sideways,p+sideways,p+vec),axis=1).reshape(-1,3).astype('f')
        me=bpy.data.meshes.new('Turf patch '+str(k+1))
        me.vertices.add(n*3);me.vertices.foreach_set('co',verts.ravel())
        me.loops.add(n*3);me.loops.foreach_set('vertex_index',np.arange(n*3,dtype='i'))
        me.polygons.add(n);me.polygons.foreach_set('loop_start',np.arange(0,3*n,3,dtype='i'))
        for j in range(5):me.materials.append(materials['Fescue'+str(j)])
        me.polygons.foreach_set('material_index',rng.integers(0,5,n,dtype='i'))
        me.update(calc_edges=True)
        ob=bpy.data.objects.new(me.name,me);col.objects.link(ob)
