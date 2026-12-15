"""Read-only Blender 4.5 checks on the reopened v004 exterior study."""
from pathlib import Path
import bpy, json, math, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
base=Path(__file__).resolve().parents[1]
scene=bpy.context.scene
bpy.context.view_layer.update()
out=base/'Documentation/Previews/v004'
previous=json.loads((out.parent/'v003/Validation.json').read_text(encoding='utf8'))
def layer(prefix):
    return next(c for c in scene.collection.children if c.name.startswith(prefix+' |'))
def verify_mesh(o):
    m=o.data.copy()
    try:
        assert not m.validate(verbose=False),o.name
        co=np.empty(3*len(m.vertices),'f')
        m.vertices.foreach_get('co',co)
        assert np.isfinite(co).all() and np.isfinite(o.matrix_world).all(),o.name
    finally:
        bpy.data.meshes.remove(m)
def bvh(objects):
    vertices,polys=[],[]
    for obj in objects:
        start=len(vertices)
        vertices.extend(obj.matrix_local@p.co for p in obj.data.vertices)
        polys.extend(tuple(start+j for j in poly.vertices) for poly in obj.data.polygons)
    return BVHTree.FromPolygons(vertices,polys)
assert scene['ground_version']=='v004' and scene.camera.name=='Flight'
assert not bpy.data.libraries
assert scene.unit_settings.scale_length==1 and scene.unit_settings.system=='METRIC'
root=next(o for o in scene.objects if 'utm_east' in o)
assert abs(root.rotation_euler.z-math.radians(28))<.00001
assert np.linalg.norm(np.array(root.location)-[10.44009164,55.54872128,0])<.00001
assert (root['utm_east'],root['utm_north'])==(481536.,5457152.)
images=[i for i in bpy.data.images if i.source=='FILE' and i.users]
missing=[i.name for i in images if not i.packed_file]
assert not missing,missing
for name in ['Garden | Walking margins','Lawn | Boundary wear']:
    img=bpy.data.images[name]
    assert img.packed_file and tuple(img.size)==(3328,1728),name
geo={}
for prefix in ['03','04','05']:
    layer_obj=layer(prefix)
    objs=list(layer_obj.objects)
    z=[(obj.matrix_world@Vector(v)).z for obj in objs for v in obj.bound_box]
    geo[layer_obj.name]=dict(objects=len(objs),mesh_z_min=round(min(z),4),mesh_z_max=round(max(z),4))
    for obj in objs:
        assert obj.data.uv_layers and obj.data.materials
        verify_mesh(obj)
assert geo==previous['geography'],geo
rows=json.loads((base/'Build/Garden/Trees.json').read_text(encoding='utf8'))
assert len([o for o in scene.objects if 'tree_id' in o])==len(rows)==325
for t in rows:
    tree=bpy.data.objects['VEG_Tree_'+str(t['id'])]
    assert np.linalg.norm(np.array(tree.location)-[t['x'],t['y'],t['z']])<.0001
checked={}
for prefix in ['01','07','08','11','12','13']:
    for o in layer(prefix).objects:
        assert o.parent==root
        verify_mesh(o)
        checked[o.name]=len(o.data.polygons)
print('Geometry passed',checked,flush=True)
assert 'Early leaf fall' not in scene.objects and 'Bowl | stone stair flights' not in scene.objects
patches=bpy.data.objects['Lawn | Mown fescue']
grass=dict(patches=len(patches.data.vertices),instanced_blades=patches['blade_count'],
           short_stems=checked['Lawn | Short blades at margin'])
assert grass['patches']*136==grass['instanced_blades'] and patches.modifiers[0].node_group
leaves={o.name:{'leaves':o['leaf_count'],'triangles':len(o.data.loop_triangles)} for o in layer('07').objects}
paving={o.name:dict(units=o['field_units']+o['border_units'],footprint_m2=o['surface_m2']) for o in layer('13').objects}
assert sum(p['units'] for p in paving.values())==6898
site=np.load(base/'Build/Ground/Site.npz')
edges=np.load(base/'Build/Ground/Edge.npz')
ground=layer('01').objects[0]
assert len(ground.data.polygons)==len(site['tri'])
count=[o['riser_count'] for o in layer('11').objects if 'riser_count' in o]
assert sum(count)==27 and sorted(count)==[5,7,7,8]
mesh=bvh([o for o in layer('11').objects if 'riser_count' in o])
under,errors=[],[]
for (a,b,z,run),((p0,n0),(p1,n1)) in zip(site['steps'],site['cross']):
    for u in [-.56,.04,.56]:
        xy=.5*(p0+p1+u*(n0+n1))
        eye=(*xy,125.)
        down=(0.,0.,-1.)
        hit=mesh.ray_cast(eye,down)[0]
        ok,below,_,_=ground.ray_cast(eye,down,distance=100.)
        assert ok and hit is not None,xy
        under.append(hit.z-below.z)
        errors.append(abs(hit.z-z))
print('Treads',len(errors),min(under),max(errors),flush=True)
assert len(errors)==81 and min(under)>.018 and max(errors)<.001
report=dict(filename=Path(bpy.data.filepath).name,blender=bpy.app.version_string,unit_m=1,
    camera=scene.camera.name,views=sorted(o.name for o in scene.objects if o.type=='CAMERA'),
    collections={c.name:len(c.objects) for c in scene.collection.children},geography=geo,
    tree_placements=len(rows),packed_images=sum(1 for i in bpy.data.images if i.users and i.packed_file),
    unpacked=missing,libraries=len(bpy.data.libraries),scene_objects=len(scene.objects),
    verified_mesh_face_counts=checked,grass=grass,litter=leaves,paving=paving,
    edge_sites={name:len(edges[name]) for name in ['crumb','trail','grass','weed']},
    risers=sum(count),tread_samples=len(errors),max_tread_error_mm=round(max(errors)*1000,4),
    min_clearance_over_grade_mm=round(min(under)*1000,4),width_m=2*site['width'].item(),
    centreline_m=round(float(site['q'][-1]),3))
out.mkdir(exist_ok=True,parents=True)
(out/'Validation.json').write_text(json.dumps(report,indent=2,ensure_ascii=False),encoding='utf8')
print('Verified saved v004',report['packed_images'],grass,leaves,flush=True)
