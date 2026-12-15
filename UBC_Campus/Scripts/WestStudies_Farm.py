"""The Barn. West yard and north pedestrian edge. Keep WestGateMall intact."""
from math import pi, sin, cos, atan2, ceil
import random
import bpy
import numpy as np
from mathutils import Vector
from Campus_Access import Grade, camera, group
from Maquette import Form
import Garden_Materials as gm
from WestStudies_Audain import palette, letters, SCANS
from WestStudies_CIRS import span


VIEWS = ('WestFarmCourt','WestFarmLane')


class Edge:
    """Small exterior additions that sit on the actual exported terrain."""
    def __init__(self,scene,tag,title,source,ids):
        self.frame = scene.objects['EPSG 32610 · Garden frame']
        self.world = self.frame.matrix_world.copy()
        self.tin = Grade(scene)
        self.col = group(scene,'West | '+title,tag)
        self.col['source'] = source
        self.name,self.ids = title,ids
        self.r = random.Random(int(ids[0][3:]))
        self.lib = palette(tag)
        self.base,self.strip,self.fittings,self.glass,self.solid,self.foliage = [Form() for _ in range(6)]
        self.stats = dict(paving=0,tufts=0,boards=0,posts=0)
        self.tones = []
        for i,c in enumerate(((.067,.122,.042),(.157,.211,.063),(.112,.19,.104),(.228,.267,.113))):
            name = 'West yards | Leaf '+str(i)
            if not bpy.data.materials.get(name):
                gm.basic(name,c,.824,.012,name)
            gm.materials[name] = bpy.data.materials[name]
            gm.meters[name] = 1.
            self.tones.append(name)

    def z(self,q):
        return self.tin(*(self.world@Vector((*q,0))).xy)

    def point(self,q,offset=0):
        return Vector((*q,self.z(q)+offset))

    def tile(self,a,b,width,n=1,m=1,mat=None,rise=.022):
        w = span(a,b)
        for j in range(n):
            for i in range(m):
                u,U = j*w.span/n+.008,(j+1)*w.span/n-.008
                d,D = width*(i/m-.5)+.009,width*((i+1)/m-.5)-.009
                self.base.add([self.point(w.p(x,y,0).xy,rise) for x,y in ((d,u),(D,u),(D,U),(d,U))],
                              [(0,1,2),(0,2,3)],mat or self.lib[5])
                self.stats['paving'] += 1

    def tuft(self,q,r=.3,h=.39):
        z = self.z(q)-.047
        x,y = q
        for j in range(9):
            angle = j*2.4+self.r.random()*.237
            a,b = cos(angle),sin(angle)
            d,H = r*self.r.uniform(.56,1.18),h*self.r.uniform(.419,1.227)
            vertices = [(x,y,z),(x+a*d*.42-b*.058,y+b*d*.42+a*.058,z+H*.87),
                        (x+a*d,y+b*d,z+H*.617),(x+a*d*.42+b*.058,y+b*d*.42-a*.058,z+H*.87)]
            self.foliage.add(vertices,[(0,1,2,3),(3,2,1,0)],self.r.choice(self.tones))
        self.stats['tufts'] += 1

    def bench(self,a,b,back=False):
        w = span(a,b)
        z = self.z(w.p(0,w.span/2,0).xy)
        for j in range(6):
            w.box(self.strip,.091*(j-2.5),w.span/2,z+.422,.079,w.span,.071,
                  self.lib[8 if j%3==0 else 7])
        w.box(self.solid,0,w.span/2,z+.336,.438,w.span-.259,.122,self.lib[11])
        for u in (.243,w.span-.243):
            w.box(self.solid,0,u,z+.079,.463,.099,.464,self.lib[11])
            if back:
                self.fittings.stem(w.p(-.198,u,z+.31),w.p(-.313,u,z+.887),
                                   .034,.034,self.lib[11],7)
        if back:
            for j in range(4):
                w.box(self.strip,-.267-j*.017,w.span/2,z+.557+j*.092,.058,w.span,.083,self.lib[7])
        self.stats['boards'] += 6+back*4

    def publish(self,views,extra=()):
        for f,n in [(self.base,'Hardscape'),(self.strip,'Millwork'),(self.fittings,'Fittings'),
                    (self.glass,'Reflective details'),(self.solid,'Ground contact'),
                    (self.foliage,'Understorey'),*extra]:
            if not f.v:
                continue
            o = gm.asset(self.col,self.name+' | '+n,f,origin=np.mean(f.v,axis=0))
            o.parent = self.frame
            if f is self.solid:
                o['collider']='mesh'
        for name,x,y,aim,lens in views:
            camera(self.col,name,(x,y,self.z((x,y))+1.642),aim,lens).parent = self.frame
        return dict(uids=self.ids,testing='pending',cameras=[v[0] for v in views],
                    meshes=sum(o.type=='MESH' for o in self.col.objects),
                    colliders=sum('collider' in o for o in self.col.objects),**self.stats)


