"""Wesbrook Mall. ZGF Evolve and Adera Ultima."""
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

from ThunderbirdHomes_Mundell import Place as Parent

MODULE = 'EvolveMall'
VIEWS = ['EvolveHouse','UltimaHouse','EvolveLane']
SITES = {'EVLV': ('VBL10422',(508.17359,-2164.08456)),
         'ULTM': ('VBL10340',(480.81351,-2095.20971))}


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

    def ultima_gate(self,w,z):
        t = w.w/2
        gap = self.portal(w,-.498,t,z,min(w.w-.229,2.277),2.659,.013)
        w.box(self.roof,4.671,t,z+3.158,9.764,3.012,.314,WOOD)
        w.box(self.trim,9.394,t,z+3.262,.314,3.327,.354,DARK)
        for side in (-1,1):
            for d in (3.619,6.301,9.093):
                u = t+side*1.253
                g = self.ground(w.p(d,u,0.).xy)
                w.box(self.body,d,u,(z+g)/2+1.383,.288,.281,z-g+3.276,'la_oak')
                w.box(self.trim,d,u,z+2.872,.321,.321,.192,WOOD)
            w.box(self.trim,5.363,t+side*1.294,z+2.952,8.061,.273,.296,'la_oak')
            u = t+side*2.452
            h = self.ground(w.p(10.133,u,0.).xy)
            w.rod(self.entrywork,10.133,u,h-.114,10.133,u,h+.778,.44,'ul_red',14)
            w.rod(self.entrywork,10.133,u,h+.792,10.133,u,h+.823,.412,'lg_Cinder',14)
            for k in range(24):
                a = self.rng.uniform(0.,tau)
                h1 = h+self.rng.uniform(1.089,1.591)
                w.rod(self.trim,10.133+.163*cos(a),u+.163*sin(a),h+.802,
                      10.133+.492*cos(a),u+.492*sin(a),h1,.014,'lg_Bracken',4)
        w.box(self.entrywork,9.144,t,z+2.796,.217,2.611,.247,'la_oak')
        self.text(w,'3479 WESBROOK MALL',9.269,t,z+2.805,2.356,PALE)
        self.walk('Ultima entry',(490.8767,-2096.50399),self.entry,1.932)
        self.walk('Cedar porch',self.entry,w.p(.108,t,0.).xy,1.932)
        return gap

    def ultima(self):
        self.wing(self.rings[0])
        roof = 92.913
        CampusHouse.lid(self,self.ring,roof,4)
        for x,y in ((466.372,-2079.146),(469.733,-2110.871)):
            CampusHouse.lift(self,x,y,roof,95.102,4.621,5.417)
        for j,w in enumerate(self.walls):
            z = self.ground(w.p(.092,w.w/2,0.).xy)+.062
            gaps = [self.ultima_gate(w,z)] if j==76 else []
            self.shell(w,z+.311,roof,gaps,'tp_Buff')
            if w.w<1.221:
                continue
            pitch = (roof-z)/4
            n = max(1,round(w.w/3.819))
            span = w.w/n
            for i in range(n):
                u = span*(i+.5)
                deck = ((i+j)%4==1 and span>2.565) and not gaps
                if deck:
                    panel(self.skin,w,.091,u-span*.5,u+span*.5,z,roof,DARK)
                for k in range(4):
                    if gaps and k==0:
                        continue
                    h = z+k*pitch
                    self.aluminum_window(w,u,h+(.223 if deck else .518),span*.757,
                                         pitch-(.697 if deck else 1.042),3,not k)
                    if k and deck:
                        self.balcony(w,u,h+.014,span-.183,1.329,False)
                    if k and not deck:
                        w.box(self.trim,.168,u,h,.215,span*.773,.483,'la_oak')
                    if k==3:
                        w.box(self.trim,.211,u,h+pitch*.694,.148,span*.785,.085,DARK)
                if span>2.378:
                    v = i*span+.087
                    w.box(self.trim,.294,v,z+pitch*1.565,.554,.372,pitch*3.231,'tp_Silt')
                    w.box(self.trim,.283,v,z+pitch*3.181,.683,.453,.096,PALE)
            height = roof+.371 if j%3==0 else roof
            w.box(self.roof,.461,w.w/2,height-.194,2.084,w.w+.437,.29,'la_oak')
            w.box(self.trim,1.477,w.w/2,height-.047,.214,w.w+.457,.233,DARK)

    def evolve(self):
        self.wing(self.rings[0])
        roof = self.base+20.343
        CampusHouse.lid(self,self.ring,roof,6)
        for x,y in ((517.553,-2190.489),(530.817,-2158.317)):
            CampusHouse.lift(self,x,y,roof,roof+2.717,8.875,6.489)
        for j,w in enumerate(self.walls):
            z = self.ground(w.p(.127,w.w/2,0.).xy)+.063
            pitch = (roof-z)/6
            gate = j==5
            gaps = []
            if gate:
                t = w.w/2+.514
                gaps.append(self.portal(w,-.706,t,z,2.163,2.724,.012))
                self.walk('Evolve lobby',(503.59365,-2163.69636),self.entry,2.215)
                w.box(self.roof,1.152,w.w/2,z+3.085,2.417,4.678,.245,PALE)
                w.box(self.entrywork,.121,.784,z+1.474,.133,1.461,3.081,'ev_gold')
                w.box(self.entrywork,.213,.784,z+1.923,.067,1.366,.432,DARK)
                self.text(w,'EVOLVE',.252,.784,z+1.929,1.086,TRIM)
                w.box(self.entrywork,.253,.849,z+1.137,.144,.272,.371,METAL)
                w.box(self.entrywork,.335,.849,z+1.212,.061,.169,.138,INK)
            self.shell(w,z+.37,roof,gaps,PALE)
            if w.w<1.393:
                continue
            n = max(1,round(w.w/3.429))
            span = w.w/n
            court = j in (11,17)
            for i in range(n):
                u = span*(i+.5)
                deck = (i%4==1 if j==11 else (i+j)%5==2) and not gate and span>2.511
                color = ('ev_gold' if j==11 else 'ev_green') if court else 'lg_Cinder'
                if not gate:
                    panel(self.skin,w,.088,u-span*.374,u+span*.374,z,roof-.744,DARK if deck else color)
                for k in range(6):
                    h = z+pitch*k
                    if gate and k==0:
                        continue
                    self.aluminum_window(w,u,h+(.257 if deck else .56),span*(.781 if deck else .512),
                                         pitch-(.758 if deck else 1.164),2,True)
                    if deck and k:
                        self.balcony(w,u,h+.047,span-.186,1.145,True)
                    else:
                        w.box(self.trim,.317,u,h+pitch-.311,.613,span-.114,.131,TRIM)
                for s in (-1,1):
                    t = u+s*span*.389
                    if gate:
                        continue
                    w.box(self.trim,.312,t,(roof+z)/2,.583,.164,roof-z,PALE)
                    for k in (2,4):
                        w.box(self.trim,.606,t,z+pitch*k,.027,.169,.026,STONE)
            for k in (2,4):
                w.box(self.trim,.122,w.w/2,z+pitch*k,.165,w.w,.062,TRIM)
            w.box(self.trim,.191,w.w/2,roof-.354,.467,w.w+.08,.739,PALE)


