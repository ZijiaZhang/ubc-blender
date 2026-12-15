"""Phase 2 v003 Blender-only assembly, keeping Phase 1 files independent."""
import bpy,sys,json,math,numpy as np
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from Garden_Render import args,setup,lighting,views,render,BASE
from Garden_Materials import finishes
import Real_Barber,Real_IRSC,Real_CLCK,Real_Trees,Garden_Set,Garden_Planting
opt=args()
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene;scene.name='Library Garden | UBC Vancouver'
scene.unit_settings.system='METRIC';scene.unit_settings.scale_length=1.
def collection(name):
    c=bpy.data.collections.new(name);scene.collection.children.link(c)
    print('Layer',name,flush=True)
    return c
folder=BASE/'Build'/'Garden'
d=np.load(folder/'Terrain.npz')
finishes()
import Garden_Weather
Garden_Weather.apply()
Garden_Set.ground(collection('01 | Graded terrain'),d)
Garden_Set.landscape(collection('02 | Paths and water'),d)
import Garden_Detail
Garden_Detail.build(collection('02b | Garden furnishings'),d)
Real_CLCK.build(collection('03 | CLCK · Ladner Clock Tower'))
Real_Barber.build(collection('04 | IBLC · Irving K. Barber'))
Real_IRSC.build(collection('05 | IRSC · Dialogue Centre'))
if not opt.rough:
    Garden_Planting.plant(collection('06 | Understorey'),d)
    import Garden_Shrubs
    Garden_Shrubs.plant(collection('06b | Established broadleaf beds'),d)
    Garden_Planting.accents(collection('07 | Leaves'),d)
    if not opt.quick:Garden_Planting.blades(collection('08 | Fine grass'),d)
trees=Real_Trees.build(collection('09 | Surveyed tree positions'),json.loads((folder/'Trees.json').read_text(encoding='utf8')))
Garden_Planting.maples(trees)
views(collection('10 | Cameras'),d)
lighting(scene,opt);setup(scene,opt)
bpy.context.view_layer.update()
origin=bpy.data.objects.new('EPSG 32610 · Garden frame',None)
origin.location=(10.44009164,55.54872128,0.)
origin.rotation_euler.z=math.radians(28)
origin.empty_display_size=.4;origin['utm_east']=481536.;origin['utm_north']=5457152.
scene.collection.objects.link(origin)
for o in list(scene.objects):
    if o!=origin and o.parent is None:o.parent=origin
bpy.context.view_layer.update()
scene.camera=bpy.data.objects['Reference']
for sc in bpy.data.screens:
    for area in sc.areas:
        if area.type=='VIEW_3D':
            space=area.spaces.active
            space.clip_end=1000;space.overlay.show_overlays=False
            space.region_3d.view_perspective='CAMERA';space.region_3d.view_camera_zoom=8
            space.region_3d.view_distance=60
            space.region_3d.view_location=(10,55,94)
            space.shading.color_type='MATERIAL'
if opt.save:
    assert not opt.quick and not opt.rough
    version=BASE/'Blender'/'UBC_Phase2_v003.blend'
    if version.exists():raise FileExistsError('Choose a new version instead of replacing '+str(version))
    bpy.ops.outliner.orphans_purge(do_recursive=True)
    bpy.ops.file.pack_all()
    scene.render.filepath='//../Documentation/Previews/v003/'
    bpy.ops.wm.save_as_mainfile(filepath=str(version),compress=True,relative_remap=True)
render(scene,opt)
