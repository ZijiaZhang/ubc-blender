"""Build on the v007 north campus. No changes to survey transforms or exterior envelopes."""
import sys, json, bpy
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from Overcast_Views import cameras,BASE,args,prepare,render
import Oak_Surface,Wall_Age,Walk_Age

s=bpy.context.scene
opt=args()
file=BASE/'Blender/UBC_Phase2_v008.blend'
folder=BASE/'Documentation/Previews/v008'
folder.mkdir(exist_ok=True,parents=True)
if s.get('ground_version')=='v007':
    if opt.save and file.exists():raise FileExistsError(file)
    positions={str(o['tree_id']):o.matrix_world.copy() for o in s.objects if 'tree_id' in o}
    cameras(s)
    stats=dict(trees=Oak_Surface.build(s),walls=Wall_Age.build(s),paths=Walk_Age.build(s))
    bpy.context.view_layer.update()
    assert len(positions)==14887 and all(positions[str(o['tree_id'])]==o.matrix_world for o in s.objects if 'tree_id' in o)
    assert all(link.is_valid for m in bpy.data.materials if m.get('oak_pass') for link in m.node_tree.links)
    print('Surface pass',stats,flush=True)
    s['ground_version']='v008'
    s['Read me']='Documentation/Phase2_Overcast.md'
    s.name='UBC Vancouver | Main Mall, overcast'
    s.camera=s.objects['StreetNorth']
    s.render.filepath='//../Documentation/Previews/v008/'
    if opt.save:
        bpy.ops.wm.save_as_mainfile(filepath=str(file),compress=True,relative_remap=True)
        (folder/'Build.json').write_text(json.dumps(stats,indent=2))
else:
    assert Path(bpy.data.filepath)==file and s['ground_version']=='v008'
    from Check_Street import terrain,roots
    stats=json.loads((BASE/'Build/Street_Lawns.json').read_text())
    count,faces,support=terrain(s,bpy.context.evaluated_depsgraph_get(),stats)
    contact=roots(s,support)
    assert count==266 and faces==3392132 and not bpy.data.libraries
    assert s.unit_settings.scale_length==1 and (s['Easting'],s['Northing'])==(481536,5457152)
    assert all(i.packed_file for i in bpy.data.images if i.users and i.source=='FILE')
    assert not any(l for m in bpy.data.materials if m.get('oak_pass') for l in m.node_tree.links if not l.is_valid)
    trees=[o for o in s.objects if 'tree_id' in o]
    detailed=[o for o in trees if o.data.name.startswith('Mall | Oak ')]
    assert len(set(str(o['tree_id']) for o in trees))==len(trees)==14887
    assert len(detailed)==29
    assert s.objects['Crescent | Flag and plinth']
    rep=dict(sectors=count,base_faces=faces,trees=len(trees),oaks=len(detailed),grass=contact,metres_per_unit=1,
        packed=sum(1 for i in bpy.data.images if i.packed_file),libraries=len(bpy.data.libraries))
    (folder/'Validation.json').write_text(json.dumps(rep,indent=2))
    print('Validated',rep,flush=True)
if opt.views:
    prepare(s,opt)
    # All listed cameras face the central four sectors. Skip distant vegetation
    # only in the render process. The complete campus is retained in the save.
    s.cycles.use_light_tree=False
    s.cycles.adaptive_threshold=.021
    for o in s.objects:
        if o.get('tree_id') is not None and o.matrix_world.translation.xy.length>485:
            o.hide_render=True
    render(s,opt)
