"""Summer lawn corrections for the v005 Blender source. No file or camera operations.

The four original survey meshes and every measured vertex remain unchanged.
Only code 5 is refined. All support geometry is internal to the modifier graphs.
"""
import bpy
import numpy as np


SECTORS = ('004_012','004_013','005_012','005_013')
MALL = (-66.801,49.590,89.45)  # Garden frame (-71,31), west approach.


def _node(tree,kind,x,y,label):
    n=tree.nodes.new(kind)
    n.location=(x,y)
    n.label=label
    return n


def _modifier(obj,name,first=False):
    t=bpy.data.node_groups.new(name,'GeometryNodeTree')
    t.interface.new_socket(name='Geometry',in_out='INPUT',socket_type='NodeSocketGeometry')
    t.interface.new_socket(name='Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry')
    src=_node(t,'NodeGroupInput',-960,180,'Original geometry')
    out=_node(t,'NodeGroupOutput',590,180,'Adjusted surface')
    mod=obj.modifiers.new(name,'NODES')
    mod.node_group=t
    if first and len(obj.modifiers)>1:
        obj.modifiers.move(len(obj.modifiers)-1,0)
    return t,src.outputs[0],out.inputs[0]


def _read(items,field,size,dtype='f'):
    a=np.empty((len(items),size),dtype)
    items.foreach_get(field,a.ravel())
    return a


def _wave(p):
    """Low, irregular undulations between samples, in world metres."""
    x,y=p[:,:2].T
    return (.021*np.sin(1.96*x+1.04*y+.8*np.cos(2.13*y))+
            .014*np.cos(2.741*y-.71*x+.71*np.sin(1.55*x))+
            .009*np.sin(4.12*x-2.65*y+.93*np.cos(3.036*y))+
            .004*np.cos(6.35*y+1.757*x+2.1*np.sin(4.26*x)))


def _refine(v,f,field):
    # Split only shared interior edges. Splitting both incident triangles
    # together leaves every other class and every sector boundary untouched.
    orig=len(v)
    original=_wave(v)
    base_z=v[:,2].copy()
    for _ in range(3):
        edges=f[:,[[0,1],[1,2],[2,0]]].reshape(-1,2)
        key=np.minimum(*edges.T).astype('int64')*len(v)+np.maximum(*edges.T)
        unique,rev,count=np.unique(key,return_inverse=True,return_counts=True)
        a,b=unique//len(v),unique%len(v)
        x,y=((v[a]+v[b])*.5)[:,:2].T
        central=(x>-113)&(x<71)&(y>-51)&(y<128)
        # The broad grid is denser around the Library Garden and both malls.
        length=np.linalg.norm(v[a,:2]-v[b,:2],axis=1)
        divide=(count==2)&(length>np.where(central,.365,.77))
        # Narrow GIS triangles keep their existing edges to avoid warped slivers.
        p,q,r=v[f].astype('d').transpose(1,0,2)
        twice=np.cross(q-p,r-p)[:,2]
        thin=twice < .016*length[rev.reshape(-1,3)].max(1)
        divide[rev.reshape(-1,3)[thin].ravel()]=False
        if not divide.any():
            break
        lookup=np.full(len(unique),-1,'i')
        lookup[divide]=len(v)+np.arange(divide.sum())
        mid=lookup[rev].reshape(-1,3)
        a,b=a[divide],b[divide]
        v=np.vstack([v,(v[a]+v[b])*.5])
        field=np.r_[field,(field[a]+field[b])*.5]
        original=np.r_[original,(original[a]+original[b])*.5]
        base_z=np.r_[base_z,(base_z[a]+base_z[b])*.5]
        mask=(mid>=0).sum(1)
        parts=[f[mask==0]]
        for k in range(3):
            # Rotate the single cut or the single uncut side to the front.
            single=(mask==1)&(mid[:,k]>=0)
            a,b,c=np.roll(f[single],-k,axis=1).T
            d=mid[single,k]
            parts.extend((np.c_[a,d,c],np.c_[d,b,c]))
            double=(mask==2)&(mid[:,k]<0)
            a,b,c=np.roll(f[double],-k,axis=1).T
            e,g=mid[double,(k+1)%3],mid[double,(k+2)%3]
            parts.extend((np.c_[a,b,e],np.c_[a,e,g],np.c_[g,e,c]))
        a,b,c=f[mask==3].T
        d,e,g=mid[mask==3].T
        parts.extend((np.c_[a,d,g],np.c_[d,b,e],np.c_[g,e,c],np.c_[d,e,g]))
        f=np.vstack(parts)
    # Remove the linearly interpolated signal of the original survey points.
    # This avoids fixed-size hollows at each grid vertex and leaves a zero
    # correction at every measured position. Protect edge strips and curbs.
    w=np.clip((field-.17)/.41,0.,1.)
    delta=np.clip((_wave(v)-original)*w*w*(3-2*w),-.037,.041)
    delta[:orig]=0.
    # Bound the grade change on thin/sloping facets. Iteratively limit both
    # ends of short cross-triangle distances, preserving zero offsets at pins.
    for _ in range(3):
        a,b,c=v[f].transpose(1,0,2)
        grad=np.cross(b-a,c-a)
        before=grad[:,:2]/np.maximum(grad[:,2,None],1.e-9)
        p=v.copy()
        p[:,2]=base_z+delta
        a,b,c=p[f].transpose(1,0,2)
        grad=np.cross(b-a,c-a)
        after=grad[:,:2]/np.maximum(grad[:,2,None],1.e-9)
        steep=np.linalg.norm(after-before,axis=1)>.14
        if not steep.any():
            break
        delta[np.unique(f[steep])]*=.28
    v[:,2]=base_z+delta
    return v,f,field,v[:,2]-base_z


