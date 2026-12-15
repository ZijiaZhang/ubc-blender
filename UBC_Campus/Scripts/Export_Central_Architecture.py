"""Export only the central v005 exterior study using headless Blender 4.5.

Read the packed v005 file, evaluate modifier stacks and preserve every object pivot.
The temporary export copies are never saved back to the Blender source. GLB carries
geometry and stable surface labels. A JSON manifest describes the PBR finishes and
external textures. Collision uses the exact lower-resolution source solids.
"""
import bpy
import hashlib
import json
import struct
import re
from collections import Counter
from pathlib import Path
import numpy as np

BASE=Path(__file__).resolve().parents[1]
OUT=BASE/'Exports'/'Central'/'v005'/'Architecture'
STUDY=('02','02b','03','04','05','11')
WATER={'Garden | Pond','Garden | Water spray'}
SCALE={'concrete_wall_008':2048,'stone_brick_wall_001':2048,'gravel_concrete_02':2048}
SCANS={
    'concrete_wall_008':(1.47,1.56,1.94),'concrete_wall_007':(1.03,1.11,1.36),
    'gravel_concrete_02':(.95,1.,1.12),'fine_grained_wood':(.71,.66,.57)}
TINT={'Riser 0':(.84,.85,.885),'Riser 1':(.92,.94,.99),'Riser 2':(.81,.829,.88),
      'Riser 3':(.96,.958,.955),'Side stone':(.67,.698,.729),
      'Hand-dressed nosing':(.95,.97,.965),'Retaining base':(.323,.335,.328)}

def triples(a):
    return [round(float(x),7) for x in a[:3]]

def describe(m,images):
    bs=m.node_tree.nodes.get('Principled BSDF')
    def scalar(name):return round(float(bs.inputs[name].default_value),6)
    store={'name':m.name,'base':triples(bs.inputs['Base Color'].default_value),
        'rough':scalar('Roughness'),'metal':scalar('Metallic'),
        'emission':triples(bs.inputs['Emission Color'].default_value),'strength':scalar('Emission Strength'),
        'tile':float(m.get('metres_per_tile',1.0)),'kind':'finish','scan':'','tint':[1.,1.,1.],
        'saturation':1.,'gain':1.,'normal_strength':.6}
    label=m.name.split(' | ')[-1]
    for n in m.node_tree.nodes:
        if n.type=='NORMAL_MAP':store['normal_strength']=round(float(n.inputs['Strength'].default_value),5)
        elif n.type=='HUE_SAT':
            store['saturation']=round(float(n.inputs['Saturation'].default_value),5)
            store['gain']=round(float(n.inputs['Value'].default_value),5)
        elif n.type=='TEX_IMAGE':
            im=n.image
            if ' ' in im.name:slug,role=im.name.rsplit(' ',1)
            else:
                slug,role=re.match(r'(.+)_(diff|rough|nor_gl)_\dk\.jpg$',im.name).groups()
            role={'Diffuse':'base','diff':'base','nor_gl':'normal','Rough':'rough','rough':'rough'}[role]
            assert im.packed_file and (not store['scan'] or store['scan']==slug)
            images.setdefault(slug,{})[role]=im
            store['scan']=slug
    if store['scan']:
        store['kind']='masonry'
        store['tint']=triples(np.array(SCANS.get(store['scan'],(1,1,1)))*np.array(TINT.get(label,(1,1,1))))
    if m.name.startswith('CLCK |'):store['kind']='tower'
    elif m.name.startswith('IBLC |') and store['scan']:store['kind']='barber'
    elif label=='Pond':store['kind']='water'
    elif label=='Water spray':store['kind']='spray'
    elif label.startswith('Glass') or 'Solar_glazing' in label or label in ('Blind','Spandrel'):store['kind']='glass'
    elif label=='GreenPatina':store['kind']='patina'
    elif label in ('Cedar','Oak') or 'Cedar_' in label or 'Glulam' in label or 'Soffit_' in label:store['kind']='wood'
    elif 'copper' in label.lower():store['kind']='copper'
    return store

