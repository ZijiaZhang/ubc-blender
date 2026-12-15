"""Village Square and the Wesbrook Professional Centre."""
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

from ThunderbirdHomes_Mews import Place as Parent

MODULE = 'VillageShopsMall'
VIEWS = ['VillageSquare','VillageCorner','ProfessionalCentre']
SITES = {'VSQU': ('VBL10170',(373.18197,-1897.42736)),
         'WPRO': ('VBL10166',(424.95193,-1863.07734))}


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

    def base_walk(self,w,j,point,route,z):
        d,t = opening(w,point)
        t = max(1.779,min(w.w-1.779,t))
        self.walk('Shopfront',route,point,2.194)
        self.canopy(w,t,z+3.639,5.231,1.512)
        return self.portal(w,min(-.583,d),t,z,2.998,3.148,.012)

    def square(self):
        self.wing(self.rings[0])
        village = self.code=='VSQU'
        levels = 6 if village else 3
        high = 104.168 if village else 98.518
        z = self.base
        first = z+4.411
        pitch = (high-first)/(levels-1)
        CampusHouse.lid(self,self.ring,high,levels)
        if village:
            for a,b in ((373.681,-1903.364),(424.173,-1907.204)):
                CampusHouse.lift(self,a,b,high,106.664,5.326,5.975)
        else:
            CampusHouse.lift(self,430.644,-1858.388,high,101.347,8.417,10.112)
        for j,w in enumerate(self.walls):
            grade = self.ground(w.p(0,w.w*.5,0.).xy)+.061
            gaps = []
            if village and j==8:
                gaps.append(self.base_walk(w,j,self.entry,(365.633,-1891.438),grade))
            elif village and j==6:
                gaps.append(self.base_walk(w,j,(421.591,-1894.058),(421.475,-1885.818),grade))
            elif not village and j==1:
                gaps.append(self.base_walk(w,j,self.entry,(422.129,-1863.026),grade))
            elif not village and j==3:
                gaps.append(self.base_walk(w,j,(444.481,-1838.657),(445.672,-1835.272),grade))
            if w.w>15.133:
                for k in range(1,round(w.w/10.771)+1):
                    t = k*w.w/(round(w.w/10.771)+1)
                    if all(t<a-3.5 or t>b+3.5 for a,b,_ in gaps):
                        gaps.append(self.portal(w,-.618,t,grade,2.237,3.076,.015))
            light = village and j not in (0,3,9,10,14)
            self.shell(w,grade+.247,high,gaps,'lg_Shake' if light else DARK if village else 'lg_Dark wood')
            if w.w<1.627:
                continue
            n = max(1,round(w.w/4.016))
            span = w.w/n
            for i in range(n):
                u = span*(i+.5)
                if not any(a-span/2<u<b+span/2 for a,b,_ in gaps):
                    self.store(w,u,grade,span-.162,first-grade-.137)
                if not any(a-.17<span*i<b+.17 for a,b,_ in gaps):
                    w.rod(self.body,.276,span*i,grade-.217,.276,span*i,first+.137,.153,METAL,12)
                    w.rod(self.brick,.276,span*i,grade,.276,span*i,grade+.263,.199,'lg_Cinder',12)
                for k in range(levels-1):
                    h = first+k*pitch
                    if village:
                        office = (k==0 and j==6)
                        if office:
                            front = Wall(w.p(.892,span*i,0.).xy,w.p(.892,span*(i+1),0.).xy)
                            w.box(self.body,.482,u,h+pitch/2,.9,span,pitch,METAL)
                            self.aluminum_window(front,span*.5,h+.245,span-.129,pitch-.493,4,False)
                        else:
                            self.aluminum_window(w,u,h+.693,span-.981,pitch-1.005,3,False)
                            if (i+j)%4==0 and k>0:
                                self.glass_balcony(w,u,h,span-.146,.967)
                    else:
                        self.aluminum_window(w,u,h+.27,span-(.147 if j==4 else .577),
                                             pitch-.617,4,False)
                        w.box(self.trim,.142,u,h+pitch-.356,.09,span,.726,'lg_Dark wood')
                if village and j==6:
                    w.box(self.trim,1.026,u,first+pitch+.128,.373,span,.286,'la_paint')
                    w.box(self.trim,1.026,u,first-.073,.373,span,.194,'la_paint')
                elif not village:
                    w.box(self.trim,.149,u-span/2,(high+first)/2,.133,.087,high-first,'lg_Dark wood')
            if w.w>4.1:
                w.box(self.trim,.217,w.w*.5,first-.146,.529,w.w,.341,DARK)
                w.box(self.roof,.304,w.w*.5,high,.906,w.w+.283,.196,METAL)
            if village and j==6:
                for t in (1.26,w.w-1.291):
                    w.box(self.body,.448,t,(high+first)/2,1.099,1.787,high-first+1.611,DARK)
                self.text(w,'VILLAGE SQUARE',1.261,w.w*.5,first-.036,3.48,DARK)
            elif not village and j in (3,4):
                self.canopy(w,w.w*.5,first-.104,w.w,1.183)
                if j==4:
                    w.box(self.trim,.695,w.w/2,first+pitch,1.188,w.w-1.782,.133,SILVER)
                    self.text(w,'CHEF HUNG',.467,w.w*.37,first-.139,2.37,'la_paint')
                else:
                    self.text(w,'BC LIQUOR',.521,w.w*.342,first-.135,3.379,'la_paint')


def build(scene):
    frame = scene.objects['EPSG 32610 · Garden frame']
    grade = Grade(scene)
    col = group(scene, '313 | Wesbrook Village · Village Square and Professional Centre', MODULE)
    col['sources'] = 'UBC VBL10170 VBL10166 VSBL10045, UBC Properties Trust and access survey.'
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
        house.square()
        house.emit()
        report[code] = house.stats
        report['walks'].extend(house.walks)
    for name,eye,target,lens in [
            ('VillageSquare',(413.364,-1879.031),(409.482,-1893.641,90.882),21.263),
            ('VillageCorner',(452.046,-1882.279),(445.377,-1891.72,88.919),22.581),
            ('ProfessionalCentre',(453.782,-1829.312),(444.428,-1836.024,90.372),22.711)]:
        camera(col,name,(*eye,house.ground(eye)+1.633),target,lens).parent = frame
    bpy.context.view_layer.update()
    return report
