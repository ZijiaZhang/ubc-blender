"""Run in Blender 4.5 with a v005 or v006 scene open, in original survey coordinates.

The output supports the editor-independent CentralGrass.gd runtime. The source
scene is read only. Each cell contains GPU-ready 3x4 transforms in Godot axes.
For the independent seven-sector addition, open v013 or v014 and pass -- --south.
"""
from pathlib import Path
import json
import struct
import time
import sys

import bpy
import numpy as np


ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT/'Build'/'Campus'
VERSION = bpy.context.scene.get('ground_version')
SUMMER = VERSION=='v006'
OUT = ROOT/'Exports'/'Central'/str(VERSION)/'Grass'
CELL = 8
Y_UP=np.asarray([[1,0,0],[0,0,1],[0,-1,0]],'f')
DETAIL_CELL = 12
SEED = 3495712
SECTORS = ('004_012','004_013','005_012','005_013')


def godot(v):
    """Blender XYZ to Godot X, Z, -Y. glTF uses the same right-handed basis."""
    return v[:,[0,2,1]]*np.array([1.,1.,-1.],'f')


def unit(v):
    return v/np.maximum(np.linalg.norm(v,axis=1,keepdims=True),1.e-8)


class GLB:
    """Indexed, vertex-coloured static primitives with a shared matte material."""
    def __init__(self):
        self.bin=bytearray()
        self.doc=dict(asset=dict(version='2.0',generator='UBC central ground '+VERSION),
                      scene=0,scenes=[dict(nodes=[])],nodes=[],meshes=[],buffers=[],
                      bufferViews=[],accessors=[],materials=[dict(name='Dry cover',
                      doubleSided=True,pbrMetallicRoughness=dict(metallicFactor=0.,
                      roughnessFactor=.87))])

    def put(self,data,kind,dtype):
        arr=np.ascontiguousarray(data,dtype=dtype)
        view=len(self.doc['bufferViews'])
        self.doc['bufferViews'].append(dict(buffer=0,byteOffset=len(self.bin),
             byteLength=arr.nbytes,target=34963 if kind=='SCALAR' else 34962))
        self.bin.extend(arr.tobytes())
        self.bin.extend(b'\0'*(-len(self.bin)%4))
        record=dict(bufferView=view,count=len(arr),type=kind,
                    componentType={'f':5126,'B':5121,'H':5123,'I':5125}[dtype])
        if kind=='VEC3':
            record.update(min=arr.min(axis=0).tolist(),max=arr.max(axis=0).tolist())
        if dtype=='B':
            record['normalized']=True
        self.doc['accessors'].append(record)
        return len(self.doc['accessors'])-1

    def mesh(self,name,p,n,c,f,recenter=False):
        pivot=(p.min(0)+p.max(0))*.5 if recenter else np.zeros(3,'f')
        assert np.isfinite(p).all() and np.isfinite(n).all()
        rgba=np.ones((len(p),4),'f')
        rgba[:,:3]=c[:,:3]
        attrs=dict(POSITION=self.put(p-pivot,'VEC3','f'),NORMAL=self.put(n,'VEC3','f'),
                   COLOR_0=self.put(np.clip(np.rint(rgba*255),0,255),'VEC4','B'))
        ix=self.put(f.ravel(),'SCALAR','H' if len(p)<65535 else 'I')
        self.doc['scenes'][0]['nodes'].append(len(self.doc['nodes']))
        self.doc['nodes'].append(dict(mesh=len(self.doc['meshes']),name=name,
                                    translation=pivot.tolist()))
        self.doc['meshes'].append(dict(name=name,primitives=[dict(attributes=attrs,indices=ix,material=0)]))

    def save(self,file):
        self.doc['buffers']=[dict(byteLength=len(self.bin))]
        info=json.dumps(self.doc,separators=(',',':')).encode()
        info+=b' '*(-len(info)%4)
        with (OUT/file).open('wb') as fp:
            fp.write(struct.pack('<4sIIII',b'glTF',2,28+len(info)+len(self.bin),len(info),0x4e4f534a))
            fp.write(info)
            fp.write(struct.pack('<II',len(self.bin),0x004e4942))
            fp.write(self.bin)


def read_data(items,name,size,dtype='f'):
    values=np.empty((len(items),size),dtype)
    items.foreach_get(name,values.ravel())
    return values


