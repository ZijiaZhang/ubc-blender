"""Eton, Binning Road tower and Gray Avenue courts."""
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

from ThunderbirdHomes_Laureates import Place as Laureates

MODULE = 'EtonMall'
VIEWS = ['EtonTower','EtonTownhouses','EtonApartments']
SITES = {'ETN1': ('VBL10135',(764.42926,-2162.21984)),
         'ETN2': ('VBL10136',(690.23619,-2164.19397)),
         'ETN3': ('VBL10244',(725.71,-2114.94))}


class Place(Laureates):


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

    def entrance(self,w,t,tower):
        z = self.base
        width = 8.714 if tower else 4.081
        depth = 3.539 if tower else 3.087
        w.box(self.roof,depth/2,t,z+3.372,depth,width,.063,'prom_guard')
        w.box(self.trim,depth,t,z+3.177,.172,width+.074,.304,DARK)
        for j in range(8):
            u = t+width*(j/7-.5)
            w.box(self.trim,depth*.5,u,z+3.21,depth,.13,.222,DARK)
            for d in (depth-.143,.337):
                w.rod(self.trim,d,u,z+3.288,d,u,z+3.416,.034,SILVER,8)
        for s in (-1,1):
            u = t+1.739*s
            if tower:
                w.rod(self.body,1.513,u,z-.285,1.513,u,z+4.171,.333,PALE,20)
                w.box(self.paths,2.115,t+3.39*s,z-.074,3.989,2.676,.281,DARK)
                w.box(self.entrywork,2.115,t+3.39*s,z+.08,3.72,2.445,.031,'ws_water')
                for e in (-1,1):
                    w.box(self.trim,2.114,t+3.39*s+e*1.278,z+.122,3.934,.112,.111,PALE)
            else:
                w.rod(self.rail,.429,u,z+.089,1.943,u,z+3.116,.077,DARK,8)
        d = 4.581 if tower else 3.686
        w.box(self.body,d,t+3.653,z+.457,.474,2.99,1.139,DARK)
        w.box(self.trim,d,t+3.653,z+1.063,.547,3.148,.138,PALE)
        for k in range(6):
            w.box(self.trim,d+.229,t+3.653,z+.184+k*.144,.031,2.988,.017,'lg_Cinder')
        w.box(self.entrywork,d+.279,t+2.607,z+.606,.088,.58,.563,WOOD)
        w.box(self.entrywork,d+.279,t+3.351,z+.739,.088,.622,.182,WOOD)
        point = (773.44,-2164.63) if tower else (689.45,-2169.08)
        self.walk('Binning drive' if tower else 'Gray entry',point,w.p(-.428,t,0.).xy,2.361)
        return self.portal(w,-.836,t,z,2.883,3.041,.01)

    def apartment(self,tower):
        self.wing(self.rings[0])
        z = self.base
        count = 20 if tower else 4
        high = z+(61.083 if tower else 14.382)
        top = z+(4.316 if tower else 4.123)
        pitch = (high-top)/(count-1)
        CampusHouse.lid(self,self.ring,high,count)
        if tower:
            CampusHouse.lift(self,752.114,-2159.695,high,high+3.742,8.161,12.991)
        else:
            CampusHouse.lift(self,689.508,-2154.218,high,high+1.373,7.415,5.491)
        for j,w in enumerate(self.walls):
            if w.w<.117:
                continue
            gaps = []
            if j==(32 if tower else 49):
                gaps.append(self.entrance(w,w.w*.5,tower))
            arc = tower and (21<=j<=30 or 34<=j<=38)
            self.shell(w,z+.31,high,gaps,METAL if j%3 else PALE)
            if w.w<1.369:
                continue
            n = max(1,round(w.w/3.343))
            width = w.w/n
            for i in range(n):
                t = (i+.5)*width
                if all(abs(t-(a+b)/2)>width/2+(b-a)/2 for a,b,_ in gaps):
                    self.aluminum_window(w,t,z+.315,width-.441,top-z-.628,3,True)
                for k in range(count-1):
                    h = top+k*pitch
                    accent = (j*3+i*2)%7==0 and k%6<4
                    self.aluminum_window(w,t,h+.203,width-(.727 if accent else .371),
                                         pitch-.442,3,True)
                    if accent:
                        w.box(self.skin,.139,t-width/2+.17,h+pitch/2,.071,.319,pitch-.263,'et_lime')
                    if not arc:
                        w.box(self.trim,.139,t,h-.062,.213,width,.221,'la_paint')
                        if w.w>4.17 and (i+j)%2==1:
                            self.glass_balcony(w,t,h,width-.136,1.577 if tower else 1.269)
            if arc:
                for k in range(count-1):
                    self.wave(w,None if j in (21,34) else self.walls[j-1],
                              None if j in (30,38) else self.walls[j+1],top+k*pitch,1.338,False)
                self.stats['balconies'] += count-1
            if tower:
                w.box(self.roof,.659,w.w/2,high+.106,1.734,w.w+.196,.226,PALE)
            elif j in (9,15,19,23,27,5,35,39,43,47,53,57):
                # Six cantilevered rectangular caps on each principal face.
                u = w.w*.5
                span = min(7.7,w.w+.384)
                w.box(self.roof,-.559,u,high+.124,4.126,span,.296,'la_paint')
                w.box(self.trim,.794,u,high-.083,1.366,span-.079,.131,'lg_Cinder')
                for side in (-1,1):
                    w.box(self.trim,.432,u+side*(span*.5-.247),high-.237,
                          1.68,.144,.25,PALE)
            elif j%4==3:
                for k in range(64):
                    w.box(self.trim,.107,w.w-.137,z+.337+k*.202,.104,.263,.037,'lg_Cinder')

    def homes(self):
        for idx,ring in enumerate(self.rings):
            self.wing(ring)
            z = sorted(self.ground(p) for p in ring)[len(ring)//2]+.092
            top = z+6.672
            CampusHouse.lid(self,ring,top,2)
            doors = (5,9,13) if idx==0 else (2,6,10,14)
            for j,w in enumerate(self.walls):
                t = w.w/2
                gates = []
                if j in doors:
                    grade = self.ground(w.p(0,t,0.).xy)+.06
                    gates.append(self.portal(w,-.59,t,grade,1.947,2.612,.011))
                    self.walk('Eton gardens',w.p(2.611,t,0.).xy,w.p(-.441,t,0.).xy,1.471)
                    w.box(self.trim,.601,t,grade+2.789,1.579,2.451,.225,'la_oak')
                    w.box(self.roof,-4.783,t,top+.947,3.841,3.195,2.076,'lg_Cinder')
                    w.box(self.trim,-4.783,t,top+2.018,4.019,3.357,.191,PALE)
                    w.box(self.rail,.018,t,top+.543,.038,w.w,1.088,'prom_guard')
                self.shell(w,z+.51,top,gates,PALE if j%3 else WOOD)
                if w.w<2.219:
                    continue
                span = min(w.w-.666,4.176)
                for k in range(2):
                    if not k and gates:
                        continue
                    h = z+3.117*k
                    self.aluminum_window(w,t,h+.463,span,2.191,3,True)
                    if k:
                        self.glass_balcony(w,t,h,span+.12,.813)
                        for side in (-1,1):
                            w.box(self.trim,.181,t+side*(span/2+.1),h+1.449,
                                  .33,.191,2.733,'lg_Walnut')

def build(scene):
    frame = scene.objects['EPSG 32610 · Garden frame']
    grade = Grade(scene)
    col = group(scene, '274 | Binning Road · Eton and Gray Avenue', MODULE)
    col['sources'] = 'UBC VBL10135 VBL10136 VBL10244, Gray Avenue and Binning Road, EPS5421 and campus building data.'
    records = json.loads((ROOT/'Build/Phase1/buildings.json').read_text(encoding='utf8'))
    palette()
    gm.materials['prom_guard'] = bpy.data.materials['Bosque | Patio guard glass']
    gm.meters['prom_guard'] = 1.
    gm.materials['ws_water'] = bpy.data.materials.get('Village | Reflected sky',gm.materials['la_glass2'])
    gm.meters['ws_water'] = 1.
    gm.basic('et_lime',(.504,.579,.081),.412,.236,'Eton | Coloured spandrel')
    gm.meters['et_lime'] = 1.
    report = dict(cameras=VIEWS, walks=[])
    for code in SITES:
        record, = [r for r in records if r['code'] == code]
        house = Place(frame, grade, col, record)
        if code == 'ETN3':
            house.homes()
        else:
            house.apartment(code=='ETN1')
        house.emit()
        report[code] = house.stats
        report['walks'].extend(house.walks)
    for name,eye,target,lens in [
            ('EtonTower',(776.013,-2165.163),(764.713,-2160.468,79.971),21.773),
            ('EtonTownhouses',(696.666,-2129.717),(689.617,-2120.918,80.067),22.449),
            ('EtonApartments',(686.137,-2175.066),(690.347,-2163.677,79.434),21.677)]:
        camera(col,name,(*eye,house.ground(eye)+1.633),target,lens).parent = frame
    bpy.context.view_layer.update()
    return report