def _sector(obj):
    mesh=obj.data
    assert np.allclose(np.asarray(obj.matrix_world),np.eye(4))
    assert len(mesh.loops)==3*len(mesh.polygons)
    slot=next(i for i,m in enumerate(mesh.materials) if m.get('surface_index')==5)
    mat=mesh.materials[slot]
    select=_read(mesh.polygons,'material_index',1,'i')[:,0]==slot
    faces=_read(mesh.loops,'vertex_index',1,'i').reshape(-1,3)[select]
    used,ids=np.unique(faces,return_inverse=True)
    v=_read(mesh.vertices,'co',3)[used].astype('d')
    f=ids.reshape(-1,3).astype('i')
    verge=_read(mesh.attributes['Verge'].data,'value',1).reshape(-1,3)[select]
    field=np.zeros(len(v),'f')
    field[f]=(1.-verge)*.247
    count=len(v)
    original=v.copy()
    old_area=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]])[:,2]
    v,f,field,dz=_refine(v,f,field)
    v=v.astype('f')
    assert np.array_equal(original,v[:count])
    a,b,c=v[f].astype('d').transpose(1,0,2)
    area=np.cross(b-a,c-a)[:,2]
    assert area.min()>0 and abs(area.sum()-old_area.sum())<.001
    detail=bpy.data.meshes.new('Lawn detail | '+obj['sector_id'])
    detail.vertices.add(len(v))
    detail.vertices.foreach_set('co',v.ravel())
    detail.loops.add(f.size)
    detail.loops.foreach_set('vertex_index',np.ascontiguousarray(f,'i').ravel())
    detail.polygons.add(len(f))
    detail.polygons.foreach_set('loop_start',3*np.arange(len(f),dtype='i'))
    detail.polygons.foreach_set('use_smooth',np.ones(len(f),bool))
    detail.materials.append(mat)
    detail.update(calc_edges=True)
    attr=detail.attributes.new('Verge','FLOAT','CORNER')
    attr.data.foreach_set('value',np.asarray(1.-field[f]/.247,'f').ravel())
    attr=detail.attributes.new('Lawn rise','FLOAT','POINT')
    attr.data.foreach_set('value',np.asarray(dz,'f'))
    # Keep the joined terrain's split normals at open edges and sector joins.
    custom=_read(mesh.corner_normals,'vector',3).reshape(-1,3,3)[select]
    norm=_read(detail.vertices,'normal',3)
    norm[ids.reshape(-1,3)]=custom
    detail.normals_split_custom_set_from_vertices(norm.tolist())
    detail.update()
    # Non-linked support meshes are referenced by the node graphs, so the
    # source terrain stays editable and no extra surface renders on its own.
    target=bpy.data.objects.new(detail.name,detail)
    t,src,out=_modifier(obj,'Summer | lawn relief')
    test=_node(t,'GeometryNodeMaterialSelection',-950,-100,'Grass only')
    test.inputs['Material'].default_value=mat
    remove=_node(t,'GeometryNodeDeleteGeometry',-668,185,'Keep the other surfaces')
    remove.domain='FACE'
    t.links.new(src,remove.inputs['Geometry'])
    t.links.new(test.outputs[0],remove.inputs['Selection'])
    info=_node(t,'GeometryNodeObjectInfo',-415,-205,'Subdivided turf')
    info.inputs['Object'].default_value=target
    join=_node(t,'GeometryNodeJoinGeometry',170,190,'Same perimeter')
    t.links.new(remove.outputs[0],join.inputs[0])
    t.links.new(info.outputs['Geometry'],join.inputs[0])
    t.links.new(join.outputs[0],out)
    stats=dict(samples=count,new_vertices=len(v)-count,source_faces=len(faces),
               faces=len(f),area_m2=round(float(area.sum()*.5),5),
               min_mm=round(1000*float(dz.min()),2),max_mm=round(1000*float(dz.max()),2),
               rms_mm=round(1000*float(np.sqrt(np.mean(dz[count:]**2))),2))
    return target,stats


