"""South Street lower court. DP25013 A101, A201, A206, A304 design only."""
import random

import bpy
import numpy as np
from mathutils import Vector

from Campus_Access import Grade, camera, group
import Garden_Materials as gm
from Maquette import Form
from WestStudies_CIRS import prism, span
from WestStudies_LowerBars import SCANS, STATUS
from WestStudies_LowerPodium import finishes


VIEWS = ('LowerFourWest','LowerFourCourt')
SITE = [(-553.858,-383.598),(-494.536,-383.514),
        (-494.457,-367.277),(-553.771,-367.227)]


class LowerCourt:
    """DP25013 lower courtyard perimeter. Local X follows the long elevation."""
    def __init__(self,scene,name,tag):
        self.scene = scene
        self.frame = scene.objects['EPSG 32610 · Garden frame']
        self.world = self.frame.matrix_world.copy()
        self.tin = Grade(scene)
        self.col = group(scene,'West | Planned construction · '+name,tag)
        self.col['source'] = 'UBC GIS. DP25013 A041, A101 and sections A304 to A306'
        self.col['construction_status'] = STATUS
        self.lib = finishes(tag)
        self.results = {}

    def grade(self,q):
        return self.tin(*(self.world@Vector((*q,0))).xy)

    def add(self,site,code,uid,L,datum,bands,foot,entry,views):
        assert next(o for o in self.scene.objects if o.name.startswith('BLD_'+code+'_'))['uid']==uid
        pier,plinth,cap,pave,wood,bronze,taupe,stone,pearl,frost,dark,al,shadow,sky = self.lib
        hull,fascia,sash,windows,posts,canopy,lobby,plant,garden = [Form() for _ in range(9)]
        rng = random.Random(int(uid[3:]))
        stats = dict(rooms=0,posts=0,construction_status=STATUS,uid=uid)
        a,b,c,d = [Vector(p) for p in site]
        five = code=='LMP5'
        four = code=='LMP4'
        colours = []
        for name in (('Salmon','Kiln','Sunlit') if four else ('Buff','Sand','Bisque')):
            s = 'Lower bars | '+name
            gm.materials[s] = bpy.data.materials[s]
            gm.meters[s] = 3.466
            colours.append(s)
        main = wood if five else colours[0]

        def xy(x,y):
            return a.lerp(b,x/L).lerp(d.lerp(c,x/L),y/16)

        def edge(ring):
            return [span(A,B) for A,B in zip(ring,ring[1:]+ring[:1])]

        def rect(x,y,X,Y):
            return [xy(x,y),xy(X,y),xy(X,Y),xy(x,Y)]

        def bay(w,A,B,z,h,left,j):
            # Each fitted reveal remains open to the underlying optical room.
            width = min(1.651,(B-A)*.482)
            p,q = (A+.239,A+.239+width) if left else (B-width-.239,B-.239)
            l,r = (q,B-.182) if left else (A+.182,p)
            top,low = h-.219,z+.313
            w.box(fascia,.131,A,(z+h)/2,.279,.391,h-z,main)
            m = wood if five else rng.choice(colours)
            w.box(fascia,.101,(l+r)/2,(low+top)/2,.227,r-l,top-low,m)
            if five:
                n = max(2,round((r-l)/.217))
                for t in range(n):
                    u = l+(t+.5)*(r-l)/n
                    w.box(fascia,.228,u,(low+top)*.5,.091,.043,top-low,wood)
            else:
                for t in range(1,round((top-low)/.158)):
                    zz = low+t*.158
                    w.sheet(fascia,.216,l,r,zz-.005,zz+.005,taupe)
            w.sheet(windows,.049,p,q,low,top,rng.choice(sky))
            for u in (p+.041,q-.041,p+.558 if left else q-.558):
                w.box(sash,.092,u,(low+top)*.5,.131,.076,top-low,bronze)
            for t in (low+.038,top-.036):
                w.box(sash,.093,(p+q)/2,t,.134,q-p,.074,bronze)
            w.box(sash,.116,p+.286 if left else q-.286,low+.631,.104,.554,.055,bronze)
            w.box(sash,.157,(p+q)/2,low-.031,.339,q-p+.088,.064,al)
            stats['rooms'] += 1

        z = datum+4
        for j,(setback,count) in enumerate(bands):
            x,X = (setback,L) if code=='LMP6' else (0,L-setback)
            ring = rect(x,0,X,16)
            h = z+(4 if j==len(bands)-1 else 3)
            prism(hull,ring,z,h,main)
            for i,w in enumerate(edge(ring)):
                n = 4 if i%2 else count
                weights = [1.]*n
                if n>5 and not five:
                    weights[2 if i==0 else -3] = 1.25
                    if not setback:
                        weights[-1 if i==0 else 0] = 1.361
                for k in range(n):
                    u = w.span*sum(weights[:k])/sum(weights)
                    v = w.span*sum(weights[:k+1])/sum(weights)
                    bay(w,u,v,z,h,(j+(i in [0,3]))%2==0,k)
                for t,rise in ((z+.156,.312),(h-.109,.218)):
                    w.box(fascia,.129,w.span/2,t,.306,w.span+.326,rise,main)
                w.box(fascia,.122,w.span,(z+h)/2,.314,.368,h-z,main)
                if five:
                    w.box(fascia,.189,w.span/2,h-.047,.541,w.span+.376,.128,bronze)
                if j==len(bands)-1 or (bands[j+1][0]!=setback and i==(1 if four else 3)):
                    w.box(fascia,.133,w.span/2,h+.128,.32,w.span+.242,.284,main)
                    w.box(fascia,.134,w.span/2,h+.288,.377,w.span+.341,.053,al)
            z = h
        prism(plant,ring,z,z+.062,cap)
        block = rect(x+3.24,3.073,X-3.28,12.948)
        prism(plant,block,z+.058,z+4.,pearl)
        prism(plant,block,z+3.996,z+4.067,al)
        for i,w in enumerate(edge(block)):
            n = max(2,round(w.span/2.65))
            for j in range(n):
                w.box(plant,.032,j*w.span/n,z+2,.078,.061,4,al)
            if i%2:
                w.box(plant,.027,w.span*.5,z+2,.078,5.673,2.707,shadow)
                for k in range(19):
                    w.box(plant,.093,w.span*.5,z+.711+k*.141,.117,5.79,.061,al)
        # Glazed garden suites and common rooms sit inside the post line.
        # Lobby and childcare recesses are in the ground collider itself.
        ground = [xy(*v) for v in foot]
        prism(hull,ground,76.848,datum+3.838,shadow)
        prism(canopy,rect(0,0,L,16),datum+3.781,datum+4.,wood)
        for i,w in enumerate(edge(ground)):
            n = max(1,round(w.span/1.618))
            for k in range(n):
                u,v = k*w.span/n,(k+1)*w.span/n
                w.sheet(windows,.039,u,v,datum-.241,datum+3.563,
                        frost if four and i==0 and k%4==0 else dark)
                w.box(sash,.094,u,datum+1.594,.138,.068,4.142,bronze)
            for h in (datum+.042,datum+2.53,datum+3.59):
                w.box(sash,.097,w.span/2,h,.147,w.span,.094,bronze)
            if i==entry[0]:
                _,u,row = entry
                q = w.p(.351,u,0).xy
                level = self.grade(q)+.046
                stats['door'] = [row,*[round(v,3) for v in w.p(.264,u,level)]]
                for sign in (-1,1):
                    c0 = u+sign*.518
                    w.box(lobby,.168,c0,level+1.169,.145,1.018,2.352,bronze)
                    w.sheet(lobby,.245,c0-.452,c0+.452,level+.119,level+2.248,dark)
                    w.box(lobby,.325,u+sign*.107,level+1.162,.165,.046,.624,al)
                w.box(lobby,.371,u,level-.039,.877,2.237,.094,pave)
                w.box(lobby,.767,u,level+2.733,1.731,3.234,.082,bronze)
                w.box(lobby,1.466,u,level+2.668,.141,2.863,.046,pearl)
        for i,w in enumerate(edge(rect(.209,.201,L-.209,15.799))):
            n = 4 if i%2 else bands[0][1]
            for j in range(n):
                u = j*w.span/n
                if (w.p(.071,u,0).xy-Vector(stats['door'][1:3])).length<1.476:
                    continue
                w.box(posts,0,u,datum+1.299,.381,.378,5.397,pier)
                w.box(posts,.014,u,datum+3.676,.49,.474,.335,pier)
                stats['posts'] += 1
            w.box(canopy,.091,w.span/2,datum+3.774,.644,w.span+.477,.423,pier)
        for i in (0,2):
            w = edge(rect(.302,.31,L-.302,15.69))[i]
            for k in range(1,6):
                u = k*w.span/6
                if (w.p(.582,u,0).xy-Vector(stats['door'][1:3])).length<3:
                    continue
                t = self.grade(w.p(.599,u,0).xy)
                w.box(garden,.596,u,t+.209,.831,3.237,.581,pier)
                w.box(garden,.597,u,t+.525,.876,3.312,.078,wood)
                for j in range(4):
                    w.box(garden,.277+j*.206,u,t+.574,.179,3.223,.061,wood)
        for f,title in [(hull,'Enclosure'),(fascia,'Reveals'),(windows,'Fenestration'),
                        (sash,'Mullions'),(posts,'Posts'),(canopy,'Soffits'),(lobby,'Lobby'),
                        (plant,'Mechanical'),(garden,'Garden benches')]:
            o = gm.asset(self.col,code+' | Planned construction · '+title,f,origin=np.mean(f.v,axis=0))
            o.parent = self.frame
            o['construction_status'] = STATUS
            if f in (hull,posts,garden):
                o['collider'] = 'mesh'
        for name,x,y,aim,lens in views:
            camera(self.col,name,(x,y,self.grade((x,y))+1.642),aim,lens).parent = self.frame
        stats['roof'] = z
        self.results[code] = stats

    def report(self):
        return dict(construction_status=STATUS,testing='pending',buildings=self.results,
                    cameras=[o.name for o in self.col.objects if o.type=='CAMERA'],
                    meshes=sum(o.type=='MESH' for o in self.col.objects),
                    colliders=sum('collider' in o for o in self.col.objects))


def build(scene):
    court = LowerCourt(scene,'Lower Mall 4','LowerFourMall')
    court.add(SITE,'LMP4','VBL10464',58.8,79.8,
              [(0,16)]*2+[(1.555,15)]*3+[(4.260,15)]*3,
              [(.649,3.214),(44.106,3.214),(44.106,.529),(56.284,.529),
               (56.284,12.738),(44.106,12.738),(44.106,15.394),(.649,15.394)],
              (0,40.479,603),
              [(VIEWS[0],-561.34,-399.1,(-549.711,-380.974,89.146),21.624),
               (VIEWS[1],-510.81,-357.28,(-521.761,-367.241,85.423),20.987)])
    return court.report()
