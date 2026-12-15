"""West Mall Annex VBL10283. Shared 1969 timber parts for AUDX A and B.

AnnexMall belongs to the earlier Main Mall assembly. The registry name for
this building is AuditoriumAnnexMall. WestStudies_Auditorium uses the same
facade components but different footprints, entrances and roof datums.
"""
import random
from math import ceil

import bpy
from mathutils import Vector
import numpy as np

from Campus_Access import Grade, camera, group
import Garden_Materials as gm
from Maquette import Form
from WestStudies_CIRS import span, prism
from WestStudies_Audain import palette, letters, SCANS as BASE


VIEWS = ('WMAXWest','WMAXSouth','WMAXCourt')
SCANS = dict(BASE)
BOARDS = {'Whitewash':(2.042,2.109,1.891),'Silver':(1.842,1.923,1.806),
          'Lichen':(1.806,1.879,1.746),'Oak':(1.33,1.097,.912),
          'Char':(.615,.474,.362),'Rail':(1.502,1.242,1.073),
          'Shutter':(.938,.736,.621)}
for name,tint in BOARDS.items():
    SCANS['Annex 1969 | '+name] = ('Architecture/fine_grained_wood_base.jpg',list(tint))


def tint(name):
    label = 'Annex 1969 | '+name
    if not bpy.data.materials.get(label):
        m = bpy.data.materials['Garden | Cedar'].copy()
        m.name = label
        node = next(n for n in m.node_tree.nodes if n.type=='MIX_RGB'
                    and n.blend_type=='MULTIPLY' and not n.inputs[2].is_linked)
        node.inputs[2].default_value = (*BOARDS[name],1)
    gm.materials[label] = bpy.data.materials[label]
    gm.meters[label] = 2.121
    return label


def along(w,d=0.,a=0.,b=None):
    return span(w.p(d,a,0).xy,w.p(d,w.span if b is None else b,0).xy)


def panels(ring):
    return [span(a,b) for a,b in zip(ring,ring[1:]+ring[:1])]


