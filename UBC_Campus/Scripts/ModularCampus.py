"""Build the modular edition in an isolated Blender 4.5 background process.
Run against Blender/UBC_Buildings.blend. Never save changes over the source.
"""
from pathlib import Path
from collections import defaultdict
import bpy, numpy as np
import json, sys, hashlib, re
ROOT=Path(__file__).resolve().parents[1]
B=ROOT/'Blender'
DEST=B/'Modular'
bank=bpy.data.scenes.get('UBC | Buildings')
site=bpy.data.scenes.get('UBC Vancouver | Street Props')

def digest(m):
    h=hashlib.blake2b(digest_size=16)
    def read(items,attr,width,dtype):
        if len(items):
            arr=np.empty(len(items)*width,dtype=dtype)
            items.foreach_get(attr,arr)
            h.update(arr)
    read(m.vertices,'co',3,'f')
    read(m.loops,'vertex_index',1,'i')
    read(m.polygons,'loop_start',1,'i')
    read(m.polygons,'material_index',1,'i')
    read(m.polygons,'use_smooth',1,'?')
    for a in m.uv_layers:read(a.data,'uv',2,'f')
    for a in m.color_attributes:read(a.data,'color',4,'f')
    if m.has_custom_normals:read(m.corner_normals,'vector',3,'f')
    return h.hexdigest()

def bookstore():
    label='BOOK | VBL10065'
    cfg=json.loads((B/'Modules/Replacements.json').read_bytes())
    name,bounds=cfg['objects'][label]
    ob=bank.objects[label]
    if 'flight_bounds' in ob:return
    originals={mat.name:mat for mat in ob.data.materials if mat}
    with bpy.data.libraries.load(str(B/'Modules/BookstoreSurvey.blend'),link=False) as (_,dst):
        dst.meshes=[name]
    mesh=dst.meshes[0]
    for idx,mat in cfg['materials'][label].items():mesh.materials[int(idx)]=originals[mat]
    assert all(mesh.materials)
    ob.data=mesh
    ob['flight_bounds']=bounds
    print('Street survey',label,len(mesh.polygons),flush=True)

def prepare_source():
    assert bpy.app.background and Path(bpy.data.filepath).resolve()==B/'UBC_Buildings.blend'
    assert len(site.objects)==44735 and len(bank.objects)==434
    bookstore()

# Each local mesh keeps lightweight swatches for standalone editing.
# The full assembly restores its real scene-driven shaders on the Object slots.
def export_group(path,items):
    if path.exists():raise FileExistsError(path)
    path.parent.mkdir(parents=True,exist_ok=True)
    scene=bpy.data.scenes.new('Edit '+path.stem)
    scene.unit_settings.system='METRIC'
    scene.display.shading.color_type='MATERIAL'
    edits=[scene]
    previews={}
    entries=[]
    for name,source in items:
        m=source.copy()
        edits.append(m)
        m.name=name
        for i,mat in enumerate(list(source.materials)):
            if not mat:continue
            if mat not in previews:
                proxy=bpy.data.materials.new('View '+mat.name)
                proxy.diffuse_color=mat.diffuse_color
                proxy.metallic=mat.metallic
                proxy.roughness=mat.roughness
                proxy['source_material']=mat.name
                previews[mat]=proxy
            m.materials[i]=previews[mat]
        view=bpy.data.objects.new('Edit '+name,m)
        view['source_mesh']=source.name
        scene.collection.objects.link(view)
        edits.append(view)
        entries.append(dict(source=source.name,mesh=m.name,faces=len(source.polygons),verts=len(source.vertices),slots=len(source.materials),checksum=digest(source)))
    bpy.data.libraries.write(str(path),{scene},compress=True,fake_user=True)
    result=dict(path=path.relative_to(DEST).as_posix(),size=path.stat().st_size,items=entries)
    return result,edits+list(previews.values())