def texture_set(images):
    # Keep source colour profiles in Blender. Resize copies only for runtime and
    # let Godot generate mip chains when the three-map sets are first requested.
    sets={}
    for slug,group in sorted(images.items()):
        assert set(group)=={'base','rough','normal'}
        files={}
        for role,img in sorted(group.items()):
            path=OUT/(slug+'_'+role+'.jpg')
            raw=img.packed_file.data
            assert raw.startswith(b'\xff\xd8')
            key=hashlib.sha256(raw).hexdigest()
            limit={'base':SCALE.get(slug,1024),'rough':512,'normal':1024}[role]
            n=max(img.size)
            # Embedded JPEGs may be reused without any further JPEG loss.
            if n<=limit:path.write_bytes(raw)
            else:
                copy=img.copy()
                copy.scale(*(max(1,round(w*limit/n)) for w in img.size))
                copy.file_format='JPEG'
                copy.filepath_raw=str(path)
                copy.save(quality=96)
                bpy.data.images.remove(copy)
            files[role]=path.name
            files[role+'_source_sha256']=key
        sets[slug]=files
        print('Exported texture set',slug,flush=True)
    return sets

def need_collider(group,obj):
    if group=='03':
        return any(t in obj.name for t in ('Foundation','Lift joints','Service leaf'))
    if group=='04':
        return not any(t in obj.name for t in ('Leaded lights','Tracery','Unitised curtain','Low-e'))
    if group=='05':
        return obj.name not in ('IRSC_Membrane_folds','IRSC_Vent_frames_and_pulls')
    return True

def collision(obj,group):
    if not need_collider(group,obj):return None
    m=obj.data
    m.calc_loop_triangles()
    ids=np.array([tri.vertices[:] for tri in m.loop_triangles
                  if m.materials[tri.material_index].name not in WATER],dtype='i')
    if len(ids)==0:return None
    points=np.empty((len(m.vertices),3),'f')
    m.vertices.foreach_get('co',points.ravel())
    # The raised west stair has 7 mm mortar joints between adjacent slabs.
    # Narrow rays should hit the same tread as a foot capsule. Close only the
    # sub-centimetre gaps between coplanar, adjacent slabs sharing one X interval.
    if 'fan stair and paving' in obj.name or obj.name=='IRSC_North_stairs':
        rows={}
        for face in m.polygons:
            if len(face.vertices)!=4 or face.normal.z<.9999:continue
            rect=points[list(face.vertices)]
            x,y,z=rect.min(0);xx,yy,zz=rect.max(0)
            if abs(z-zz)>1e-5:continue
            rows.setdefault((x,xx,z),[]).append((y,yy))
        seams=[]
        for (x,xx,z),spans in rows.items():
            spans.sort()
            for (_,y),(yy,_) in zip(spans,spans[1:]):
                if not .0001<yy-y<.009:continue
                seams.extend([(x,y,z),(xx,y,z),(xx,yy,z),(x,yy,z)])
        if seams:
            extra=np.arange(len(seams),dtype='i').reshape(-1,4)[:,[0,1,2,0,2,3]].reshape(-1,3)
            ids=np.vstack((ids,extra+len(points)))
            points=np.vstack((points,seams))
    T=np.asarray(obj.matrix_world)
    world=points@T[:3,:3].T+T[:3,3]
    xyz=world[:,[0,2,1]].copy()
    xyz[:,2]*=-1.
    # Static Godot faces are clockwise, with backface collision enabled.
    tris=xyz[ids[:,::-1]]
    area=np.linalg.norm(np.cross(tris[:,1]-tris[:,0],tris[:,2]-tris[:,0]),axis=1)
    tris=tris[area>1.e-8]
    return tris.astype('<f4') if len(tris) else None