def _projection(targets):
    """Transfer the change in grade, not an absolute height, to roots and litter."""
    t=bpy.data.node_groups.new('Summer | match blade roots to grade','GeometryNodeTree')
    t.interface.new_socket(name='Source',in_out='INPUT',socket_type='NodeSocketGeometry')
    t.interface.new_socket(name='Moved',in_out='OUTPUT',socket_type='NodeSocketGeometry')
    link=t.links.new
    join=_node(t,'GeometryNodeJoinGeometry',-602,300,'Only refined grass faces')
    for i,ob in enumerate(targets):
        n=_node(t,'GeometryNodeObjectInfo',-883,360-307*i,ob.name)
        n.transform_space='RELATIVE'
        n.inputs['Object'].default_value=ob
        link(n.outputs['Geometry'],join.inputs[0])
    src=_node(t,'NodeGroupInput',-130,528,'Retain offsets')
    out=_node(t,'NodeGroupOutput',675,528,'Surface contact')
    data=_node(t,'GeometryNodeInputNamedAttribute',-628,52,'Bed correction')
    data.data_type='FLOAT'
    data.inputs['Name'].default_value='Lawn rise'
    pos=_node(t,'GeometryNodeInputPosition',-627,-251,'Blade root')
    start=_node(t,'ShaderNodeVectorMath',-420,-231,'Start above grass')
    start.operation='ADD'
    link(pos.outputs[0],start.inputs[0])
    start.inputs[1].default_value=(0,0,.17)
    ray=_node(t,'GeometryNodeRaycast',-126,245,'Read the fitted plane at this XY')
    ray.data_type='FLOAT'
    ray.mapping='INTERPOLATED'
    link(join.outputs[0],ray.inputs['Target Geometry'])
    link(data.outputs['Attribute'],ray.inputs['Attribute'])
    link(start.outputs[0],ray.inputs['Source Position'])
    ray.inputs['Ray Direction'].default_value=(0.,0.,-1.)
    ray.inputs['Ray Length'].default_value=.39
    delta=_node(t,'ShaderNodeCombineXYZ',116,176,'Vertical change only')
    link(ray.outputs['Attribute'],delta.inputs['Z'])
    move=_node(t,'GeometryNodeSetPosition',329,458,'Follow changes to the lawn')
    link(src.outputs[0],move.inputs['Geometry'])
    link(ray.outputs['Is Hit'],move.inputs['Selection'])
    link(delta.outputs[0],move.inputs['Offset'])
    link(move.outputs[0],out.inputs[0])
    return t