def build(scene):
    frame = scene.objects['EPSG 32610 · Garden frame']
    grade = Grade(scene)
    col = group(scene, '392 | Wesbrook Mall · Evolve and Ultima', MODULE)
    col['sources'] = 'VBL10422 VBL10340, UBC Properties Trust, UBC Applied Science, REW and MLS R2344102.'
    records = json.loads((ROOT/'Build/Phase1/buildings.json').read_text(encoding='utf8'))
    palette()
    gm.materials['prom_guard'] = bpy.data.materials['Bosque | Patio guard glass']
    gm.meters['prom_guard'] = 1.
    gm.materials['ws_water'] = bpy.data.materials.get('Village | Reflected sky',gm.materials['la_glass2'])
    gm.meters['ws_water'] = 1.
    gm.materials['mh_milk'] = bpy.data.materials['Mundell | Opal screen']
    gm.meters['mh_milk'] = 1.
    gm.basic('ev_green',(.179,.273,.12),.486,.161,'Evolve | Green recess')
    gm.basic('ev_gold',(.479,.231,.039),.463,.194,'Evolve | Ochre panel')
    gm.basic('ul_red',(.45,.032,.014),.332,.103,'Ultima | Red planter')
    report = dict(cameras=VIEWS, walks=[])
    for code in SITES:
        record, = [r for r in records if r['code'] == code]
        house = Place(frame, grade, col, record)
        if code=='EVLV':
            house.evolve()
        else:
            house.ultima()
        house.emit()
        report[code] = house.stats
        report['walks'].extend(house.walks)
    for name,eye,target,lens in [
            ('EvolveHouse',(491.965,-2169.662),(508.256,-2163.624,83.128),21.446),
            ('UltimaHouse',(499.894,-2097.147),(481.637,-2094.944,84.367),22.677),
            ('EvolveLane',(518.637,-2131.531),(528.872,-2147.206,83.721),21.984)]:
        camera(col,name,(*eye,house.ground(eye)+1.633),target,lens).parent = frame
    bpy.context.view_layer.update()
    return report
