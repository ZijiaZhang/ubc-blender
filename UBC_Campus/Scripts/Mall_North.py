"""North Main Mall. Load in memory over v006 and call build(scene).

Plan extents follow the class 17 borders of SEC_004_013 and the two central lawns.
All dimensions are metric in the Garden frame. Courses, wear, mulch and oak forms
are visual estimates. Base terrain, tree survey positions and buildings stay intact.
"""
import math
import numpy as np
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

# Inside bounds measured from the class-17 TIN. An inset of 12 to 39 mm
# accommodates the more sinuous local edges. Cross-walk areas stay exposed.
# (south Y, north Y, outer left/right X at south, outer left/right X at north)
RUNS = (
    (90.193,129.488,-92.552,-86.553,-92.600,-86.610),
    (89.964,129.445,-72.604,-66.630,-72.572,-66.630),
    (138.689,207.721,-92.605,-86.622,-92.609,-86.826),
    (138.689,209.431,-72.750,-66.657,-72.852,-66.760),
)
TREES=(707,224,5532,1308,1449,225,1333,1672,1217,5533,1589,5543,5261,729,5239,581)
# (Garden x,y, eye height above grade, local azimuth, tilt, lens mm)
CAMERAS={
    'NorthAllee':(-71.045,145.22,1.58,4.9,-2.6,23.5),
    'NorthVerge':(-87.42,105.7,.81,336.8,-6.2,23.0)
}


def _read(items,prop,cols,dtype):
    a=np.empty((len(items),cols),dtype)
    items.foreach_get(prop,a.ravel())
    return a


