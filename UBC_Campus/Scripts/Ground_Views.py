"""Paired, physically identical ground-study cameras for Library Garden v003 and v004."""
import sys,bpy,math
from pathlib import Path
from mathutils import Vector
sys.path.insert(0,str(Path(__file__).parent))
from Garden_Render import args,setup,render
def cameras(scene):
    name='14 | Ground-level studies'
    if name in bpy.data.collections:return
    layer=bpy.data.collections.new(name);scene.collection.children.link(layer)
    root=next(o for o in scene.objects if 'utm_east' in o)
    def add(name,eye,motif,f,shift=0):
        c=bpy.data.cameras.new(name);c.lens=f;c.clip_end=800;c.clip_start=.035;c.shift_y=shift
        o=bpy.data.objects.new(name,c);layer.objects.link(o);o.parent=root;o.location=eye
        o.rotation_euler=(Vector(motif)-Vector(eye)).to_track_quat('-Z','Y').to_euler()
        c.dof.focus_distance=(Vector(motif)-Vector(eye)).length
        c.dof.aperture_fstop=10.;c.dof.use_dof=True
    add('Flight',(-35.55,-17.4,81.83),(-31.7,-14.99,81.52),32)
    add('Rise',(-20.4,-12.1,83.99),(-16.3,-10.35,83.85),28)
    add('Bend',(-28.86,-13.42,83.15),(-25.64,-11.21,82.36),34)
    add('Path',(-22.8,-9.35,83.87),(-19.4,-11.59,82.99),28)
    add('Margin',(1.,-21.,87.58),(3.9,-18.8,86.83),38)
    add('Paving',(4.58,-23.72,87.96),(4.13,-18.6,86.81),31)
    add('GardenBed',(5.45,-14.89,87.53),(3.22,-12.2,86.69),36)
    add('Square',(4.3,-22.6,87.45),(10.53,-18.8,87.29),28)
    add('Curb',(1.79,-24.35,87.32),(3.87,-23.31,86.61),45)
    add('Court',(18.3,-25.3,87.95),(21.6,-19.3,87.32),31)
    add('Grain',(-70.61,-9.80,90.61),(-67.99,-6.23,89.97),37)
    add('Landing',(-36.54,-19.15,81.46),(-34.11,-16.1,80.89),31)
    add('Ribbon',(-33.3,-17.10,81.37),(-31.37,-15.11,81.43),39)
    add('LawnEdge',(4.98,-19.18,87.15),(3.71,-16.32,86.71),47)
    add('Overlook',(-39.06,-20.2,83.77),(-25,-10,83.72),36)
    add('Crossing',(-23.08,-8.96,83.35),(-25.77,-11.16,82.14),38)
    bpy.context.view_layer.update()
if __name__=='__main__':
    s=bpy.context.scene;opt=args();setup(s,opt);cameras(s);render(s,opt)