class Annex:
    def __init__(self,scene,title,tag,code,uid):
        shell = next(o for o in scene.objects if o.name.startswith('BLD_'+code+'_'))
        assert shell['uid']==uid
        self.code = code
        self.uid = uid
        self.frame = scene.objects['EPSG 32610 · Garden frame']
        self.world = self.frame.matrix_world.copy()
        self.tin = Grade(scene)
        self.col = group(scene,'West | '+title,tag)
        self.col['source'] = 'UBC GIS '+uid+', HRDEM, UBC Studios, campus photos November 2016'
        self.rng = random.Random(int(uid[3:]))
        p = palette(code.lower())
        self.ivory,self.blue,_,self.grey,self.cast,self.pave,self.gravel,_,_,self.al,\
            self.black,self.metal,self.white,self.navy = p
        self.lumber = [tint(k) for k in BOARDS]
        self.oak,self.char,self.rail,self.dark = self.lumber[3:]
        self.gold = 'Annex 1969 | Ochre'
        if not bpy.data.materials.get(self.gold):
            gm.basic(self.gold,(.674,.428,.119),.544,.028,self.gold)
        else:
            gm.materials[self.gold] = bpy.data.materials[self.gold]
            gm.meters[self.gold] = 1.
        self.hull,self.skin,self.fascia,self.roof,self.glass,self.frames,self.doors,\
            self.deck,self.posts,self.rails,self.stairs,self.fittings,self.site = [
                Form() for _ in range(13)]
        self.coords = {}
        self.counts = dict(lights=0,vents=0,posts=0,treads=0,flights=0,cladding=0)

    def grade(self,p):
        return self.tin(*(self.world@Vector((*p,0))).xy)

    def put(self,views):
        for f,title in [(self.hull,'Building cores'),(self.skin,'Vertical siding'),
                        (self.fascia,'Fascia boards'),(self.roof,'Membrane'),
                        (self.glass,'Office lights'),(self.frames,'Opener and trim'),
                        (self.doors,'Yellow entrances'),(self.deck,'Open galleries'),
                        (self.posts,'Posts'),(self.rails,'Guard rails'),(self.stairs,'Flights'),
                        (self.fittings,'Steel brackets'),(self.site,'Entry signs')]:
            if not f.v:
                continue
            o = gm.asset(self.col,self.code+' | '+title,f,origin=np.mean(f.v,axis=0))
            o.parent = self.frame
            if f in (self.hull,self.deck,self.posts,self.stairs):
                o['collider'] = 'mesh'
        for name,x,y,aim,lens in views:
            camera(self.col,name,(x,y,self.grade((x,y))+1.642),aim,lens).parent = self.frame
        return dict(uid=self.uid,testing='pending',doors=self.coords,
                    cameras=[v[0] for v in views],meshes=sum(o.type=='MESH' for o in self.col.objects),
                    colliders=sum('collider' in o for o in self.col.objects),**self.counts)

    def block(self,core,outline,floor,top):
        prism(self.hull,core,floor-3.,floor-.047,self.cast)
        prism(self.hull,core,floor-.047,top-.324,self.lumber[2])
        prism(self.roof,outline,top-.516,top-.108,self.ivory[1])
        prism(self.roof,outline,top-.118,top-.087,self.grey)
        for w in panels(outline):
            self.band(w,0.,w.span,top-.576)
            w.box(self.roof,-.085,w.span/2,top-.093,.252,w.span,.182,self.metal)
            w.box(self.roof,.078,w.span/2,top-.083,.038,w.span,.131,self.al)

    def band(self,w,a,b,z):
        for j in range(4):
            w.box(self.fascia,.089+.006*(j%2),(a+b)/2,z+.067+j*.133,
                  .102,b-a,.123,self.oak if j!=1 else self.rail)
        w.box(self.fascia,.075,(a+b)/2,z+.546,.192,b-a,.033,self.al)

    def siding(self,w,base,top,n,levels=None,doors=(),front=False):
        if levels is None:
            levels = [base,base+(top-base)/2]
        N = ceil(w.span/.219)
        for i in range(N):
            u = (i+.5)*w.span/N
            w.box(self.skin,.024,u,(base+top-.612)*.5,.059,w.span/N-.012,
                  top-base+.353,self.rng.choice(self.lumber[:3]))
            self.counts['cladding'] += 1
        for j,z in enumerate(levels):
            h = (levels[j+1] if j+1<len(levels) else top)-.556
            self.band(w,0.,w.span,z-.529)
            chosen = []
            for k,u,idx in doors:
                if k==j:
                    self.entry(w,u,z,h,idx)
                    chosen.append(u)
            for i in range(n):
                # Pair the narrow panes across every other structural post.
                # Exclude the first and last bays around the end returns.
                v = (i+(.216 if i%2==0 else .784))*w.span/n
                if .509<v<w.span-.509 and all(abs(v-k)>1.183 for k in chosen):
                    self.window(w,v,z,h)
            for u in chosen:
                if front:
                    for v in (u+1.231,u-1.231):
                        if .61<v<w.span-.61 and all(abs(v-k)>1.126 for k in chosen):
                            if all(abs(v-(i+(.216 if i%2==0 else .784))*w.span/n)>1.041
                                   for i in range(n)):
                                self.window(w,v,z,h)
                                break
        if not front:
            for j in range(n+1):
                w.box(self.posts,.134,j*w.span/max(1,n),(top+base-.936)*.5,
                      .163,.149,top-base+.068,self.dark)

    def window(self,w,u,z,H):
        width = 1.047
        h = min(z+2.751,H-.392)
        low = z+.987
        w.box(self.frames,.082,u,(z+H)/2,.067,width,H-z,self.gold)
        w.box(self.frames,.118,u,(low+h)/2,.077,width+.025,h-low,self.al)
        w.sheet(self.glass,.163,u-.478,u+.478,low+.053,h-.397,self.rng.choice(self.blue))
        w.box(self.frames,.181,u,low+.003,.211,1.123,.049,self.al)
        depth = self.rng.choice([.0,.0,.0,.103,.227])
        p = [(d,v,t) for d,v,t in ((depth,-.479,h-.357),(depth,.479,h-.357),
                                    (0,.479,h-.044),(0,-.479,h-.044))]
        vs = [w.p(.164+d,u+v,t) for d,v,t in p]
        self.glass.add(vs,[(0,1,2,3)],self.blue[5])
        for a,b in zip(vs,vs[1:]+vs[:1]):
            self.frames.stem(a,b,.027,.027,self.al,4)
        self.counts['lights'] += 1

    def entry(self,w,u,z,H,idx):
        self.coords[str(idx)] = [round(v,3) for v in w.p(.159,u,z)]
        w.box(self.doors,.094,u,(H+z)/2,.091,1.096,H-z,self.gold)
        w.box(self.doors,.146,u,z+1.245,.085,1.037,2.486,self.al)
        w.box(self.doors,.192,u,z+1.056,.072,.962,2.109,self.gold)
        for a,b in [(.382,1.963),(2.187,2.417)]:
            w.sheet(self.doors,.234,u-.376,u+.376,z+a,z+b,self.blue[5])
        w.box(self.doors,.238,u+.355,z+.982,.122,.141,.061,self.al)
        w.box(self.doors,.108,u,H-.422,.108,.7,.366,self.char)
        for j in range(7):
            w.box(self.doors,.173,u,H-.556+j*.045,.054,.665,.028,self.oak)
        self.counts['vents'] += 1
        w.box(self.doors,.245,u,z+.021,.411,1.111,.043,self.al)

    def barrier(self,w,d,a,b,z):
        if b-a<.07:
            return
        for level,t,material in ((.377,.132,self.dark),(.843,.229,self.rail),(.996,.046,self.oak)):
            w.box(self.rails,d,(a+b)/2,z+level,.103 if t>.1 else .148,b-a,t,material)

    def gallery(self,w,D,levels,top,n,gaps,cuts=()):
        # Edge of the gallery is represented by the survey line. Inside
        # wall is recessed by D. Stair openings remove only the outer strip.
        for j,z in enumerate(levels):
            deck0 = D-1.459
            active = sorted(cuts) if j else []
            if active:
                w.box(self.deck,-D+deck0*.5,w.span/2,z-.182,deck0,w.span,.357,self.pave)
            edge = 0.
            for left,right in active+[(w.span,w.span)]:
                if left-edge>.07:
                    width = 1.459 if active else D
                    w.box(self.deck,-width/2,(edge+left)*.5,z-.183,width,left-edge,.364,
                          self.pave)
                edge = right
            edge = 0.
            for left,right in sorted(gaps[j])+[(w.span,w.span)]:
                if left-edge>.07:
                    self.band(w,edge,left,z-.528)
                    self.barrier(w,.044,edge,left,z)
                edge = right
            for k in range(n+1):
                u = k*w.span/n
                if any(a+.085<u<b-.085 for a,b in gaps[j]):
                    continue
                w.box(self.rails,.166,u,z+.275,.167,.176,1.444,self.dark)
                w.box(self.fittings,.242,u,z-.173,.074,.197,.486,self.al)
                for h in (-.341,-.098,.421,.857):
                    w.box(self.fittings,.247,u,z+h,.068,.052,.053,self.metal)
        for k in range(n+1):
            u = k*w.span/n
            w.box(self.posts,-D+.104,u,(top+levels[0]-.614)*.5,.17,.144,
                  top-levels[0]+.268,self.char)
            for h in (levels[-1]-.488,top-.639):
                w.box(self.posts,-D*.5,u,h,D,.159,.194,self.char)
                w.box(self.fittings,.095,u,h+.286,.111,.156,.628,self.dark)
            self.counts['posts'] += 1

    def flight(self,w,d,u,v,z,H,width=1.427):
        n = max(2,round((H-z)/.166))
        step = (v-u)/n
        for j in range(n):
            t = u+(j+.5)*step
            h = z+(j+1)*(H-z)/n
            w.box(self.stairs,d,t,h-.043,width,abs(step)+.012,.089,self.oak)
            w.box(self.fittings,d,t-step*.402,h+.009,width-.031,.042,.021,self.al)
        for s in (-1,1):
            a = d+s*(width/2-.046)
            for off,t in ((-.114,.258),(.385,.154),(.921,.183)):
                p,q = w.p(a,u,z+off),w.p(a,v,H+off)
                axis = (q-p).normalized()
                rot = w.rot.copy()
                rot.col[1] = axis
                rot.col[2] = rot.col[0].cross(axis)
                self.rails.box((p+q)*.5,(.107,(q-p).length+.086,t),self.dark if off<0 else self.rail,rot)
            for j in range(5):
                t = j*.25
                w.box(self.rails,a,u+(v-u)*t,z+(H-z)*t+.411,.146,.146,1.234,self.dark)
        self.counts['flights'] += 1
        self.counts['treads'] += n

    def sign(self,w,u,z,title,subtitle,width=1.721):
        w.box(self.site,.217,u,z,.097,width,.687,self.navy)
        letters(self.site,self.col,w,title,.276,u,z+.133,width*.883,self.white)
        letters(self.site,self.col,w,subtitle,.276,u,z-.163,width*.671,self.white)


