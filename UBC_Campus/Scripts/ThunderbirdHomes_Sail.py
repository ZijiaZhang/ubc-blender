"""The two phases of Sail and the timber gateway from Mundell Park."""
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

MODULE = 'SailMall'
VIEWS = ['SailEast','SailWest','SailGarden']
SITES = {'SAL1': ('VBL10172',(419.11334,-2112.48108)),
         'SAL2': ('VBL10390',(432.60106,-2087.48074))}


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

    def sailing(self,south):
        self.wing(self.rings[0])
        roof = 98.764 if south else 99.562
        CampusHouse.lid(self,self.ring,roof,6)
        for j,w in enumerate(self.walls):
            t = w.w/2
            z = self.ground(w.p(.143,t,0.).xy)+.056
            pitch = (roof-z)/6
            entry = j==(1 if south else 4)
            park = j in ((24,28,31,39) if south else (29,31))
            gaps = []
            if entry:
                d,u = opening(w,self.entry)
                u = min(w.w-1.516,max(1.516,u))
                gaps.append(self.portal(w,min(d,-.633),u,z,2.816,2.675,.012))
                self.walk('Sail access',(432.08263,-2109.5303) if south else
                          (430.77407,-2096.39744),self.entry,2.455)
                w.box(self.roof,.906,u,z+2.936,2.341,4.464,.287,'la_oak')
                w.box(self.trim,2.059,u,z+3.014,.192,4.631,.357,DARK)
                self.text(w,'5983' if south else '5981',2.174,u,z+3.017,.737,TRIM)
            self.shell(w,z+.311,roof,gaps,PALE if park else ('tp_Silt' if j%3==2 else 'tp_Buff'))
            if w.w<1.379:
                continue
            n = max(1,round(w.w/3.681))
            span = w.w/n
            for i in range(n):
                u = (i+.5)*span
                deck = (i+j)%3==1 and span>2.473
                fin = (park and i==1 and not south) or (i+j)%9==3 and w.w>4.583
                if fin:
                    panel(self.skin,w,.092,i*span,(i+1)*span,z,roof,'sl_rust')
                    w.box(self.trim,.323,i*span,(z+roof)/2+.471,.672,.211,roof-z+1.111,'sl_rust')
                if deck:
                    w.box(self.trim,1.212,u-span*.421,(z+roof)/2,.162,.162,roof-z,'la_oak')
                for k in range(6):
                    if k==0 and entry and any(a<(i+1)*span and b>i*span for a,b,_ in gaps):
                        continue
                    h = z+k*pitch
                    self.aluminum_window(w,u,h+(.17 if deck else .494),span*(.586 if fin else .753),
                                         pitch-(.688 if deck else 1.101),2 if span<3.22 else 3,False)
                    if deck and k:
                        self.glass_balcony(w,u,h+.038,span-.124,1.44)
                        w.box(self.trim,.719,u,h-.194,1.486,span,.133,'la_oak')
                        w.box(self.rail,1.467,u,h-.047,.124,span+.037,.19,DARK)
                        for k1 in range(2 if park else 5):
                            w.box(self.rail,1.503,u,h+.201+k1*.169,.067,span-.168,.052,DARK)
                    if park and k==5:
                        w.box(self.roof,.687,u,h,1.974,span+.161,.162,WOOD)
                        w.box(self.trim,1.617,u,h+.033,.186,span+.161,.194,DARK)
                if span>2.512 and (i+j)%3==2:
                    u0 = i*span+.13
                    w.box(self.trim,.139,u0,(z+roof)/2,.322,.336,roof-z,'tp_Ash')
                    for k in range(4):
                        w.box(self.trim,.112,u0,roof+.132+.116*k,.547,.498,.081,METAL)
            w.box(self.roof,.571,t,roof-.232,1.934,w.w+.238,.184,'la_oak')
            w.box(self.trim,1.489,t,roof-.09,.244,w.w+.274,.218,DARK)
            if w.w>4.324:
                count = max(1,round(w.w/6.407))
                for k in range(count):
                    u = w.w*(k+.5)/count
                    width = w.w/count-.778
                    h = (2.233 if south else 2.042)-.272*((k+j)%3)
                    depth = 3.838 if k%2 else 4.643
                    w.box(self.roof,-3.811,u,roof+h/2-.087,depth,width,h,'tp_Silt')
                    w.box(self.trim,-3.811,u,roof+h,depth+.519,width+.468,.219,DARK)
                    w.box(self.trim,-3.811+depth/2,u,roof+h/2,.096,width*.638,h*.547,'la_glass1')
                    w.box(self.trim,-3.71+depth/2,u,roof+h/2,.139,.106,h*.578,SILVER)

    def garden(self):
        # Surveyed route, timber posts clear of the centre walk.
        a,b,c = (365.03412,-2080.13687),(381.54827,-2092.44193),(430.77407,-2096.39744)
        self.walk('Mundell path',a,b,2.438)
        self.walk('Sail passage',b,c,2.438)
        w = Wall(a,b)
        start = w.w-6.713
        z = self.ground(w.p(0.,start,0.).xy)
        for d in (-2.034,2.034):
            for i in range(5):
                u = start+i*.788
                ground = self.ground(w.p(d,u,0.).xy)
                w.box(self.body,d,u,(z+ground)/2+1.487,.281,.265,z-ground+3.625,'la_oak')
                w.box(self.trim,d,u,ground+.078,.367,.347,.311,DARK)
                w.box(self.trim,d,u,z+3.391,.351,.257,.194,DARK)
            w.rod(self.rail,d,start-1.626,z+3.477,d,start+.619,z+1.346,.042,DARK)
            w.box(self.trim,d,start+.973,z+3.496,.436,5.369,.238,DARK)
        w.box(self.roof,0.,start+1.004,z+3.543,5.746,5.587,.235,WOOD)
        for i in range(31):
            w.box(self.trim,0.,start-1.672+i*.176,z+3.393,5.621,.152,.078,'la_oak')
        w.box(self.trim,0.,start-1.736,z+3.598,5.781,.185,.371,DARK)
        w.box(self.trim,0.,start+3.724,z+3.598,5.781,.185,.371,DARK)


