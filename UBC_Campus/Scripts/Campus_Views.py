"""View centres for actual material and sector crossings in the integrated map."""
from pathlib import Path
import sys, bpy, math
from mathutils import Vector
sys.path.insert(0,str(Path(__file__).resolve().parent))
from Garden_Render import args,render,setup
# World seam target, travel direction, distance from target, eye above target.
VIEWS={
    'NorthWalk':((-256,319,77.23),(-.98,.18),2.55,.89),
    'NorthMall':((-79,256,84.77),(.47,-.88),3.1,.86),
    'EastWalk':((691.03,-256,91.93),(.48,-.88),2.4,.89),
    'EastLawn':((1024,-518.92,96.24),(-.79,-.61),2.7,.65),
    'SouthMall':((0,-719,83.67),(.58,-.81),2.7,.84),
    'GardenSouth':((407,-1280,77.14),(-.29,.95),2.5,.76),
    'Wesbrook':((1280,-1651.12,80.31),(.89,.45),2.9,.86),
    'SouthCampus':((1792,-2537,49.98),(.70,.72),2.4,.80),
    'Acadia':((1363,-512,100.23),(-.89,-.45),3.25,1.15),
    'WestWalk':((-262.95,-256,78.01),(.47,-.88),2.8,.87),
    'CampusCore':((0,-115,89.93),(-.47,.88),2.8,.72),
    'ExtendedMall':((-107,127,88.25),(.47,-.88),3.25,1.06),
    'CourtNorth':((-53.76,29.43,89.46),(-.47,.88),3.15,1.1),
    'WestLibrary':((-121,0,85.15),(-.47,.88),3.1,1.25)}
def cameras(scene):
    if 'NorthWalk' in scene.objects:return
    col=bpy.data.collections.new('19 | Campus walks and survey')
    scene.collection.children.link(col)
    def add(name,eye,target,lens=31,scale=None):
        c=bpy.data.cameras.new(name)
        o=bpy.data.objects.new(name,c);col.objects.link(o)
        o.location=eye;o.rotation_euler=(Vector(target)-Vector(eye)).to_track_quat('-Z','Y').to_euler()
        c.clip_end=16000;c.clip_start=.075;c.lens=lens
        if scale:
            c.type='ORTHO';c.ortho_scale=scale
        else:
            c.dof.focus_distance=(Vector(target)-Vector(eye)).length
            c.dof.use_dof=True;c.dof.aperture_fstop=13
    for name,((x,y,z),(dx,dy),r,h) in VIEWS.items():
        add(name,(x-dx*r,y-dy*r,z+h),(x+dx*.47,y+dy*.47,z+.09),33)
    add('AxisWide',(-108,127,89.78),(-76,72,87),26)
    add('NorthUp',(512,-896,5300),(512,-896,0),scale=7950)
    add('CampusEast',(-525,-784,644),(150,-300,47),scale=1270)
    add('FullCampus',(3200,-2150,3700),(512,-896,0),scale=7120)
    add('MallOblique',(-371,-189,331),(-72,26,84),scale=484)
    bpy.context.view_layer.update()

if __name__=='__main__':
    opt=args();scene=bpy.context.scene
    cameras(scene);setup(scene,opt);render(scene,opt)
