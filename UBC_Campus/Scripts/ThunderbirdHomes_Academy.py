"""Academy and the Conservatory, east Berton Avenue."""
from math import ceil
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

MODULE = 'AcademyMall'
VIEWS = ['AcademyTower','AcademyLane','ConservatoryTower','ConservatoryLane']
SITES = {'ACD1': ('VBL10183',(704.02687,-1846.004)),
         'ACD2': ('VBL10199',(705.8,-1917.25)),
         'CSY1': ('VBL10428',(779.43,-1849.13)),
         'CSY2': ('VBL10427',(824.43,-1849.13))}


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

    def beam_walk(self,w,t,z):
        # Five glulam portals, exposed fixings and outward diagonal struts.
        for k in range(5):
            d = .684+k*1.716
            w.box(self.body,d,t-1.573,z+1.484,.294,.387,3.386,WOOD)
            w.box(self.trim,d,t+.958,z+3.176,.294,5.437,.379,WOOD)
            w.box(self.body,d,t-1.573,z+.133,.642,.672,.474,'lg_Cinder')
            w.rod(self.trim,d,t+1.481,z+.061,d,t+3.103,z+3.359,.093,SILVER,6)
            for i in range(3):
                for s in (-1,1):
                    w.rod(self.trim,d+.148,t-1.573+s*.092,z+2.986+.145*i,
                          d+.18,t-1.573+s*.092,z+2.986+.145*i,.032,SILVER,6)
        w.box(self.roof,4.016,t, z+3.461,8.114,3.684,.122,METAL)
        w.box(self.trim,4.071,t,z+3.363,8.202,3.628,.074,'la_oak')
        for i in range(25):
            w.box(self.trim,4.233,t+1.845+i*.071,z+3.455,8.104,.043,.069,SILVER)
        self.walk('Academy portal',(703.19,-1835.7),self.entry,2.493)
        water = self.ground((689.47,-1841.17))+.119
        for x,y,dx,dy in [(688.224,-1845.04,2.956,14.726),(688.15,-1857.649,2.144,10.421),
                          (695.947,-1841.982,12.437,6.808)]:
            self.paths.box((x,y,water-.191),(dx,dy,.352),'lg_Bracken')
            self.entrywork.box((x,y,water),(dx,dy,.032),'ws_water')
        for i in range(5):
            self.paths.box((695.947,-1838.671-i*1.543,water+.083),(12.437,.471,.157),PALE)
        self.body.box((706.719,-1840.821,z+.553),(.379,5.119,1.438),PALE)

    def highrise(self,academy):
        z = self.base
        self.wing(self.rings[0])
        high,levels = (138.904,18) if academy else (z+63.87,20)
        lobby = z+(4.558 if academy else 5.43)
        pitch = (high-lobby)/(levels-1)
        CampusHouse.lid(self,self.ring,high,levels)
        if academy:
            CampusHouse.lift(self,703.215,-1861.892,high,144.206,11.845,10.366)
        else:
            CampusHouse.lift(self,824.487,-1868.537,high,high+5.156,9.118,17.126)
        for j,w in enumerate(self.walls):
            t = w.w/2
            gaps = []
            if j==(4 if academy else 2):
                d,u = opening(w,self.entry)
                gaps.append(self.portal(w,min(d,-.416),u,z,3.067,3.138,.021))
                if academy:
                    self.beam_walk(w,u,z)
                else:
                    self.porte(w,u,z,8.86,3.472,3.369,True)
                    self.walk('Conservatory',(826.13,-1840.66),self.entry,2.911)
                    w.box(self.body,2.821,u-2.621,z+.611,.347,1.893,1.518,PALE)
                    w.box(self.trim,3.013,u-2.621,z+.772,.033,1.347,.383,'lg_Cinder')
            wallmat = 'lg_Walnut' if not academy and j in (0,6,8) else DARK
            self.shell(w,z+.244,high,gaps,wallmat)
            if w.w<1.122:
                continue
            n = max(1,round(w.w/4.128))
            span = w.w/n
            for i in range(n):
                u = (i+.5)*span
                if all(abs(u-(a+b)/2)>span*.5+(b-a)/2 for a,b,_ in gaps):
                    self.aluminum_window(w,u,z+.211,span-.296,lobby-z-.548,3,False)
                if not academy and j in (4,6,8):
                    # DP19036-4 changes the south sunscreen to a 9.5-inch mullion.
                    for offset in (-.25,.25):
                        w.box(self.trim,.226,u+offset*span,(high+lobby)/2,.2413,.073,high-lobby,SILVER)
                if academy and (i%2==0 or j in (1,3)):
                    w.box(self.trim,1.084,u,high-.478,2.341,.112,.134,WOOD)
                    for h in range(1,8):
                        w.box(self.trim,h*.274,u,high-.286,.113,span,.156,WOOD)
                for level in range(1,levels):
                    floor = lobby+(level-1)*pitch
                    self.aluminum_window(w,u,floor+.139,span-.21,pitch-.49,
                                         max(1,round(span/1.354)),True)
                    balcony = (j in (1,3,4,6,7,8) and i%2==0) if academy else (
                        j in (0,3,6,9) and (i%3!=1 or j==9))
                    if balcony:
                        self.glass_balcony(w,u,floor,span-.046,1.853 if academy else 1.726)
                        w.box(self.trim,.914,u,floor-.213,1.788,span-.048,.077,'la_paint')
                    w.box(self.skin,.079,u,floor-.051,.061,span,.271,PALE)
            w.box(self.roof,.683,t,high+.208,1.941,w.w+.066,.224,PALE)

    def homes(self,academy):
        for index,ring in enumerate(self.rings):
            if len(ring)<3:
                continue
            self.wing(ring)
            z = min(self.ground(p) for p in ring)+.279
            levels = 2 if academy else 3
            high = z+(7.973 if academy else 9.382)
            CampusHouse.lid(self,ring,high,levels)
            for j,w in enumerate(self.walls):
                t = w.w/2
                door = (j==5 if index<2 else j in (32,38,44,50,54)) if academy else j in (0,2,12,14)
                if door and not academy:
                    t = w.w*.312
                gaps = []
                if door:
                    grade = self.ground(w.p(0,t,0).xy)+.076
                    gaps.append(self.portal(w,-.416,t,grade,1.797,2.56,.016))
                    self.walk('Court approach',w.p(3.447,t,0.).xy,w.p(-.298,t,0.).xy,1.547)
                    w.box(self.roof,.579,t,grade+2.811,1.524,2.172,.161,PALE)
                    w.box(self.trim,.579,t,grade+2.706,1.489,2.143,.069,'la_oak')
                self.shell(w,z+.479,high,gaps,DARK if j%3 else STONE)
                if w.w<1.815:
                    continue
                count = max(1,round(w.w/3.254))
                span = w.w/count
                for i in range(count):
                    u = (i+.5)*span
                    for k in range(levels):
                        if not k and door and abs(u-t)<1.19+span*.5:
                            continue
                        h = z+(3.669 if academy else 3.017)*k
                        self.aluminum_window(w,u,h+.494,span-.489,2.495 if academy else 2.067,3,True)
                        if k and (j%4==0 or door) and span>2.586:
                            self.glass_balcony(w,u,h,span-.14,.967)
                if door or j%3==0:
                    w.box(self.trim,.173,w.w/2,high-.261,.397,w.w,.403,WOOD)


def build(scene):
    frame = scene.objects['EPSG 32610 · Garden frame']
    grade = Grade(scene)
    col = group(scene, '248 | Berton east · Academy and The Conservatory', MODULE)
    col['sources'] = 'UBC VBL10183 VBL10199 VBL10428 VBL10427, HRDEM, DP19036 and VWF10007.'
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
        if code in ('ACD1','CSY2'):
            house.highrise(code=='ACD1')
        else:
            house.homes(code=='ACD2')
        house.emit()
        report[code] = house.stats
        report['walks'].extend(house.walks)
    for name,eye,target,lens in [
            ('AcademyTower',(703.341,-1834.553),(704.018,-1846.384,88.185),21.171),
            ('AcademyLane',(697.227,-1924.369),(693.98,-1918.42,85.782),20.466),
            ('ConservatoryTower',(827.256,-1836.932),(824.681,-1848.908,92.496),21.316),
            ('ConservatoryLane',(793.69,-1857.72),(783.512,-1851.638,90.289),21.584)]:
        camera(col,name,(*eye,house.ground(eye)+1.633),target,lens).parent = frame
    bpy.context.view_layer.update()
    return report
