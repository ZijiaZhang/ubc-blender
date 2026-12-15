"""Matching Cycles views for the Main Mall / Library Garden Street View pass."""
from pathlib import Path
import sys,math,bpy
from mathutils import Vector
sys.path.insert(0,str(Path(__file__).resolve().parent))
from Garden_Render import BASE,args,setup,render,lighting
# Local positions and azimuth in the garden axes (bearing from garden north).
# Supplied Street View coordinate in EPSG:32610, after removing the 28 degree
# garden-frame rotation. Remaining cameras are inspection angles.
SHOTS={
    'StreetNorth':((-80.29578464,38.09346201,91.61),130.06,4.43,14.45),
    'SouthWalk':((-79.3,-64.1,91.42),77.15,4.05,14.10),
    'NorthLanding':((-75.8,31.6,91.04),129.,.2,21.),
    'FromPlaza':((-75.8,12.5,91.13),7.,-3.,21.),
    'SouthLawn':((-75.76,-71.7,90.46),32.,-7.,22.),
    'NorthReturn':((-62.9,32.95,90.6),238.,-.5,20.),
    'WestWells':((-84.73,-16.5,91.16),328.,6.,19.),
    'GrassBank':((-73.82,29.72,89.99),62.,-8.,31.),
    'VergeWalk':((-76.06,33.36,90.17),153.,-13.7,24.),
    'PlazaEdge':((-83.2,33.6,91.03),177.,-7.,22.),
    'StreetReverse':((-80.29578464,38.09346201,91.38),218.,-8.,16.),
    'NorthTree':((-73.9,29.9,91.07),141.,12.,18.),
    'FountainWalk':((9.379875,-8.625669,88.16),156.57,-6.,18.75),
    'LibraryReturn':((9.379875,-8.625669,88.16),57.13,3.,19.),
    'TowerTurn':((9.379875,-8.625669,88.16),321.,32.4,10.35),
    'PoolReverse':((17.58,-17.925,88.05),270.,-7.5,14.45),
    'MallSummer':((-80.3,48.8,90.66),175.,-3.6,25.),
}
def add(scene):
    group=bpy.data.collections.new('20 | Street studies · Main Mall')
    scene.collection.children.link(group)
    for name,(point,bearing,pitch,lens) in SHOTS.items():
        c=bpy.data.cameras.new(name)
        o=bpy.data.objects.new(name,c)
        group.objects.link(o);o.parent=bpy.data.objects['EPSG 32610 · Garden frame']
        o.location=point
        theta=math.radians(bearing)
        front=Vector((math.sin(theta),math.cos(theta),math.tan(math.radians(pitch))))
        o.rotation_euler=front.to_track_quat('-Z','Y').to_euler()
        c.clip_end=16000;c.clip_start=.046;c.lens=lens
        c.dof.use_dof=False
        o['source']='UBC Studios July 2019 · viewpoint estimate' if name in ('StreetNorth','FountainWalk','LibraryReturn','TowerTurn') else 'Inspection view'
    bpy.context.view_layer.update()
def sky(scene,opt):
    old=scene.world
    old.use_fake_user=True
    old['note']='Saved v005 daylight. Restore in World Properties for direct sun.'
    opt.sky='kloofendal_overcast_puresky'
    lighting(scene,opt)
    scene.world.name='Main Mall | Summer cloud · v006'
    scene.view_settings.look='AgX - Medium High Contrast'
def prepare(scene,opt):
    setup(scene,opt)
    scene.render.resolution_y=round(opt.width*1242/2188.)
    scene.render.image_settings.compression=29
    if opt.samples<30:
        scene.cycles.max_bounces=5
        scene.cycles.diffuse_bounces=2
if __name__=='__main__':
    scene=bpy.context.scene
    opt=args()
    if 'StreetNorth' not in scene.objects:add(scene)
    if opt.override_light:sky(scene,opt)
    prepare(scene,opt)
    render(scene,opt)