def export_buildings():
    rows=[]
    cleanup=[]
    byid=sorted(bank.objects,key=lambda o:o['uid'])
    for i,ob in enumerate(byid):
        uid=str(ob['uid'])
        code=re.sub('[^A-Za-z0-9_-]+','_',ob['code']).strip('_') or 'Building'
        fname=f'{code}_{uid}'
        assert re.fullmatch('[a-zA-Z0-9_-]+',fname)
        result,edits=export_group(DEST/'Buildings'/(fname+'.blend'),[('Shell '+uid,ob.data)])
        cleanup+=edits
        result.update(uid=uid,code=ob['code'],name=ob['building_name'],object=ob.name,transform=[list(r) for r in ob.matrix_world])
        rows.append(result)
        if len(cleanup)>2000 or i==len(byid)-1:
            bpy.data.batch_remove(ids=cleanup)
            cleanup=[]
        assert result['size']<50_000_000,result
        if i%25==0:print('Wrote',i+1,round(sum(r['size'] for r in rows)/1e6,1),'MB',flush=True)
    (DEST/'Buildings.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
    print('Building files',len(rows),sum(r['size'] for r in rows),flush=True)
    return rows


def site_category(m):
    text=m.name.casefold()
    if text.startswith('env_sec_'):return 'Ground'
    if any(x in text for x in ('tree','canopy','oak ','maple ','fir ','cypress','cedar ','branch','pine ','cherry','jacaranda','woodland')):return 'Trees'
    if any(x in text for x in ('foliage','plant','flower','shrub','hedge','garden','border','fern','rose','grass','wild','lawn','grasses','sedge','iris','rush','shrub','daisy','meadow','green','bed ','tuft','leaf ','leaves','vine','understory')):return 'Planting'
    if any(x in text for x in ('plaza','path','road','walk','pav','slab','curb','kerb','street','cross','asphalt','lane','drive','parking','verge','mall')):return 'Paving'
    return 'Details'

def export_site():
    separate={o.data for o in bank.objects}
    uses=defaultdict(list)
    for ob in site.objects:
        if ob.type=='MESH':uses[ob.data].append(ob)
    buckets=defaultdict(list)
    for m,objs in uses.items():
        if m in separate or m.shape_keys or m.animation_data or len(m.loops)<500:continue
        buckets[site_category(m)].append(m)
    def mesh_id(m):
        return m.name+'@'+(m.library.name if m.library else 'base')
    groups=[]
    for key,meshes in sorted(buckets.items()):
        count=0
        weight=0
        for m in sorted(meshes,key=mesh_id):
            w=len(m.loops)+.9*len(m.vertices)
            if not weight or weight+w>1_650_000 or len(groups[-1][1])>=75:
                count+=1
                groups.append((f'{key}_{count:03}',[]))
                weight=0
            groups[-1][1].append(('Site '+hashlib.sha256(mesh_id(m).encode()).hexdigest()[:20],m))
            weight+=w
    print('Site packs',len(groups),flush=True)
    result=[]
    cleanup=[]
    for i,(label,items) in enumerate(groups):
        file=DEST/'Site'/(label+'.blend')
        row,extra=export_group(file,items)
        cleanup+=extra
        for a,(_,mesh) in zip(row['items'],items):
            primary=uses[mesh][0]
            a['source']=mesh_id(mesh)
            a['anchor']=primary.name
            a['data_name']=mesh.name
            a['transform']=[list(r) for r in primary.matrix_world]
            a['instances']=len(uses[mesh])
        result.append(row)
        if row['size']>48_000_000: print('Large',row['path'],row['size'],flush=True)
        if len(cleanup)>1200 or i==len(groups)-1:
            bpy.data.batch_remove(ids=cleanup)
            cleanup=[]
        if i%10==0:print('Site',label,i+1,round(sum(r['size'] for r in result)/1e6,1),'MB',flush=True)
    (DEST/'Site.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
    return result


def catalogue(filename,scene):
    with bpy.data.libraries.load(str(DEST/filename),link=True) as (_,out):
        out.scenes=[scene]
    libscene=out.scenes[0]
    assert libscene and not libscene.is_missing
    data={o['source_mesh']:o.data for o in libscene.objects}
    assert len(data)==len(libscene.objects) and all(m and not m.is_missing for m in data.values())
    print('Catalogue',filename,len(data),flush=True)
    return data

def bind(o,mesh):
    mats=[sl.material for sl in o.material_slots]
    assert len(mats)==len(mesh.materials),(o.name,len(mats),len(mesh.materials))
    o.data=mesh
    for sl,mat in zip(o.material_slots,mats):
        sl.link='OBJECT'
        sl.material=mat
    assert [sl.material for sl in o.material_slots]==mats,o.name

def connect_buildings():
    group=catalogue('Architecture.blend','UBC | Modular architecture')
    info=json.loads((DEST/'Buildings.json').read_bytes())
    objects={o['uid']:o for o in bank.objects}
    assert len(group)==len(objects)==len(info)
    for row in info:
        o=objects[row['uid']]
        bind(o,group[row['items'][0]['source']])
    print('Bound all buildings',len(objects),flush=True)


def connect_site():
    group=catalogue('Site.blend','UBC | Site geometry')
    set_bank=set(bank.objects)
    tasks={}
    for ob in site.objects:
        if ob.type!='MESH' or ob in set_bank:continue
        mesh=ob.data
        key=mesh.name+'@'+(mesh.library.name if mesh.library else 'base')
        if key in group:
            tasks[ob]=group[key]
    assert set(tasks.values())==set(group.values())
    print('Target placements',len(tasks),flush=True)
    # Only the owner of a linked mesh needs local material overrides.
    # Copy a linked object once, preserving its original transform and parent.
    replace={}
    used=set(site.objects)
    for i,(orig,mesh) in enumerate(tasks.items()):
        if orig.library:
            copy=orig.copy()
            replace[orig]=copy
        else:copy=orig
        bind(copy,mesh)
        if i%5000==0:print('Bound site',i,flush=True)
    for old,new in replace.items():
        if old.parent in replace:
            new.parent=replace[old.parent]
    converted={}
    def change(c):
        if c in converted:return converted[c]
        children=[(child,change(child)) for child in c.children]
        children=[(old,new) for old,new in children if old!=new]
        swaps=[ob for ob in c.objects if ob in replace]
        target=c.copy() if (children or swaps) and c.library else c
        converted[c]=target
        for old,new in children:
            target.children.unlink(old)
            target.children.link(new)
        for ob in swaps:
            target.objects.unlink(ob)
            target.objects.link(replace[ob])
        if len(swaps)>300:print('Collection',target.name,len(swaps),flush=True)
        return target
    change(site.collection)
    assert set(site.objects)=={replace.get(ob,ob) for ob in used}
    print('Connected site',len(tasks),len(replace),len(site.objects),flush=True)


def save_assembly():
    # Store only the two production scenes. The index scenes are for discovery
    # and their loose editing objects must never enter the campus.
    # Blender 4.5 writes indirect library paths relative to the source directory.
    dest=B/'UBC_Modular.blend'
    if dest.exists():raise FileExistsError(dest)
    site['modular_campus']=True
    bank['modular_campus']=True
    assert len(site.objects)==44735 and set(bank.objects)<=set(site.objects)
    assert all(o.data.library and o.data.library.name.endswith('.blend') for o in bank.objects)
    bpy.context.view_layer.update()
    bpy.data.libraries.write(str(dest),{site,bank},compress=True,path_remap='RELATIVE_ALL')
    print('Saved',dest,dest.stat().st_size,flush=True)

if __name__=='__main__':
    prepare_source()
    mode=sys.argv[-1]
    if mode=='--buildings':export_buildings()
    elif mode=='--site':export_site()
    elif mode=='--assemble':
        connect_buildings()
        connect_site()
        save_assembly()
    else:raise ValueError('Expected --buildings, --site or --assemble')
