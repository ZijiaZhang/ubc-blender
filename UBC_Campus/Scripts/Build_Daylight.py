"""Reproducible exterior modules, revised weather and independent v009 checkpoint."""
import sys,runpy,json,bpy,importlib
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from Street_Views import BASE,args,lighting,prepare
s=bpy.context.scene
opt=args()
target=BASE/'Blender/UBC_Phase2_v009.blend'
out=BASE/'Documentation/Previews/v009'
out.mkdir(exist_ok=True,parents=True)
if s.get('ground_version')=='v008':
    if opt.save and target.exists():raise FileExistsError(target)
    if opt.quick and opt.save:raise ValueError('Partial builds may only run in memory')
    placement={str(o['tree_id']):o.matrix_world.copy() for o in s.objects if 'tree_id' in o}
    modules=['Mall_South','Buchanan_West','Campus_Access','Campus_Courts','Garden_Terrace','Garden_Marsh','Garden_Flagstone']
    if not opt.quick:modules+=['Athletic_Fields','Campus_Produce','Campus_Crossings','Koerner_Glass']
    stats={}
    for name in modules:
        stats[name]=importlib.import_module(name).build(s)
        print('Completed',name,stats[name],flush=True)
    bpy.context.view_layer.update()
    assert len(placement)==14887 and all(placement[str(o['tree_id'])]==o.matrix_world for o in s.objects if 'tree_id' in o)
    s['cloud_world']=s.world.name
    s['cloud_ev']=s.view_settings.exposure
    s.world.use_fake_user=True
    if '--ev' not in sys.argv:opt.ev=.66
    lighting(s,opt)
    s.world.name='Point Grey | Summer sun · v009'
    im=next(n.image for n in s.world.node_tree.nodes if n.type=='TEX_ENVIRONMENT')
    if not im.packed_file:im.pack()
    stats['weather']=dict(sky=im.name,rotation=opt.rot,ev=opt.ev,cloud_world=s['cloud_world'],cloud_ev=s['cloud_ev'])
    s['ground_version']='v009'
    s['Read me']='Documentation/Daylight.md'
    s.name='UBC Vancouver | Campus exteriors'
    s.camera=s.objects['GardenReturn']
    s.render.filepath='//../Documentation/Previews/v009/'
    if opt.save:
        prepare(s,opt)
        s.render.resolution_x=1920;s.render.resolution_y=1090
        s.cycles.samples=64;s.cycles.adaptive_threshold=.015
        s.cycles.max_bounces=7;s.cycles.diffuse_bounces=3
        s.cycles.denoiser='OPENIMAGEDENOISE'
        s.render.image_settings.color_depth='16'
        bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True,relative_remap=True)
        (out/'Build.json').write_text(json.dumps(stats,indent=2))
    if opt.quick:
        from Export_Mall_South import run
        run(s)
else:
    assert Path(bpy.data.filepath)==target and s['ground_version']=='v009'
    from Check_Street import terrain,roots
    from Campus_Access import validate
    stats=json.loads((BASE/'Build/Street_Lawns.json').read_text())
    count,faces,support=terrain(s,bpy.context.evaluated_depsgraph_get(),stats)
    contact=roots(s,support)
    assert count==266 and faces==3392132 and not bpy.data.libraries
    assert s.unit_settings.scale_length==1 and (s['Easting'],s['Northing'])==(481536,5457152)
    assert all(i.packed_file for i in bpy.data.images if i.users and i.source=='FILE')
    trees=[o for o in s.objects if 'tree_id' in o]
    detailed=[o for o in trees if o.data.name.startswith('Mall | Oak ')]
    assert len(set(str(o['tree_id']) for o in trees))==len(trees)==14887
    assert len(detailed)==29
    assert s.objects['Crescent | Flag and plinth'] and s.objects['S Mall | Great Trek Cairn']['stones']>300
    assert s['cloud_world'] in bpy.data.worlds and s.world!=bpy.data.worlds[s['cloud_world']]
    data=json.loads((out/'Build.json').read_text())
    cameras=[n for part in data.values() for n in part.get('cameras',[])]
    assert all(s.objects[n].type=='CAMERA' for n in cameras)
    rep=dict(sectors=count,base_faces=faces,trees=len(trees),oaks=len(detailed),grass=contact,metres_per_unit=1,
        packed=sum(1 for i in bpy.data.images if i.packed_file),libraries=len(bpy.data.libraries),
        world=s.world.name,cameras=cameras,access=validate(s))
    (out/'Validation.json').write_text(json.dumps(rep,indent=2))
    print('Validated',rep,flush=True)
if opt.views:
    if opt.override_light:
        s.world=bpy.data.worlds[s['cloud_world']]
        s.view_settings.exposure=s['cloud_ev']
    runpy.run_path(str(BASE/'Scripts/Preview_Overcast.py'),run_name='__main__')
