"""Main Mall tree wells for the v006 Street View study. Run build(scene) on v005.
Garden-frame metres, absolute elevations. The dimensions of the concrete detail,
retaining work, seasonal foliage and fill are visual estimates. Keep tree roots at
the target soil levels in BEDS. All texture nodes reuse packed garden images.
"""
import math
from math import pi, tau, sin, cos
import numpy as np
import bpy
import bmesh

# Surface arcs fitted to UBCV landscape_soft object 11500 (east) and 11522, 11524,
# 11526, 11528 (west). The north-east arc is inset 0.199 m at the stair landing.
# Bed 605 is inset 0.388 m to clear existing deck and guard posts.
# OBJECTID, centre in garden frame, outer radius, soil elevation, measured trunk XY
BEDS = (
    (725, -64.92976, 19.90005, 4.69, 89.80, -65.29097, 20.38757),
    (5254, -64.66566, 2.59301, 5.26061, 89.80, -64.84231, 4.04228),
    (605, -64.82889, -37.37059, 4.67, 89.75, -65.55776, -36.33102),
    (596, -94.23861, 19.78390, 5.10436, 89.78, -94.49647, 20.40903),
    (3780, -94.26309, 2.71059, 5.09471, 89.73, -94.32353, 3.68596),
    (595, -94.05013, -37.32016, 5.12479, 89.80, -94.38916, -36.73318),
    (74, -64.57106, -54.41172, 5.07028, 89.88, -64.61818, -53.16205),
    (845, -93.96013, -54.34085, 5.08968, 89.79, -94.12163, -54.40558)
)


def _clear_existing(scene, frame):
    # Clear only planted instances over new fills. Preserve source meshes (the same
    # shrubs decorate the rest of the site) and the complete surveyed tree inventory.
    cleared = 0
    for c in scene.collection.children_recursive:
        if not c.name.startswith(('06 |', '06b |')):
            continue
        for o in list(c.objects):
            if o.parent != frame:
                continue
            if any((o.location.x-x)**2+(o.location.y-y)**2 < (r+(.43 if x>-80 and o.location.x<x else .12))**2
                   for _,x,y,r,*_ in BEDS):
                o.hide_render = o.hide_viewport = True
                cleared += 1
    # Surrounding-campus beds distribute close-up instances on a separate triangle
    # scatter mesh. Excise those faces at the four west wells. Never affect the TIN.
    obj = scene.objects.get('Planting | Shrubs and low planting')
    clipped = 0
    if obj and obj.type == 'MESH' and obj.data.name.startswith('Scatter faces'):
        mesh = obj.data
        pos = np.empty((len(mesh.vertices),3),np.float32)
        mesh.vertices.foreach_get('co',pos.ravel())
        M = np.array(frame.matrix_world.inverted() @ obj.matrix_world)
        xy = pos @ M[:2,:3].T + M[:2,3]
        ids = np.zeros(len(xy),bool)
        for _,x,y,r,*_ in BEDS:
            ids |= np.sum((xy-[x,y])**2,axis=1)<(r-.02)**2
        if ids.any():
            bm = bmesh.new()
            bm.from_mesh(mesh)
            bm.verts.ensure_lookup_table()
            clipped = int(ids.sum())
            bmesh.ops.delete(bm, geom=[bm.verts[int(i)] for i in np.flatnonzero(ids)],context='VERTS')
            bm.to_mesh(mesh)
            bm.free()
            mesh.update()
    return cleared,clipped