def build(scene):
    k = Annex(scene,'West Mall Annex','AuditoriumAnnexMall','WMAX','VBL10283')
    outer = [(-274.427,-27.773),(-274.564,52.589),(-290.104,52.562),(-289.966,-27.8)]
    front = panels(outer)[0]
    D = 2.911
    core = [front.p(-D,0,0).xy,front.p(-D,front.span,0).xy,*outer[2:]]
    base,top = 81.449,89.01
    floors = [base,85.238]
    k.block(core,outer,base,top)
    main,N,W,S = panels(core)
    entrance = [(0,7.357,248),(0,14.053,1063),(0,23.217,1064),(0,40.199,774),
                (0,51.395,1065),(0,60.414,1066),(0,63.228,1067),(0,69.116,1068),
                (1,69.254,1069),(1,65.79,1070),(1,60.183,1071),(1,56.034,1072),
                (1,51.488,1073),(1,40.698,1074),(1,25.868,1075),(1,21.999,1076),
                (1,5.659,1077)]
    k.siding(main,base,top,22,floors,entrance,True)
    k.siding(W,base,top,22,floors)
    for w in (N,S):
        k.siding(w,base,top,0,floors)
        for j,z in enumerate(floors):
            for u in (2.119,6.182,10.458) if j or w is N else (2.119,10.458):
                k.window(w,u,z,z+3.213)
    openings = [(.525,6.034),(33.532,39.354),(72.508,79.136)]
    k.gallery(front,D,floors,top,22,
              [[(6.122,8.582),(38.893,41.505)],openings],openings)
    for a,b in openings:
        k.flight(front,-.727,b,a,*floors,1.348)
        k.barrier(front,-1.435,a,b,floors[1])
    # Southern ramp turns into the lower gallery at UBC entrance 248.
    a = (-272.961,-27.37)
    b = (-272.94,-20.42)
    start = k.grade(a)+.039
    for i in range(14):
        u,v = i/14,(i+1)/14
        z,H = start+(base-start)*u,start+(base-start)*v
        t,T = a[1]+u*(b[1]-a[1]),a[1]+v*(b[1]-a[1])
        low = [(-273.735,t,z),(-272.16,t,z),(-272.16,T,H),(-273.735,T,H)]
        k.deck.add([(x,y,h+d) for d in (-.197,0.) for x,y,h in low],
                   [(0,3,2,1),(4,5,6,7),(0,1,5,4),(2,3,7,6),(1,2,6,5),(3,0,4,7)],k.pave)
    for x in (-273.689,-272.208):
        for j in range(6):
            u = j/5
            y,h = a[1]+u*(b[1]-a[1]),start+u*(base-start)
            k.rails.stem((x,y,h-.138),(x,y,h+.923),.027,.027,k.metal,7)
        k.rails.stem((x,a[1],start+.922),(x,b[1],base+.922),.036,.036,k.metal,7)
    front.box(k.deck,.937,7.357,base-.131,1.889,1.618,.258,k.cast)
    front.box(k.deck,.838,40.199,base-.189,1.68,2.609,.371,k.oak)
    w = span(front.p(1.669,40.199,0).xy,front.p(2.914,40.199,0).xy)
    k.flight(w,0.,w.span,0.,k.grade(front.p(2.914,40.199,0).xy),base,2.531)
    k.sign(main,36.976,83.308,'West Mall Annex','1933 West Mall')
    k.sign(S,8.376,83.407,'West Mall Annex','1933 West Mall',1.507)
    for d in (-10.44,-8.212):
        for u in (3.012,5.419):
            front.box(k.roof,d,u,top+.491,.088,.089,1.236,k.al)
        front.box(k.roof,d,4.216,top+1.083,.113,2.566,.088,k.al)
    for u in (3.012,5.419):
        front.box(k.roof,-9.327,u,top+1.083,2.345,.103,.085,k.al)
    return k.put([(VIEWS[0],-262.287,4.341,(-274.761,11.899,84.916),26.12),
                  (VIEWS[1],-270.151,-38.293,(-280.09,-27.779,84.339),22.142),
                  (VIEWS[2],-270.079,42.131,(-275.166,31.083,84.137),22.803)])
