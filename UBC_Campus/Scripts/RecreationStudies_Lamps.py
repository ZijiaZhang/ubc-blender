"""Small exterior fixtures. Coloured emitting faces only, no global lighting."""
from math import cos, pi, sin
import Garden_Materials as gm


class Lamps:
    def __init__(self,s):
        self.s=s
        self.lens=s.key('Opal lamp')
        shade=(.917,.762,.513)
        _,bs=gm.basic(self.lens,shade,.278,.021,self.lens)
        bs.inputs['Emission Color'].default_value=(*shade,1.)
        bs.inputs['Emission Strength'].default_value=1.72
        s.stats.update(additional_lenses=0)

    def disc(self,x,y,z,r=.114):
        s=self.s
        for z0,z1,r0,r1,k in ((.016,.064,r,r*.842,s.rail),(.003,.019,r,r,s.dark),
                               (-.004,.003,r*.846,r*.846,self.lens)):
            s.lights.stem((x,y,z+z0),(x,y,z+z1),r0,r1,k,12)
        s.stats['additional_lenses']+=1

    def box(self,w,d,u,z,width=.61):
        s=self.s
        w.box(s.lights,d,u,z,.113,width,.086,s.dark)
        w.box(s.lights,d+.054,u,z-.024,.024,width-.067,.044,self.lens)
        w.box(s.lights,d+.028,u,z-.047,.051,width-.067,.023,self.lens)
        s.stats['additional_lenses']+=1

    def path(self,x,y,z,height=.774,r=.103):
        s=self.s
        for a,b,ratio,k in ((-.086,.058,1.341,s.stain),(.053,height-.194,1.,s.dark),
                            (height-.194,height-.032,.915,self.lens),(height-.032,height,1.121,s.rail)):
            s.lights.stem((x,y,z+a),(x,y,z+b),r*ratio,r*ratio,k,12)
        for j in range(4):
            a=j*pi/2
            p,q=x+.933*r*cos(a),y+.933*r*sin(a)
            s.line((p,q,z+height-.206),(p,q,z+height-.025),.014,s.dark)
        s.solid('Path light',(x,y,z+height*.434),(r*2.337,r*2.337,height+.178))
        s.stats['additional_lenses']+=1