def details():
    """Keep the actual individual v005 blades, leaves, gravel and low clover."""
    source=[]
    for col in bpy.context.scene.collection.children:
        if not col.name.startswith(('07 |','08 |','12 |')):
            continue
        for obj in col.objects:
            if obj.type!='MESH':
                continue
            if col.name.startswith('08 |') and obj.name!='Lawn | Short blades at margin':
                continue
            # In v006 the verge and windfall follow the same fitted lawn as the tufts.
            mesh=obj.evaluated_get(bpy.context.evaluated_depsgraph_get()).data if SUMMER else obj.data
            matrix=np.array(obj.matrix_world,dtype='f')
            pos=read_data(mesh.vertices,'co',3)
            xyz=godot(pos@matrix[:3,:3].T+matrix[:3,3])
            normal=godot(read_data(mesh.vertices,'normal',3)@matrix[:3,:3].T)
            tri=read_data(mesh.loop_triangles,'vertices',3,'i')
            if 'Pigment' in mesh.color_attributes:
                pigment=read_data(mesh.color_attributes['Pigment'].data,'color',4)[:,:3]
                normal[:,1]=np.abs(normal[:,1])+.9
            elif 'Colour' in mesh.color_attributes:
                pigment=read_data(mesh.color_attributes['Colour'].data,'color',4)[:,:3]
                pigment*=.85
                # Leaf vein ribbons are independent geometry, just as in Blender.
                normal[:,1]=np.abs(normal[:,1])+.45
            else:
                index=read_data(mesh.loop_triangles,'material_index',1,'i')
                palette=np.array([m.diffuse_color[:3] for m in mesh.materials],'f')
                pigment=np.zeros_like(xyz)
                pigment[tri]=palette[index]
                if 'Turf' in obj.name:
                    normal[:,1]=np.abs(normal[:,1])+1.1
            zero=np.linalg.norm(normal,axis=1)<1.e-7
            normal[zero]=(0,1,0)
            source.append((xyz,unit(normal),pigment,tri))
    assert len(source)==8, 'Expected the v005 garden detail collections'
    p,n,c=[np.concatenate(arr) for arr in list(zip(*source))[:3]]
    offsets=np.cumsum([0]+[len(s[0]) for s in source[:-1]])
    f=np.concatenate([s[3]+off for s,off in zip(source,offsets)])
    # Shared, locally centred draw batches for range and frustum culling.
    xy=p[f].mean(1)[:,[0,2]]
    cells=np.floor(xy/DETAIL_CELL).astype('i')
    key=cells[:,0]*1024+cells[:,1]
    order=np.argsort(key,kind='stable')
    groups=np.split(order,1+np.flatnonzero(np.diff(key[order])))
    glb=GLB()
    for k,group in enumerate(groups):
        used,remap=np.unique(f[group],return_inverse=True)
        glb.mesh('GardenTrim%03d'%k,p[used],n[used],c[used],remap.reshape(-1,3),True)
    glb.save('GardenTrim.glb')
    return dict(triangles=len(f),batches=len(groups))


def prototypes():
    """Three additive layers from the actual fescue nursery."""
    glb=GLB()
    mesh=bpy.data.objects['Fescue | Nursery'].data
    rgb=read_data(mesh.color_attributes['Pigment'].data,'color',4)[:,:3].reshape(-1,5,3)
    points=godot(read_data(mesh.vertices,'co',3)).reshape(-1,5,3)
    rng=np.random.default_rng(SEED)
    ids=rng.permutation(len(points))
    offset=0
    for label,num,widen in [('Outer',15,2.4),('Middle',23,1.68),('Near',48,1.28)]:
        which=ids[offset:offset+num]
        offset+=num
        p=points[which].copy()
        for q,r in [(0,1),(2,3)]:
            delta=(p[:,q]-p[:,r])*((widen-1.)*.5)
            p[:,q]+=delta
            p[:,r]-=delta
        p[:,:,1]-=.0026
        face=np.array([[0,1,4]] if label=='Outer' else
                      [[0,1,2],[0,2,3],[3,2,4]],'i')
        f=(face[None]+np.arange(num)[:,None,None]*5).reshape(-1,3)
        n=np.zeros_like(p)
        n[:,:,1]=1.
        n[:,2:,:]=unit(p[:,4]-p[:,0])[:,None,:]
        n[:,:,1]+=.86
        used,ix=np.unique(f,return_inverse=True)
        glb.mesh(label,p.reshape(-1,3)[used],unit(n.reshape(-1,3)[used]),
                 rgb[which].reshape(-1,3)[used],ix.reshape(-1,3))
    glb.save('Fescue.glb')