def _palette():
    def stone(slug, source, tint):
        mat = bpy.data.materials['Garden | '+source].copy()
        mat.name='Wells | '+slug
        tr=mat.node_tree
        link=tr.links.new
        bs=next(n for n in tr.nodes if n.type=='BSDF_PRINCIPLED')
        def node(key,x,y):
            n=tr.nodes.new('ShaderNode'+key)
            n.location=(x,y)
            return n
        def mul(color,mod,x,y):
            n=node('MixRGB',x,y)
            n.blend_type='MULTIPLY'
            n.inputs[0].default_value=1.
            link(color,n.inputs[1])
            if isinstance(mod,tuple): n.inputs[2].default_value=(*mod,1.)
            else: link(mod,n.inputs[2])
            return n.outputs[0]
        attr=node('Attribute',-1080,1460)
        attr.attribute_name='Patina'
        tone=mul(bs.inputs['Base Color'].links[0].from_socket,tint,-650,1070)
        tone=mul(tone,attr.outputs[0],-425,1070)
        geo=node('NewGeometry',-1830,1470)
        vec=node('VectorMath',-1620,1470)
        vec.operation='MULTIPLY'
        vec.inputs[1].default_value=(6.5,6.5,1.85)
        link(geo.outputs['Position'],vec.inputs[0])
        rain=node('TexNoise',-1420,1470)
        rain.inputs['Scale'].default_value=1.67
        rain.inputs['Detail'].default_value=5.
        rain.inputs['Roughness'].default_value=.64
        link(vec.outputs[0],rain.inputs['Vector'])
        ramp=node('ValToRGB',-980,1800)
        ramp.color_ramp.elements[0].position=.315
        ramp.color_ramp.elements[0].color=(.67,.66,.63,1.)
        ramp.color_ramp.elements[1].position=.59
        ramp.color_ramp.elements[1].color=(1.025,1.019,1.005,1.)
        link(rain.outputs[0],ramp.inputs[0])
        link(mul(tone,ramp.outputs[0],-210,1070),bs.inputs['Base Color'])
        pores=node('TexNoise',-1180,-630)
        pores.inputs['Scale'].default_value=213.
        pores.inputs['Detail'].default_value=2.
        link(geo.outputs['Position'],pores.inputs['Vector'])
        bump=node('Bump',-265,-630)
        bump.inputs['Strength'].default_value=.27
        bump.inputs['Distance'].default_value=.0022
        link(pores.outputs['Fac'],bump.inputs['Height'])
        if bs.inputs['Normal'].links:
            link(bs.inputs['Normal'].links[0].from_socket,bump.inputs['Normal'])
        link(bump.outputs[0],bs.inputs['Normal'])
        mat.diffuse_color=(.112,.109,.103,1)
        return mat

    def organic(name,color,rough,leaf=False):
        mat=bpy.data.materials.new('Wells | '+name)
        mat.diffuse_color=(*color,1.)
        mat.use_nodes=True
        tr=mat.node_tree
        bs=tr.nodes.get('Principled BSDF')
        bs.inputs['Base Color'].default_value=mat.diffuse_color
        bs.inputs['Roughness'].default_value=rough
        bs.inputs['Specular IOR Level'].default_value=.23 if leaf else .08
        col=tr.nodes.new('ShaderNodeAttribute')
        col.location=(-620,230)
        col.attribute_name='Patina'
        tr.links.new(col.outputs[0],bs.inputs['Base Color'])
        if leaf:
            t=tr.nodes.new('ShaderNodeBsdfTranslucent')
            t.location=(30,-610)
            tr.links.new(col.outputs[0],t.inputs[0])
            m=tr.nodes.new('ShaderNodeMixShader')
            m.location=(350,155)
            m.inputs[0].default_value=.18
            tr.links.new(bs.outputs[0],m.inputs[1])
            tr.links.new(t.outputs[0],m.inputs[2])
            out=next(n for n in tr.nodes if n.type=='OUTPUT_MATERIAL')
            out.location=(600,155)
            tr.links.new(m.outputs[0],out.inputs[0])
        return mat

    return (stone('Worn exposed aggregate','Coping',(.55,.51,.465)),
            stone('Rain-darkened retaining concrete','Cast',(.57,.53,.45)),
            bpy.data.materials['Garden | Earth'],
            organic('Dark inner branches',(.011,.023,.006),.88),
            organic('Summer foliage',(.047,.087,.014),.51,True),
            organic('Spent leaves and bark',(.107,.043,.012),.93))


