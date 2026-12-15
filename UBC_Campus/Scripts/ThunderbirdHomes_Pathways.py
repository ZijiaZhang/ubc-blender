"""Pathways east and west, their common arrival court and Keenleyside."""
from math import ceil, sin, cos, tau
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

MODULE = 'PathwaysMall'
VIEWS = ['PathwaysEast','PathwaysWest','KeenleysideLane']
SITES = {'PTHE': ('VBL10239',(644.91119,-1961.93679)),
         'PTHW': ('VBL10240',(627.32853,-1953.38604)),
         'KEEN': ('VBL10040',(615.30965,-2011.07120))}


class Place(Berton):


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

    def basin(self,x,y):
        h = self.ground((x,y))+.547
        self.entrywork.stem((x,y,h-.169),(x,y,h),1.529,1.529,'ws_water',40)
        self.body.stem((x,y,h-.826),(x,y,h-.195),1.799,1.799,'lg_Cinder',40)
        def pt(i,r):
            return (x+r*cos(tau*i/40),y+r*sin(tau*i/40))
        for i in range(40):
            w = Wall(pt(i,1.634),pt(i+1,1.634))
            w.box(self.body,.0,w.w*.5,h-.186,.253,w.w+.026,.53,'lg_Cinder')
            w.box(self.trim,.0,w.w*.5,h+.108,.361,w.w+.019,.115,STONE)
            for k in range(3):
                w.box(self.brick,.122,w.w*.5,h-.389+.153*k,.049,w.w-.004,.147,
                      'lg_Bracken' if (i+3*k)%5==0 else 'lg_Cinder')
        self.entrywork.stem((x,y,h),(x,y,h+.204),.079,.026,'la_paint',12)
        for k in range(13):
            a,b = pt(k*40/13,.033),pt(k*40/13,.156)
            self.entrywork.stem((*a,h+.191),(*b,h+.008),.018,.01,'prom_guard',7)

    def timber(self,w,t,z):
        # Shallow front trellis bridges the two different building axes.
        for k in range(4):
            u = t-2.967+3.531*k
            self.stone_pier(w,6.791,u,.69,.491)
            for side in (-1,1):
                w.box(self.body,6.791,u+.132*side,z+1.726,.344,.19,2.483,WOOD)
                w.box(self.trim,6.791,u+.132*side,z+2.99,2.955,.188,.317,WOOD)
                w.box(self.trim,6.791,u+.132*side,z+2.758,.401,.217,.105,DARK)
            w.rod(self.trim,6.791,u,z+.883,6.791,u+.747,z+2.954,.126,WOOD,4)
        for d in (6.037,6.543,7.091,7.564):
            w.box(self.trim,d,t+2.343,z+3.158,.211,12.349,.312,WOOD)
        for k in range(24):
            w.box(self.trim,6.847,t-3.632+.511*k,z+3.378,2.344,.116,.17,WOOD)

    def lobby(self,w,keen):
        z = self.base
        d,t = opening(w,self.entry)
        t = min(w.w-2.196,max(2.196,t))
        gap = self.portal(w,min(d,-.814),t,z,3.489,2.915,.017)
        if keen:
            self.timber(w,t,z)
            self.walk('Birney timber walk',(615.73747,-1994.596),self.entry,2.97)
            self.porte(w,t,z,4.62,2.196,3.065,False)
            return gap
        self.walk('Pathways court',(638.71677,-1957.65952),self.entry,2.826)
        height = 5.432
        for sign in (-1,1):
            self.stone_pier(w,.663,t+2.164*sign,.646,height-.183)
        self.aluminum_window(w,t,z+2.996,3.483,2.288,4,False)
        w.box(self.roof,1.097,t,z+height,3.067,7.012,.353,DARK)
        w.box(self.trim,1.137,t,z+height-.202,2.887,6.951,.113,'la_oak')
        for k in range(4):
            u = t-2.391+k*1.593
            w.rod(self.entrywork,1.745,u,z+height-.266,1.745,u,z+height-.233,.096,'la_lamp',10)
        if self.code=='PTHE':
            self.basin(638.591,-1953.081)
            self.basin(634.592,-1960.278)
            axis = Wall((633.223,-1963.218),(632.438,-1955.884))
            for k in range(5):
                a = k*axis.w/4
                low = self.ground(axis.p(0.,a,0.).xy)
                axis.box(self.body,0.,a,low+1.348,.134,.151,3.041,DARK)
                axis.box(self.trim,.38,a,z+2.711,2.112,.102,.187,DARK)
            axis.box(self.roof,.371,axis.w/2,z+2.849,2.023,axis.w,.052,'prom_guard')
        return gap

    def flats(self):
        self.wing(self.rings[0])
        keen = self.code=='KEEN'
        east = self.code=='PTHE'
        high = 94.868 if keen else 95.257
        levels = 4
        CampusHouse.lid(self,self.ring,high,levels)
        xs = [(573.31,-2014.165),(614.793,-2015.116),(646.819,-2016.88)] if keen else (
            [(657.48,-1961.933),(680.18,-1955.622)] if east else [(573.511,-1950.466),(611.673,-1945.51)])
        for a,b in xs:
            CampusHouse.lift(self,a,b,high,high+1.037,5.533,3.284)
        if east:
            # Three roof arrays over the southeast wing.
            solar = Wall((652.65,-1967.54),(678.63,-1977.97))
            for row in range(3):
                d = -2.764*row
                for i in range(18):
                    u = .971+i*1.335
                    slope(self.roof,[solar.p(a,b,h) for a,b,h in
                          [(d,u,high+.181),(d,u+1.279,high+.181),
                           (d-1.839,u+1.279,high+.731),(d-1.839,u,high+.731)]],.074,'la_Slate')
                    solar.box(self.trim,d-1.748,u,high+.293,.093,.091,.754,SILVER)
                    solar.rod(self.trim,d,u,high+.188,d-1.839,u,high+.739,.025,SILVER,6)
        z = self.base
        pitch = (high-z)/levels
        for j,w in enumerate(self.walls):
            if east and j in (34,35,36) or self.code=='PTHW' and j in (73,74,75,76,0):
                continue
            entry = (keen and j==20) or (east and j==33) or (self.code=='PTHW' and j==72)
            if entry and not keen:
                w = Wall(self.ring[j],self.ring[37 if east else 1])
            gaps = [self.lobby(w,keen)] if entry else []
            t = w.w/2
            color = 'lg_Bracken' if j%4 else 'lg_Grain'
            self.shell(w,z+.391,high,gaps,color)
            if w.w<1.344:
                continue
            n = max(1,round(w.w/3.373))
            span = w.w/n
            for i in range(n):
                u = (i+.5)*span
                for k in range(levels):
                    if entry and any(abs(u-(a+b)*.5)<(b-a+span)/2 for a,b,_ in gaps) and k<(1 if keen else 2):
                        continue
                    h = z+k*pitch
                    if entry and keen and k:
                        self.aluminum_window(w,u,h+.136,span-.079,pitch-.233,3,False)
                    else:
                        self.window(w,-.018,u,h+.677,span-.571,pitch-1.099,3,.73)
                    if keen:
                        for s in (-1,1):
                            w.box(self.trim,.212,u+s*(span-.514)/2,h+pitch/2,.129,.119,pitch,'la_oak')
                        w.box(self.trim,.214,u,h+.524,.126,span,.187,WOOD)
                    if k and span>2.44 and (j+i)%3==1 and not entry:
                        self.glass_balcony(w,u,h,span-.154,1.193)
                        if keen:
                            for r in range(5):
                                w.box(self.rail,1.251,u,h+.214+.132*r,.087,span-.119,.093,WOOD)
            if w.w>3.77:
                for k in range(1,4):
                    w.box(self.trim,.143,t,z+k*pitch,.204,w.w,.117,WOOD if keen else DARK)
                w.box(self.roof,.382,t,high+.122,1.014,w.w+.47,.233,DARK)
                w.box(self.trim,.466,t,high-.043,.821,w.w+.449,.112,'la_oak')
                if keen and j in (4,16,24,32,38,52,68,80,88):
                    self.gable(w,.169,t,w.w+.225,high,high+1.317,4.361,'lg_Grain')
            if j%3==0 and not entry:
                for i in range(round((high-z)/.187)):
                    h = z+.187*i
                    w.box(self.trim,.087,t,h,.022,w.w,.026,'lg_Cinder')


def build(scene):
    frame = scene.objects['EPSG 32610 · Garden frame']
    grade = Grade(scene)
    col = group(scene, '282 | Birney Avenue · Pathways and Keenleyside', MODULE)
    col['sources'] = 'UBC VBL10239 VBL10240 VBL10040, HRDEM, UBC Facilities, Pathways court photographs.'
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
        house.flats()
        house.emit()
        report[code] = house.stats
        report['walks'].extend(house.walks)
    for name,eye,target,lens in [
            ('PathwaysEast',(633.632,-1955.587),(643.466,-1961.825,84.564),21.927),
            ('PathwaysWest',(641.33,-1959.343),(629.158,-1953.192,84.413),23.172),
            ('KeenleysideLane',(615.694,-1994.171),(615.247,-2009.923,85.392),23.229)]:
        camera(col,name,(*eye,house.ground(eye)+1.633),target,lens).parent = frame
    bpy.context.view_layer.update()
    return report
