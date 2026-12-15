"""Library Garden. Reuse the in-place walking line, four flights and TIN.

The split face, joint layout and bank courses interpret the street panoramas
and UBC Library Garden landscape studies. No survey vertices are changed.
"""
import math, random, sys
from pathlib import Path
import bpy, bmesh, numpy as np
from mathutils.bvhtree import BVHTree
sys.path.insert(0,str(Path(__file__).resolve().parent))
import Garden_Materials as gm
from Maquette import Form

NAME='39 | Garden · Flagstones'


def _materials():
    for key,source,tint,span in [('Silver granite','Coping',(1.35,1.31,1.26),1.32),
                                  ('Bentgrass','Grit',(.46,.59,.37),1.7),
                                  ('Stitch',None,(.15,.20,.036),1.)]:
        name='Stones | '+key
        if source:
            m=bpy.data.materials['Garden | '+source].copy()
            m.name=name
            gm.materials[key]=m
            gm.meters[key]=span
            tree=m.node_tree
            bs=tree.nodes['Principled BSDF']
            first=next(n for n in tree.nodes if n.type=='MIX_RGB' and not n.inputs[2].is_linked)
            first.inputs[2].default_value=(*tint,1.)
            if key=='Bentgrass':
                first.inputs[2].default_value=(.14,.244,.064,1.)
                # The turf image is shared with the packed v004 ground.
                for n in tree.nodes:
                    if n.type=='TEX_IMAGE':
                        role=n.image.name.split()[-1]
                        tex=bpy.data.images.get('leafy_grass '+role)
                        if tex:n.image=tex
                        elif role=='Diffuse':
                            first.inputs[2].default_value=(.28,.42,.095,1.)
            m.diffuse_color=(*((.076,.115,.027) if key=='Bentgrass' else (.36,.35,.34)),1.)
            m['metres_per_tile']=span
        else:
            m,bs=gm.basic(key,tint,.84,title=name)
            tree=m.node_tree
        attr=tree.nodes.new('ShaderNodeVertexColor')
        attr.layer_name='Patina'
        attr.location=(bs.location.x-520,bs.location.y+310)
        op=tree.nodes.new('ShaderNodeMixRGB')
        op.blend_type='MULTIPLY'
        op.inputs[0].default_value=1
        op.location=(bs.location.x-255,bs.location.y+310)
        pin=bs.inputs['Base Color']
        if pin.is_linked:tree.links.new(pin.links[0].from_socket,op.inputs[1])
        else:op.inputs[1].default_value=pin.default_value
        tree.links.new(attr.outputs[0],op.inputs[2])
        tree.links.new(op.outputs[0],pin)


class Batch(Form):
    def __init__(self,key='Silver granite'):
        super().__init__()
        self.key=key
        self.col=[]

    def put(self,verts,faces,values):
        self.add(verts,faces,self.key)
        self.col.extend(values)

    def finish(self,collection,frame,label,solid=False):
        pivot=np.asarray(self.v).mean(0)
        ob=gm.asset(collection,'Stones | '+label,self,0,tuple(pivot))
        ob.parent=frame
        if solid:ob['collider']='mesh'
        me=ob.data
        assert not me.validate(),label
        att=me.color_attributes.new(name='Patina',type='FLOAT_COLOR',domain='POINT')
        att.data.foreach_set('color',np.asarray(self.col,'f').ravel())
        me.update()
        return ob


def _site(s,frame):
    # Exact final EPSG tile triangles, including cuts at the shared meridian.
    verts=[];faces=[];bed=Batch('Bentgrass')
    for tag in ('004','005'):
        ob=s.objects['ENV_SEC_'+tag+'_013_Ground']
        me=ob.data
        p=np.empty((len(me.vertices),3),'f')
        me.vertices.foreach_get('co',p.ravel())
        m=np.array(frame.matrix_world.inverted()@ob.matrix_world)
        p=p@m[:3,:3].T+m[:3,3]
        idx=np.empty(len(me.loops),'i')
        me.loops.foreach_get('vertex_index',idx)
        ix=idx.reshape(-1,3)
        mat=np.empty(len(ix),'i')
        me.polygons.foreach_get('material_index',mat)
        mat=np.array([a.get('surface_index',-1) for a in me.materials])[mat]
        x,y,z=p[ix].mean(1).T
        mask=(x>-42)&(x<-4)&(y>-25)&(y<12)&(mat!=20)
        for take,ground in ((mask,True),(mask&(mat==10)&(x>-36.84)&(x<-8.95)&(y>-18.65)&(y<-6.5),False)):
            used,rev=np.unique(ix[take],return_inverse=True)
            tri=rev.reshape(-1,3)
            points=p[used]
            if ground:
                faces.extend((tri+len(verts)).tolist())
                verts.extend(points.tolist())
            else:
                points[:,2]+=.0065
                a,b=points[:,:2].T
                k=.84+.12*np.sin(2.1*a+b)+.09*np.sin(a*5.-3.*b)
                bed.put(points.tolist(),tri,np.c_[k,k,k*.88,np.ones(len(k))])
    tree=BVHTree.FromPolygons(verts,faces,all_triangles=True)
    def grade(x,y):
        return tree.ray_cast((x,y,100.),(0,0,-1))[0].z
    return bed,grade


