"""Sauder rear elevations. Preserve Main Mall, tower mass, and Angus arcade."""
from math import sin, cos, pi
import random

import bpy
import numpy as np
from mathutils import Vector
from Campus_Access import Grade, camera, group
import Garden_Materials as gm
from Maquette import Form
from WestStudies_CIRS import span
from WestStudies_Audain import palette, letters, SCANS


VIEWS = ('AngusCourt','AngusLane')
RING = [(-141.421,-165.302),(-153.692,-165.28),(-153.69,-177.863),
        (-149.265,-177.9),(-149.229,-185.593),(-142.701,-185.594),
        (-142.689,-190.037),(-135.475,-190.019),(-135.468,-193.093),
        (-155.636,-193.125),(-155.621,-226.618),(-135.061,-226.513),
        (-135.061,-233.406),(-166.905,-233.286),(-166.995,-239.055),
        (-165.704,-239.055),(-165.734,-244.12),(-167.052,-244.105),
        (-167.052,-249.8),(-132.719,-249.667),(-132.756,-259.411),
        (-109.267,-259.465),(-109.3,-165.282)]


class Returns:
    """Secondary wall and entry details applied to retained perimeter meshes."""
    def __init__(self,scene,code,uid,title,tag):
        self.frame = scene.objects['EPSG 32610 · Garden frame']
        self.world = self.frame.matrix_world.copy()
        self.tin = Grade(scene)
        self.col = group(scene,'West | '+title,tag)
        self.title = title
        self.uid = uid
        self.rng = random.Random(int(uid[3:]))
        self.top = self.height(scene,code,uid)
        self.pal = palette(tag)
        (self.fill,self.panes,self.frames,self.cap,self.entry,self.trim,self.blocks) = [
            Form() for _ in range(7)]
        self.stats = dict(window_lights=0,entries={})

    def grade(self,q):
        return self.tin(*(self.world@Vector((*q,0))).xy)

    def height(self,scene,code,uid):
        raw = next(o for o in scene.objects if o.name.startswith('BLD_'+code+'_'))
        assert raw['uid']==uid
        local = self.world.inverted()@raw.matrix_world
        return max((local@v.co).z for v in raw.data.vertices)

    def base(self,w,mat,top=None,low=85.):
        H = top or self.top
        w.box(self.fill,.092,w.span/2,(low+H)*.5,.243,w.span,H-low,mat)
        w.box(self.cap,.141,w.span/2,H-.049,.397,w.span+.158,.223,mat)
        w.box(self.cap,.179,w.span/2,H+.109,.448,w.span+.178,.071,self.pal[9])

    def window(self,w,u,z,width,height,n,tint=None,edge=None):
        a,b = u-width/2,u+width/2
        mat = edge or self.pal[11]
        w.box(self.frames,.247,u,z+height/2,.111,width+.115,height+.108,mat)
        for i in range(n):
            l,r = a+i*width/n,a+(i+1)*width/n
            w.sheet(self.panes,.312,l,r,z,z+height,tint or self.rng.choice(self.pal[1]))
            w.box(self.frames,.348,l,z+height/2,.097,.066,height+.07,mat)
            self.stats['window_lights'] += 1
        w.box(self.frames,.348,b,z+height/2,.097,.066,height+.061,mat)
        w.box(self.trim,.339,u,z-.034,.274,width+.272,.094,self.pal[4])

    def door(self,w,u,idx,z=None,pair=False,mat=None):
        h = self.grade(w.p(.619,u,0).xy)+.056 if z is None else z
        self.stats['entries'][str(idx)] = [round(v,3) for v in w.p(.517,u,h)]
        width = 2.024 if pair else 1.029
        w.box(self.entry,.421,u,h+1.286,.198,width+.211,2.591,mat or self.pal[11])
        w.sheet(self.panes,.528,u-width/2,u+width/2,h+2.144,h+2.503,self.pal[1][4])
        for s in ((-1,1) if pair else (0,)):
            c = u+s*.514
            w.sheet(self.panes,.526,c-.457,c+.457,h+.233,h+2.045,self.pal[1][5])
            w.box(self.entry,.617,c+(-s*.389 if s else .384),h+1.085,.173,.051,.462,self.pal[9])
            w.box(self.entry,.553,c,h+.895,.082,.979,.069,self.pal[9])
        w.box(self.entry,.503,u,h-.049,.937,width+.238,.127,self.pal[5])
        return h

    def publish(self,views,extra=()):
        for f,n in [(self.fill,'Return walls'),(self.panes,'Office glass'),(self.frames,'Frames'),
                    (self.cap,'Roof edges'),(self.entry,'Entries'),(self.trim,'Sills'),
                    (self.blocks,'Ground contact'),*extra]:
            if not f.v:
                continue
            o = gm.asset(self.col,self.title+' | '+n,f,origin=np.mean(f.v,axis=0))
            o.parent = self.frame
            if f is self.blocks:
                o['collider'] = 'mesh'
        for name,x,y,aim,lens in views:
            camera(self.col,name,(x,y,self.grade((x,y))+1.642),aim,lens).parent=self.frame
        return dict(uid=self.uid,testing='pending',cameras=[v[0] for v in views],
                    meshes=sum(o.type=='MESH' for o in self.col.objects),
                    colliders=sum('collider' in o for o in self.col.objects),**self.stats)


