"""Bake v005 central vegetation for an editor-independent Godot 4.8 scene.

Run Blender with --background --factory-startup -P Export_Central_Trees.py.
Use -- --canopies for distant crown sheets only, -- --geometry for meshes only.
"""
from pathlib import Path
import bpy
import math
import numpy as np
import json
import sys
from collections import defaultdict

BASE = Path(__file__).resolve().parents[1]
SOURCE = BASE/'Blender'/'UBC_Phase2_v005.blend'
DEST = BASE/'Exports'/'Central'/'v005'/'Trees'
DEST.mkdir(exist_ok=True,parents=True)
CARMINE = {'2373','821','2374','820'}


def coords(mesh):
    xyz = np.empty((len(mesh.vertices),3),'f')
    mesh.vertices.foreach_get('co',xyz.ravel())
    return xyz


def sheet_size(xyz):
    lower, upper = xyz[:,2].min(), xyz[:,2].max()
    side = 1.035 * max(upper-lower, 2.*np.linalg.norm(xyz[:,:2],axis=1).max())
    return float(side), float((lower+upper)*.5)


def sheet_name(m):
    return m.name.replace(' | ','_').replace(' ','_')+'.png'


def sheets(shrubs_only=False):
    # Bake four orthographic azimuths in a single transparent Cycles frame.
    bpy.ops.wm.read_factory_settings(use_empty=True)
    with bpy.data.libraries.load(str(SOURCE),link=False) as (src,dst):
        dst.meshes = sorted(n for n in src.meshes if n.startswith(('Shrub | broadleaf','Planting | shrub_02')) or
                           (not shrubs_only and n.startswith('UBC_Garden_') and '_LOD1' in n))
    scene = bpy.context.scene
    scene.render.engine = 'CYCLES'
    prefs = bpy.context.preferences.addons['cycles'].preferences
    prefs.compute_device_type = 'OPTIX'
    prefs.refresh_devices()
    for dev in prefs.devices:
        dev.use = dev.type=='OPTIX'
    if any(dev.use for dev in prefs.devices):
        scene.cycles.device='GPU'
    scene.cycles.samples = 8
    scene.cycles.transparent_max_bounces = 24
    scene.cycles.max_bounces = 2
    scene.cycles.use_denoising = True
    scene.render.film_transparent = True
    scene.render.image_settings.file_format = 'PNG'
    scene.render.image_settings.color_mode = 'RGBA'
    scene.render.image_settings.color_depth = '8'
    scene.render.resolution_percentage = 100
    scene.view_settings.view_transform = 'Standard'
    scene.world = bpy.data.worlds.new('Diffuse skylight')
    scene.world.color = (1.25,1.28,1.3)
    bpy.ops.object.light_add(type='SUN',rotation=(.65,-.61,.1))
    bpy.context.object.data.energy = 1.7
    bpy.context.object.data.angle = .4
    bpy.ops.object.camera_add(location=(0,-70,0),rotation=(math.pi*.5,0,0))
    scene.camera=bpy.context.object
    scene.camera.data.type='ORTHO'
    for m in dst.meshes:
        size, center = sheet_size(coords(m))
        scene.render.resolution_x = scene.render.resolution_y = (1536 if size>10 else 1024) if m.name.startswith('UBC_') else 512
        scene.camera.data.ortho_scale = 2*size
        scene.camera.location.z = center
        copies = []
        for i in range(4):
            obj=bpy.data.objects.new('Azimuth %d'%i,m)
            scene.collection.objects.link(obj)
            obj.rotation_euler.z = -i*math.pi/4
            obj.location = (size*(i%2-.5),0,size*(.5-i//2))
            copies.append(obj)
        scene.render.filepath=str(DEST/sheet_name(m))
        print('Bake',m.name,size,flush=True)
        bpy.ops.render.render(write_still=True)
        for obj in copies:
            bpy.data.objects.remove(obj,do_unlink=True)

def array(items,key,width,typ='i'):
    raw=np.empty((len(items),width),typ)
    items.foreach_get(key,raw.ravel())
    return raw if width>1 else raw[:,0]


def islands(triangles):
    # Collapse connected leaf islands, preserving the source's individual UV islands.
    ids, local = np.unique(triangles,return_inverse=True)
    local = local.reshape(-1,3)
    roots=np.arange(len(ids),dtype='i')
    active=local
    while len(active):
        active=roots[active]
        active=active[(active[:,0]!=active[:,1]) | (active[:,1]!=active[:,2])]
        np.minimum.at(roots,active.ravel(),np.repeat(active.min(1),3))
        roots=roots[roots]
    _, labels=np.unique(roots[local[:,0]],return_inverse=True)
    return labels


def cards(xyz,tri,uv,limit,rng):
    """Fit an oriented alpha-cut quad to each retained connected spray."""
    tags=islands(tri)
    n=tags.max()+1
    points=xyz[tri]
    weights=np.linalg.norm(np.cross(points[:,1]-points[:,0],points[:,2]-points[:,0]),axis=1)
    mass=np.bincount(tags,weights=weights)
    if len(mass)>limit:
        chosen=rng.choice(n,limit,replace=False,p=(mass+.00000001)**.46/((mass+.00000001)**.46).sum())
        retain=np.isin(tags,chosen)
        keep=mass[chosen].sum()/mass.sum()
        points,uv=points[retain],uv[retain]
        _,tags=np.unique(tags[retain],return_inverse=True)
    else:
        keep=1.
    labels=np.repeat(tags,3)
    n=tags.max()+1
    uv=uv.reshape(-1,2).astype('d')
    points=points.reshape(-1,3).astype('d')
    count=np.bincount(labels)
    def mean(a):
        return np.column_stack([np.bincount(labels,weights=x)/count for x in a.T])
    center=mean(points)
    st=mean(uv)
    lm=uv-st[labels]
    offsets=points-center[labels]
    gram=mean((lm[:,:,None]*lm[:,None,:]).reshape(-1,4)).reshape(-1,2,2)
    rhs=mean((lm[:,:,None]*offsets[:,None,:]).reshape(-1,6)).reshape(-1,2,3)
    basis=np.linalg.pinv(gram,rcond=1e-6)@rhs
    low=np.full((n,2),np.inf)
    high=np.full((n,2),-np.inf)
    np.minimum.at(low,labels,uv)
    np.maximum.at(high,labels,uv)
    bounds=low[:,None,:] + (high-low)[:,None,:]*np.array([[0,0],[1,0],[1,1],[0,1]])[None,:,:]
    delta=(bounds-st[:,None,:])@basis
    radius=np.zeros(n)
    np.maximum.at(radius,labels,np.linalg.norm(offsets,axis=1))
    gain=np.minimum(1.0,radius*1.45/np.maximum(.0001,np.linalg.norm(delta,axis=2).max(1)))
    gain*=min(3.15,math.sqrt(.98/keep))
    pts=center[:,None,:]+delta*gain[:,None,None]
    radial=center-np.array([0,0,xyz[:,2].max()*.51])
    radial/=np.maximum(.00001,np.linalg.norm(radial,axis=1,keepdims=True))
    radial[:,2]=.42+radial[:,2]*.68
    radial/=np.maximum(.00001,np.linalg.norm(radial,axis=1,keepdims=True))
    norm=np.repeat(radial,4,axis=0)
    faces=np.tile([[0,1,2],[0,2,3]],(n,1))+np.repeat(np.arange(n)*4,2)[:,None]
    return pts.reshape(-1,3),norm,bounds.reshape(-1,2),faces


def simplify(points,tri,uv,target):
    # Blender's edge collapse favours continuous trunk sections and retains UV seams.
    ids,index=np.unique(tri,return_inverse=True)
    work=bpy.data.meshes.new('Runtime simplification')
    work.from_pydata(points[ids].tolist(),[],index.reshape(-1,3).tolist())
    work.update()
    tex=work.uv_layers.new()
    tex.data.foreach_set('uv',uv.astype('f').ravel())
    obj=bpy.data.objects.new('Runtime simplification',work)
    bpy.context.scene.collection.objects.link(obj)
    mod=obj.modifiers.new('Trunk reduction','DECIMATE')
    mod.ratio=target/len(tri)
    mod.use_collapse_triangulate=True
    result=obj.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
    xyz=coords(result)
    norm=array(result.vertices,'normal',3,'f')
    loops=array(result.loop_triangles,'loops',3)
    inds=array(result.loop_triangles,'vertices',3)
    tex=array(result.uv_layers[0].data,'uv',2,'f')[loops]
    bpy.data.objects.remove(obj,do_unlink=True)
    bpy.data.meshes.remove(work)
    return indexed(xyz,norm,inds,tex)


def indexed(xyz,norm,tri,uv):
    key=np.column_stack((tri.ravel(),uv.reshape(-1,2).astype('f').view('i')))
    _,take,index=np.unique(key,axis=0,return_index=True,return_inverse=True)
    v=tri.ravel()[take]
    return xyz[v],norm[v],uv.reshape(-1,2)[take],index.reshape(-1,3)


def source_pixels(img):
    pixels=np.empty((img.size[1],img.size[0],4),'f')
    img.pixels.foreach_get(pixels.ravel())
    # Packed JPEG buffers in the original glTF assets contain sRGB values.
    # Float-buffer Blender images save via the scene-linear to sRGB transform.
    if img.file_format=='JPEG':
        rgb=pixels[:,:,:3]
        rgb[:]=np.where(rgb<.04045,rgb/12.92,((rgb+.055)/1.055)**2.4)
    return pixels


def texture(mat,cache):
    if mat.name in cache:
        return cache[mat.name]
    images=[node.image for node in mat.node_tree.nodes if node.type=='TEX_IMAGE' and node.image]
    colors=[img for img in images if '_diff' in img.name]
    alpha=[img for img in images if '_alpha' in img.name and img not in colors]
    rgba=tuple(mat.diffuse_color)
    if not colors:
        value=dict(texture='',color=rgba,cut=False)
    else:
        img=colors[0]
        name=img.name.replace('.png','')+'.png'
        cut=bool(alpha) or '_alpha' in img.name or 'opacity' in img.name
        path=DEST/name
        supplemental=DEST/'Alpha'/(mat.name+'.png')
        if supplemental.is_file() and not alpha:
            # The packed glTF colour JPEGs for these three plants omit the
            # opacity channel. Restore it from each original CC0 asset.
            alpha=[bpy.data.images.load(str(supplemental),check_existing=True)]
            alpha[0].colorspace_settings.name='Non-Color'
        if not path.exists() or img.file_format=='JPEG':
            if alpha:
                pixels=source_pixels(img)
                mask=np.empty_like(pixels)
                alpha[0].pixels.foreach_get(mask.ravel())
                pixels[:,:,3]=mask[:,:,0]
                page=bpy.data.images.new('Cutout',width=img.size[0],height=img.size[1],alpha=True,float_buffer=True)
                page.alpha_mode='STRAIGHT'
                page.pixels.foreach_set(pixels.ravel())
                page.update()
                page.file_format='PNG'
                page.save(filepath=str(path))
                bpy.data.images.remove(page)
            elif img.packed_file and bytes(img.packed_file.data[:4])==b'\x89PNG':
                path.write_bytes(img.packed_file.data)
            else:
                pixels=source_pixels(img)
                page=bpy.data.images.new('Colour',width=img.size[0],height=img.size[1],alpha=False,float_buffer=True)
                page.pixels.foreach_set(pixels.ravel())
                page.update()
                page.file_format='PNG'
                page.save(filepath=str(path))
                bpy.data.images.remove(page)
        value=dict(texture=name,color=(1.,1.,1.,1.),cut=cut)
    cache[mat.name]=value
    return value


def uv_coords(m,mat):
    if mat.name.startswith('tree_small_02_branches'):
        name='UV_map_01'
    else:
        name='UVMap'
    layer=m.attributes.get(name)
    if not layer:
        return np.zeros((len(m.loops),2),'f')
    width=3 if layer.data_type=='FLOAT_VECTOR' else 2
    return array(layer.data,'vector',width,'f')[:,:2]


def geometry():
    bpy.ops.wm.open_mainfile(filepath=str(SOURCE))
    scene=bpy.context.scene
    plants={o for c in bpy.data.collections if c.name.startswith(('06 |','06b |')) for o in c.objects}
    groups=defaultdict(list)
    records=[]
    mapping=np.array([[1.,0.,0.,0.],[0.,0.,1.,0.],[0.,-1.,0.,0.],[0.,0.,0.,1.]])
    for o in sorted(scene.objects,key=lambda a:a.name):
        if o.type!='MESH' or ('tree_id' not in o and o not in plants):
            continue
        x,y,z=o.matrix_world.translation
        if not (-256<=x<256 and -256<=y<256):
            continue
        m=o.data
        tree='tree_id' in o
        category=('tree' if tree else 'shrub' if m.name.startswith(('Shrub |','Planting | shrub_02'))
                  else 'stone' if 'rock_' in m.name else 'herb')
        uid=str(o.get('tree_id',''))
        transform=mapping@np.array(o.matrix_world)@mapping.T
        groups[m].append((transform[:3].reshape(-1),uid,category))
        if tree:
            records.append((uid,o.get('taxa',''),m.name,x,y,z))
    print('Selected',len(records),'trees and',sum(map(len,groups.values()))-len(records),'plants/rocks',flush=True)
    (DEST/'IDs.json').write_text(json.dumps(records,ensure_ascii=False),encoding='utf8')
    # Catalogue the original instances before creating any temporary decimation objects.
    rng=np.random.default_rng(277)
    cache={}
    manifest=[]
    stream=(DEST/'plants.bin').open('wb')
    def pack(data,kind='f'):
        raw=np.ascontiguousarray(data,dtype=kind).tobytes()
        ref=(stream.tell(),len(raw))
        stream.write(raw)
        return ref
    def godot(a):
        return a[:,[0,2,1]]*np.array([1.,1.,-1.])
    for m in sorted(groups,key=lambda item:item.name):
        rows=groups[m]
        kind=rows[0][2]
        xyz=coords(m)
        normals=array(m.vertices,'normal',3,'f')
        slots=array(m.loop_triangles,'material_index',1)
        tri=array(m.loop_triangles,'vertices',3)
        loops=array(m.loop_triangles,'loops',3)
        models=[]
        red=np.array([uid in CARMINE for _,uid,_ in rows])
        entry=dict(name=m.name,kind=kind,transform=pack(np.array([v for v,uid,_ in rows])),
                   maples=np.flatnonzero(red).tolist(),surfaces=models)
        if kind in ('tree','shrub'):
            entry['size']=sheet_size(xyz)
            entry['sheet']=sheet_name(m)
        for i,mat in enumerate(m.materials):
            current=slots==i
            if not current.any():
                continue
            f=tri[current]
            uv=uv_coords(m,mat)[loops[current]]
            matdef=texture(mat,cache)
            if kind=='tree' and matdef['cut']:
                limit=7600 if 'jacaranda' in m.name else 5500 if 'tree_small' in m.name else 4200
                verts,norm,tex,indices=cards(xyz,f,uv,limit,rng)
            elif kind=='tree':
                trunk='trunk' in mat.name
                target=5900 if trunk else 4300
                if 'dead' in mat.name:
                    target=800
                if len(f)>85000 and not trunk:
                    tags=islands(f)
                    counts=np.bincount(tags)
                    order=counts.argsort()[::-1]
                    use=order[:np.searchsorted(np.cumsum(counts[order]),63000)+1]
                    take=np.isin(tags,use)
                    f,uv=f[take],uv[take]
                if len(f)>target*1.2:
                    verts,norm,tex,indices=simplify(xyz,f,uv,target)
                else:
                    verts,norm,tex,indices=indexed(xyz,normals,f,uv)
            else:
                verts,norm,tex,indices=indexed(xyz,normals,f,uv)
            if not len(indices):
                continue
            tex=tex.copy()
            tex[:,1]=1.-tex[:,1]
            models.append(dict(vertices=pack(godot(verts)),normals=pack(godot(norm)),
                               uv=pack(tex),indices=pack(indices[:,[0,2,1]],'i'),material=matdef))
        manifest.append(entry)
        print(m.name,kind,len(rows),sum(s['indices'][1]//12 for s in models),'triangles',flush=True)
    stream.close()
    (DEST/'plants.json').write_text(json.dumps(manifest,separators=(',',':')),encoding='utf8')


if __name__=='__main__':
    if '--geometry' not in sys.argv:
        sheets()
    if '--canopies' not in sys.argv:
        geometry()