def main():
    assert bpy.app.background and Path(bpy.data.filepath).name=='UBC_Phase2_v005.blend'
    OUT.mkdir(parents=True,exist_ok=True)
    scene=bpy.context.scene
    source={c.name.split(' ')[0]:c for c in scene.collection.children if c.name.split(' ')[0] in STUDY}
    assert set(source)==set(STUDY)
    objs=[(key,o) for key in STUDY for o in sorted(source[key].all_objects,key=lambda x:x.name) if o.type=='MESH']
    mats=sorted({m for _,o in objs for m in o.data.materials},key=lambda m:m.name)
    proxies={};desc={};images={}
    for i,m in enumerate(mats):
        key='Surface%03d'%i
        spec=describe(m,images)
        proxy=bpy.data.materials.new(key)
        proxy.diffuse_color=m.diffuse_color
        proxy.metallic=spec['metal'];proxy.roughness=spec['rough']
        proxies[m]=proxy
        desc[key]=spec
    scans=texture_set(images)
    tmp=bpy.data.collections.new('Central runtime export')
    scene.collection.children.link(tmp)
    bpy.ops.object.select_all(action='DESELECT')
    graph=bpy.context.evaluated_depsgraph_get()
    manifest={};bodies=[];count=Counter()
    with (OUT/'Solids.f32').open('wb') as col:
        for i,(group,obj) in enumerate(objs):
            key='Study%03d'%i
            evaluated=obj.evaluated_get(graph)
            me=bpy.data.meshes.new_from_object(evaluated,preserve_all_data_layers=False,depsgraph=graph)
            me.name=key
            for j,m in enumerate(me.materials):me.materials[j]=proxies[m]
            # An independent, unparented export node bakes the Garden frame into
            # its global transform while retaining the modelling origin.
            copy=bpy.data.objects.new(key,me)
            tmp.objects.link(copy)
            copy.matrix_world=obj.matrix_world.copy()
            # Explicit n-gon triangulation allows Blender to generate MikkTSpace
            # tangents even on the beveled tracery, curved doors and bronze pipes.
            tri=copy.modifiers.new('Runtime n-gons','TRIANGULATE')
            tri.min_vertices=5
            tri.ngon_method='BEAUTY'
            tri.keep_custom_normals=True
            copy.select_set(True)
            me.calc_loop_triangles()
            record={'label':obj.name,'collection':group,'triangles':len(me.loop_triangles),
                    'uv_layers':len(me.uv_layers),'modifiers':[m.type for m in obj.modifiers],
                    'materials':[m.name for m in me.materials],
                    'pivot':[float(v) for v in (obj.matrix_world.translation.x,obj.matrix_world.translation.z,-obj.matrix_world.translation.y)]}
            collision_tri=collision(obj,group)
            if collision_tri is not None:
                bodies.append(dict(key=key,offset=col.tell(),triangles=len(collision_tri)))
                col.write(collision_tri.tobytes())
            if 'riser_count' in obj:record['steps']=int(obj['riser_count'])
            manifest[key]=record;count[group]+=1
    bpy.context.view_layer.update()
    glb=OUT/'Studies.glb'
    print('Selected',len(bpy.context.selected_objects),'of',len(objs),'objects',flush=True)
    assert set(bpy.context.selected_objects)==set(tmp.objects)
    result=bpy.ops.export_scene.gltf(filepath=str(glb),use_selection=True,export_format='GLB',
       export_yup=True,export_apply=True,export_animations=False,export_cameras=False,export_lights=False,
       export_materials='EXPORT',export_normals=True,export_tangents=True,export_texcoords=True)
    assert result=={'FINISHED'}
    with glb.open('rb') as fp:
        hdr=struct.unpack('<5I',fp.read(20))
        root=json.loads(fp.read(hdr[3]).decode('utf-8'))
    assert not root.get('images')
    assert {n['name'] for n in root['nodes']}==set(manifest)
    assert {m['name'] for m in root['materials']}==set(desc)
    for n in root['nodes']:
        record=manifest[n['name']]
        mesh=root['meshes'][n['mesh']]
        primitives=mesh['primitives']
        assert all(all(k in p['attributes'] for k in ('TEXCOORD_0','NORMAL','TANGENT')) for p in primitives)
        record['surfaces']=[root['materials'][p['material']]['name'] for p in primitives]
        record['export_triangles']=sum(root['accessors'][p['indices']]['count']//3 for p in primitives)
    stats=dict(objects=len(objs),by_collection=dict(count),material_count=len(desc),pbr_sets=len(scans),
             triangles=sum(o['export_triangles'] for o in manifest.values()),colliders=len(bodies),
             collision_triangles=sum(o['triangles'] for o in bodies),riser_count=sum(o.get('steps',0) for o in manifest.values()))
    out={'source':Path(bpy.data.filepath).name,'axes':'Blender X Z -Y','geometry':glb.name,'objects':manifest,
         'solids':bodies,'materials':desc,'textures':scans,'counts':stats}
    (OUT/'Architecture.json').write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding='utf-8')
    print('Validated',stats,flush=True)

if __name__=='__main__':main()