def build(scene):
    k = Returns(scene,'ANGU','VBL10067','Henry Angus court','AngusCourtMall')
    k.col['source'] = 'UBC VBL10067, UBC Studios June 2022. Retain BusinessMall frontage.'
    pale,blue,frit,grey,cast,pave,gravel,wood,fir,al,black,mullion,letter,navy = k.pal
    gm.basic('ang_teal',(.149,.326,.288),.218,.412,'Angus | Blue green spandrel')
    gm.basic('ang_smoke',(.091,.158,.159),.242,.391,'Angus | Dark turquoise')
    w = [span(a,b) for a,b in zip(RING,RING[1:])]
    ribs,atrium,canopy = Form(),Form(),Form()
    for j,wall in enumerate(w[:21]):
        k.base(wall,cast if j not in (8,9,10) else grey)
        if j in (8,9,10,13,14,15,16,17,18):
            continue
        n = max(1,round(wall.span/3.664))
        for t in range(n):
            u = (t+.5)*wall.span/n
            width = wall.span/n-.793
            if width<.733:
                continue
            for floor in range(6):
                z = 95.481+floor*4.024
                k.window(wall,u,z,width,2.612,2)
                wall.box(ribs,.349,u,z+2.829,.211,width+.114,.381,pale[1])
            if j in (1,3,12,20):
                k.window(wall,u,90.832,width,3.033,2)
    # South tower. A narrow full-height glazed stair sits inside two
    # ribbed concrete blades with a wider upper glass crown.
    stair = w[15]
    for j in range(8):
        z = 90.485+j*3.714
        k.window(stair,2.522,z,1.571,3.409,2,blue[5],al)
        stair.box(ribs,.376,2.519,z-.128,.193,1.836,.248,pale[1])
    for j in (13,14,15,16,17):
        f = w[j]
        for n in range(max(3,round(f.span/.181))):
            u = .078+n*.181
            if j==15 and abs(u-2.519)<.973:
                continue
            f.box(ribs,.288,u,103.438,.204,.088,27.971,cast)
        if j in (13,17):
            k.window(f,f.span/2,117.674,f.span-.442,2.626,4,blue[5],al)
    f = w[18]
    for t in range(10):
        u = f.span*(t+.5)/10
        f.box(ribs,.303,u-f.span/20,104.433,.456,.398,31.178,pale[1])
        for j in range(8):
            z = 90.537+j*3.707
            k.window(f,u,z,2.914,2.411,3,None,al)
            f.box(ribs,.266,u,z+2.988,.168,2.943,1.095,pale[2])
    # Blue-green court with alternating opacified lights, two levels
    # of concrete above the old curved cornice line and four diffusers.
    for i,n in ((8,15),(9,24),(10,15)):
        f = w[i]
        for j in range(n):
            a,b = f.span*j/n,f.span*(j+1)/n
            for t in range(4):
                z = 90.167+t*4.733
                k.window(f,(a+b)*.5,z,b-a-.06,4.608,1,
                         k.rng.choice([blue[0],blue[1],'ang_teal','ang_smoke',blue[5]]),al)
                if (j+t)%4==0:
                    f.box(atrium,.365,(a+b)*.5,z+1.447,.076,b-a-.087,.883,'ang_teal')
            for t in range(2):
                k.window(f,(a+b)*.5,111.363+t*4.162,b-a-.123,2.642,1)
            h = 109.53+1.132*sin((j+.5)*pi/n)
            f.box(canopy,.626,(a+b)*.5,h,1.298,b-a+.03,.164,al)
            f.box(canopy,.557,(a+b)*.5,h-.231,1.145,b-a,.335,grey)
        for j in range(8):
            u = f.span*(j+.5)/8
            f.box(ribs,.281,u,109.834,.063,f.span/8-.021,1.818,pale[2])
    for i in range(4):
        u = 5.448+i*7.571
        centre = w[9].p(.429,u,101.677)
        pts = [w[9].p(.411,u+v,101.677+t) for v,t in ((0,-1.142),(1.429,0),(0,1.142),(-1.429,0))]
        atrium.add([*pts,centre+Vector((-.379,0,0))],[(0,1,4),(1,2,4),(2,3,4),(3,0,4)],letter)
    for idx,i,u in [(451,18,32.914),(239,5,3.024),(238,11,2.589),(1257,2,3.008),
                    (1451,1,10.312),(1452,11,6.061),(1453,12,10.637),(1454,12,13.026)]:
        z = k.door(w[i],u,idx)
        w[i].box(canopy,.786,u,z+2.758,1.647,1.963,.112,al)
    # Short concrete ledges along the west court.
    for u in (5.472,15.623,26.891):
        z = k.grade(w[9].p(1.076,u,0).xy)
        w[9].box(k.blocks,.881,u,z+.194,.771,4.471,.586,cast)
        for t in range(5):
            w[9].box(k.trim,.608+t*.143,u,z+.507,.122,4.463,.066,wood)
    return k.publish([(VIEWS[0],-172.642,-221.184,(-155.633,-207.842,97.539),21.709),
                      (VIEWS[1],-179.242,-245.748,(-165.776,-241.345,99.063),19.219)],
                     [(ribs,'Ribbed precast'),(atrium,'Diamond lights'),(canopy,'Shallow arc')])