def _instancer(obj,projection):
    t=obj.modifiers[0].node_group.copy()
    t.name='Summer | '+obj.name
    obj.modifiers[0].node_group=t
    node=next(n for n in t.nodes if n.bl_idname=='GeometryNodeInstanceOnPoints')
    link=t.links.new
    # Adjust point coordinates after the seeded scatter, retaining root identity.
    pin=node.inputs['Points']
    origin=pin.links[0].from_socket
    offset=_node(t,'GeometryNodeGroup',node.location.x-250,node.location.y+270,'Adjust root elevation')
    offset.node_tree=projection
    link(origin,offset.inputs[0])
    link(offset.outputs[0],pin)
    # Preserve root count and ground clearance. Shorter patches and irregular
    # islands of fresh growth keep a recently mown summer profile.
    x,y=node.location.x-1100,node.location.y-1040
    pos=_node(t,'GeometryNodeInputPosition',x,y,'Tuft centres')
    noise=_node(t,'ShaderNodeTexNoise',x+182,y,'Regrowth')
    noise.inputs['Scale'].default_value=2.16
    noise.inputs['Detail'].default_value=3.5
    noise.inputs['Roughness'].default_value=.66
    link(pos.outputs[0],noise.inputs['Vector'])
    height=_node(t,'ShaderNodeMapRange',x+407,y,'Summer cut')
    for i,v in enumerate([.28,.72,.59,1.13],1):
        height.inputs[i].default_value=v
    link(noise.outputs[0],height.inputs[0])
    scale=_node(t,'ShaderNodeCombineXYZ',x+640,y,'Blade length')
    scale.inputs['X'].default_value=1.
    scale.inputs['Y'].default_value=1.
    cut=height.outputs[0]
    if obj.name=='Planting | Fine grass':
        # This emitter lives in campus metres. The path junction near the
        # northwest approach has uneven dry, closely clipped turf in July.
        def remap(value,label,left,bottom,limits):
            op=_node(t,'ShaderNodeMapRange',left,bottom,label)
            op.interpolation_type='SMOOTHERSTEP'
            link(value,op.inputs[0])
            for i,v in enumerate(limits,1):
                op.inputs[i].default_value=v
            return op.outputs[0]
        dist=_node(t,'ShaderNodeVectorMath',x-424,y-424,'Northwest path junction')
        dist.operation='DISTANCE'
        link(pos.outputs[0],dist.inputs[0])
        dist.inputs[1].default_value=MALL
        stress=remap(dist.outputs['Value'],'Path approach',x-212,y-424,(1.35,12.3,1.,0.))
        dry=_node(t,'ShaderNodeTexNoise',x-434,y-792,'Irregular thin patches')
        dry.inputs['Scale'].default_value=.839
        dry.inputs['Detail'].default_value=4.7
        dry.inputs['Roughness'].default_value=.65
        link(pos.outputs[0],dry.inputs['Vector'])
        loss=remap(dry.outputs[0],'Summer thinning',x-212,y-792,(.34,.678,0.,.685))
        cover=_node(t,'ShaderNodeMath',x+14,y-504,'Short dry grass')
        cover.operation='MULTIPLY'
        link(stress,cover.inputs[0])
        link(loss,cover.inputs[1])
        factor=remap(cover.outputs[0],'Retain short stubble',x+225,y-504,(0.,.686,1.,.337))
        clipped=_node(t,'ShaderNodeMath',x+445,y-407,'Variable trim')
        clipped.operation='MULTIPLY'
        link(cut,clipped.inputs[0])
        link(factor,clipped.inputs[1])
        cut=clipped.outputs[0]
    link(cut,scale.inputs['Z'])
    varied=_node(t,'ShaderNodeVectorMath',x+819,y+115,'Retain original tilt and radius')
    varied.operation='MULTIPLY'
    link(node.inputs['Scale'].links[0].from_socket,varied.inputs[0])
    link(scale.outputs[0],varied.inputs[1])
    link(varied.outputs[0],node.inputs['Scale'])


