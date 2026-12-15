"""Shared exterior detailing for the adjoining SRC and Aquatic Centre."""
from math import atan2, ceil
from random import Random

import bpy
from mathutils import Matrix, Vector
from Campus_Access import Grade, camera, group
import Garden_Materials as gm
from Maquette import Form
from RecreationStudies_RecNorth import Run


def scan_table(code):
    return {
        code+' | Cast': ('Architecture/concrete_wall_008_base.jpg', [.987,1.031,1.061]),
        code+' | Pale tread': ('Architecture/concrete_wall_007_base.jpg', [1.32,1.32,1.28]),
        code+' | Stain': ('Architecture/concrete_wall_008_base.jpg', [.518,.541,.535]),
        code+' | Silver roof': ('Architecture/concrete_wall_007_base.jpg', [1.74,1.80,1.824]),
    }


class Site:
    def __init__(self, scene, code, uid, number, title, module, sources):
        assert scene.unit_settings.scale_length == 1.
        assert (scene['Easting'],scene['Northing']) == (481536,5457152)
        src, = [o for o in scene.objects if o.name.startswith('BLD_'+code+'_')]
        assert src['uid'] == uid and code+' | Campus envelope' in scene.objects
        self.code = code
        self.col = group(scene, str(number)+' | '+title, module)
        self.col['sources'] = sources
        self.frame = scene.objects['EPSG 32610 · Garden frame']
        self.M = self.frame.matrix_world.copy()
        self.tin = Grade(scene)
        self.rng = Random(int(uid[3:]))
        w = self.M.inverted() @ src.matrix_world
        self.pts = [w @ v.co for v in src.data.vertices]
        self.peak = max(v.z for v in self.pts)
        self.origin = sum(self.pts, Vector((0.,0.,0.)))/len(self.pts)
        self.stats = dict(uid=uid, roof_peak_m=round(self.peak,4), panes=0, doors=0,
                          door_fits={}, controller_legs=[])
        self.shell, self.trim, self.lights, self.glass, self.entries = (Form() for _ in range(5))
        self.site, self.bars, self.letters, self.walk = (Form() for _ in range(4))
        self.finishes()

    def ground(self, x, y):
        return self.tin(*(self.M @ Vector((x,y,0.))).xy)

    def point(self, xy):
        v = min(self.pts,key=lambda p:(p.xy-Vector(xy)).length)
        assert (v.xy-Vector(xy)).length < .005, (v,xy)
        return tuple(v.xy)

    def key(self, label):
        return self.code+' | '+label

    def basic(self, label, color, rough=.71, metal=.0):
        name = self.key(label)
        gm.basic(name,color,rough,metal,name)
        return name

    def finishes(self):
        for name, (file, tint) in scan_table(self.code).items():
            m = bpy.data.materials['Garden | Cast' if '008' in file else 'Garden | Coping'].copy()
            m.name = name
            mix = next(n for n in m.node_tree.nodes if n.type=='MIX_RGB'
                       and n.blend_type=='MULTIPLY' and not n.inputs[2].is_linked)
            mix.inputs[2].default_value = (*tint,1.)
            m.diffuse_color = (*[v*.21 for v in tint],1.)
            gm.materials[name] = m
            gm.meters[name] = 3.16
        self.stone, self.tread, self.stain, self.roof = [
            self.key(x) for x in ('Cast','Pale tread','Stain','Silver roof')]
        self.daylight = ['Street | Reflected daylight '+str(i) for i in range(5)]
        for name in self.daylight:
            gm.materials[name] = bpy.data.materials[name]
            gm.meters[name] = 1.
        self.black = self.basic('Recess',(.009,.012,.014),.54,.11)
        self.al = self.basic('Aluminium',(.312,.338,.344),.33,.64)
        self.dark = self.basic('Graphite',(.041,.047,.052),.38,.39)
        self.white = self.basic('Warm white',(.697,.705,.697),.38,.17)
        self.pearl = self.basic('Powder coating',(.489,.527,.533),.4,.22)
        self.blue = self.basic('Blue enamel',(.008,.034,.182),.31,.34)
        self.rail = self.basic('Satin steel',(.196,.203,.209),.29,.79)

    def put(self, f, title, bevel=0., collider=False):
        if not f.v:
            return
        o = gm.asset(self.col,self.key(title),f,bevel,self.origin)
        o.parent = self.frame
        if bevel:
            o.modifiers[0].segments = 1
        if collider:
            o['collider'] = 'mesh'
        return o

    def solid(self, title, center, size, rot=None):
        assert min(size) > .001
        ob = bpy.data.objects.new(self.key(title),None)
        self.col.objects.link(ob)
        ob.location, ob.parent = center, self.frame
        if rot is not None:
            ob.rotation_euler = rot.to_euler()
        ob.empty_display_size = .027
        ob['collider'], ob['size_m'] = 'box', list(size)

    def wall(self, w, low, high, mat=None, collider=True):
        w.panel(self.shell,0,w.length,low,high,high,0.,mat or self.stone)
        if collider:
            self.solid('Wall contact',w.p(-.181,w.length/2,(low+high)/2),
                       (.484,w.length+.063,high-low),w.r)

    def volume(self, points, low, high, mat=None, collider=True):
        walls = [Run(a,b) for a,b in zip(points,points[1:]+points[:1])]
        for wall in walls:
            self.wall(wall,low,high,mat,collider)
        self.shell.add([(*p,high) for p in points],[tuple(range(len(points)))],self.roof)
        self.shell.add([(*p,low) for p in points],[tuple(reversed(range(len(points))))],self.dark)
        return walls

    def line(self, a, b, r=.022, k=None):
        self.bars.stem(a,b,r,r,k or self.rail,8)

    def beam(self, a, b, dx, dy, k, f=None):
        a,b = Vector(a),Vector(b)
        assert (a-b).length > .0001
        (f or self.trim).box((a+b)/2,(dx,dy,(a-b).length),k,(b-a).to_track_quat('Z','Y').to_matrix())

    def window(self,w,u0,u1,z0,z1,n,rows=(),d=.12,tone=None,sill=True):
        tone = tone or self.al
        pitch = (u1-u0)/n
        levels = (z0,*rows,z1)
        w.box(self.trim,d-.053,(u0+u1)/2,(z0+z1)/2,.098,u1-u0+.041,z1-z0+.054,self.black)
        for i in range(n):
            left = u0+i*pitch
            for lo,hi in zip(levels,levels[1:]):
                w.panel(self.glass,left+.018,left+pitch-.018,lo+.017,hi-.017,hi-.017,
                        d,self.rng.choice(self.daylight))
                self.stats['panes'] += 1
        for i in range(n+1):
            w.box(self.trim,d+.027,u0+i*pitch,(z0+z1)/2,.126,.061,z1-z0+.012,tone)
        for z in levels:
            w.box(self.trim,d+.016,(u0+u1)/2,z,.115,u1-u0,.063,tone)
        if sill:
            w.box(self.trim,d+.021,(u0+u1)/2,z0-.053,.273,u1-u0+.145,.064,self.stone)

    def door(self, w, xy, z, leaves=2, d=.128, metal=False, label=None):
        u = (w.r.transposed() @ (Vector((*xy,0.))-w.o)).y
        fit = (w.p(0.,u,0).xy-Vector(xy)).length
        self.stats['door_fits'][label or str(xy)] = round(fit,3)
        self.stats['doors'] += 1
        width = leaves*.99
        assert u > width/2-.02 and w.length-u > width/2-.02, (xy,u,w.length)
        w.box(self.entries,d-.052,u,z+1.16,.101,width+.16,2.342,self.black)
        for i in range(leaves):
            a = u-width/2+.495+i*.99
            hinge = -1 if i%2 else 1
            if metal:
                w.box(self.entries,d+.012,a,z+1.136,.044,.98,2.258,self.dark)
            else:
                w.panel(self.glass,a-.46,a+.46,z+.19,z+2.209,z+2.209,d+.011,
                        self.rng.choice(self.daylight))
                self.stats['panes'] += 1
                for edge in (-.452,.452):
                    w.box(self.entries,d+.044,a+edge,z+1.128,.091,.071,2.239,self.al)
                for h,height in ((.113,.211),(1.02,.117),(2.187,.109)):
                    w.box(self.entries,d+.049,a,z+h,.094,.95,height,self.al)
            for h in (.805,1.211):
                self.line(w.p(d+.07,a+hinge*.331,z+h),w.p(d+.172,a+hinge*.331,z+h),.016)
            self.line(w.p(d+.172,a+hinge*.331,z+.764),w.p(d+.172,a+hinge*.331,z+1.252),.018)
        w.box(self.entries,d+.077,u,z+.015,.332,width+.065,.029,self.al)
        w.box(self.entries,d+.024,u,z+2.302,.215,width+.187,.128,self.al)
        for i in (-1,1):
            w.box(self.entries,d+.045,u+i*(width/2+.051),z+1.144,.205,.086,2.288,self.al)

    def sign(self,w,u,z,d,width,body,k=None):
        t = bpy.data.curves.new(self.code+' lettering','FONT')
        t.body, t.align_x, t.align_y = body,'CENTER','CENTER'
        t.space_character, t.resolution_u, t.extrude = 1.08,3,.015
        o = bpy.data.objects.new(self.code+' lettering',t)
        self.col.objects.link(o)
        try:
            mesh = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        finally:
            bpy.data.objects.remove(o,do_unlink=True)
            bpy.data.curves.remove(t)
        try:
            scale = width/(max(v.co.x for v in mesh.vertices)-min(v.co.x for v in mesh.vertices))
            self.letters.add([w.p(d+v.co.z*scale,u+v.co.x*scale,z+v.co.y*scale) for v in mesh.vertices],
                             [tuple(t.vertices) for t in mesh.loop_triangles if t.area*scale*scale>1.e-9],
                             k or self.white)
        finally:
            bpy.data.meshes.remove(mesh)

    def guard(self, a, b, height=1.04, low=True):
        a,b = Vector(a),Vector(b)
        n = max(1,ceil((a-b).length/1.65))
        up = Vector((0.,0.,1.))
        for h in ((.19,.525,.81,height) if low else (height,)):
            self.line(a+h*up,b+h*up,.024 if h==height else .013)
        for i in range(n+1):
            p = a.lerp(b,i/n)
            self.line(p-.069*up,p+height*up,.026)
            self.line(p-.019*up,p+.043*up,.053,self.dark)
        mid = (a+b)/2
        w = Run(tuple(a.xy),tuple(b.xy))
        self.solid('Rail contact',(mid.x,mid.y,mid.z+height/2),
                   (.083,w.length,height+abs(a.z-b.z)),w.r)

    def strip(self, a, b, width, stairs=0, rails=(), depth=.18, seams=0):
        """The simple contact plane bridges tread nosings in both directions."""
        a,b = Vector(a),Vector(b)
        w = Run(tuple(a.xy),tuple(b.xy))
        length, half = w.length,width/2
        if stairs:
            assert b.z > a.z
        n = stairs or 1
        for i in range(n):
            u,v = i*length/n,(i+1)*length/n
            z1 = a.z + (b.z-a.z)*(i+1)/n
            z0 = z1 if stairs else a.z
            if stairs:
                w.box(self.walk,0,(u+v)/2,z1-depth/2,width,v-u,depth,self.tread)
                w.box(self.walk,0,u+.035,z1+.001,width-.037,.03,.004,self.stain)
            else:
                self.walk.add([w.p(d,t,z-dz) for dz in (depth,0.)
                               for d,t,z in ((-half,u,z0),(half,u,z0),(half,v,z1),(-half,v,z1))],
                              [(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],self.tread)
        slope = w.r @ Matrix.Rotation(atan2(b.z-a.z,length),3,'X')
        self.solid('Approach contact',(a+b)/2-slope.col[2]*.065,
                   (width,(b-a).length+.002,.13),slope)
        for side in rails:
            q = side*(half-.08)
            self.guard(w.p(q,0,a.z),w.p(q,length,b.z))
        for i in range(1,seams):
            w.box(self.site,0,length*i/seams,a.z+(b.z-a.z)*i/seams+.002,width-.014,.011,.006,self.stain)

    def eye(self,name,x,y,aim,lens=23.,z=None):
        z = self.ground(x,y) if z is None else z
        camera(self.col,name,(x,y,z+1.64),aim,lens).parent = self.frame

    def finish(self):
        self.put(self.shell,'Exterior shell')
        self.put(self.trim,'Flashing mullions and reveals')
        self.put(self.lights,'Exterior light fittings')
        self.put(self.glass,'Glazing')
        self.put(self.entries,'Door leaves and frames',.003)
        self.put(self.site,'Site concrete and joints')
        self.put(self.bars,'Brushed tubes and guards')
        self.put(self.letters,'Building identification')
        self.put(self.walk,'Exterior walks and steps')
        bpy.context.view_layer.update()
        self.stats['colliders'] = sum('collider' in o for o in self.col.objects)
        return self.stats
