"""Blender 4.5 batch preview. See Edit/GardenLight/README.md."""
from pathlib import Path
import sys,bpy,collections
D=Path(__file__).resolve().parent
P=D.parent
def log(*args):print('DAYLIGHT',*args,flush=True)
master=bpy.context.scene
assert master.name.startswith("Garden Light")
exec(compile((D/'GardenLightArea.py').read_bytes(),'GardenLightArea','exec'),globals())
if '--tail' in sys.argv:
 import json
 # Bound the remaining shadow casters and the background along the last reveal.
 from mathutils import Vector
 poses=[np.array(r['matrix']) for r in json.loads((P/'Edit/GardenWide/flight.json').read_bytes())[445::4]]
 axes=np.array([m[:3,:3] for m in poses])
 eyes=np.array([m[:3,3] for m in poses])
 def needed(ob):
  if ob.name.startswith(('Lawn | Mown','Planting |','Produce |')):return False
  bb=bounds[ob.name]
  lo,hi=bb[:3],bb[3:]
  if hi[0]<-50 or lo[1]>75 or hi[1]<-99:return False
  if lo[0]<59 and hi[0]>-39 and lo[1]<7 and hi[1]>-56:return True
  if hi[2]<105 and lo[0]>80:return False
  ctr=.5*(lo+hi)
  r=np.linalg.norm(hi-lo)*.5
  a,b,z=np.einsum('tji,tj->ti',axes,ctr-eyes).T
  return np.any((np.abs(a)<-z*1.165+1.55*r+6)&(np.abs(b)<-z*.66+1.25*r+6)&(z<r))
 keeps[2]=[o for o in keeps[2] if needed(o)]
 log('tail geometry',len(keeps[2]),sum(len(m.polygons) for m in {o.data for o in keeps[2] if o.type=='MESH'}))
def create_stage(i):
 # Copy scene settings, timeline, world, exposure action and camera without duplicating meshes.
 sc=master.copy()
 sc.name=['Morning | Bookstore','Clear | Orchard Commons','Evening | IKB'][i]
 keep_collections={master.camera.users_collection[0].name,'Garden Light | Solar arc'}
 for col in list(sc.collection.children):
  if col.name not in keep_collections:sc.collection.children.unlink(col)
 for ob in list(sc.collection.objects):
  if ob.type!='LIGHT':sc.collection.objects.unlink(ob)
 pool=bpy.data.collections.new(sc.name+' | campus')
 sc.collection.children.link(pool)
 for o in keeps[i]:
  if not o.name.startswith(('Lawn | Mown','Planting |','Produce |')):pool.objects.link(o)
 sc.camera=master.camera
 assert sc.camera.name in sc.objects and sc.objects.get('Vancouver | East to west')
 return sc
version='GardenLight_Survey' if master.get('flight_survey') else 'GardenLight'
if master.get('transit_walk'):version='GardenLight_Transit'
if master.get('main_mall_walk'):version='GardenLight_MainMall'
if master.get('modular_campus'):version='GardenLight_Modular'
out=P/'Frames'/version
if master.get('flight_survey') and '--tail' in sys.argv:
 raise ValueError('The first 445 frames belong to the earlier assembly. Use the full survey sequence.')
out.mkdir(parents=True,exist_ok=True)
def film(sc,first,last):
 sc.render.resolution_x=1152;sc.render.resolution_y=648
 sc.eevee.taa_render_samples=8
 if '--tail' in sys.argv:sc.eevee.shadow_pool_size='256'
 sc.render.use_motion_blur=False
 sc.render.use_overwrite='--replace' in sys.argv
 sc.render.image_settings.compression=10
 sc.frame_start=first;sc.frame_end=last;sc.frame_step=1
 sc.render.filepath=str(out/'####')
 bpy.context.window.scene=sc
 sc.frame_set(first)
 log("BEGIN",sc.name,first,last)
 bpy.ops.render.render(animation=True,scene=sc.name)
 log('END',sc.name,last)
for i,(a,b) in enumerate([(1,216),(217,360),(361,576)]):
 if "--shot" in sys.argv and int(sys.argv[sys.argv.index("--shot")+1])!=i+1:continue
 if '--tail' in sys.argv:
  if i!=2:continue
  a=446
 stage=create_stage(i)
 film(stage,a,b)