def _summer_field():
    """One world field across the grass texture, actual blades and short margins."""
    t=bpy.data.node_groups.new('Summer | July turf colours','ShaderNodeTree')
    t.interface.new_socket(name='Tint',in_out='OUTPUT',socket_type='NodeSocketColor')
    link=t.links.new
    pos=_node(t,'ShaderNodeNewGeometry',-1462,353,'Campus metres').outputs['Position']
    def arithmetic(op,x,y,a,b,title):
        n=_node(t,'ShaderNodeMath',x,y,title)
        n.operation=op
        for s,v in zip(n.inputs,(a,b)):
            if isinstance(v,bpy.types.NodeSocket):
                link(v,s)
            else:
                s.default_value=v
        return n.outputs[0]
    def noise(freq,detail,x,y,title):
        n=_node(t,'ShaderNodeTexNoise',x,y,title)
        n.inputs['Scale'].default_value=freq
        n.inputs['Roughness'].default_value=.65
        n.inputs['Detail'].default_value=detail
        link(pos,n.inputs['Vector'])
        return n.outputs['Fac']
    def influence(p,x,y,start,end,peak,label):
        dist=_node(t,'ShaderNodeVectorMath',x,y,label)
        dist.operation='DISTANCE'
        link(pos,dist.inputs[0])
        dist.inputs[1].default_value=p
        w=_node(t,'ShaderNodeMapRange',x+220,y,'Feather into adjoining grass')
        w.interpolation_type='SMOOTHERSTEP'
        link(dist.outputs['Value'],w.inputs[0])
        for i,v in enumerate([start,end,peak,0.],1):
            w.inputs[i].default_value=v
        return w.outputs[0]
    broad=noise(.179,4.2,-1140,1123,'Broad July moisture')
    patch=noise(.839,4.7,-1140,707,'Patchy regrowth')
    fleck=noise(7.26,3.,-1140,286,'Intermixed dry tips')
    west=influence(MALL,-1110,-220,1.7,11.8,.138,'Worn northwest approach')
    south=influence((-14.8,-38.25,87.5),-1110,-632,4.,18.,-.036,'South Mall verge')
    mix=arithmetic('ADD',-641,945,arithmetic('MULTIPLY',-888,1140,broad,.57,'Growing conditions'),
                   arithmetic('MULTIPLY',-888,816,patch,.29,'Short patches'),'Local moisture')
    mix=arithmetic('ADD',-375,737,mix,arithmetic('MULTIPLY',-800,483,fleck,.14,'Small clumps'),'Fine breakup')
    mix=arithmetic('ADD',-185,531,mix,arithmetic('ADD',-516,-101,west,south,'Location'),'Slope and trampling')
    ramp=_node(t,'ShaderNodeValToRGB',40,444,'Deep green, hay-green, straw')
    cr=ramp.color_ramp
    cr.interpolation='EASE'
    for i,(v,rgb) in enumerate([(.26,(.53,.74,.92)),(.423,(.71,.96,.964)),
                                (.52,(.939,1.022,1.02)),(.61,(1.279,1.045,1.28)),
                                (.708,(1.519,.972,1.76)),(.83,(1.344,.741,1.62))]):
        e=cr.elements[i] if i<2 else cr.elements.new(v)
        e.position=v
        e.color=(*rgb,1.)
    link(mix,ramp.inputs[0])
    end=_node(t,'NodeGroupOutput',462,444,'Summer pigment')
    link(ramp.outputs[0],end.inputs[0])
    return t


def _paint(mat,field):
    t=mat.node_tree
    link=t.links.new
    # Keep the fine scan and dry blade tips, soften the earlier autumn oranges.
    for node in t.nodes:
        if node.label=='Green through straw':
            node.inputs[0].default_value=.34
        if node.label=='Grass pigment':
            node.inputs[0].default_value=.38
        if node.label=='Wear on the margin':
            node.inputs[1].default_value=.093
            node.inputs[2].default_value=.47
        if node.label=='Disturbed soil':
            node.inputs['Scale'].default_value=11.26
    receivers=[]
    for node in t.nodes:
        if node.type=='BSDF_PRINCIPLED':
            receivers.append(node.inputs['Base Color'])
        elif node.type in ('BSDF_DIFFUSE','BSDF_TRANSLUCENT'):
            receivers.append(node.inputs['Color'])
    data=receivers[0].links[0].from_socket
    x,y=data.node.location
    group=_node(t,'ShaderNodeGroup',x,y-310,'Summer vigour')
    group.node_tree=field
    mixer=_node(t,'ShaderNodeMixRGB',x+240,y,'Shared summer colour')
    mixer.blend_type='MULTIPLY'
    mixer.inputs[0].default_value=1.
    link(data,mixer.inputs[1])
    link(group.outputs[0],mixer.inputs[2])
    for pin in receivers:
        link(mixer.outputs[0],pin)
    for n in t.nodes:
        if n.type in ('BSDF_PRINCIPLED','BSDF_DIFFUSE','BSDF_TRANSLUCENT','MIX_SHADER','OUTPUT_MATERIAL'):
            n.location.x+=386


def build(scene):
    """Apply to the open v005 study, returning JSON-compatible QA statistics."""
    if 'summer_lawn' in scene:
        raise RuntimeError('Summer grass already built in this scene')
    targets=[]
    report={}
    for sector in SECTORS:
        target,stats=_sector(bpy.data.objects['ENV_SEC_'+sector+'_Ground'])
        targets.append(target)
        report[sector]=stats
    projection=_projection(targets)
    for name in ('Lawn | Mown fescue','Planting | Fine grass'):
        _instancer(bpy.data.objects[name],projection)
    for obj in scene.objects:
        if obj.name=='Lawn | Short blades at margin' or obj.name.startswith('Leaf litter |'):
            obj.modifiers.new('Summer | contact','NODES').node_group=projection
    field=_summer_field()
    for name in ('Campus | 05 Lawn','Garden | Fine fescue and dry tips'):
        _paint(bpy.data.materials[name],field)
    scene['summer_lawn']='Survey samples and shared edges pinned. Render relief in metres.'
    return report
