"""After Blender review, export the optional maquette studies and one copy of each canopy mesh."""
import bpy
import json
from pathlib import Path
import argparse,sys,re,shutil
root=Path(__file__).resolve().parents[1]
p=argparse.ArgumentParser()
p.add_argument('--version',default='v002')
p.add_argument('--assets',default='v001')
opts=p.parse_args(sys.argv[sys.argv.index('--')+1:])
v=opts.version
assert all(re.fullmatch('v[0-9]{3,}',s) for s in [v,opts.assets])
assert bpy.app.background and not bpy.data.filepath
study=root/'Exports'/'Buildings'/v
trees=root/'Exports'/'Vegetation'/v
assert not study.exists() and not trees.exists(),'Export to a new version directory'
def export(p):
    bpy.ops.export_scene.gltf(filepath=str(p),export_format='GLB',export_yup=True,
         export_animations=False,export_cameras=False,export_lights=False,
         export_normals=True,export_texcoords=True,export_materials='EXPORT')
    assert p.exists() and p.stat().st_size>100

bpy.ops.wm.read_factory_settings(use_empty=True)
library=root/'Blender'/'Buildings'/('LibraryPlaza_'+v+'.blend')
with bpy.data.libraries.load(str(library),link=False) as (a,b):
    b.collections=a.collections
for collection in b.collections:
    bpy.context.scene.collection.children.link(collection)
assert len(bpy.context.scene.objects)==3
study.mkdir()
export(study/'LibraryPlaza.glb')
bpy.ops.wm.read_factory_settings(use_empty=True)
library=root/'Blender'/'Materials'/('UBC_Maquette_'+opts.assets+'.blend')
with bpy.data.libraries.load(str(library),link=False) as (a,b):
    b.meshes=a.meshes
for mesh in b.meshes:
    o=bpy.data.objects.new(mesh.name,mesh)
    bpy.context.scene.collection.objects.link(o)
assert len(b.meshes)==17
trees.mkdir()
export(trees/'Prototypes.glb')
src=root/'Build'/'Phase1'
rows=json.loads((src/'trees.json').read_text(encoding='utf8'))
instances={k:[[x,z,-y,h,w,yaw,kind] for x,y,z,h,w,yaw,kind,*attrs in vals] for k,vals in rows.items()}
(trees/'Instances.json').write_text(json.dumps(instances,separators=(',',':')))
shutil.copyfile(src/'cameras.json',study/'Cameras.json')
print('Optional studies exported:',sum(map(len,instances.values())),'tree instances')
