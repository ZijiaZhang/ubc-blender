"""Optional daylight variant of the packed overcast master. Keep the original file unchanged."""
from pathlib import Path
import sys,bpy,json,math
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
from Garden_Render import BASE,args,lighting
s=bpy.context.scene
assert s.get("ground_version")=="v008"
op=args()
f=BASE/"Blender/UBC_Phase2_v008_Sun.blend"
if not s.get('sun_study'):
    if op.save and f.exists():raise FileExistsError(f)
    old=s.world
    old.use_fake_user=True
    lighting(s,op)
    s.world.name="Point Grey | Sun through broken cloud"
    im=next(n.image for n in s.world.node_tree.nodes if n.type=='TEX_ENVIRONMENT')
    if not im.packed_file:im.pack()
    s["sun_study"]=True
    s["Read me"]="Documentation/Daylight.md"
    s.name="UBC Vancouver | Main Mall daylight"
    s.camera=s.objects['StreetNorth']
    s.render.filepath='//../Documentation/Previews/Sun/'
    if op.save:bpy.ops.wm.save_as_mainfile(filepath=str(f),compress=True,relative_remap=True)
else:
    assert Path(bpy.data.filepath)==f and not bpy.data.libraries and s.unit_settings.scale_length==1.
    assert len({o['tree_id'] for o in s.objects if o.get('tree_id') is not None})==14887
    assert all(i.packed_file for i in bpy.data.images if i.users and i.source=='FILE')
    im=next(n.image for n in s.world.node_tree.nodes if n.type=='TEX_ENVIRONMENT')
    assert "48d_partly_cloudy" in im.name
    print("Reloaded",s.name,"exposure",s.view_settings.exposure,"HDR",im.name,flush=True)
if op.views:
    import runpy
    runpy.run_path(str(BASE/'Scripts/Preview_Overcast.py'),run_name='__main__')
