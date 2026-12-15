"""Read-only Cycles vertex irradiance for Godot's exact indexed architectural meshes."""
from pathlib import Path
import sys,json,time
from types import SimpleNamespace
import bpy
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
from Garden_Render import BASE,setup

out=BASE/'Exports/Central/v006/Lighting'
meta=json.loads((out/'ArchitectureTargets.json').read_text('utf8'))
s=bpy.context.scene
assert s.get('ground_version')=='v006'
start=time.perf_counter()
setup(s,SimpleNamespace(cpu=False,width=1024,samples=24))
s.cycles.use_adaptive_sampling=False
s.cycles.max_bounces=4
s.cycles.diffuse_bounces=2
s.cycles.glossy_bounces=1
s.cycles.transmission_bounces=2
s.cycles.use_light_tree=False
s.cycles.use_denoising=False

def to_blender(points):
    return np.column_stack((points[:,0],-points[:,2],points[:,1]))

coords=[];norms=[];tris=[];offset=0
with (out/'ArchitectureVertices.bin').open('rb') as fp:
    for rec in meta:
        assert fp.tell()==rec['offset']
        count=rec['vertices']
        p,n=np.fromfile(fp,'<f4',count*6).reshape(2,count,3)
        # Reverse Godot's clockwise winding to reconstruct Blender's CCW loops.
        ids=np.fromfile(fp,'<i4',rec['indices']).reshape(-1,3)[:,::-1]
        assert ids.min()>=0 and ids.max()<count
        coords.append(to_blender(p))
        norms.append(to_blender(n))
        tris.append(ids+offset)
        offset+=count
v=np.concatenate(coords);f=np.concatenate(tris);n=np.concatenate(norms)
n/=np.maximum(1.e-7,np.linalg.norm(n,axis=1,keepdims=True))
def unit(a):
    return a/np.maximum(1.e-12,np.linalg.norm(a,axis=1,keepdims=True))
# Inset 2 mm towards the polygon at a split corner, then raise the receiver
# 1.2 mm clear of the scanned surface. Original objects still cast all shadows.
center=v[f].mean(1)
dest=np.zeros_like(v)
for i in range(3):
    np.add.at(dest,f[:,i],unit(center-v[f[:,i]]))
strength=np.linalg.norm(dest,axis=1,keepdims=True)
step=unit(dest)
v+=.002*step+.0012*n
a,b,c=v[f].transpose(1,0,2)
cosang=(unit(np.cross(b-a,c-a))*n[f].mean(1)).sum(1)
print("Winding percentiles",np.percentile(cosang,[1,25,50,99]),flush=True)
# Tiny triangulation bevels may invert after the inset. Align only the probe.
f[cosang<0]=f[cosang<0,::-1]
me=bpy.data.meshes.new('Architecture | matched receivers')
me.vertices.add(len(v));me.vertices.foreach_set('co',v.ravel())
me.loops.add(f.size);me.loops.foreach_set('vertex_index',f.ravel())
me.polygons.add(len(f));me.polygons.foreach_set('loop_start',np.arange(len(f),dtype='i')*3)
me.polygons.foreach_set('use_smooth',np.ones(len(f),bool))
me.update(calc_edges=True)
me.normals_split_custom_set_from_vertices(n.tolist())
me.update()
color=me.color_attributes.new(name='Diffuse light',type='FLOAT_COLOR',domain='CORNER')
me.color_attributes.active_color=color
mat=bpy.data.materials.new('White diffuse receiver')
mat.use_nodes=True
tree=mat.node_tree
node=tree.nodes.new('ShaderNodeBsdfDiffuse')
node.inputs[0].default_value=(1.,1.,1.,1.)
tree.links.new(node.outputs[0],tree.nodes.get('Material Output').inputs['Surface'])
me.materials.append(mat)
target=bpy.data.objects.new('Architecture | receiver',me)
s.collection.objects.link(target)
target.visible_shadow=False
target.visible_diffuse=False
target.visible_glossy=False
target.visible_transmission=False
for ob in s.objects:
    if ob.type!='MESH' or ob==target:continue
    if ob.name.startswith(('Lawn |','Planting | Fine grass','Margins | Campus','Leaf litter |')):
        ob.hide_render=True
    elif ob.get('tree_id') is not None or ob.name.startswith('BLD_'):
        x,y,z=ob.matrix_world.translation
        if max(abs(x),abs(y))>320:ob.hide_render=True
bpy.ops.object.select_all(action='DESELECT')
target.select_set(True);bpy.context.view_layer.objects.active=target
bpy.context.view_layer.update()
print("Baking Cycles diffuse direct and indirect",len(v),len(f),s.cycles.samples,flush=True)
result=bpy.ops.object.bake(type='DIFFUSE',pass_filter={'DIRECT','INDIRECT'},target='VERTEX_COLORS',use_clear=True,use_selected_to_active=False)
assert 'FINISHED' in result
rgba=np.empty((f.size,4),'f')
me.color_attributes['Diffuse light'].data.foreach_get('color',rgba.ravel())
raw=np.clip(rgba[:,:3],.0,2.)
rgb=np.zeros_like(v)
np.add.at(rgb,f.ravel(),raw)
weights=np.bincount(f.ravel(),minlength=len(v))
rgb/=np.maximum(1,weights[:,None])
print('Baked P0-100',np.percentile(rgb.mean(1),[0,5,25,50,75,95,100]),flush=True)
assert np.isfinite(rgb).all() and np.percentile(rgb,90)>.04
np.savez_compressed(out/'ArchitectureBake.npz',rgb=rgb,normals=n,triangles=f,seconds=time.perf_counter()-start,samples=s.cycles.samples)
print('Saved vertex bake after',time.perf_counter()-start,flush=True)
