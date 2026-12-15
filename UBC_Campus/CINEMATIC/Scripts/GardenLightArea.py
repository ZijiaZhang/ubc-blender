import numpy as np
s=bpy.context.scene
master=s
def visible(l):
 if l.exclude or l.collection.hide_render:return
 for ob in l.collection.objects:
  if not ob.hide_render and ob.type in {'MESH','CURVE','SURFACE','FONT'}:yield ob
 for c in l.children:yield from visible(c)
objects=list(dict.fromkeys(visible(s.view_layers[0].layer_collection)))
bounds={n:np.array(v.split(),float) for n,v in [r.split('\t') for r in (P/'Scout/places.tsv').read_text('utf8').splitlines()]}
if master.get('flight_survey'):
 for ob in objects:
  if 'flight_bounds' in ob:
   bounds[ob.name]=np.asarray(ob['flight_bounds'],dtype=float)
stages=[[(144,-221),(110,-287),(50,-283),(-9,-281)],[(-300,-838),(-245,-767),(-230,-718)],[(0,0),(-25,-35)]]
def zone(points,radius):
 keep=[]
 positions=np.array(points)
 for o in objects:
  a=bounds.get(o.name)
  if a is None:continue
  d=np.linalg.norm(np.maximum(0,np.maximum(a[:2]-positions,positions-a[3:5])),axis=1).min()
  if d>radius or (d>76 and max(a[3:]-a[:3])<2) or o.name.startswith(('Leaf litter |','Margins | Campus','Verge detail |','Lawn | Short blades')):continue
  keep.append(o)
 log('area',len(keep),sum(len(m.polygons) for m in {o.data for o in keep if o.type=='MESH'}),len({m for o in keep for m in o.data.materials}),collections.Counter(m.type for o in keep for m in o.modifiers))
 return keep
keeps=[zone(v,r) for v,r in zip(stages,[180,195,215])]
log('unknown',len(objects),sum(1 for ob in objects if ob.name not in bounds))
log('inst',[(o.name, len(o.modifiers)) for o in keeps[2] if any(m.type=='NODES' for m in o.modifiers)][:12])
