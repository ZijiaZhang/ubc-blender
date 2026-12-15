"""Continue Main Mall north from the packed v006 master without rewriting it."""
import sys,bpy,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from Street_Views import BASE,args,prepare,render
from Mall_North import build
s=bpy.context.scene
opt=args()
out=BASE/'Blender'/'UBC_Phase2_v007.blend'
folder=BASE/'Documentation'/'Previews'/'v007'
folder.mkdir(parents=True,exist_ok=True)
if s.get('ground_version')=='v006':
    data=build(s)
    import Flag_Plaza
    Flag_Plaza.build(s)
    s['ground_version']='v007'
    s['Read me']='Documentation/Phase2_North.md · North Main Mall exterior extension'
    s.name='UBC Vancouver | Main Mall north'
    s.camera=s.objects['NorthAllee']
    s.render.filepath='//../Documentation/Previews/v007/'
    if opt.save:
        if out.exists():raise FileExistsError(out)
        bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True,relative_remap=True)
        (folder/'North.json').write_text(json.dumps(data,indent=2))
else:
    assert s.get('ground_version')=='v007' and Path(bpy.data.filepath)==out
    from Check_Street import terrain,roots
    stats=json.loads((BASE/'Build/Street_Lawns.json').read_text())
    count,faces,support=terrain(s,bpy.context.evaluated_depsgraph_get(),stats)
    assert count==266 and faces==3392132
    contact=roots(s,support)
    assert next(o for o in s.objects if o.name.startswith('BLD_PARR_')).hide_render
    assert s.objects['Crescent | Flag and plinth'] and s.objects['FlagReturn']
    objs=list(s.objects)
    paving=[o for o in objs if 'north_field_units' in o]
    assert len(paving)==4
    assert sum(o['north_field_units']+o['north_border_units'] for o in paving)==35096
    assert not bpy.data.libraries and s.unit_settings.scale_length==1
    assert (s['Easting'],s['Northing'])==(481536,5457152)
    trees=[str(o['tree_id']) for o in objs if 'tree_id' in o]
    assert len(set(trees))==len(trees)==14887
    assert all(i.packed_file for i in bpy.data.images if i.users and i.source=='FILE')
    assert all(n in s.objects for n in ['NorthVerge','NorthAllee','StreetNorth','FountainWalk'])
    rep=dict(flagpole=True,deck_correction='PARR',sectors=count,original_faces=faces,grass_contact=contact,tree_ids=len(trees),library_count=0,
             meters_per_unit=1,active=s.camera.name,packed_images=sum(1 for i in bpy.data.images if i.packed_file),
             north=json.loads((folder/'North.json').read_text()))
    (folder/'Validation.json').write_text(json.dumps(rep,indent=2))
    print('Saved v007 validated',rep,flush=True)
if opt.views:
    prepare(s,opt)
    render(s,opt)