def _mesh(col,frame,bed,label,xyz,faces,mat,color=None,uv=None):
    oid,x,y,_,z,*_=bed
    name='Well %d | '%oid+label
    me=bpy.data.meshes.new(name)
    xyz=np.ascontiguousarray(xyz,np.float32)
    if isinstance(faces,np.ndarray):
        faces=np.ascontiguousarray(faces,np.int32)
        me.vertices.add(len(xyz))
        me.vertices.foreach_set('co',xyz.ravel())
        me.loops.add(faces.size)
        me.loops.foreach_set('vertex_index',faces.ravel())
        me.polygons.add(len(faces))
        me.polygons.foreach_set('loop_start',np.arange(len(faces),dtype=np.int32)*faces.shape[1])
        me.update(calc_edges=True)
    else:
        me.from_pydata(xyz.tolist(),[],faces)
        me.update()
    if uv is not None:
        layer=me.uv_layers.new(name='Measured UV')
        layer.data.foreach_set('uv',np.ascontiguousarray(uv,np.float32).ravel())
    if color is not None:
        color=np.asarray(color)
        if color.ndim==1: color=np.repeat(color[:,None],3,axis=1)
        attr=me.color_attributes.new('Patina','FLOAT_COLOR','POINT')
        attr.data.foreach_set('color',np.ascontiguousarray(np.c_[color,np.ones(len(xyz))],np.float32).ravel())
    me.materials.append(mat)
    ob=bpy.data.objects.new(name,me)
    col.objects.link(ob)
    ob.parent=frame
    ob.location=(x,y,z)
    ob['survey_tree_objectid']=oid
    ob['garden_radius_m']=bed[3]
    ob['soil_cgvd2013_m']=z
    return ob


def _wells(add,bed,rng):
    oid,x,y,R,z,tx,ty=bed
    # Two left/right shadow reveals under each casting. Continuous supporting drum
    # extends below the TIN at the lowest point on each sloping perimeter.
    depth={725:5.35,5254:5.8,605:5.83,74:4.1}.get(oid,1.03)
    phase=rng.uniform(-.8,.8)
    def casting(label,profile,m,segments,count,margin,tile):
        verts,faces,uv,values=[],[],[],[]
        k=len(profile)
        for j in range(segments):
            t0=phase+j*tau/segments+margin/R
            t1=phase+(j+1)*tau/segments-margin/R
            lift=rng.uniform(-.0014,.0014)
            wear=rng.uniform(.87,1.09)
            first=len(verts)
            for i,t in enumerate(np.linspace(t0,t1,count+1)):
                joint=min(i,count-i)==0 and margin>0.
                p=rng.uniform(-.001,.001)
                for h,(offset,level,tone) in enumerate(profile):
                    rad=R+offset+p
                    if joint: rad-=.003
                    dz=lift+rng.uniform(-.0008,.0008)
                    if joint and level>.05:dz-=.004
                    verts.append((cos(t)*rad,sin(t)*rad,level+dz))
                    values.append(tone*wear*rng.uniform(.91,1.09)*(.69 if joint else 1.))
            for i in range(count):
                for h in range(k):
                    hh=(h+1)%k
                    a=first+i*k
                    face=[a+h,a+k+h,a+k+hh,a+hh]
                    faces.append(face)
                    u=R*(t0+(t1-t0)*i/count)
                    du=R*(t1-t0)/count
                    if abs(profile[h][1]-profile[hh][1])>.0015:
                        uv.extend(((u+(du if n in (1,2) else 0))/tile,verts[v][2]/tile) for n,v in enumerate(face))
                    else:
                        uv.extend((verts[v][0]/tile,verts[v][1]/tile) for v in face)
            if margin:
                for face in [list(range(first,first+k)),list(reversed(range(first+count*k,first+(count+1)*k)))]:
                    faces.append(face)
                    uv.extend((profile[(v-first)%k][0]/tile,verts[v][2]/tile) for v in face)
        add(label,verts,faces,m,values,uv)
    shoulder=[(-.055,-depth,.36),(-.044,-depth+.12,.68)]
    for level in reversed(np.arange(-1.05,-depth+.2,-1.02)):
        shoulder.extend([(-.044,level-.017,.8),(-.055,level-.009,.42),(-.055,level,.37),(-.044,level+.012,.89)])
    shoulder.extend([(-.044,-.398,.61),(-.045,-.341,.24),(-.073,-.334,.19),
                     (-.077,-.311,.19),(-.045,-.303,.26),(-.045,.048,.48),
                     (-.184,.048,.36),(-.187,-depth,.65)])
    casting('Recessed retaining drum',shoulder,1,1,208,0.,4.08)
    cap=[(-.028,-.312,.3),(-.008,-.306,.38),(-.001,-.297,.47),
         (0.,-.257,.68),(0.,-.18,.98),(0.,.018,.94),
         (0.,.074,.86),(-.002,.082,1.12),(-.011,.088,1.25),
         (-.019,.090,1.19),(-.171,.091,1.16),(-.185,.087,1.04),
         (-.191,.078,.82),(-.191,.022,.57),(-.191,-.312,.36)]
    casting('Chamfered arc castings',cap,0,12,23,.004,2.18)

    def top(a,b):
        return (.021*np.cos(a*2.04+b*1.7)*np.sin(a*2.3-b*1.38)
                +.031*np.exp(-((a-(tx-x))**2+(b-(ty-y))**2)/1.32)
                +.006*np.sin(a*9.8+b*12.2)*np.cos(b*11.6-a*9.)
                -.022*np.exp((np.hypot(a,b)-(R-.175))*8.))
    t,r=np.meshgrid(np.arange(148)*tau/148,np.linspace(.067,R-.178,57))
    a=(np.cos(t)*r).ravel()
    b=(np.sin(t)*r).ravel()
    verts=np.c_[a,b,top(a,b)]
    faces=[]
    for j in range(len(r)-1):
        for i in range(148):
            v=j*148+i
            w=j*148+(i+1)%148
            faces.append([v,v+148,w+148,w])
    faces.append(list(range(148)))
    uv=np.concatenate([verts[f,:2]/1.9 for f in faces])
    add('Raised loam and mulch',verts,faces,2,None,uv)
    return top


