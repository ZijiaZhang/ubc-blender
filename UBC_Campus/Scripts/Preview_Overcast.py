"""Local Cycles previews. Distance masks live only in the render process."""
from pathlib import Path
import bpy,sys,time
sys.path.insert(0,str(Path(__file__).resolve().parent))
from Street_Views import BASE,args,prepare
from mathutils import Vector
s=bpy.context.scene
opt=args()
assert s['ground_version'] in ('v008','v009','v010','v011','v012','v013','v014','v015','v016','v017','v018','v019','v020')
prepare(s,opt)
s.cycles.use_light_tree=False
s.cycles.adaptive_threshold=.022
s.render.use_persistent_data=True
s.render.image_settings.color_depth='16'
folder=BASE/opt.dir
folder.mkdir(exist_ok=True,parents=True)
views=[v for v in opt.views.split(',') if v and not (folder/(v+'.png')).exists()]
def add_range(group,name):
    ob=s.objects[name]
    t=ob.modifiers[0].node_group
    for n in list(t.nodes):
        if n.bl_idname!='GeometryNodeInstanceOnPoints':continue
        old=n.inputs['Selection']
        pos=t.nodes.new('GeometryNodeInputPosition')
        dist=t.nodes.new('ShaderNodeVectorMath');dist.operation='DISTANCE'
        t.links.new(pos.outputs[0],dist.inputs[0])
        mask=t.nodes.new('ShaderNodeMath');mask.operation='LESS_THAN'
        t.links.new(dist.outputs['Value'],mask.inputs[0])
        mask.inputs[1].default_value=92 if 'Shrub' in name else 40
        sel=t.nodes.new('FunctionNodeBooleanMath');sel.operation='AND'
        if old.links:t.links.new(old.links[0].from_socket,sel.inputs[0])
        else:sel.inputs[0].default_value=old.default_value
        t.links.new(mask.outputs[0],sel.inputs[1]);t.links.new(sel.outputs[0],old)
        group.append((ob,dist))
group=[]
for name in ['Lawn | Mown fescue','Planting | Shrubs and low planting','Planting | Fine grass']:add_range(group,name)
bpy.context.view_layer.update()
eye=[s.objects[k].matrix_world.translation for k in views]
# These cameras look straight down the avenue. Do not end the tree rows
# at the radial preview cutoff. Keep the continuation in Garden metres.
avenue=any(k in ('ScienceSouth','ScienceNorth','SouthernSouth','SouthernNorth','ThunderbirdWalk') for k in views)
if avenue:
    frame=s.objects['EPSG 32610 · Garden frame'].matrix_world
    inverse=frame.inverted()
    ground=eye+[frame@Vector((-79.,y,94.)) for y in (-900.,-1230.)]
else:ground=eye
for o in s.objects:
    if o.type!='MESH' or o.hide_render:continue
    if 'source_building' in o or 'tree_id' in o or 'uid' in o or o.name.startswith('BLD_'):
        if avenue:
            x,y,_=inverse@o.matrix_world.translation
            if -168.<x<12. and -1310.<y<-590.:continue
        if not any((o.matrix_world.translation-p).length<300 for p in eye):o.hide_render=True
    elif 'sector_id' in o or o.name.startswith('Margins | Campus'):
        bounds=[o.matrix_world@Vector(v) for v in o.bound_box]
        if not any(all(min(x[j] for x in bounds)<=p[j]+320 and max(x[j] for x in bounds)>=p[j]-320 for j in (0,1)) for p in ground):
            o.hide_render=True
exposure=s.view_settings.exposure
for name in views:
    # Meter the deep timber colonnade separately, preserving the same HDR sky.
    if s['ground_version']=='v014':
        s.view_settings.exposure=exposure+(.85 if name.startswith('Earth') else .28 if name=='KaiserFront' else 0.)
    if s['ground_version']=='v015':
        # Two sheltered thresholds require more light than the open walk.
        stops={'AquaticFront':1.38,'BeatyPath':1.55,'AquaticPath':.36,'BeatyFront':.42,
               'ScienceSouth':.31,'ScienceNorth':.31}
        s.view_settings.exposure=exposure+stops.get(name,0.)
    if s['ground_version'] in ('v016','v017','v018','v019','v020'):
        stops={'EastGatePath':.8,'WestGateFront':.44,'ComputingFront':.56,'ForestFront':.61,'CIRSPassage':1.25,'CIRSWest':.32,'ForwardEntry':4.8,'RootGarden':1.07}
        s.view_settings.exposure=exposure+stops.get(name,.36)
    t=time.perf_counter()
    s.camera=s.objects[name]
    for ob,node in group:node.inputs[1].default_value=ob.matrix_world.inverted()@s.camera.matrix_world.translation
    s.render.filepath=str(folder/(name+'.png'))
    bpy.ops.render.render(write_still=True)
    print('Preview',name,round(time.perf_counter()-t,2),flush=True)