def transforms(p,n,width,height,rng):
    """Slope-aligned transforms, stored directly in MultiMesh.buffer row order."""
    angle=rng.random(len(p),dtype='f')*np.float32(np.pi*2)
    x=np.column_stack((np.cos(angle),np.sin(angle),np.zeros_like(angle)))
    # Blender local X, height, negative Y become the Godot basis columns.
    back=unit(np.cross(x,n))
    lateral=np.cross(n,back)
    return np.stack([godot(lateral)*width[:,None],godot(n)*height[:,None],
                     godot(back)*width[:,None],godot(p)],axis=2).astype('f')


def summer_cut(pos,scattered):
    # Slow-growing islands within the northwest path fan. Fitted to the same
    # metres, height range and centre as Street_Grass._instancer.
    x,y=pos[:,:2].T
    wear=.5+.17*np.sin(4.17*x+.8*np.sin(y*2.37))+.18*np.cos(3.18*y+.81*x)
    cut=.86+.11*np.cos(8.41*x+3.3*y)+.08*np.sin(12.71*y-1.57*x)
    if scattered:
        d=np.linalg.norm(pos-[-66.801,49.590,89.45],axis=1)
        t=np.clip((d-1.35)/10.95,0.,1.)
        stress=1.-t*t*t*(10.+t*(-15.+6.*t))
        cut*=1.-.663*stress*np.clip((wear-.34)/.338,0.,1.)
    return cut


def summer_ground(sec):
    obj=bpy.data.objects['ENV_SEC_'+sec+'_Ground']
    me=obj.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
    v=read_data(me.vertices,'co',3)
    f=read_data(me.loops,'vertex_index',1,'i').reshape(-1,3)
    slot=read_data(me.polygons,'material_index',1,'i')[:,0]
    m=np.array([int(a['surface_index']) for a in me.materials],'i')[slot]
    # Only grass-bearing classes use the 247 mm definition. Keep the corner
    # weights until after the face filter so a neighbouring wall cannot overwrite them.
    edge=read_data(me.attributes['Verge'].data,'value',1).reshape(-1,3)
    return v,f,m,(1.-edge)*np.float32(.247)


def fit_mown(world):
    from mathutils.bvhtree import BVHTree
    before=world[:,2].copy()
    for sec in SECTORS:
        loc=(world[:,0]>=0)==sec.startswith('005')
        loc&=(world[:,1]>=0)==sec.endswith('013')
        if not loc.any():continue
        v,f,m,_=summer_ground(sec)
        tree=BVHTree.FromPolygons(v.tolist(),f[m==5].tolist(),all_triangles=True)
        for i in np.flatnonzero(loc):
            x,y,z=world[i]
            point=tree.ray_cast((x,y,z+.12),(0.,0.,-1.),.24)[0]
            if point is None:raise ValueError(('Missing grass surface',sec,i,x,y,z))
            world[i,2]=point.z
        del tree
    change=world[:,2]-before
    assert np.max(np.abs(change))<.043
    print('Garden root shifts (m)',float(change.min()),float(change.max()),flush=True)


def mown():
    """Retain every collection 08 root, inclinations and local dimensions."""
    from mathutils import Euler
    obj=bpy.data.objects['Lawn | Mown fescue']
    mesh=obj.data
    p=read_data(mesh.vertices,'co',3)
    tilt=read_data(mesh.attributes['Surface tilt'].data,'vector',3)
    size=read_data(mesh.attributes['Blade scale'].data,'vector',3)
    frame=np.asarray(obj.matrix_world,'f')
    rot=np.asarray([Euler(a).to_matrix() for a in tilt],'f')
    out=np.empty((len(p),3,4),'f')
    out[:,:,:3]=Y_UP@frame[:3,:3]@(rot*size[:,None,:])@Y_UP.T
    world=p@frame[:3,:3].T+frame[:3,3]
    if SUMMER:
        fit_mown(world)
        out[:,:,1]*=summer_cut(world,False)[:,None]
    out[:,:,3]=godot(world)
    return out


