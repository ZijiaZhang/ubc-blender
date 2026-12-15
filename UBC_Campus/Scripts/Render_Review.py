"""Render and audit actual linked Blender data. No scene edits are saved."""
import sys, argparse, json
from pathlib import Path
from collections import Counter
import bpy
from mathutils import Vector

root=Path(__file__).resolve().parents[1]
p=argparse.ArgumentParser()
p.add_argument('--file',default='UBC_Master.blend')
p.add_argument('--draft',action='store_true')
p.add_argument('--only',nargs='+')
p.add_argument('--out',default='v001')
opts=p.parse_args(sys.argv[sys.argv.index('--')+1:])
assert bpy.app.background and not bpy.data.filepath
bpy.ops.wm.open_mainfile(filepath=str(root/'Blender'/opts.file),load_ui=False)
scene=bpy.context.scene
out=(root/('Build' if opts.draft else 'Documentation/Previews')/opts.out)
out.mkdir(exist_ok=True,parents=True)
print('Scene audit',len(scene.objects),'objects',len(bpy.data.libraries),'libraries',flush=True)
missing=[li.filepath for li in bpy.data.libraries if li.is_missing or not Path(bpy.path.abspath(li.filepath)).exists()]
assert not missing, missing[:4]
protos={}
stats=Counter()
for o in scene.objects:
    if o.type!='MESH':continue
    assert not o.is_missing and not o.data.is_missing,o.name
    m=o.data
    if m not in protos:
        assert m.uv_layers and m.materials and all(mat and not mat.is_missing for mat in m.materials),m.name
        protos[m]=len(m.loop_triangles)
    group='Terrain' if o.name.startswith('ENV') else 'Trees' if o.name.startswith('VEG') else 'Buildings' if 'uid' in o else 'Studies'
    stats[group+'_objects']+=1
    stats[group+'_triangles']+=protos[m]
assert stats['Buildings_objects']==449 and stats['Terrain_objects']==266 and stats['Trees_objects']==14887,stats
stats['unique_mesh_triangles']=sum(protos.values())
stats['unique_meshes']=len(protos)
stats['library_count']=len(bpy.data.libraries)
stats['absolute_library_paths']=sum(not li.filepath.startswith('//') for li in bpy.data.libraries)
stats['material_count']=len(bpy.data.materials)
print(stats,flush=True)
(out/'Audit.json').write_text(json.dumps(stats,indent=2))
prefs=bpy.context.preferences.addons['cycles'].preferences
for mode in ['OPTIX','CUDA','HIP','METAL']:
    try:
        prefs.compute_device_type=mode
        prefs.get_devices()
        devices=[d for d in prefs.devices if d.type==mode]
        if not devices:continue
        for device in prefs.devices:device.use=device.type==mode
        print('Render device',mode,devices[0].name,flush=True)
        scene.cycles.device='GPU'
        break
    except TypeError:
        pass
scene.render.use_persistent_data=True
scene.render.resolution_percentage=42 if opts.draft else 100
scene.cycles.samples=4 if opts.draft else 24
scene.cycles.use_denoising=True
scene.cycles.use_adaptive_sampling=True
scene.cycles.adaptive_threshold=.04
scene.render.image_settings.file_format='PNG'
scene.render.image_settings.color_mode='RGB'
for name in (opts.only or ['LibraryGarden','Koerner','LibraryPlaza','AcademicCore','NorthUp','MainMall','Clock','Barber','LibraryGarden_Sun']):
    sunny=name.endswith('_Sun')
    key=name.split('_')[0]
    scene.camera=bpy.data.objects['CAM_'+key]
    sky=scene.world.node_tree.nodes.get('Background')
    light=bpy.data.lights['SUN_Overcast']
    light.angle=.045 if sunny else .26 if key in ['AcademicCore','LibraryPlaza','NorthUp'] else .35
    light.energy=5.6 if sunny else 2.05
    sky.inputs[1].default_value=.64 if sunny else .78
    scene.render.resolution_x,scene.render.resolution_y=(2464,3344) if key=='NorthUp' else (2048,1280)
    scene.render.filepath=str(out/(name+'.png'))
    print('Rendering',name,flush=True)
    bpy.ops.render.render(write_still=True)
