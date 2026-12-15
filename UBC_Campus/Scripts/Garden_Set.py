"""Topo surface, pool, terrace and hardscape."""
import bpy,numpy as np
from mathutils import Vector
from Garden_Materials import assign, Form,asset
def ground(col,d):
    v,f,m=d['xyz'],d['tri'],d['mat']
    keys=['Earth','Earth','Turf','Earth','Earth','Turf','Earth','Turf','Turf','Chip','Chip','Grit','Grit','Slate','Grit','Grit','Grit','Walk','Slate','Pond']
    uniq=list(dict.fromkeys(keys))
    me=bpy.data.meshes.new('Library precinct | Graded site')
    me.from_pydata(v.tolist(),[],f.tolist());me.update()
    assign(me,uniq,np.array([uniq.index(k) for k in keys])[m])
    me.polygons.foreach_set('use_smooth',np.ones(len(f),dtype=bool))
    ob=bpy.data.objects.new(me.name,me);col.objects.link(ob)
    ob['source']='Phase 1 triangulation, refined and graded. See Garden_GIS.py'
def landscape(col,d):
    f=Form()
    for a,b in d['border']:
        if np.linalg.norm(a-b)>.02:
            p,q=Vector(a),Vector(b)
            f.stem(p,q,.018,.018,'Damp',6)
    asset(col,'Aggregate walk | edge restraints',f)
    f=Form()
    f.box((-42.4,-15.9,80.493),(8.34,8.77,.052),'Pond')
    for x in [-46.6,-38.19]:
        f.box((x,-15.9,80.282),(.21,8.95,.585),'Coping')
    for y in [-20.31,-11.49]:
        f.box((-42.4,y,80.282),(8.25,.204,.585),'Coping')
    f.box((-45.25,-31.8,84.285),(12.47,8.8,.421),'Grit')
    f.box((-45.25,-27.46,82.3),(12.48,.28,4.55),'Cast')
    asset(col,'Lower garden | water mirror and western terrace',f,.008)
    f=Form()
    verts=[(14.4,-12.1),(10.1,-12.1),(8.5,-13.4),(8.5,-22.5),(10.1,-23.8),(14.4,-23.8),(16,-22.5),(16,-13.4)]
    f.add([(x,y,86.637) for x,y in verts],[tuple(range(8))],'Pond')
    for i,(x,y) in enumerate(verts):
        u,v=verts[(i+1)%8]
        def q(a,b,h,s):return (12.25+(a-12.25)*s,-17.95+(b+17.95)*s,h)
        for w,h,m in [(1.037,86.689,'Damp'),(1.051,86.76,'Coping')]:
            z=86.26 if m=='Damp' else 86.689
            f.add([q(a,b,k,s) for k in [z,h] for a,b,s in [(x,y,w),(u,v,w),(u,v,.97),(x,y,.97)]],[(0,1,5,4),(4,5,6,7),(2,3,7,6)],m)
    asset(col,'Buck Fountain | stone surround',f)
