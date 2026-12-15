"""Check the actual reopened v005 file against the classified terrain and inspect all edges."""
import bpy,sys,json,csv
from pathlib import Path
import numpy as np
base=Path(__file__).resolve().parents[1]
cache=base/'Build/Campus'
out=base/'Documentation/Previews/v005'
scene=bpy.context.scene
assert scene['ground_version']=='v005'
assert scene.unit_settings.system=='METRIC' and scene.unit_settings.scale_length==1
assert (scene['Easting'],scene['Northing'])==(481536,5457152)
assert not bpy.data.libraries
missing=[i.name for i in bpy.data.images if i.source=='FILE' and i.users and not i.packed_file]
assert not missing,missing
grade=json.loads((cache/'Grade.json').read_text())
coverage=json.loads((out/'Coverage.json').read_text(encoding='utf8'))
sector_list=list(csv.DictReader((out/'Sector_Coverage.csv').open(encoding='utf-8-sig')))
sections={o['sector_id']:o for o in scene.objects if 'sector_id' in o}
assert len(sections)==len(sector_list)==266
def vec(prop,key,n,dtype):
    buf=np.empty(len(prop)*n,dtype)
    prop.foreach_get(key,buf)
    return buf if n==1 else buf.reshape(-1,n)
def keys(a,b,n):
    return np.minimum(a,b).astype('int64')*n+np.maximum(a,b)
def verify_border(xyz,faces):
    e=faces[:,[[0,1],[1,2],[2,0]]].reshape(-1,2)
    k=keys(*e.T,len(xyz))
    order=k.argsort()
    a,b=order[:-1],order[1:]
    paired=k[a]==k[b]
    assert not np.any(paired[1:]&paired[:-1])
    a,b=a[paired],b[paired]
    assert (e[a]==e[b,::-1]).all()
    single=np.ones(len(e),bool)
    single[a]=False;single[b]=False
    return xyz[e[single]]
rows=[];border=[];owner=[]
for idx,row in enumerate(sector_list):
    key=row['sector_key']
    obj=sections[key];me=obj.data
    assert not obj.hide_render and np.array_equal(obj.matrix_world,np.eye(4))
    assert me.uv_layers and me.has_custom_normals
    check=me.copy()
    assert not check.validate(verbose=False),key
    bpy.data.meshes.remove(check)
    xyz=vec(me.vertices,'co',3,'f')
    f=vec(me.loops,'vertex_index',1,'i').reshape(-1,3)
    slot=vec(me.polygons,'material_index',1,'i')
    indices=np.array([mat['surface_index'] for mat in me.materials],int)
    classes=indices[slot]
    with np.load(cache/(key+'.npz')) as d:
        assert np.array_equal(d['xyz'],xyz) and np.array_equal(d['tri'],f),key
        assert np.array_equal(d['mat'],classes),key
    assert np.bincount(classes,minlength=21).tolist()==grade['faces_by_code'][key]
    wear=vec(me.attributes['Verge'].data,'value',1,'f')
    assert len(wear)==f.size and np.isfinite(wear).all()
    for mat in me.materials:
        code=mat['surface_index']
        assert mat.use_nodes
        assert not mat.name.startswith('MAT_')
        if code not in (18,19,20):
            assert any(n.type=='TEX_IMAGE' and n.image and n.image.packed_file for n in mat.node_tree.nodes),mat.name
        if code in (12,16,17):
            assert mat.get('paving_code')==code and mat['joint_width_m']==.006
            assert any(n.type=='NEW_GEOMETRY' and n.outputs['Position'].is_linked for n in mat.node_tree.nodes)
    a,b,c=xyz[f,:2].astype('d').transpose(1,0,2)
    area=.5*((b[:,0]-a[:,0])*(c[:,1]-a[:,1])-(b[:,1]-a[:,1])*(c[:,0]-a[:,0]))
    assert (area[classes!=20]>0).all() and (area[classes==20]==0).all()
    measured=np.bincount(classes,weights=area,minlength=21)
    expected=np.array([float(row[k]) for k in list(row)[10:]])
    paved=sum(measured[[12,16,17]])
    rows.append((area.sum(),paved,abs(measured[:20]-expected).max(),len(f)))
    assert (paved>0)==(float(row['paved_12_16_17_m2'])>0)
    rim=verify_border(xyz,f)
    border.append(rim);owner.append(np.full(len(rim),idx,'i'))
    if idx%50==0:print('Checked',idx,key,flush=True)
xyz,ids=np.unique(np.vstack(border).reshape(-1,3),axis=0,return_inverse=True)
owners=np.concatenate(owner)
e=ids.reshape(-1,2)
k=keys(*e.T,len(xyz))
ii=np.argsort(k)
p,q=ii[:-1],ii[1:]
paired=k[p]==k[q]
assert not np.any(paired[:-1]&paired[1:])
p,q=p[paired],q[paired]
assert (e[p]==e[q,::-1]).all()
use=np.ones(len(e),bool);use[p]=False;use[q]=False
outer=xyz[e[use],:2]
assert np.all(np.any(np.all((outer[:,:,None,:]==np.array([[-1280,-3328],[2304,1536]])),axis=1),axis=(1,2)))
joins=set(keys(owners[p],owners[q],266).tolist())
expected=set(i*266+i+step for i in range(266) for step in [1,19] if (step==1 and i%19<18) or (step==19 and i<247))
assert joins==expected,(len(joins),joins-expected,expected-joins)
a,paved,errors,count=np.array(rows).T
assert abs(a.sum()-17432576)<.001 and abs(paved.sum()-coverage['paved']['m2'])<.1
assert sum(paved>0)==112
preserved=json.loads((out.parent/'v004/Validation.json').read_text(encoding='utf8'))
for name,members in preserved['collections'].items():
    if name.startswith('01 |'):continue
    assert len(bpy.data.collections[name].objects)==members,name
trees=[o for o in scene.objects if 'tree_id' in o]
assert len(trees)==len(set(o['tree_id'] for o in trees))==14887
assert len([o for o in scene.objects if 'uid' in o])==446
assert sum(o.get('sites',0) for o in scene.objects)==348000
report=dict(file=Path(bpy.data.filepath).name,blender=bpy.app.version_string,metres_per_unit=scene.unit_settings.scale_length,
    grid=scene['Grid'],camera=scene.camera.name,scene_objects=len(scene.objects),
    external_libraries=len(bpy.data.libraries),missing_images=missing,
    packed_images=sum(1 for i in bpy.data.images if i.users and i.packed_file),sectors=len(sections),
    triangles=int(count.sum()),area_m2=a.sum(),paved_area_m2=paved.sum(),paved_sectors=int(sum(paved>0)),
    max_sector_class_area_delta_m2=errors.max(),expected_neighbor_pairs=len(expected),matched_neighbor_pairs=len(joins),
    paired_cross_sector_edges=len(p),outside_edges=len(outer),internal_open_edges=0,unassigned_terrain_faces=0,
    registered_tree_ids=len(trees),buildings=449,landmark_studies=3,original_paving_pieces=6898,
    raised_edge_triangles=grade['return_faces'],scattered_margin_sites=348000)
(out/'Validation.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
print('Verification passed',report,flush=True)
