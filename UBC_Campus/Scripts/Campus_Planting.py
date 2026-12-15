"""Distance-dependent Cycles instances using the active scene camera and true ground classes."""
from pathlib import Path
import bpy, numpy as np

def emitter(col,label,blocks):
    xyz,tri,dist=[],[],[]
    off=0
    for p,q,d in blocks:
        xyz.append(p);tri.append(q+off);dist.append(d);off+=len(p)
    p=np.vstack(xyz).astype('f')
    f=np.vstack(tri).astype('i')
    me=bpy.data.meshes.new('Scatter faces | '+label)
    me.vertices.add(len(p));me.vertices.foreach_set('co',p.ravel())
    me.loops.add(f.size);me.loops.foreach_set('vertex_index',f.ravel())
    me.polygons.add(len(f));me.polygons.foreach_set('loop_start',np.arange(0,f.size,3,dtype='i'))
    me.update(calc_edges=True)
    source=me.attributes.new('Clearance','FLOAT','POINT')
    source.data.foreach_set('value',np.concatenate(dist).astype('f'))
    o=bpy.data.objects.new('Planting | '+label,me);col.objects.link(o)
    return o

def canopy(source,bed):
    label='Beds' if bed else 'Grass'
    group=bpy.data.node_groups.new('Active camera | '+label,'GeometryNodeTree')
    group.interface.new_socket(name='Terrain',in_out='INPUT',socket_type='NodeSocketGeometry')
    group.interface.new_socket(name='Instances',in_out='OUTPUT',socket_type='NodeSocketGeometry')
    def op(name,x,y,title=''):
        node=group.nodes.new(name)
        node.location=(x,y);node.label=title
        return node
    link=group.links.new
    def value(pin,v):
        if isinstance(v,bpy.types.NodeSocket):link(v,pin)
        else:pin.default_value=v
    def remap(inp,x,y,a,b,v,w,title):
        n=op('ShaderNodeMapRange',x,y,title)
        for pin,v in zip(n.inputs,[inp,a,b,v,w]):value(pin,v)
        n.clamp=True
        return n.outputs[0]
    def math(kind,x,y,a,b):
        n=op('ShaderNodeMath',x,y);n.operation=kind
        value(n.inputs[0],a);value(n.inputs[1],b)
        return n.outputs[0]
    def random(x,y,a,b,seed):
        n=op('FunctionNodeRandomValue',x,y)
        n.data_type='FLOAT'
        n.inputs[2].default_value=a;n.inputs[3].default_value=b
        n.inputs['Seed'].default_value=seed
        return n.outputs[1]
    geometry=op('NodeGroupInput',-1150,560)
    camera=op('GeometryNodeInputActiveCamera',-1430,200)
    info=op('GeometryNodeObjectInfo',-1210,200)
    info.transform_space='RELATIVE'
    link(camera.outputs[0],info.inputs['Object'])
    p=op('GeometryNodeInputPosition',-1190,-180)
    distance=op('ShaderNodeVectorMath',-980,210);distance.operation='DISTANCE'
    link(info.outputs['Location'],distance.inputs[0]);link(p.outputs[0],distance.inputs[1])
    metres=distance.outputs['Value']
    attr=op('GeometryNodeInputNamedAttribute',-972,-198)
    attr.data_type='FLOAT';attr.inputs['Name'].default_value='Clearance'
    clearance=attr.outputs['Attribute']
    result=op('GeometryNodeJoinGeometry',1550,330)
    for i in range(2 if bed else 1):
        y=500-i*1170
        if not bed:
            models=['Fescue | Bent blades']
            near,far,rate,minimum=12.,33.,94.,0.
            inner,outer=.045,.17
            low,high=.72,1.18
        elif i==0:
            models=['Shrub | broadleaf '+str(k) for k in range(5)]+['Planting | shrub_02_a','Planting | shrub_02_c']
            near,far,rate,minimum=19.,84.,.985,.17
            inner,outer=.14,.82
            low,high=.75,1.45
        else:
            models=sorted(me.name for me in bpy.data.meshes if me.name.startswith(('Planting | fern_02','Planting | grass_medium_02','Planting | periwinkle_plant')))
            near,far,rate,minimum=14.,53.,6.4,0.
            inner,outer=.042,.255
            low,high=.82,1.68
        density=remap(metres,-700,y-80,near,far,rate,minimum,'Camera distance in metres')
        # Restrict evaluations to nearby triangles. The baseline shrub cover
        # is intentionally persistent in oblique and overhead views.
        spread=op('GeometryNodeDistributePointsOnFaces',-323,y,'Seeded distribution')
        link(geometry.outputs[0],spread.inputs['Mesh'])
        link(density,spread.inputs['Density'])
        if minimum==0:
            link(math('LESS_THAN',-517,y+164,metres,far+11.),spread.inputs['Selection'])
        spread.inputs['Seed'].default_value=337+109*i
        bank=bpy.data.collections.new('Plant sources | '+label+' '+str(i))
        assert models
        for name in models:
            instance=bpy.data.objects.new('Sprig | '+name,bpy.data.meshes[name])
            bank.objects.link(instance)
        lib=op('GeometryNodeCollectionInfo',-48,y-190)
        lib.inputs['Collection'].default_value=bank
        lib.inputs['Separate Children'].default_value=True
        lib.inputs['Reset Children'].default_value=True
        n=op('GeometryNodeInstanceOnPoints',602,y)
        n.inputs['Pick Instance'].default_value=True
        link(spread.outputs['Points'],n.inputs['Points'])
        link(lib.outputs['Instances'],n.inputs['Instance'])
        link(math('GREATER_THAN',80,y+155,clearance,inner),n.inputs['Selection'])
        link(spread.outputs['Rotation'],n.inputs['Rotation'])
        release=remap(clearance,-402,y-408,inner,outer,.23 if not bed else .28,1.,'Trim at walking edge')
        scale=math('MULTIPLY',6,y-482,release,random(-192,y-589,low,high,i+33))
        size=op('ShaderNodeCombineXYZ',354,y-374)
        link(scale,size.inputs[0]);link(scale,size.inputs[1])
        link(math('MULTIPLY',164,y-528,scale,random(-40,y-702,.62 if bed else .82,1.21,i+71)),size.inputs[2])
        link(size.outputs[0],n.inputs['Scale'])
        spin=op('GeometryNodeRotateInstances',1030,y)
        link(n.outputs[0],spin.inputs[0])
        turn=op('ShaderNodeCombineXYZ',823,y-369)
        link(random(590,y-558,0,6.28318,i+75),turn.inputs[2])
        link(turn.outputs[0],spin.inputs['Rotation'])
        link(spin.outputs[0],result.inputs[0])
    output=op('NodeGroupOutput',1770,330)
    link(result.outputs[0],output.inputs[0])
    mod=source.modifiers.new('Ground cover · '+label,'NODES')
    mod.node_group=group

def build(col,cache):
    grass=[];beds=[]
    theta=np.deg2rad(28.)
    basis=np.array([[np.cos(theta),-np.sin(theta)],[np.sin(theta),np.cos(theta)]])
    for path in sorted(Path(cache).glob('SEC_*.npz')):
        with np.load(path) as d:
            m=d['mat']
            if not np.isin(m,[0,2,3,4,5,6,7]).any():continue
            v,f,dist=d['xyz'],d['tri'],d['distance']
        x,y=((v[:,:2]-[10.44009164,55.54872128])@basis)[f].mean(axis=1).T
        for blocks,mask in [(grass,np.isin(m,[0,2,3,4,5,7])&~((x>-38)&(x<39)&(y>-32)&(y<6))),
                (beds,(m==6)&~((x>-72)&(x<36)&(y>-49)&(y<45)))]:
            if not mask.any():continue
            used,ix=np.unique(f[mask],return_inverse=True)
            blocks.append((v[used],ix.reshape(-1,3),dist[used]))
    for bed,blocks,name in [(False,grass,'Fine grass'),(True,beds,'Shrubs and low planting')]:
        source=emitter(col,name,blocks)
        canopy(source,bed)
        print('Camera detail',source.name,len(source.data.polygons),flush=True)