def build(scene):
    frame = scene.objects['EPSG 32610 · Garden frame']
    grade = Grade(scene)
    col = group(scene, '350 | Sail · Mundell Park', MODULE)
    col['sources'] = 'VBL10172 VBL10390, campus routes, HRDEM, BC Housing Mid-Rise Best Practice Guide.'
    records = json.loads((ROOT/'Build/Phase1/buildings.json').read_text(encoding='utf8'))
    palette()
    gm.materials['prom_guard'] = bpy.data.materials['Bosque | Patio guard glass']
    gm.meters['prom_guard'] = 1.
    gm.materials['ws_water'] = bpy.data.materials.get('Village | Reflected sky',gm.materials['la_glass2'])
    gm.meters['ws_water'] = 1.
    gm.basic('sl_rust',(.447,.074,.029),.545,.086,'Sail | Terracotta fin')
    gm.meters['sl_rust'] = 1.
    report = dict(cameras=VIEWS, walks=[])
    for code in SITES:
        record, = [r for r in records if r['code'] == code]
        house = Place(frame, grade, col, record)
        house.sailing(code=='SAL1')
        if code=='SAL1':
            house.garden()
        house.emit()
        report[code] = house.stats
        report['walks'].extend(house.walks)
    for name,eye,target,lens in [
            ('SailEast',(442.181,-2106.782),(422.117,-2111.577,87.543),22.234),
            ('SailWest',(354.631,-2077.581),(378.172,-2074.883,89.164),22.782),
            ('SailGarden',(365.846,-2080.693),(376.673,-2089.594,82.443),23.325)]:
        camera(col,name,(*eye,house.ground(eye)+1.633),target,lens).parent = frame
    bpy.context.view_layer.update()
    return report