def scatter(path,rng,south=False):
    if SUMMER or south:
        v,f,m,edge_field=summer_ground(path.stem.removeprefix('SEC_'))
    else:
        with np.load(path) as d:
            v,f,m,dist=(d[k] for k in ('xyz','tri','mat','distance'))
    mask=np.isin(m,[5,7] if south else [0,2,3,4,5,7])
    edge_field=edge_field[mask] if SUMMER or south else dist[f[mask]]
    f,m=f[mask],m[mask]
    t=v[f]
    n=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0])
    area=np.maximum(n[:,2]*.5,0.)
    n=unit(n)
    # Do not populate walls or grade returns.
    area[n[:,2]<.79]=0.
    x,y,_=t.mean(1).T
    hero=(x>-85)&(x<62)&(y>-17)&(y<108)
    priority=(m==5)|(m==7)
    density=np.where(priority,np.where(hero,39.,23.),np.where(hero,16.,7.))
    # Match Campus_Planting.py where the authored garden takes over.
    frame=np.asarray(bpy.data.objects['Lawn | Mown fescue'].matrix_world.inverted(),'f')
    lx,ly=(np.stack([x,y],axis=1)@frame[:2,:2].T+frame[:2,3]).T
    if south:
        # Only mapped lawns. Reserve the denser sample for the Main Mall
        # camera corridor and taper to the campus density across a 12 m strip.
        density=18.+13.*np.clip((31.-np.abs(lx+80.5))/12.,0.,1.)
    elif SUMMER:
        mall=(lx>-97)&(lx<-45)&(ly>-85)&(ly<60)&(m==5)
        density[mall]=74.
    density[(lx>-38)&(lx<39)&(ly>-32)&(ly<6)]=0.
    indices=np.repeat(np.arange(len(f)),rng.poisson(area*density))
    u=rng.random((len(indices),2),dtype='f')
    over=u.sum(1)>1
    u[over]=1-u[over]
    bary=np.column_stack((1-u.sum(1),u))
    pos=np.einsum('ni,nij->nj',bary,t[indices])
    edge=(edge_field[indices]*bary).sum(1)
    x,y,_=pos.T
    broken=.012*np.sin(x*7.12+2.64*np.sin(y*5.3))+.016*np.cos(y*7.+x)
    keep=(edge>.044+broken)&(rng.random(len(pos))>np.maximum(0,.26-edge*1.24))
    pos,edge,indices=pos[keep],edge[keep],indices[keep]
    x,y,_=pos.T
    weight=np.clip((edge-.03)/.18,0.,1.)
    patch=1.+.092*np.sin(6*x+np.cos(y*7))+.11*np.cos(3*y+.9*x)
    width=np.minimum(rng.uniform(.90,1.21,len(x)),np.maximum(.11,(edge-.013)/.144))
    height=rng.uniform(.74,1.26,len(x))*patch*(.28+.72*weight)
    if SUMMER or south:height*=summer_cut(pos,True)
    return transforms(pos,n[indices],width,height,rng)


def margins():
    """Translate v005 collection 17's actual instance records and strip meshes."""
    from mathutils import Euler
    col=next(c for c in bpy.context.scene.collection.children if c.name.startswith('17 |'))
    library=bpy.data.collections['Margins | Strip library']
    instances=[]
    for ob in col.objects:
        me=ob.data
        p=read_data(me.vertices,'co',3)
        valid=(p[:,:2]>=-256).all(axis=1)&(p[:,:2]<256).all(axis=1)
        if not valid.any():
            continue
        assert np.allclose(np.asarray(ob.matrix_world),np.eye(4))
        prof=read_data(me.attributes['Profile'].data,'value',1,'i')[valid,0]
        angles=read_data(me.attributes['Bank'].data,'vector',3)[valid]
        size=read_data(me.attributes['Dimensions'].data,'vector',3)[valid]
        rot=np.asarray([Euler(a).to_matrix() for a in angles],'f')
        rows=np.empty((len(size),3,4),'f')
        rows[:,:,:3]=Y_UP@(rot*size[:,None,:])@Y_UP.T
        rows[:,:,3]=godot(p[valid])
        instances.append((prof,rows))
    ids,transforms_by_id=[np.concatenate(a) for a in zip(*instances)]
    glb=GLB()
    for profile in np.unique(ids):
        ob=library.objects[int(profile)]
        assert ob.name.startswith('Margin %03d'%profile)
        me=ob.data
        p=godot(read_data(me.vertices,'co',3))
        up=godot(read_data(me.vertices,'normal',3))
        up[:,1]=np.abs(up[:,1])+.6
        rgba=read_data(me.color_attributes['Pigment'].data,'color',4)
        f=read_data(me.loop_triangles,'vertices',3,'i')
        glb.mesh('Strip%03d'%profile,p,unit(up),rgba,f)
    glb.save('Margins.glb')
    cell=np.floor(transforms_by_id[:,[0,2],3]/CELL).astype('i')
    keys=(cell[:,0]*1024+cell[:,1])*256+ids
    order=np.argsort(keys,kind='stable')
    slices=np.split(order,1+np.flatnonzero(np.diff(keys[order])))
    with (OUT/'Margins.bin').open('wb') as fp:
        fp.write(struct.pack('<4sIII',b'UBM5',len(slices),len(ids),CELL))
        pos=0
        for ix in slices:
            k=ix[0]
            fp.write(struct.pack('<hhHHI',*cell[k],ids[k],len(ix),pos))
            pos+=len(ix)
        fp.write(transforms_by_id[order].astype('<f4',copy=False).tobytes())
    return dict(profiles=len(np.unique(ids)),strips=len(ids))


