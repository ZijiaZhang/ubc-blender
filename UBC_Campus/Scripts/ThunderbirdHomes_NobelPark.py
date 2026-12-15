"""Polygon at Nobel Park. Tower, entry bridge, midrise and townhouse courts."""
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

MODULE = 'NobelParkMall'
VIEWS = ['NobelTower','NobelHomes','NobelGate']
SITES = {'REN1': ('VBL10353',(310.67671,-2248.27282)),
         'REN2': ('VBL10352',(257.25128,-2198.39793))}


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

    def apartments(self,ring,tower,gate,roof,levels):
        self.wing(ring)
        CampusHouse.lid(self,ring,roof,levels)
        z = self.base
        lobby = z+4.162
        pitch = (roof-lobby)/(levels-1)
        for j,w in enumerate(self.walls):
            t = w.w*.5
            base = self.ground(w.p(.064,t,0.).xy)+.06
            openings = []
            if j==gate:
                point = self.entry if tower else (340.45112,-2258.07844)
                d,u = opening(w,point)
                a,b,cap = self.portal(w,min(d,-.527),u,base,3.214,3.182,.01)
                openings.append((a,b,cap))
                self.canopy(w,u,base+3.467,5.229,2.311)
                self.walk('Tower entrance' if tower else 'Midrise entrance',
                          (312.35751,-2244.0797) if tower else (341.838,-2252.6925),point,3.244)
                for p,q in ((.039,a-.104),(b+.117,w.w-.038)):
                    if q-p>.931:
                        self.store(w,(p+q)/2,base,q-p,lobby-base)
                if tower:
                    w.box(self.body,1.904,u-3.567,base+.621,.31,3.868,1.231,STONE)
                    w.box(self.entrywork,2.081,u-3.567,base+.934,.064,3.786,.788,PALE)
                    self.text(w,'THE RESIDENCES',2.124,u-3.567,base+1.043,3.234,METAL)
                    self.text(w,'AT NOBEL PARK',2.124,u-3.567,base+.746,2.264,METAL)
            self.shell(w,base+.284,roof,openings,DARK if tower else 'lg_Cinder')
            if w.w<1.178:
                continue
            n = max(1,round(w.w/3.547))
            span = w.w/n
            joint = j==(len(ring)-2 if tower else len(ring)-1)
            for i in range(n):
                u = span*(i+.5)
                lime = (i+j)%5==1 or (j==gate and i==n-1)
                narrow = min(span*.318,.739) if lime else .037
                if j!=gate:
                    self.store(w,u,base,span-.139,lobby-base-.118)
                if lime:
                    w.box(self.trim,.154,i*span+narrow/2,(z+roof)/2,.109,narrow-.022,roof-z,'nb_green')
                for k in range(levels-1):
                    h = lobby+pitch*k
                    if joint and k<3:
                        continue
                    width = span-narrow-.148
                    self.aluminum_window(w,u+narrow/2,h+.154,width,pitch-.557,max(1,round(width/1.326)),True)
                    deck = (i+j)%4!=2 and span>2.061 and (not joint or k>=4)
                    if deck:
                        self.glass_balcony(w,u,h+.054,span-.063,1.426 if tower else .988)
                    else:
                        w.box(self.trim,.201,u,h,.477,span+.024,.206,PALE)
            if tower and j%7 in (0,3):
                w.box(self.trim,.284,.093,(lobby+roof)*.5,.732,.292,roof-lobby,PALE)
            w.box(self.roof,.584,t,roof-.071,1.531,w.w+.18,.345,PALE)
            for i in range(max(1,round(w.w/2.557))):
                u = (i+.5)*w.w/max(1,round(w.w/2.557))
                w.box(self.trim,-.428,u,roof+.218,3.008,.397,.332,TRIM)

    def bridge(self,ring,cap):
        self.wing(ring)
        CampusHouse.lid(self,ring,cap,3)
        h = self.base+4.12
        slope(self.body,[(*p,h+.043) for p in ring],.234,'la_oak')
        for j in (0,2):
            w = self.walls[j]
            n = round(w.w/2.812)
            span = w.w/n
            panel(self.skin,w,.058,0,w.w,h,cap,DARK)
            w.box(self.trim,.117,w.w/2,h+.169,.268,w.w,.716,'la_oak')
            for i in range(n):
                u = (i+.5)*span
                for k in range(3):
                    z = h+k*(cap-h)/3
                    self.aluminum_window(w,u,z+.536,span-.103,(cap-h)/3-.738,2,True)
                    w.box(self.trim,.151,u,z+.382,.208,span-.064,.518,METAL)
        # The open portico frames a shallow pool with rim lights under the arch.
        a,b = self.walls[0],self.walls[2]
        pts = [a.p(-1.331,a.w*t,0.).xy for t in (.227,.773)]
        pts += [b.p(-.682,b.w*t,0.).xy for t in (.227,.773)]
        level = max(self.ground(p) for p in pts)+.125
        slope(self.roof,[(*p,level) for p in pts],.046,'ws_water')
        for p,q in zip(pts,pts[1:]+pts[:1]):
            w = Wall(p,q)
            w.box(self.body,.034,w.w/2,level-.338,.374,w.w+.119,.931,STONE)
            w.box(self.trim,.052,w.w/2,level+.168,.388,w.w+.156,.082,PALE)
            w.box(self.entrywork,-.161,w.w/2,level+.091,.031,w.w,.058,'la_lamp')

    def nobel(self):
        r = self.rings[0]
        a,b = r[6].lerp(r[5],.193),r[6].lerp(r[5],.514)
        c,d = r[52].lerp(r[53],.247),r[52].lerp(r[53],.864)
        tower = r[6:53]+[c,a]
        low = [d]+r[53:]+r[:6]+[b]
        self.apartments(tower,True,len(tower)-1,self.base+44.319,14)
        self.apartments(low,False,len(low)-2,self.base+16.177,5)
        self.bridge([b,a,c,d],self.base+13.164)
        top = self.base+44.319
        CampusHouse.lift(self,296.194,-2267.032,top,top+3.318,8.511,19.834)
        CampusHouse.lift(self,289.167,-2279.348,top,top+2.775,16.429,7.422)
        CampusHouse.lift(self,344.531,-2284.689,self.base+16.177,self.base+18.311,6.102,9.647)

    def rows(self):
        # 26 units in the six municipal footprint parts. Door returns are
        # retained on short survey segments between the larger projecting bays.
        fronts = ({12:1,14:1,16:1},{0:3,22:1,25:1},
                  {12:1,14:1,16:1},{24:1,28:1,30:1,34:2},
                  {22:1,26:1,30:4},{14:3,16:1})
        for index,ring in enumerate(self.rings):
            self.wing(ring)
            levels = 2 if index in (0,2,5) else 3
            height = 7.161 if levels==2 else 9.663
            top = sum(self.ground(p) for p in ring)/len(ring)+height
            CampusHouse.lid(self,ring,top,levels)
            for j,w in enumerate(self.walls):
                t = w.w/2
                z = self.ground(w.p(.138,t,0.).xy)+.047
                pitch = (top-z)/levels
                units = fronts[index].get(j,0)
                n = units or max(1,round(w.w/3.853))
                span = w.w/n
                gaps = []
                for i in range(units):
                    u = span*(i+.5)
                    gaps.append(self.portal(w,-.779,u,z,min(1.649,span-.153),2.378,.009))
                    self.walk('Nobel row '+str(index+1),w.p(2.352,u,0.).xy,w.p(.121,u,0.).xy,min(1.633,span-.166))
                    w.box(self.roof,.727,u,z+2.713,1.776,min(span,2.871),.174,'la_oak')
                self.shell(w,z+.334,top,gaps,DARK if j%3 else 'la_oak')
                if w.w<1.333:
                    continue
                for i in range(n):
                    u = span*(i+.5)
                    width = span*.709
                    for k in range(1 if units else 0,levels):
                        h = z+pitch*k
                        self.aluminum_window(w,u,h+.308,width,pitch-.769,max(1,round(width/1.172)),2==k)
                    if units or span>2.517:
                        for v in (u-width/2-.119,u+width/2+.119):
                            w.box(self.trim,.284,v,(z+top)/2,.512,.169,top-z,PALE)
                        w.box(self.trim,.279,u,top-.137,.522,width+.407,.277,PALE)
                        w.box(self.trim,.263,u,z+pitch-.108,.487,width+.407,.211,PALE)
                        w.box(self.roof,-1.619,u,top+.072,4.452,span-.044,.179,TRIM)