def _heights(scene,frame):
    """Build small BVHs in garden coordinates, including the evaluated lawn."""
    target=scene.objects['ENV_SEC_004_013_Ground']
    obj=target.evaluated_get(bpy.context.evaluated_depsgraph_get())
    me=obj.data
    loc=np.asarray(frame.matrix_world.inverted()@obj.matrix_world)
    xyz=_read(me.vertices,'co',3,'f')@loc[:3,:3].T+loc[:3,3]
    f=_read(me.loops,'vertex_index',1,'i').reshape(-1,3)
    m=np.array([q.get('surface_index',-1) for q in me.materials])[
        _read(me.polygons,'material_index',1,'i').ravel()]
    near=(xyz[:,0]>-105)&(xyz[:,0]<-54)&(xyz[:,1]>79)&(xyz[:,1]<220)
    fids=near[f].any(axis=1)
    trees={}
    for cls in [17,5]:
        tr=f[fids&(m==cls)]
        used,idx=np.unique(tr,return_inverse=True)
        trees[cls]=BVHTree.FromPolygons(xyz[used].tolist(),idx.reshape(-1,3).tolist(),all_triangles=True)
    def grade(cls,xy):
        cast=trees[cls].ray_cast
        def hits():
            for x,y in xy.reshape(-1,2):
                hit=cast((x,y,95.),(0.,0.,-1.),15.)[0]
                if hit is None:
                    raise ValueError(('Outside mapped class',cls,round(float(x),4),round(float(y),4)))
                yield hit.z
        return np.fromiter(hits(),dtype='f',count=xy.size//2).reshape(xy.shape[:-1])
    return grade


def _mesh(col,frame,label,xyz,tri,material,attr=None,uv=None,smooth=False):
    assert np.isfinite(xyz).all() and tri.min()>=0 and tri.max()<len(xyz)
    name='N Mall | '+label
    me=bpy.data.meshes.new(name)
    origin=np.round(xyz.mean(0),2)
    me.vertices.add(len(xyz))
    me.vertices.foreach_set('co',np.ascontiguousarray(xyz-origin,'f').ravel())
    me.loops.add(tri.size)
    me.loops.foreach_set('vertex_index',np.ascontiguousarray(tri,'i').ravel())
    me.polygons.add(len(tri))
    me.polygons.foreach_set('loop_start',np.arange(0,tri.size,3,dtype='i'))
    me.materials.append(bpy.data.materials[material])
    me.update(calc_edges=True)
    if smooth:me.polygons.foreach_set('use_smooth',np.ones(len(tri),bool))
    if uv is not None:
        layer=me.uv_layers.new(name='Scanned atlas')
        layer.data.foreach_set('uv',np.ascontiguousarray(uv[tri],'f').ravel())
    for key,val in (attr or {}).items():
        if val.ndim==1:
            data=me.attributes.new(key,'FLOAT','POINT')
            data.data.foreach_set('value',np.ascontiguousarray(val,'f'))
        else:
            data=me.color_attributes.new(key,'FLOAT_COLOR','POINT')
            data.data.foreach_set('color',np.ascontiguousarray(np.c_[val,np.ones(len(val))],'f').ravel())
    me.update()
    obj=bpy.data.objects.new(name,me)
    col.objects.link(obj)
    obj.parent=frame
    obj.location=origin
    obj['ground_source']='SEC_004_013 and v006 graded lawn'
    return obj


def _lay(col,frame,run,key,grade,rng):
    """Lay a full-brick border in each direction, half-starters in alternate rows."""
    start,end,l0,r0,l1,r1=run
    # Compose a grid in dimensionless width relative to the taper of each walk.
    count=round((end-start-.52)/.14)
    step=(end-start-.52)/count
    a,b=np.mgrid[0:count,0:21]
    a,b=a.ravel(),b.ravel()
    ok=(a%2!=0)|(b<20)
    a,b=a[ok],b[ok]
    left=(b-.5*(a%2))/20
    right=left+.05
    xx=.0425+.915*np.maximum(0,left)
    xe=.0425+.915*np.minimum(1,right)
    yy=start+.26+a*step
    blocks=[np.c_[xx,xe,yy,yy+step]]
    # Soldier bands at the openings of the cross walks.
    for y in (start,end-.26):
        h=np.linspace(0,1,40)
        blocks.append(np.c_[h[:-1],h[1:],np.full(39,y),np.full(39,y+.26)])
    for x in (0,.9575):
        h=np.linspace(start+.26,end-.26,count+1)
        blocks.append(np.c_[np.full(count,x),np.full(count,x+.0425),h[:-1],h[1:]])
    pieces=np.vstack(blocks)
    n=len(pieces)
    u=pieces[:,[0,1,1,0]]
    y=pieces[:,[2,2,3,3]]
    t=(y-start)/(end-start)
    left=l0+(l1-l0)*t
    right=r0+(r1-r0)*t
    x=left+u*(right-left)
    orient=np.array([[1.,1.],[-1.,1.],[-1.,-1.],[1.,-1.]])
    xy=np.stack((x,y),axis=2)
    joint=rng.uniform(.00175,.00222,(n,1,1))
    shoulders=xy+orient*joint
    caps=shoulders+orient*rng.uniform(.0021,.00285,(n,1,1))
    z=grade(17,shoulders)
    center=grade(17,shoulders.mean(1))
    # Follow the TIN at sharp junctions and avoid hiding the tile surface in creases.
    lift=rng.uniform(.0047,.0066,(n,1))+np.maximum(0.,center-z.mean(1))[:,None]
    xyz=np.empty((n,12,3),'f')
    xyz[:,:4,:2]=shoulders
    xyz[:,4:8,:2]=shoulders
    xyz[:,8:,:2]=caps
    xyz[:,:4,2]=z-.011
    xyz[:,4:8,2]=z+lift-.00195
    xyz[:,8:,2]=z+lift
    scene_ids=np.arange(n,dtype='i')[:,None,None]*12
    pattern=[[8,9,10],[8,10,11]]
    for s in (0,4):
        for i in range(4):
            a=s+i;b=s+(i+1)%4
            pattern.extend(([a,b,b+4],[a,b+4,a+4]))
    faces=(scene_ids+np.asarray(pattern,'i')).reshape(-1,3)
    # The packed slab scan contains 6 by 6 units. Keep the bevel inside one cell.
    src=np.array([[0,0],[1,0],[1,1],[0,1]],'f')
    coords=np.vstack((src+.005,src,src+orient*.014))
    uv=(rng.integers(0,6,(n,1,2))+.038+coords*.924)/6
    shade=np.clip(rng.normal(.825,.062,n),.60,1.04)
    shade[len(blocks[0]):]*=.742
    warm=rng.normal(0.,.019,n)
    tone=np.stack((shade+warm,shade,shade-warm),axis=1)
    diffuse=np.repeat(tone[:,None,:],12,axis=1)
    diffuse[:,:4]*=.275
    diffuse[:,4:8]*=.78
    attrs={'Batch tone':diffuse.reshape(-1,3),'Arris':np.tile([0.]*4+[1.]*4+[0.]*4,n)}
    ob=_mesh(col,frame,'Walk '+key,xyz.reshape(-1,3).astype('d'),faces,
             'Library Garden | Weathered plaza units',attrs,uv.reshape(-1,2))
    ob['north_field_units']=len(blocks[0])
    ob['north_border_units']=n-len(blocks[0])
    ob['horizontal_area_m2']=(r1-l1+r0-l0)*.5*(end-start)
    ob['profile']='Slightly proud of original survey. Individual dimensions interpreted from the local paving palette.'
    return n


def _oak_bases(col,frame,scene,grade,rng):
    """Reuse recovered red-oak forms with the survey widths, heights and exact XY."""
    frames=[]
    labels=[]
    inv=frame.matrix_world.inverted()
    for uid in TREES:
        tree=scene.objects['VEG_Tree_'+str(uid)]
        x,y,z=inv@tree.matrix_world.translation
        assert 90<y<208 and 'rubra' in tree['taxa'].lower()
        height=tree.data['tree_height']*tree.scale.z
        width=tree.data['tree_width']*tree.scale.x
        if height>7 and 'mall_growth' not in tree:
            tree['north_previous_form']=tree.data.name
            tree['north_survey_height']=height
            tree['north_survey_width']=width
            variant=1+((uid+int(y))%3)
            mesh=bpy.data.meshes['Mall | Oak '+str(variant)]
            tree.data=mesh
            tree.scale=(width/mesh['tree_width'],width/mesh['tree_width'],height/mesh['tree_height'])
            tree['north_replacement']=True
            labels.append(uid)
        radius=np.clip(.475+width*.041,.52,1.19)
        frames.append((x,y,z,radius))
    frames=np.array(frames)
    n=len(frames)
    ribs,rings=80,13
    angle=np.arange(ribs)*math.tau/ribs
    t=np.linspace(.04,1.,rings)
    phase=rng.uniform(0,math.tau,(n,3,1))
    r=frames[:,3,None]*(1.+.032*np.sin(5*angle+phase[:,0])+.025*np.sin(8*angle+phase[:,1])+
                        .017*np.sin(13*angle+phase[:,2])+rng.normal(0,.009,(n,ribs)))
    radial=t[None,:,None]*r[:,None,:]
    x=frames[:,0,None,None]+radial*np.cos(angle)
    y=frames[:,1,None,None]+radial*np.sin(angle)
    xy=np.stack([x,y],axis=-1)
    z=grade(5,xy)
    rise=.022+.123*(1.-t)**3
    dz=rise[None,:,None]+rng.uniform(-.004,.005,z.shape)
    dz[:,-1]=-.023
    z+=dz
    xyz=np.dstack([xy.reshape(-1,ribs,2),z.reshape(-1,ribs)]).reshape(-1,3)
    ids=np.arange(len(xyz),dtype='i').reshape(n,rings,ribs)
    a=ids[:,:-1];b=ids[:,1:]
    c=np.roll(b,-1,axis=2);d=np.roll(a,-1,axis=2)
    faces=np.concatenate([np.stack([a,b,c],axis=3),np.stack([a,c,d],axis=3)]).reshape(-1,3)
    soil=_mesh(col,frame,'Oak soil collars',xyz,faces,'Garden | Earth',
               uv=xy.reshape(-1,2)/1.55,smooth=True)
    soil['survey_trunks']=list(TREES)
    # An explicit soil target lets the live grass instancer avoid collar centres.
    # Only the chosen source receives a new node tree. Surveyed ground remains intact.
    bpy.context.view_layer.update()
    emitter=scene.objects['Planting | Fine grass']
    m=next(m for m in emitter.modifiers if m.type=='NODES')
    graph=m.node_group.copy()
    graph.name='North | Short grass outside tree bases'
    m.node_group=graph
    link=graph.links.new
    def op(kind,x,y):
        q=graph.nodes.new(kind)
        q.location=x,y
        return q
    draw=next(q for q in graph.nodes if q.bl_idname=='GeometryNodeInstanceOnPoints')
    target=op('GeometryNodeObjectInfo',-315,1245)
    target.transform_space='RELATIVE'
    target.inputs['Object'].default_value=soil
    start=op('GeometryNodeInputPosition',-515,1010)
    high=op('ShaderNodeVectorMath',-301,968);high.operation='ADD'
    link(start.outputs[0],high.inputs[0])
    high.inputs[1].default_value=(0.,0.,.36)
    cast=op('GeometryNodeRaycast',-41,1211)
    link(target.outputs['Geometry'],cast.inputs['Target Geometry'])
    link(high.outputs[0],cast.inputs['Source Position'])
    cast.inputs['Ray Direction'].default_value=(0,0,-1)
    cast.inputs['Ray Length'].default_value=.63
    keep=op('FunctionNodeBooleanMath',180,1125)
    keep.operation='NOT'
    link(cast.outputs['Is Hit'],keep.inputs[0])
    visible=op('FunctionNodeBooleanMath',383,922)
    visible.operation='AND'
    link(draw.inputs['Selection'].links[0].from_socket,visible.inputs[0])
    link(keep.outputs[0],visible.inputs[1])
    link(visible.outputs[0],draw.inputs['Selection'])
    return frames,labels,soil
# Position records projected from UBC ubcv_bollards.geojson "Flag Pole plaza".
# Type and plan coordinates follow UBC. Height, finish and cap profile estimated.
POSTS=(
    (-94.20183,209.25849,17,'Static'),
    (-90.01679,209.98520,17,'Collapsible'),
    (-80.25725,209.43813,5,'Static'),
    (-69.88511,209.48341,17,'Collapsible'),
    (-60.46891,209.19864,5,'Static'),
)


def _fixtures(scene,col,frame,grade):
    """Re-use v006 local kit. Seating and light placement remain adjustable estimates."""
    from mathutils import Matrix
    import Garden_Materials as gm
    from Maquette import Form
    for key in ('Cedar','Pewter','Coping','Slate'):
        mat=bpy.data.materials['Garden | '+key]
        gm.materials[key]=mat
        gm.meters[key]=mat.get('metres_per_tile',1.64 if key=='Cedar' else 1.)
    def z(x,y,cls=17):
        return float(grade(cls,np.array([[x,y]]))[0])
    def link_asset(ob,x,y,cls=17):
        dupe=ob.copy()
        dupe.name='N Mall | '+ob.name.split('·')[0].strip()
        dupe.location=(x,y,z(x,y,cls))
        dupe.parent=frame
        col.objects.link(dupe)
        return dupe
    posts=next(o for o in scene.objects if o.name.startswith('Main Mall | South · bollard'))
    lamp=next(o for o in scene.objects if o.name.startswith('Main Mall | Disc luminaire'))
    for i,(x,y,cls,kind) in enumerate(POSTS):
        unit=link_asset(posts,x,y,cls)
        unit.name='N Mall | Flag Pole plaza post %02d'%(i+1)
        unit['north_post']=kind
        unit['foot_z']=unit.location.z
        unit['method']='UBC ubcv_bollards · existing local kit, estimated dimensions'
        unit['reference']='Flag Pole plaza'
    # The paving edges cue positioning and orientation. Keep crossings unobstructed.
    for side,x in enumerate([-91.98,-67.32]):
        face=1 if side==0 else -1
        for i,y in enumerate([93.44,117.7,147.14,172.05,200.13]):
            dupe=link_asset(lamp,x,y)
            dupe.name='N Mall | Pedestrian light '+('W','E')[side]+str(i+1)
            dupe['method']='Illustrative, placed at the outside shoulder of mapped paving'
            dupe.location.z+=.004
        for i,y in enumerate([121.56,141.82,195.84]):
            seat=Form()
            h=z(x,y)+.006
            def clip(u,v,w,d,l,r,mat,rot=None):
                seat.box((face*u,v,w),(d,l,r),mat,rot)
            # Stone feet and galvanized transverse straps support longitudinal cedar.
            for station in (-.821,.821):
                ground=z(x,y+station)-h
                clip(.0,station,.144+ground/2,.435,.134,.425-ground,'Coping')
                clip(.0,station,.373,.515,.093,.043,'Pewter')
                clip(-.233,station,.613,.053,.051,.61,'Slate',Matrix.Rotation(-face*.157,3,'Y'))
                clip(.008,station,.645,.472,.046,.039,'Slate')
                clip(.226,station,.535,.041,.043,.241,'Slate')
            for k in range(6):
                u=.222-.0888*k
                clip(u,0,.434,.081,2.162,.061,'Cedar')
                for station in (-.821,.821):
                    seat.stem((u*face,station,.458),(u*face,station,.466),.007,.007,'Pewter',10)
            for k in range(5):
                clip(-.157-.0135*k,0,.548+.083*k,.046,2.152,.074,'Cedar',
                     Matrix.Rotation(-face*.157,3,'Y'))
            unit=gm.asset(col,'N Mall | Slatted seat '+('W','E')[side]+str(i+1),seat,.0025)
            unit.parent=frame
            unit.location=(x,y,h)
            unit['method']='Illustrative. UBC Main Mall site photos, placement along actual walk shoulders.'
    return len(POSTS)


def _windfall(col,frame,grade,rng,trees):
    """Sparse curled oak leaves, tiny volunteer tufts and displaced mulch at the edge."""
    pts=[]
    colors=[]
    faces=[]
    # Drifts concentrate to leeward of trees and are absent across the centre of the walk.
    for tx,ty,tz,radius in trees:
        side=1 if tx<-80 else -1
        mark=0 if tx<-80 else 1
        if ty>135:mark+=2
        sy,ny,l0,r0,l1,r1=RUNS[mark]
        for k in range(135):
            y=rng.normal(ty+.36,1.48)
            if y<sy+.1 or y>ny-.1:continue
            t=(y-sy)/(ny-sy)
            edge=(l0+(l1-l0)*t) if side==1 else (r0+(r1-r0)*t)
            x=edge+side*(.086+min(1.31,rng.exponential(.184)))
            z=float(grade(17,np.array([[x,y]]))[0])
            ang=rng.normal(.9,1.39)
            vec=np.array([math.cos(ang),math.sin(ang),0])
            perp=np.array([-vec[1],vec[0],0])
            h=rng.uniform(.025,.147)
            blade=np.array([x,y,z+.0069])
            w=rng.uniform(.108,.3)
            v0=len(pts)
            tip=[blade]
            for a in (.15,.39,.57,.71,.84):
                mid=blade+vec*a*h
                mid[2]+=(a-.44)**2*.19*h
                tip.extend((mid+perp*w*math.sin(a*math.pi)*h,mid-perp*w*math.sin(a*math.pi)*h))
            end=blade+vec*h
            end[2]+=h*rng.uniform(.021,.135)
            tip.append(end)
            tip.append(blade+.53*h*vec+np.array([0.,0.,h*.053]))
            ring=[0,2,4,6,8,10,11,9,7,5,3,1]
            for i,j in zip(ring,ring[1:]+ring[:1]):faces.append((v0+i,v0+j,v0+12))
            pts.extend(tip)
            tint=np.array([.112,.066,.024])*rng.uniform(.27,1.68)
            if k%9==0:tint=np.array([.071,.095,.023])*rng.uniform(.38,1.61)
            colors.extend([tint]*12+[tint*1.25])
    xyz=np.array(pts)
    obj=_mesh(col,frame,'Windblown oak leaves',xyz,np.array(faces),'Wells | Spent leaves and bark',
              {'Patina':np.array(colors)})
    obj['north_leaves']=len(xyz)//13
    return len(xyz)//13


def _camera(col,frame,code,values,grade):
    x,y,h,bearing,pitch,lens=values
    z=float(grade(17,np.array([[x,y]]))[0])
    cam=bpy.data.cameras.new(code)
    obj=bpy.data.objects.new(code,cam)
    col.objects.link(obj)
    obj.parent=frame
    obj.location=(x,y,z+h)
    angle=math.radians(bearing)
    v=Vector((math.sin(angle),math.cos(angle),math.tan(math.radians(pitch))))
    obj.rotation_euler=v.to_track_quat('-Z','Y').to_euler()
    cam.clip_start=.046
    cam.clip_end=16000
    cam.lens=lens
    obj['height_above_base_m']=h
    return obj


def build(scene):
    if 'NorthAllee' in scene.objects:raise ValueError('North Main Mall already exists')
    frame=scene.objects['EPSG 32610 · Garden frame']
    col=bpy.data.collections.new('26 | Main Mall · north walks')
    scene.collection.children.link(col)
    rng=np.random.default_rng(47746)
    grade=_heights(scene,frame)
    count=0
    for run,key in zip(RUNS,('W1','E1','W2','E2')):
        count+=_lay(col,frame,run,key,grade,rng)
    trees,swaps,soil=_oak_bases(col,frame,scene,grade,rng)
    posts=_fixtures(scene,col,frame,grade)
    fallen=_windfall(col,frame,grade,rng,trees)
    for code,params in CAMERAS.items():_camera(col,frame,code,params,grade)
    bpy.context.view_layer.update()
    report=dict(flagpole_posts=posts,lights=10,benches=6,leaves=fallen,pavers=count,oak_bases=len(trees),oak_replacements=len(swaps),
                paving_area_m2=round(sum(o.get('horizontal_area_m2',0) for o in col.objects),2),
                cameras=list(CAMERAS))
    print('North Main Mall',report,flush=True)
    return report