def _leaves(add,base,tilt,angle,L,width,fold,color,label,m,rng):
    n=len(base)
    vertical=np.array([0.,0.,1.])
    d=np.c_[np.cos(angle)*np.cos(tilt),np.sin(angle)*np.cos(tilt),np.sin(tilt)]*L[:,None]
    side=np.c_[-np.sin(angle),np.cos(angle),rng.uniform(-.4,.4,n)]*width[:,None]
    mid=base+.53*d+vertical*fold[:,None]
    ridge=mid-vertical*(fold*.56)[:,None]
    verts=np.stack([base,mid+side,ridge,mid-side,base+d],axis=1)
    faces=np.array([[0,2,1],[0,3,2],[1,2,4],[2,3,4]])[None,:,:]+np.arange(n)[:,None,None]*5
    add(label,verts.reshape(-1,3),faces.reshape(-1,3),m,np.repeat(color,5,axis=0))


def _debris(add,bed,rng,top):
    oid,x,y,R,*_=bed
    n=370 if x>-80 else 1350
    angle=rng.uniform(0,tau,n)
    r=(R-.27)*np.sqrt(rng.random(n))
    a,b=r*np.cos(angle),r*np.sin(angle)
    length=rng.uniform(.024,.103,n)
    leaf=rng.random(n)<.24
    width=length*np.where(leaf,.268,.097)
    facing=rng.uniform(0,tau,n)
    height=top(a,b)
    end=top(a+np.cos(facing)*length,b+np.sin(facing)*length)
    base=np.c_[a,b,height+.002]
    color=np.where(leaf[:,None],(.183,.083,.023),(.066,.030,.012))
    color*=rng.uniform(.42,1.72,(n,1))
    _leaves(add,base,np.arctan2(end-height,length),facing,length,width,
            length*rng.uniform(.036,.18,n),color,'Leaf litter and bark curls',5,rng)


