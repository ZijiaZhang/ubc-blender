"""Cycles diffuse light under the summer sky. World-aligned single height field for Godot."""
import sys,bpy,numpy as np,json,time
from pathlib import Path
from types import SimpleNamespace
sys.path.insert(0,str(Path(__file__).resolve().parent))
from Garden_Render import BASE,setup
from Street_Grass import _read,SECTORS
version=bpy.context.scene['ground_version']
out=BASE/'Exports/Central'/version/'Lighting'
out.mkdir(exist_ok=True,parents=True)
s=bpy.context.scene
assert version in ('v006','v007')
dg=bpy.context.evaluated_depsgraph_get()
start=time.perf_counter()
N=2048
setup(s,SimpleNamespace(cpu=False,width=N,samples=48))
s.cycles.use_adaptive_sampling=False
s.cycles.max_bounces=4
s.cycles.diffuse_bounces=2
s.cycles.glossy_bounces=1
s.cycles.transmission_bounces=2
s.cycles.use_light_tree=False
s.cycles.use_denoising=True
print('Preparing static receiver',flush=True)
pos=[];tri=[];off=0
for sec in SECTORS:
    m=s.objects['ENV_SEC_'+sec+'_Ground'].evaluated_get(dg).data
    v=_read(m.vertices,'co',3)
    f=_read(m.loops,'vertex_index',1,'i').reshape(-1,3)
    v[:,2]+=.067
    p,q,r=v[f].transpose(1,0,2)
    f=f[np.cross(q-p,r-p)[:,2]>1.e-7]
    pos.append(v);tri.append(f+off);off+=len(v)
v=np.concatenate(pos);f=np.concatenate(tri)
mesh=bpy.data.meshes.new('Light field | +67 mm')
mesh.vertices.add(len(v));mesh.vertices.foreach_set('co',v.ravel())
mesh.loops.add(f.size);mesh.loops.foreach_set('vertex_index',f.ravel())
mesh.polygons.add(len(f));mesh.polygons.foreach_set('loop_start',np.arange(len(f),dtype='i')*3)
mesh.update(calc_edges=True)
uv=mesh.uv_layers.new(name='World')
uv.data.foreach_set('uv',(v[f.ravel(),0:2]/512.+.5).ravel())
im=bpy.data.images.new('Irradiance',width=N,height=N,alpha=False,float_buffer=True)
im.colorspace_settings.name='Non-Color'
mat=bpy.data.materials.new('Light field')
mat.use_nodes=True
t=mat.node_tree
d=t.nodes.new('ShaderNodeBsdfDiffuse')
d.inputs[0].default_value=(1,1,1,1)
t.links.new(d.outputs[0],t.nodes.get('Material Output').inputs['Surface'])
img=t.nodes.new('ShaderNodeTexImage');img.image=im
t.nodes.active=img
mesh.materials.append(mat)
target=bpy.data.objects.new('Light field',mesh)
s.collection.objects.link(target)
# Receive light only. Do not occlude the surveyed ground or alter its bounce colours.
target.visible_shadow=False
target.visible_diffuse=False
target.visible_glossy=False
for o in s.objects:
    if o.type!='MESH' or o==target:continue
    if o.name.startswith(('Lawn |','Planting | Fine grass','Margins | Campus','Leaf litter |')):
        o.hide_render=True
    elif o.get('tree_id') is not None or o.name.startswith('BLD_'):
        x,y,z=o.matrix_world.translation
        if max(abs(x),abs(y))>370:o.hide_render=True
bpy.ops.object.select_all(action='DESELECT')
target.select_set(True);bpy.context.view_layer.objects.active=target
bpy.context.view_layer.update()
print('Baking direct diffuse and bounced light',len(f),'triangles',flush=True)
status=bpy.ops.object.bake(type='DIFFUSE',pass_filter={'DIRECT','INDIRECT'},target='IMAGE_TEXTURES',margin=3,use_clear=True,use_selected_to_active=False)
assert 'FINISHED' in status
buffer=np.empty(N*N*4,dtype='f')
im.pixels.foreach_get(buffer)
data=buffer.reshape(N,N,4)
light=data[:,:,:3].copy()
energy=light.mean(-1)
assert np.isfinite(energy).all() and np.median(energy)>.001
# Normalize open sky and remove single-texel Monte Carlo fireflies, keeping linear light.
peak=float(np.percentile(energy,94))
val=np.clip(light/peak,.085,1.24)
for _ in range(2):
    edge=np.pad(val,((1,1),(1,1),(0,0)),mode='edge')
    val=val*.50+.125*(edge[:-2,1:-1]+edge[2:,1:-1]+edge[1:-1,:-2]+edge[1:-1,2:])
data[:,:,:3]=val
data[:,:,3]=1.
im.pixels.foreach_set(data.ravel())
im.filepath_raw=str(out/'SkyBounce.exr')
im.file_format='OPEN_EXR';im.save()
report=dict(name=s.name,device=s.cycles.device,samples=s.cycles.samples,passes=['DIFFUSE_DIRECT','DIFFUSE_INDIRECT'],size=N,extent=512,
  offset_m=.067,uv='u = 0.5 + east/512, v = 0.5 + Godot Z/512, top left origin',
  faces=len(f),percentiles=np.percentile(energy,[0,10,25,50,80,94,100]).tolist(),open_sky=peak,
  linear_min=float(val.min()),linear_max=float(val.max()),seconds=round(time.perf_counter()-start,2))
(out/'Bake.json').write_text(json.dumps(report,indent=2))
print(report,flush=True)