def build(scene):
    frame = scene.objects['EPSG 32610 · Garden frame']
    grade = Grade(scene)
    col = group(scene, '343 | The Residences at Nobel Park', MODULE)
    col['sources'] = 'VBL10353 VBL10352, Polygon, Francl Architecture and PWL Partnership.'
    records = json.loads((ROOT/'Build/Phase1/buildings.json').read_text(encoding='utf8'))
    palette()
    gm.materials['prom_guard'] = bpy.data.materials['Bosque | Patio guard glass']
    gm.meters['prom_guard'] = 1.
    gm.materials['ws_water'] = bpy.data.materials.get('Village | Reflected sky',gm.materials['la_glass2'])
    gm.meters['ws_water'] = 1.
    gm.basic('nb_green',(.311,.556,.059),.407,.195,'Nobel | Lime panel')
    gm.meters['nb_green'] = 1.
    report = dict(cameras=VIEWS, walks=[])
    for code in SITES:
        record, = [r for r in records if r['code'] == code]
        house = Place(frame, grade, col, record)
        if code=='REN1':
            house.nobel()
        else:
            house.rows()
        house.emit()
        report[code] = house.stats
        report['walks'].extend(house.walks)
    for name,eye,target,lens in [
            ('NobelTower',(271.512,-2211.167),(295.044,-2251.061,93.182),21.302),
            ('NobelHomes',(274.821,-2185.366),(257.835,-2196.288,80.694),23.354),
            ('NobelGate',(331.411,-2232.641),(324.351,-2253.063,80.311),21.702)]:
        camera(col,name,(*eye,house.ground(eye)+1.633),target,lens).parent = frame
    bpy.context.view_layer.update()
    return report
