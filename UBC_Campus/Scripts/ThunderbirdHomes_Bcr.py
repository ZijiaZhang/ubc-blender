"""BCR 7 amended design. Five residences, open galleries and a common elevator."""
from math import ceil, sin, cos, tau, radians
import json
import random
import bpy
from mathutils import Vector
from Campus_Access import group, camera, Grade
from Mall_Residence import Wall
from Maquette import Form
from ThunderbirdHomes_Larkin import INK, TRIM, ROOF, panel, patch, opening, slope
from ThunderbirdHomes_Legacy import Dwelling, palette, ROOT, SCANS, CampusHouse, DARK, METAL
import Garden_Materials as gm


SILVER = 'tp_Satin'
from ThunderbirdHomes_Wesbrook import Place as Berton, STONE, PALE, WOOD

from ThunderbirdHomes_Mews import Place as Parent

MODULE = 'BcrHomesMall'
VIEWS = ['BcrTower','BcrCourt','BcrLane']
SITES = {'BCR7A': ('VBL10459',(499.76079,-2257.28095)),
         'BCR7B': ('VBL10460',(503.511,-2230.34358)),
         'BCR7C': ('VBL10461',(565.45941,-2256.27231))}


class Place(Parent):


    def __init__(self, frame, grade, col, record):
        self.frame, self.grade, self.col = frame, grade, col
        transform = frame.matrix_world.copy()
        inv = transform.inverted()
        self.ground = lambda p: grade(*(transform @ Vector((*p, 0.))).xy)
        self.code = record['code']
        uid, self.entry = SITES[self.code]
        points = [inv @ Vector(p) for p in record['vertices']]
        edges = {a: b for a, b, c in record['faces'] if points[a].z == points[b].z < points[c].z}
        self.rings = []
        while edges:
            ring = []
            a = next(iter(edges))
            while a in edges:
                ring.append(points[a].xy.copy())
                a = edges.pop(a)
            self.rings.append(ring)
        self.base = self.ground(self.entry)+.039
        self.stats = dict(uid=uid, entry=[*self.entry, round(self.base, 4)], windows=0, doors=0,
                          bricks=0, balconies=0, gables=0, blocks=[],
                          original_cap_m=round(max(p.z for p in points), 4), roof_z_m=[], levels=[])
        self.body, self.skin, self.brick, self.roof = Form(), Form(), Form(), Form()
        self.glazing, self.trim, self.rail, self.entrywork = Form(), Form(), Form(), Form()
        self.paths, self.walks = Form(), []
        self.leaves, self.faces, self.colors = [], [], []
        self.rng = random.Random(int(uid[3:]))

    def screened(self,w,t,z,span,depth,walk=False):
        w.box(self.rail,depth*.5,t,z-.108,depth+.048,span,.217,PALE)
        w.box(self.rail,depth,t,z-.122,.123,span,.224,DARK)
        rails = max(1,round(span/1.164))
        for i in range(rails):
            u = t+span*((i+.5)/rails-.5)
            w.box(self.rail,depth,u,z+.549,.061,span/rails-.021,1.097,
                  ('lg_Cinder' if i%2 else METAL) if walk else ('prom_guard' if i%3 else DARK))
        w.box(self.rail,depth,t,z+1.117,.076,span,.064,DARK)
        if not walk:
            for side in (-1,1):
                w.box(self.rail,depth*.5,t+side*span*.499,z+.564,depth,.06,1.097,DARK)
            self.stats['balconies'] += 1

    def mall(self,tower):
        self.wing(self.rings[0])
        high = self.base+(46.12 if tower else 18.21)
        floors = 14 if tower else 6
        lobby = self.base+(4.173 if tower else 3.487)
        pitch = (high-lobby)/(floors-1)
        CampusHouse.lid(self,self.ring,high,floors)
        if tower:
            CampusHouse.lift(self,512.437,-2260.291,high,self.base+49.993,10.73,10.422)
        else:
            CampusHouse.lift(self,518.254,-2226.342,high,high+2.544,5.196,6.174)
        for j,w in enumerate(self.walls):
            u = w.w/2
            z = self.ground(w.p(.141,u,0.).xy)+.061
            gate = j==(7 if tower else 13)
            gaps = []
            if gate:
                d,t = opening(w,self.entry)
                width = min(w.w-.187,2.841)
                t = max(width/2+.082,min(t,w.w-width/2-.082))
                gaps.append(self.portal(w,min(d,-.712),t,z,width,3.105 if tower else 2.689,.014))
                self.canopy(w,t,lobby-.445,6.521 if tower else 4.117,2.365)
                self.walk('Wesbrook entrance',(493.77694,-2255.07408) if tower else (496.85145,-2228.06556),
                          self.entry,2.373)
                for a,b in ((0.,gaps[0][0]),(gaps[0][1],w.w)):
                    if b-a>1.141:
                        self.store(w,(a+b)/2,z,b-a-.104,lobby-z-.084)
            units = 4 if tower and j==0 else 0
            if units:
                for i in range(units):
                    t = (i+.676)*w.w/units
                    level = self.ground(w.p(.106,t,0.).xy)+.054
                    gaps.append(self.portal(w,-.483,t,level,1.53,2.514,.01,True))
                    self.walk('Townhouse apron',w.p(1.992,t,0.).xy,w.p(.101,t,0.).xy,1.491)
            stone = DARK if (not tower and j%3==0) or (tower and j in (0,3,9)) else PALE
            self.shell(w,z+.372,high,gaps,stone)
            if w.w<1.293:
                continue
            n = max(1,round(w.w/3.334))
            span = w.w/n
            if not gaps:
                self.store(w,u,z,w.w-.156,lobby-z-.215)
            elif units:
                for i in range(units):
                    self.aluminum_window(w,(i+.271)*w.w/units,z+.393,2.921,lobby-z-.992,3,False)
            for i in range(n):
                t = span*(i+.5)
                if tower:
                    balcony = (i in (0,n-1) or j==6 and i%3==1) and span>2.483
                else:
                    balcony = ((i+j)%4==1 and n>=3) or (j in (0,6) and i==n-2)
                for k in range(floors-1):
                    h = lobby+k*pitch
                    deck = balcony and not (units and k==0)
                    self.aluminum_window(w,t,h+(.19 if deck else .518),span*(.868 if deck else .536),
                                         pitch-(.718 if deck else 1.154),2 if span<3.864 else 3,deck)
                    if deck:
                        self.screened(w,t,h+.018,span-.066,1.649 if tower else 1.414)
                    elif tower:
                        w.box(self.trim,.121,t,h,.127,span,.047,METAL)
                w.box(self.trim,.178,i*span,lobby+(high-lobby)/2,.223,.093,high-lobby,METAL)
            if tower and j in (0,9):
                for i in range(int((high-lobby)/.341)):
                    w.box(self.trim,.083,u,lobby+i*.341,.024,w.w,.022,METAL)
            w.box(self.trim,.338,u,lobby-.139,.812,w.w,.328,DARK)
            w.box(self.trim,.287,u,high-.141,.814,w.w+.086,.372,PALE)

    def shaft(self):
        self.wing(self.rings[0])
        h = self.base+20.373
        CampusHouse.lid(self,self.ring,h,6)
        for j,w in enumerate(self.walls):
            t = w.w/2
            gaps = []
            if j==1:
                gaps.append(self.portal(w,-.362,t,self.base,2.147,2.569,.012))
                self.walk('Court access',(495.92913,-2236.16797),w.p(.59,t,0.).xy,2.541)
            self.shell(w,self.base+.147,h,gaps,METAL)
            count = 3 if w.w>3. else 1
            for k in range(1 if gaps else 0,9):
                s = self.base+2.246*k
                if gaps and k==1:
                    continue
                self.aluminum_window(w,t,s+.122,w.w-.142,2.054,count,True)

    def landing_flights(self,w,u,level,pitch):
        # C-range exterior stairs rising between the upper galleries.
        for k in range(2,5):
            z = level+k*pitch
            for side in (-1,1):
                d = 2.911+side*.602
                t = u-1.279 if side<0 else u+1.279
                h = z if side<0 else z+pitch/2
                for j in range(9):
                    y = t-side*(j+.5)*.284
                    top = h+pitch*(j+1)/18
                    w.box(self.body,d,y,top-.087,1.193,.291,.174,STONE)
                    if j in (0,4,8):
                        w.rod(self.rail,d+side*.555,y,top,d+side*.555,y,top+1.067,.028,DARK)
                w.rod(self.rail,d+side*.555,t,h+1.172,d+side*.555,t-side*2.556,h+pitch/2+1.139,.039,DARK)
            w.box(self.body,2.911,u+1.886,z+pitch/2-.106,2.427,1.219,.214,STONE)
            w.box(self.rail,2.911,u+2.477,z+pitch/2+.557,2.441,.086,1.126,METAL)
        for k in range(2,6):
            w.box(self.body,2.911,u-1.89,level+k*pitch-.104,2.427,1.224,.213,STONE)
            w.box(self.rail,2.911,u-2.482,level+k*pitch+.559,2.441,.086,1.119,METAL)

    def court(self):
        self.shaft()
        level = self.base+.142
        pitch = 3.016
        high = level+pitch*6.
        # Municipal order is lift, C2, C1 and C3, with two rotations on C3.
        for idx,ring in enumerate(self.rings[1:]):
            self.wing(ring)
            CampusHouse.lid(self,ring,high,6)
            fronts = ({3:4},{2:3},{2:3,3:3})[idx]
            galleries = ({1},{0},{0,5})[idx]
            for j,w in enumerate(self.walls):
                t = w.w*.5
                z = self.ground(w.p(.089,t,0.).xy)+.062
                n = fronts.get(j,max(1,round(w.w/3.788)))
                span = w.w/n
                gaps = []
                if j in fronts:
                    for i in range(n):
                        u = (i+.382)*span
                        zz = self.ground(w.p(.104,u,0.).xy)+.054
                        gaps.append(self.portal(w,-.462,u,zz,1.522,2.531,.01,True))
                        self.walk('Garden unit',w.p(2.373,u,0.).xy,w.p(.12,u,0.).xy,1.474)
                        w.box(self.trim,.661,u,zz+2.719,1.556,2.238,.173,DARK)
                self.shell(w,z+.235,high,gaps,'lg_Cinder' if j in fronts or j in galleries else PALE)
                if j==(1,0,0)[idx]:
                    self.landing_flights(w,3.033 if idx!=2 else w.w-3.033,level,pitch)
                for k in range(6):
                    h = level+k*pitch if k else z
                    if k>=2 and j in galleries:
                        self.screened(w,t,h,w.w+.046,1.851,True)
                    for i in range(n):
                        u = span*(i+.5)
                        if not k and gaps:
                            self.aluminum_window(w,u+span*.234,h+.394,span*.319,1.922,2,False)
                            continue
                        if j in fronts:
                            self.aluminum_window(w,u,h+.211,span*.714,2.325,4,True)
                            if k>=2:
                                self.screened(w,u,h,span*.681,1.433)
                        else:
                            self.aluminum_window(w,u,h+.546,span*.617,1.787,2,False)
                w.box(self.trim,.131,t,level+pitch*2-.077,.35,w.w,.18,DARK)
                w.box(self.trim,.377,t,high-.095,1.037,w.w+.127,.264,PALE)
        # Three open gallery arms reach the common lift over the walk.
        for a,b in (((567.932,-2247.11),(568.263,-2251.294)),
                    ((568.747,-2253.857),(573.118,-2254.021)),
                    ((566.961,-2256.503),(568.908,-2263.641))):
            w = Wall(a,b)
            for k in range(2,6):
                h = level+k*pitch
                w.box(self.body,0.,w.w/2,h-.097,1.989,w.w+.133,.208,STONE)
                for side in (-1,1):
                    w.box(self.rail,side*.966,w.w/2,h+.554,.096,w.w,1.127,METAL)
                    w.box(self.trim,side*.966,w.w/2,h+1.151,.131,w.w,.058,DARK)