def _hedge(add,bed,rng):
    oid,x,y,R,z,tx,ty=bed
    east=x>-80
    phase=rng.uniform(0,tau)
    # A low skirt of clipped leaves in front, the inner growth a step higher.
    # The west wells expose the mulch, with shorter half-moon planting at the rear.
    spans=[]
    if east:
        gap=rng.uniform(2.65,3.7)
        spans=[(.9,R-1.25,0,tau,.91),(R-1.51,R-.335,gap+.024,gap+3.06,.565),
               (R-1.51,R-.335,gap+3.091,gap+tau-.024,.607)]
    else:
        spans=[(R-2.02,R-.39,1.67+phase*.047,4.55+phase*.026,.46)]
    points,faces=[],[]
    for inner,outer,start,end,H in spans:
        n=round(outer*(end-start)/.066)
        main=end-start>6.28
        radii=np.linspace(inner+.14,outer-.14,max(5,round((outer-inner)/.067)))
        profiles=[(inner+.1,-.075),(inner,.14),(inner,H-.18),(inner+.04,H-.073)]
        profiles.extend((r,H) for r in radii)
        profiles.extend([(outer-.042,H-.067),(outer,H-.163),(outer,H-.272),
                         (outer-.034,.112),(outer-.134,-.064)])
        rr,zz=np.array(profiles).T
        t=np.linspace(start,end,n+1)[:,None]
        v=np.minimum(t-start,end-t)
        radius=rr+.065*np.cos(5*t+phase)+.032*np.sin(11*t+phase)+.018*np.cos(19*t)
        radius+=rng.uniform(-.024,.024,radius.shape)
        if main:
            # Centre the opening on the surveyed trunk as far as possible.
            a=radius*np.cos(t)+(tx-x)*np.clip((outer-radius)/(outer-inner),0.,1.)*.68
            b=radius*np.sin(t)+(ty-y)*np.clip((outer-radius)/(outer-inner),0.,1.)*.68
        else:
            a,b=radius*np.cos(t),radius*np.sin(t)
        h=zz+np.clip(zz/H,0.,1.)*(.052*np.sin(3.*t+phase)+.028*np.cos(8*t+phase)
           +.023*np.sin(a*5.6+b*4.)+.015*np.sin(a*9.5-b*7.5)+rng.normal(0,.017,radius.shape))
        if not main:
            h=(h+.06)*np.clip(np.sqrt(v*15),0.,1.)-.06
        else:
            a[-1],b[-1],h[-1]=a[0],b[0],h[0]
        ix=len(points)
        k=len(profiles)
        points.extend(np.stack([a,b,h],axis=2).reshape(-1,3))
        for i in range(n):
            for j in range(k-1):
                p=ix+i*k+j
                faces.extend([(p,p+1,p+k+1),(p,p+k+1,p+k)])
    points=np.array(points)
    faces=np.array(faces)
    color=np.array([.021,.041,.011])*rng.uniform(.37,1.77,(len(points),1))
    add('Clipped canopy shade',points,faces,3,color)
    tri=points[faces]
    normal=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0])
    norm=np.maximum(np.linalg.norm(normal,axis=1),1e-9)
    area=.5*norm
    area[tri[:,:,2].mean(1)<.043]=0
    n=round(area.sum()*436)
    index=rng.choice(len(tri),n,p=area/area.sum())
    # Stratified leaf inclination and depth produce the fine silhouette.
    weights=rng.dirichlet([1.,1.,1.],n)
    base=(tri[index]*weights[:,:,None]).sum(axis=1)
    out=normal[index]/norm[index,None]
    delta=rng.uniform(-.014,.044,(n,1))
    base+=out*delta
    facing=rng.uniform(-pi,pi,n)
    side=(out[:,2]<.69)&(rng.random(n)<.64)
    facing[side]=np.arctan2(out[side,1],out[side,0])+rng.normal(0,1.,side.sum())
    tilt=np.clip(rng.normal(.28,.52,n)+out[:,2]*.115,-1.05,1.38)
    length=rng.uniform(.053,.10,n)
    width=length*rng.uniform(.197,.332,n)
    fold=length*rng.uniform(.065,.22,n)
    fresh=rng.random(n)<(.055+.068*np.sin(base[:,0]*3.1+base[:,1]*2.3+phase))
    color=np.where(fresh[:,None],(.157,.225,.037),(.045,.099,.016))
    color*=rng.uniform(.45,1.52,(n,1))*(.72+np.clip(base[:,2:3],0.,.9)*.46)
    color*=1.+.16*np.cos(base[:,:1]*3.2+base[:,1:2]*2.5)
    color[:,0]*=rng.uniform(.77,1.29,n)
    color[:,2]*=rng.uniform(.85,1.75,n)
    _leaves(add,base,tilt,facing,length,width,fold,color,'Folded evergreen leaves',4,rng)
    return n


