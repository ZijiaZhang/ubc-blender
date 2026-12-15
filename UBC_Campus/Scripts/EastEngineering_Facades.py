"""Metric facade and small works tools for the East Mall exteriors."""
from math import atan2, ceil, hypot
from random import Random

import bpy
from mathutils import Matrix, Vector
import numpy as np

from Campus_Access import Grade, camera, group
from EastEngineering_Design import Face
from EastEngineering_Brimacombe import _lettering, _volume
from Maquette import Form
import Garden_Materials as gm


def edge(points,i):
    x,y = points[i]
    a,b = points[(i+1)%len(points)]
    return Face(x,y,atan2(b-y,a-x)),hypot(b-y,a-x)


class Exterior:
    def __init__(self,scene,title,module,uid,code,sources,scans):
        self.frame = scene.objects['EPSG 32610 · Garden frame']
        self.world = self.frame.matrix_world.copy()
        self.tin = Grade(scene)
        self.col = group(scene,'Engineering | '+title,module)
        self.col['source_uid'] = uid
        self.col['sources'] = sources
        self.code = code
        self.stats = dict(uid=uid,doors={},cameras=[],lights=0)
        self.rng = Random(int(uid[3:]))
        self.forms = {}
        self.scans = []
        for tag,(source,tint) in scans.items():
            mat = bpy.data.materials['Garden | Cedar' if 'wood' in source else 'Garden | Coping'].copy()
            mat.name = tag
            mult = next(n for n in mat.node_tree.nodes if n.type=='MIX_RGB'
                        and n.blend_type=='MULTIPLY' and not n.inputs[2].is_linked)
            mult.inputs[2].default_value = (*tint,1.)
            self.scans.append(self.use(tag,3.041))
        self.glass = [self.use('Street | Reflected daylight '+str(i)) for i in range(5)]
        self.zinc,self.alum,self.slate,self.black,self.white,self.opal = [self.use(n) for n in (
            'Learners | zinc','Garden | Aluminium','Garden | Slate','Street | Black gasket',
            'IBLC | Porcelain','Barber | Opal')]
        self.alloy = self.paint('Silver flashing',(.457,.483,.493),.369,.477)
        self.steel = self.paint('Window profile',(.027,.036,.046),.37,.511)
        self.navy = self.paint('Sign blank',(.008,.029,.114),.36,.187)
        self.body = self.form('Stepped roof volumes',True)
        self.frames = self.form('Mullions and gaskets')
        self.glazing = self.form('Exterior glazing')
        self.clear = self.form('Entry and stair glass')
        self.flash = self.form('Hardware and returns')
        self.doors = self.form('Door leaves',True)
        self.signs = self.form('Signage and numbers')
        self.vents = self.form('Louvers and caps')

    def ground(self,x,y):
        return self.tin(*(self.world @ Vector((x,y,0))).xy)

    def use(self,name,scale=1.):
        key = self.code+'_'+name
        gm.materials[key] = bpy.data.materials[name]
        gm.meters[key] = scale
        return key

    def paint(self,name,rgb,rough=.443,metal=.312):
        key = self.code+'_'+name
        gm.basic(key,rgb,rough,metal,self.code+' | '+name)
        return key

    def form(self,name,solid=False):
        if name not in self.forms:
            self.forms[name] = (Form(),solid)
        return self.forms[name][0]

    def prism(self,ring,lo,hi,mat):
        _volume(self.body,ring,lo,hi,mat)

    def box(self,label,xyz,size,R=None):
        ob = bpy.data.objects.new(self.code+' | '+label,None)
        self.col.objects.link(ob)
        ob.parent = self.frame
        ob.location = xyz
        ob.empty_display_size = .067
        ob['collider'] = 'box'
        ob['size_m'] = size
        if R is not None:
            ob.rotation_euler = R.to_euler()

    def finish(self,poses):
        for label,(form,solid) in self.forms.items():
            if not form.f:
                continue
            ob = gm.asset(self.col,self.code+' | '+label,form,0.,np.mean(form.v,axis=0))
            ob.parent = self.frame
            if solid:
                ob['collider'] = 'mesh'
        for label,x,y,target,lens in poses:
            camera(self.col,label,(x,y,self.ground(x,y)+1.64),target,lens).parent = self.frame
            self.stats['cameras'].append(label)
        self.stats['colliders'] = sum('collider' in o for o in self.col.objects)
        return self.stats

    @staticmethod
    def span(form,a,b,width,height,mat):
        p,q = Vector(a),Vector(b)
        d = q-p
        axis = Matrix.Rotation(atan2(d.y,d.x),3,'Z') @ Matrix.Rotation(-atan2(d.z,d.xy.length),3,'Y')
        form.box((p+q)*.5,(d.length,width,height),mat,axis)

    def letters(self,f,text,u,d,z,width,mat=None):
        _lettering(self.col,self.signs,f,text,u,d,z,width,mat or self.white)

    def pane(self,f,u,d,z,width,height,clear=False):
        form = self.clear if clear else self.glazing
        form.add([f.point(u+x*width/2,d,z+y*height/2) for x,y in
                  ((-1,-1),(1,-1),(1,1),(-1,1))],[(0,1,2,3)],self.glass[self.rng.choice((0,0,1,2,3,4))])
        self.stats['lights'] += 1

    def window(self,f,a,b,lo,hi,n,rows=1,d=.074,mat=None,clear=False):
        finish = mat or self.steel
        h = (hi-lo)/rows
        us = [a+(b-a)*j/n for j in range(n+1)] if isinstance(n,int) else [a,*n,b]
        f.put(self.frames,(a+b)/2,d-.042,(lo+hi)/2,b-a+.069,.077,hi-lo+.091,self.black)
        for u,v in zip(us,us[1:]):
            for j in range(rows):
                self.pane(f,(u+v)/2,d+.011,lo+(j+.5)*h,v-u-.043,h-.051,clear)
        for u in us:
            f.put(self.frames,u,d+.041,(lo+hi)/2,.053,.091,hi-lo+.094,finish)
        for j in range(rows+1):
            f.put(self.frames,(a+b)/2,d+.038,lo+j*h,b-a+.07,.101,.061,finish)
        f.put(self.flash,(a+b)/2,d+.087,lo-.051,b-a+.102,.202,.044,self.zinc)

    def grille(self,f,u,z,w,h,n,d=.106):
        f.put(self.vents,u,d-.023,z,w,.079,h,self.black)
        for i in range(n):
            f.put(self.vents,u,d+.022,z+(i+.5-n*.5)*h/n,w-.024,.119,h/n*.479,self.zinc)
        for sign in (-1,1):
            f.put(self.vents,u+sign*.5*w,d+.034,z,.053,.141,h+.061,self.alloy)

    def door(self,idx,x,y,angle,count=1,colour=None,glass=True,width=1.011,z=None):
        f = Face(x,y,angle)
        z = self.ground(x,y)+.019 if z is None else z
        mat = colour or self.steel
        self.stats['doors'][str(idx)] = [x,y,round(float(z),4)]
        for i in range(count):
            u = (i-(count-1)*.5)*width
            f.put(self.doors,u,.072,z+1.16,width-.012,.131,2.346,mat)
            if glass:
                self.pane(f,u,.155,z+1.207,width-.143,2.083,True)
                f.put(self.flash,u,.203,z+1.031,width-.132,.09,.064,mat)
            f.put(self.flash,u,.162,z+.126,width-.104,.059,.172,self.zinc)
            sign = 1 if i==0 else -1
            for j in range(3):
                f.put(self.flash,u-sign*(width*.5-.053),.179,z+.341+j*.763,.046,.064,.133,self.alloy)
            v = u+sign*(width*.5-.133)
            for dz in (.816,1.319):
                f.put(self.flash,v,.223,z+dz,.035,.163,.031,self.alum)
            self.flash.stem(f.point(v,.303,z+.788),f.point(v,.303,z+1.35),.022,.022,self.alum,10)
        for j in range(count+1):
            f.put(self.frames,(j-.5*count)*width,.148,z+1.19,.077,.131,2.382,mat)
        f.put(self.frames,0.,.15,z+2.39,count*width+.18,.177,.113,mat)
        f.put(self.flash,.5*count*width+.18,.133,z+1.202,.131,.104,.255,self.steel)
        f.put(self.flash,.5*count*width+.18,.191,z+1.249,.093,.015,.054,self.opal)
        return f,z

    def pavement(self,x0,x1,y0,y1,mat,pitch=1.38):
        flags = self.form('Approach paving')
        n,m = ceil((x1-x0)/pitch),ceil((y1-y0)/pitch)
        step,run = (x1-x0)/n,(y1-y0)/m
        for i in range(n):
            for j in range(m):
                xx = np.linspace(x0+i*step+.005,x0+(i+1)*step-.005,4)
                yy = np.linspace(y0+j*run+.005,y0+(j+1)*run-.005,4)
                pts = [(x,y,self.ground(x,y)+.017) for x in xx for y in yy]
                flags.add(pts,[(k,k+4,k+5,k+1) for k in range(12) if k%4<3],mat)