def build(scene):
    k = Edge(scene,'WestFarmMall','Barn yard',
             'UBC VBL10181, routes 2008 and 5902, lawns 1838/1847/1850 and 1887, Owl at the Barn',
             ['VBL10181'])
    pale,blue,frit,grey,cast,pave,gravel,wood,fir,al,black,mullion,letter,navy = k.lib
    # Leave the two gable stairways and the existing east dog-leg clear.
    k.tile((-119.046,-598.714),(-116.901,-605.834),1.801,6,2)
    k.tile((-116.854,-605.886),(-114.712,-607.618),1.815,2,2)
    k.tile((-128.613,-604.394),(-118.012,-604.373),1.345,8,2)
    k.tile((-130.241,-608.938),(-128.723,-604.299),1.147,5,2,gravel)
    k.tile((-129.177,-615.252),(-130.309,-608.969),1.288,6,2,gravel)
    k.tile((-129.166,-615.248),(-130.161,-628.583),.724,11,1,gravel)
    k.tile((-129.983,-630.893),(-126.728,-632.838),1.041,4,1,gravel)
    k.tile((-126.677,-632.853),(-120.289,-632.816),1.128,6,2,gravel)
    k.bench((-128.887,-603.461),(-126.922,-603.447),True)
    # Small planted islands and the rain strip, outside the tracked lawn
    # interiors. Low timber edging follows rather than crossing the paths.
    for a,b,n in [((-128.483,-616.684),(-128.77,-628.351),48),
                  ((-131.094,-618.33),(-133.281,-617.463),12),
                  ((-134.387,-617.934),(-136.228,-621.114),16),
                  ((-136.163,-621.526),(-132.337,-626.962),22),
                  ((-132.213,-612.231),(-134.317,-611.887),12),
                  ((-134.711,-612.114),(-135.297,-613.911),9)]:
        w = span(a,b)
        N = max(1,ceil(w.span/1.882))
        for j in range(N):
            u = j*w.span/N
            v = (j+1)*w.span/N
            z = k.z(w.p(.175,(u+v)*.5,0).xy)
            w.box(k.strip,.274,(u+v)*.5,z+.037,.096,v-u-.019,.154,wood)
            w.box(k.fittings,.319,u+.045,z+.033,.067,.075,.241,fir)
            k.fittings.stem(w.p(.348,u+.045,z+.063),w.p(.362,u+.045,z+.063),.012,.012,al,6)
        for j in range(n):
            q = w.p(k.r.uniform(-.357,.118),k.r.uniform(.121,w.span-.121),0).xy
            k.tuft(q,k.r.uniform(.162,.265),k.r.uniform(.19,.394))
    # Gable eave rafter tails and clips, located above the retained windows.
    for s,x in ((1,-115.014),(-1,-128.37)):
        for i in range(27):
            y = -628.717+i*.792
            k.strip.box((x,y,98.013),(.629,.077,.107),letter)
            k.fittings.box((x+s*.268,y,97.993),(.039,.102,.091),grey)
        for y in (-628.872,-607.667):
            for z in (95.164,96.488,97.533):
                k.fittings.stem((x-.249*s,y,z),(x-.482*s,y,z),.026,.026,al,8)
    return k.publish([(VIEWS[0],-128.651,-601.261,(-123.082,-607.659,97.742),20.22),
                      (VIEWS[1],-135.861,-619.015,(-127.925,-615.427,97.349),21.413)])