def build(scene):
    frame = scene.objects['EPSG 32610 · Garden frame']
    grade = Grade(scene)
    col = group(scene, '364 | Wesbrook Mall · BCR 7 amended design', MODULE)
    col['sources'] = 'UBC DP24018-1. DYS Architecture 2026. VBL10459 VBL10460 VBL10461. Under construction.'
    col['construction_status'] = 'Under construction, amended permit design.'
    records = json.loads((ROOT/'Build/Phase1/buildings.json').read_text(encoding='utf8'))
    palette()
    gm.materials['prom_guard'] = bpy.data.materials['Bosque | Patio guard glass']
    gm.meters['prom_guard'] = 1.
    gm.materials['ws_water'] = bpy.data.materials.get('Village | Reflected sky',gm.materials['la_glass2'])
    gm.meters['ws_water'] = 1.
    report = dict(cameras=VIEWS, walks=[])
    for code in SITES:
        record, = [r for r in records if r['code'] == code]
        house = Place(frame, grade, col, record)
        house.stats['status'] = 'Permit design, construction in progress'
        if code=='BCR7C':
            house.court()
        else:
            house.mall(code=='BCR7A')
        house.emit()
        report[code] = house.stats
        report['walks'].extend(house.walks)
    for name,eye,target,lens in [
            ('BcrTower',(477.358,-2257.183),(507.528,-2259.457,91.422),21.301),
            ('BcrCourt',(551.631,-2253.383),(567.438,-2253.383,81.652),21.788),
            ('BcrLane',(507.636,-2207.719),(516.759,-2219.434,81.639),22.659)]:
        camera(col,name,(*eye,house.ground(eye)+1.633),target,lens).parent = frame
    bpy.context.view_layer.update()
    return report