def cells(south=False,thunderbird=False):
    rng=np.random.default_rng(SEED)
    groups={}
    if south:
        sys.path.insert(0,str(ROOT/'Scripts'))
        from Export_South_Ground import EXTRA,key
        sectors=[key(t)[4:] for t in EXTRA]
        assert len(set(sectors))==7 and set(sectors).isdisjoint(SECTORS)
        garden=[]
        target=ROOT/'Godot/World/Street/SouthTurf.bin'
        if thunderbird:
            sectors=[key(t)[4:] for t in [(5,9),(6,9),(7,9),(7,10)]]
            target=ROOT/'Godot/World/Street/ThunderbirdTurf.bin'
    else:
        sectors=(*SECTORS,None)
        garden=mown()
        target=OUT/'Turf.bin'
    for sec in sectors:
        rows=scatter(CACHE/('SEC_'+sec+'.npz'),rng,south) if sec else garden
        x,z=rows[:,0,3],rows[:,2,3]
        if south:
            valid=(x>=-256)&(x<512)&(z>0)&(z<768)&((z>256)|(x>=256))
            if thunderbird:
                valid=(x>=0)&(x<768)&(z>=512)&(z<1024)&((z>=768)|(x>=512))
        else:
            valid=(x>=-256)&(x<256)&(z>-256)&(z<=256)
        rows=rows[valid]
        assert np.isfinite(rows).all()
        xy=np.floor(rows[:,[0,2],3]/CELL).astype('i')
        key=xy[:,0]*1024+xy[:,1]
        order=np.argsort(key,kind='stable')
        for group in np.split(order,1+np.flatnonzero(np.diff(key[order]))):
            if not len(group):
                continue
            coord=tuple(int(k) for k in xy[group[0]])
            groups.setdefault(coord,[]).append(rows[group])
    # Header, then a compact resident index, followed by seekable float transforms.
    index=[]
    if south:
        size=16+20*len(groups)+48*sum(len(data) for parts in groups.values() for data in parts)
        assert 0<size<=80_000_000, size
    with target.open('wb') as fp:
        fp.write(struct.pack('<4sIII',b'UBG5',CELL,len(groups),48))
        fp.seek(16+20*len(groups))
        total=0
        for (x,z),parts in sorted(groups.items()):
            offset=fp.tell()
            data=np.concatenate(parts)
            rng.shuffle(data)
            total+=len(data)
            fp.write(data.astype('<f4',copy=False).tobytes())
            index.append(struct.pack('<hhIIff',x,z,offset,len(data),data[:,1,3].min(),
                                     data[:,1,3].max()))
        fp.seek(16)
        fp.writelines(index)
    return dict(cells=len(groups),tufts=total,garden_roots=len(garden),metres=CELL,seed=SEED)


if __name__=='__main__':
    start=time.perf_counter()
    if '--thunderbird' in sys.argv:
        assert VERSION in ('v015','v016')
        print('Thunderbird turf',cells(south=True,thunderbird=True),flush=True)
        sys.exit(0)
    if '--south' in sys.argv:
        assert VERSION in ('v013','v014')
        assert Path(bpy.data.filepath).name=='UBC_Phase2_'+VERSION+'.blend'
        print('South turf',cells(south=True),flush=True)
        sys.exit(0)
    assert VERSION in ('v005','v006')
    assert Path(bpy.data.filepath).name=='UBC_Phase2_'+VERSION+'.blend'
    OUT.mkdir(parents=True,exist_ok=True)
    prototypes()
    report=dict(source=Path(bpy.data.filepath).name,collections=['07','08','12','17'],sectors=SECTORS,
                trim=details(),margins=margins(),scatter=cells())
    (OUT/'Coverage.json').write_text(json.dumps(report,indent=2),encoding='utf8')
    print('Central grass',report,'seconds',round(time.perf_counter()-start,3),flush=True)
