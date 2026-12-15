"""Read-only checks on the saved, packaged Blender garden scene."""
import bpy,json,numpy as np,sys
from pathlib import Path
from mathutils import Vector
base=Path(__file__).resolve().parents[1]
s=bpy.context.scene
assert s.unit_settings.scale_length==1 and s.unit_settings.system=='METRIC'
assert s.camera.name=='Reference'
o=bpy.data.objects['EPSG 32610 · Garden frame']
assert np.linalg.norm(np.array(o.location)-[10.44009164,55.54872128,0])<.00001
images=[i for i in bpy.data.images if i.source=='FILE' and i.users]
unpacked=[i.name for i in images if not i.packed_file]
print('File sources',len(images),'unpacked',unpacked,flush=True)
assert not unpacked
geo={}
for prefix in ['03 |','04 |','05 |']:
    c=next(c for c in s.collection.children if c.name.startswith(prefix))
    objects=[obj for obj in c.objects if obj.type=='MESH']
    lo=min((obj.matrix_world@Vector(v)).z for obj in objects for v in obj.bound_box)
    hi=max((obj.matrix_world@Vector(v)).z for obj in objects for v in obj.bound_box)
    geo[c.name]={'objects':len(objects),'mesh_z_min':round(lo,4),'mesh_z_max':round(hi,4)}
    print(c.name,geo[c.name],flush=True)
    for obj in objects:
        assert obj.data.uv_layers and len(obj.data.materials)>0
        assert np.all(np.isfinite(obj.matrix_world))
        me=obj.data.copy()
        assert not me.validate(verbose=False),obj.name
        bpy.data.meshes.remove(me)
    if prefix=='03 |':assert abs(hi-120.144)<.002
    if prefix=='04 |':assert abs(hi-112.182)<.02
trees=[ob for ob in s.objects if 'tree_id' in ob]
rows=json.loads((base/'Build/Garden/Trees.json').read_text(encoding='utf8'))
assert len(trees)==len(rows)==325
for t in rows:
    tree=bpy.data.objects['VEG_Tree_'+str(t['id'])]
    assert np.linalg.norm(np.array(tree.location)-[t['x'],t['y'],t['z']])<.0001
cam=[ob.name for ob in s.objects if ob.type=='CAMERA']
assert not bpy.data.libraries
report={'filename':Path(bpy.data.filepath).name,'blender':bpy.app.version_string,'unit_m':s.unit_settings.scale_length,'camera':s.camera.name,'views':sorted(cam),'collections':{c.name:len(c.objects) for c in s.collection.children},'geography':geo,'packed_images':len(images),'unpacked':unpacked,'libraries':len(bpy.data.libraries),'tree_placements':len(trees),'shared_tree_meshes':len(set(t.data.name for t in trees)),'scene_objects':len(s.objects),'mesh_data':len(bpy.data.meshes),'source_polygons_in_unique_meshes':sum(len(m.polygons) for m in bpy.data.meshes)}
out=base/'Documentation/Previews/v003';out.mkdir(exist_ok=True,parents=True)
(out/'Validation.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
print('Saved scene verification passed',flush=True)