def build(s):
    assert NAME not in bpy.data.collections
    frame=next(o for o in s.objects if 'Garden frame' in o.name)
    col=bpy.data.collections.new(NAME)
    col['godot_module']='Stones'
    s.collection.children.link(col)
    _materials()
    bed,grade=_site(s,frame)
    bed.finish(col,frame,'Grass and moss joints')
    rng=random.Random(29421)
    u=rng.uniform
    with np.load(gm.BASE/'Build'/'Ground'/'Site.npz') as d:
        q,left,right,cross,steps=(d[k] for k in ('q','left','right','cross','steps'))
    cent=(left+right)/2
    normal=(left-right)/(2*.926)
    def at(t,b):
        return np.array([np.interp(t,q,cent[:,i])+b*np.interp(t,q,normal[:,i]) for i in (0,1)])

    def block(batch,poly,z,depth,lip,wear):
        # Split skirts buried in soil, irregular weathered shoulder, dressed top.
        p=np.asarray(poly)
        c=p.mean(0)
        n=len(p)
        v=[];f=[];cols=[]
        k=u(.73,1.0)
        cold=u(.86,1.035)
        for j,(xy,h) in enumerate(zip(p,z)):
            shrink=min(.185,lip/max(.002,np.linalg.norm(xy-c)))
            for inset,dz,fac in [(0,-depth,.39),(0,-lip*u(.65,1.2),u(.67,.84)),(shrink,0,u(.93,1.04))]:
                v.append((*((1-inset)*xy+c*inset),h+dz))
                w=k*fac
                cols.append((w,w*(1.+(cold-.96)*.28),w*cold,1.))
            a=j*3;b=((j+1)%n)*3
            f.extend([(a,b,b+1,a+1),(a+1,b+1,b+2,a+2)])
        v.append((*c,np.mean(z)+wear))
        cols.append((k,k*.997,k*cold,1))
        f.extend((3*i+2,3*((i+1)%n)+2,n*3) for i in range(n))
        f.append(tuple(range(3*n-3,-1,-3)))
        batch.put(v,f,cols)

    # Use the original prism sections rather than a second approximation to the
    # stairs. New faces sit 5 mm above each old tread. Existing collisions remain.
    stairs=Batch()
    for ((p,n),(a,b)),(_,_,h,run) in zip(cross,steps):
        cuts=[-.813,.813] if rng.random()<.51 else [-.813,u(-.26,.26),.813]
        for lo,hi in zip(cuts,cuts[1:]):
            p0,p1,a0,a1=p+n*(lo+.005),p+n*(hi-.005),a+b*(lo+.005),a+b*(hi-.005)
            poly=[p0+(p0-a0)*.016,a0+(p0-a0)*.015,a1+(p1-a1)*.015,p1+(p1-a1)*.016]
            block(stairs,poly,[h+.0055]*4,.022,.007,.0007)
    stairs.finish(col,frame,'Split granite treads')

    # Convex, jittered cells in station space. Broad walking stones down the
    # middle and occasional smaller pieces towards the clipped lawn.
    flags=Batch();grass=Batch('Stitch');count=0
    limits=[(.03,2.46),(5.62,20.77),(24.33,24.91),(27.27,27.95),(32.13,q[-1]-.03)]
    for start,stop in limits:
        seeds=[]
        for b,spacing in [(-.67,.68),(0.,.80),(.67,.61)]:
            n=max(1,round((stop-start)/spacing))
            for j in range(n):
                seeds.append(np.array([start+(j+u(.28,.72))*(stop-start)/n,b+u(-.13,.13)]))
        for seed in seeds:
            poly=[np.array([x,y]) for x,y in [(start,-.89),(stop,-.89),(stop,.89),(start,.89)]]
            for other in seeds:
                if seed is other or abs(other[0]-seed[0])>1.75:continue
                normal_to=other-seed
                mid=(other+seed)*.5
                clipped=[]
                for a,b in zip(poly,poly[1:]+poly[:1]):
                    sa=(a-mid)@normal_to;sb=(b-mid)@normal_to
                    if sa<0:clipped.append(a)
                    if (sa<0)!=(sb<0):clipped.append(a+(b-a)*sa/(sa-sb))
                poly=clipped
            scale=u(.80,.923) if abs(seed[1])<.4 else u(.68,.91)
            rp=[seed+(p-seed)*scale for p in poly]
            pieces=[]
            for j,p in enumerate(rp):
                for k in (j-1,(j+1)%len(rp)):
                    pt=p+(rp[k]-p)*u(.08,.24)
                    if not pieces or np.linalg.norm(pt-pieces[-1])>.032:pieces.append(pt)
            if np.linalg.norm(pieces[0]-pieces[-1])<.035:pieces.pop()
            pts=[at(*p) for p in pieces]
            h=u(.020,.033)
            block(flags,pts,[grade(*xy)+h+u(-.002,.002) for xy in pts],.093,.013,.002)
            count+=1
            for p in pieces:
                if rng.random()<.27:continue
                for _ in range(rng.randint(3,8)):
                    x,y=at(*(seed+(p-seed)*u(1.015,1.091)))
                    z=grade(x,y)+.004
                    bent=u(-.022,.022)
                    w=u(.002,.005)
                    green=u(.55,1.)
                    grass.put([(x-w,y,z),(x+w,y,z),(x+bent,y+u(-.02,.02),z+u(.018,.051))],
                              [(0,1,2)],[(.32,.45,.23,1),(.32,.45,.23,1),(green,green,.76,1)])
    flags.finish(col,frame,'Lawn stepping stones')
    grass.finish(col,frame,'Tufts in the open seams')

    # Course lines follow the uphill bend, kept well to the north of the walk.
    banks=Batch();blocks=0
    for x0,y0,n in [(-26.15,-7.7,8),(-23.26,-6.66,8),(-20.0,-5.06,6)]:
        def arc(t):
            return np.asarray([x0-.20*t-.052*t*t,y0+t])
        for j in range(n):
            a,b=arc(j*1.09+.009),arc((j+1)*1.09-.009)
            # Radial joints avoid wedge overlaps on the inside of the bend.
            def offset(t,w):
                dx=.20+.104*t
                return np.array([1.,dx])*w/math.hypot(1.,dx)
            pa,pb=offset(j*1.09,u(.21,.265)),offset((j+1)*1.09,u(.20,.26))
            p=[a+pa,b+pb,b-pb,a-pa]
            z=max(grade(*v) for v in p)+u(.195,.265)
            block(banks,p,[z]*4,.685,.031,.003)
            blocks+=1
    banks.finish(col,frame,'Three curved courses',True)
    rocks=Batch()
    sites=[(-34.48,-14.37,.65),(-33.42,-13.95,.33),(-30.54,-15.62,.43),
           (-27.82,-11.06,.42),(-25.10,-12.51,.35),(-23.33,-10.92,.58),
           (-22.51,-11.47,.29),(-19.35,-10.23,.48),(-18.45,-9.69,.52),
           (-17.29,-12.77,.34),(-15.28,-7.39,.64),(-12.76,-11.34,.39)]
    bm=bmesh.new()
    bmesh.ops.create_icosphere(bm,subdivisions=3,radius=1)
    bm.verts.index_update()
    faces=[tuple(a.index for a in face.verts) for face in bm.faces]
    for x,y,r in sites:
        z=grade(x,y)
        pts=[];colors=[]
        k=u(.67,1.)
        for p in bm.verts:
            a,b,c=p.co
            d=r*(1.+.082*math.sin(3*a+4*b+c)+u(-.032,.032))
            pts.append((x+d*(a+.14*b),y+d*(.82*b-.13*a),z+d*(.68*c+.045)))
            colr=k*(.46+.5*min(1,max(0.,c+.18)))*u(.84,1.06)
            colors.append((colr,colr*.99,colr*.89,1.))
        rocks.put(pts,faces,colors)
    bm.free()
    rock=rocks.finish(col,frame,'Glacial stones',True)
    for p in rock.data.polygons:p.use_smooth=True
    bpy.context.view_layer.update()
    result=dict(slabs=count,risers=len(steps),courses=3,ashlars=blocks,boulders=len(sites),
                blades=len(grass.f),meshes=len(col.objects),colliders=2,cameras=[])
    print('Garden flagstones',result,flush=True)
    return result


if __name__=='__main__':
    build(bpy.context.scene)
