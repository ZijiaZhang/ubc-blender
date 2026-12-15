"""Create a new v004 ground detail study in memory, starting with saved v003."""
import sys,bpy,numpy as np
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from Garden_Render import BASE,args,setup,render
from Ground_Views import cameras
import Lawn,Plaza_Paving,Ground_Stone,Ground_Trim,Garden_Set,Leaf_Litter
from Garden_Materials import materials
scene=bpy.context.scene
opt=args()
assert Path(bpy.data.filepath).name=='UBC_Phase2_v003.blend'
root=next(o for o in scene.objects if 'utm_east' in o)
def new(label):
    c=bpy.data.collections.new(label);scene.collection.children.link(c)
    print(label,flush=True)
    return c
def layer(number):
    return next(c for c in scene.collection.children if c.name.startswith(number+' |'))
def retire(ob):
    print('Superseded in this study only',ob.name,flush=True)
    bpy.data.objects.remove(ob,do_unlink=True)
site=BASE/'Build/Ground/Site.npz'
data=np.load(site)
details=np.load(site.with_name('Edge.npz'))
for key in ('01','07','08'):
    for obj in list(layer(key).objects):retire(obj)
for name in ('Bowl | stone stair flights','Aggregate walk | edge restraints'):retire(bpy.data.objects[name])
Ground_Stone.use_original()
materials['Turf']=Lawn.build(layer('08'),site)
Ground_Stone.build(new('11 | Garden stone flights'),data)
Garden_Set.ground(layer('01'),data)
grade=layer('01').objects[0]
grade.name='Library precinct | Garden grade v004'
grade.data.name=grade.name
grade['source']='Garden_GIS.py and Ground_GIS.py | Build/Ground/Site.npz'
Ground_Trim.bind(data,details)
Ground_Trim.build(new('12 | Grass and gravel margins'),details)
Plaza_Paving.build(new('13 | Paving'))
bpy.context.view_layer.update()
Leaf_Litter.TERRAIN=site
Leaf_Litter.build(layer('07'))
for o in list(scene.objects):
    if o!=root and o.parent is None:o.parent=root
cameras(scene)
scene.name='Library Garden | Walks and terraces'
scene.camera=bpy.data.objects['Flight']
scene['ground_version']='v004'
bpy.context.view_layer.update()
setup(scene,opt)
if opt.save:
    version=BASE/'Blender'/'UBC_Phase2_v004.blend'
    if version.exists():raise FileExistsError('Keep the approved file intact and choose a new version')
    bpy.ops.outliner.orphans_purge(do_recursive=True)
    bpy.ops.file.pack_all()
    scene.render.filepath='//../Documentation/Previews/v004/'
    bpy.ops.wm.save_as_mainfile(filepath=str(version),compress=True,relative_remap=True)
render(scene,opt)