def _ground(scene,frame):
    """Vertical queries against actual sector triangles and cut pavers."""
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    dg=bpy.context.evaluated_depsgraph_get()
    surfaces=[]
    for o in scene.objects:
        if not (o.name.startswith('ENV_SEC_') and o.name.endswith('_Ground')
                or o.name.startswith('Paving | Mall')):
            continue
        mat=frame.matrix_world.inverted() @ o.matrix_world
        box=np.array([mat @ Vector(p) for p in o.bound_box])
        x0,y0=box.min(axis=0)[:2]
        x1,y1=box.max(axis=0)[:2]
        if x0>-58 or x1<-101 or y1<-61 or y0>27:
            continue
        surfaces.append((BVHTree.FromObject(o,dg),mat,mat.inverted(),x0,y0,x1,y1))
    def hit(x,y):
        h=-1.e4
        for o,mat,inv,x0,y0,x1,y1 in surfaces:
            if x0<=x<=x1 and y0<=y<=y1:
                p,normal,index,_=o.ray_cast(inv @ Vector((x,y,96.)),(0.,0.,-1.),14.)
                if p is not None and normal.z>.8:
                    h=max(h,(mat @ p).z)
        return h
    return hit


def _margin(add,bed,hit):
    # Wind-blown fragments trapped at the foot of the ring. Check both ends
    # of each blade against the existing walking grade, including raised pavers.
    oid,x,y,R,z,*_=bed
    rng=np.random.default_rng(1507+oid)
    n=380
    angles=rng.uniform(0,tau,60)
    t=rng.choice(angles,n)+rng.normal(0,.038,n)
    radius=R+.017+np.minimum(.29,rng.exponential(.067,n))
    a,b=radius*np.cos(t),radius*np.sin(t)
    facing=t+rng.normal(0,1.27,n)
    length=rng.uniform(.022,.086,n)
    h=np.array([hit(x+u,y+v)-z for u,v in zip(a,b)])
    e=np.array([hit(x+u,y+v)-z for u,v in zip(
        a+length*np.cos(facing),b+length*np.sin(facing))])
    ok=(np.abs(h-e)<.015)&(h>-.56)&(h<-.173)
    if not ok.any(): return
    base=np.c_[a,b,h+.0006]
    color=np.array([.147,.073,.022])*rng.uniform(.28,1.76,(n,1))
    width=length*rng.uniform(.058,.257,n)
    _leaves(add,base[ok],np.arctan2(e-h,length)[ok],facing[ok],length[ok],width[ok],
            length[ok]*rng.uniform(.027,.17,ok.sum()),color[ok],'Windblown fragments',5,rng)
    t=rng.uniform(0,tau,38)
    radius=R+rng.uniform(.003,.048,len(t))
    a,b=radius*np.cos(t),radius*np.sin(t)
    h=np.array([hit(x+u,y+v)-z for u,v in zip(a,b)])
    base=np.repeat(np.c_[a,b,h-.009][(h>-.56)&(h<-.173)],15,axis=0)
    n=len(base)
    if not n:return
    length=rng.uniform(.027,.093,n)
    color=np.array([.112,.138,.024])*rng.uniform(.31,1.64,(n,1))
    _leaves(add,base,rng.uniform(.36,1.5,n),rng.uniform(0,tau,n),length,
            length*rng.uniform(.025,.076,n),length*.142,color,'Volunteer grass',4,rng)


def build(scene):
    """Add the eight Main Mall wells in place. Returns a small QA summary."""
    frame=next(o for o in scene.objects if 'utm_east' in o)
    col=bpy.data.collections.new('21 | Main Mall · raised oak wells')
    scene.collection.children.link(col)
    palette=_palette()
    cleared,clipped=_clear_existing(scene,frame)
    hit=_ground(scene,frame)
    total=0
    for bed in BEDS:
        rng=np.random.default_rng(4000+bed[0])
        def add(label,xyz,faces,mat,color=None,uv=None):
            return _mesh(col,frame,bed,label,xyz,faces,palette[mat],color,uv)
        top=_wells(add,bed,rng)
        _debris(add,bed,rng,top)
        _margin(add,bed,hit)
        total+=_hedge(add,bed,rng)
    summary=dict(wells=len(BEDS),objects=len(col.objects),folded_leaves=total,
                 hidden_understorey=cleared,clipped_scatter_vertices=clipped)
    print('Main Mall planters',summary,flush=True)
    return summary
