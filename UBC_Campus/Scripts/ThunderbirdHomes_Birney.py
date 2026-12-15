"""The Laureates. Additive finishes over the v037 envelopes."""
from math import ceil, sin, cos, tau, radians
import json
import random
import bpy
import numpy as np
from Mall_North import _mesh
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

MODULE = 'BirneyEdgesMall'
VIEWS = ['LaureatesSouth','LowRiseGarden','BirneyEdge']
SITES = {'LAR1': ('VBL10241',(768.361,-2069.57372)),
         'LAR2': ('VBL10261',(744.4227,-2055.18108))}


class Place(Parent):


    def __init__(self, frame, grade, col, record, sites=SITES):
        self.frame, self.grade, self.col = frame, grade, col
        transform = frame.matrix_world.copy()
        inv = transform.inverted()
        self.ground = lambda p: grade(*(transform @ Vector((*p, 0.))).xy)
        self.code = record['code']
        uid, self.entry = sites[self.code]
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

    def finish(self,module):
        for form,suffix,solid in ((self.body,'Edge supports',True),(self.paths,'Walk support',True),
                                 (self.trim,'Hardware',False),(self.rail,'Guard details',False),
                                 (self.skin,'Bed and soil',False),(self.entrywork,'Surface',False),
                                 (self.roof,'Upper detail',False),(self.glazing,'Lights',False)):
            if not form.f:
                continue
            name = self.code+' | '+module+' '+suffix
            ob = gm.asset(self.col,name,form,0.,(*self.entry,self.base))
            ob.parent = self.frame
            if solid:
                ob['collider'] = 'mesh'
        if self.leaves:
            _mesh(self.col,self.frame,self.code+' | '+module+' planting',np.array(self.leaves),
                  np.array(self.faces,'i'),'Wells | Summer foliage',{'Patina':np.array(self.colors)})
        self.stats['foliage_faces'] = len(self.faces)

    def border(self,a,b,width,height,raised=False):
        w = Wall(a,b)
        n = max(1,ceil(w.w/.526))
        span = w.w/n
        for i in range(n):
            u = (i+.5)*span
            p = w.p(0.,u,0.).xy
            z = self.ground(p)
            lip = .397 if raised else .043
            w.box(self.skin,0.,u,z+lip-.152,width,span+.019,.299,'lg_Cinder')
            for side in (-1,1):
                d = side*width*.49
                h = self.ground(w.p(d,u,0.).xy)
                w.box(self.body if raised else self.trim,d,u,h+lip-.179,
                      .152 if raised else .074,span-.006,.418,STONE)
                if raised:
                    w.box(self.trim,d,u,h+lip+.054,.179,span-.006,.073,PALE)
            for k in range(3):
                root = w.p((k-1)*width*.223,u+.046*sin(i+k),z+lip-.047)
                tip = root+Vector((self.rng.uniform(-.073,.073),self.rng.uniform(-.068,.071),height*self.rng.uniform(.43,.74)))
                self.trim.stem(root,tip,.022,.009,WOOD,5)
                self.spray(tip,min(width*.289,height*.399),34,(k+i)%19==0)
        self.stats.setdefault('borders',[]).append([*a,*b,width])

    def hoop(self,w,d,t):
        g = self.ground(w.p(d,t,0.).xy)
        for i in (-1,1):
            u = t+i*.261
            w.rod(self.trim,d,u,g-.152,d,u,g+.57,.029,SILVER)
            w.rod(self.trim,d,u,g-.029,d,u,g+.049,.081,METAL)
        for k in range(10):
            a,b = tau*k/20,tau*(k+1)/20
            w.rod(self.trim,d,t+.261*cos(a),g+.57+.261*sin(a),
                  d,t+.261*cos(b),g+.57+.261*sin(b),.029,SILVER,8)

    def grating(self,w,d,t,span):
        z = self.ground(w.p(d,t,0.).xy)+.049
        w.box(self.entrywork,d,t,z,.184,span,.018,INK)
        n = max(3,round(span/.042))
        for i in range(n):
            w.box(self.trim,d,t+span*((i+.5)/n-.5),z+.013,.186,.021,.016,METAL)

    def tower(self):
        self.wing(self.rings[0])
        low,high = self.base+4.534,143.279
        pitch = (high-low)/20.
        # Fold the terracotta pilaster around two narrow adjacent reveals.
        # The glazing starts .3065 m inboard of both ends of the bays.
        for j in (20,21):
            w = self.walls[j]
            u = w.w-.119 if j==20 else .119
            w.box(self.trim,.261,u,(low+high)/2,.227,.237,high-low,'be_orange')
            w.box(self.trim,.338,w.w-.263 if j==20 else .263,(low+high)/2,
                  .371,.067,high-low,TRIM)
            for k in range(20):
                w.box(self.trim,.377,u,low+pitch*k,.031,.236,.017,'la_Russet')
        self.border((751.914,-2093.662),(758.526,-2096.355),1.071,.532)
        self.border((760.913,-2097.015),(766.552,-2099.366),.923,.626)

    def lowrise(self):
        self.wing(self.rings[0])
        line = Wall((690.214,-2025.353),(738.845,-2053.416))
        for k in range(4):
            u = line.w*(k+.5)/4
            h = 96.646-.116*(k%2)
            line.box(self.roof,2.991,u,(94.604+h)/2,5.213,7.846,h-94.604,STONE)
            line.box(self.trim,2.991,u,h,5.471,8.147,.168,DARK)
            for sign in (-1,1):
                line.box(self.trim,2.991,u+sign*3.942,h-.689,4.227,.071,.725,METAL)
                for i in range(5):
                    line.box(self.trim,2.991,u+sign*3.991,h-.418-.122*i,4.268,.089,.038,INK)
        for j in (5,35):
            w = self.walls[j]
            z = self.base+3.712
            for side in (-1,1):
                v = w.w/2+side*min(w.w*.478,w.w/2-.117)
                w.box(self.trim,.194,v,(94.779+z)/2,.149,.157,94.779-z,'be_orange')
        w = self.walls[38]
        self.border(w.p(3.247,1.731,0.).xy,w.p(3.247,w.w-1.353,0.).xy,.817,.524)
        self.border(w.p(4.891,2.659,0.).xy,w.p(4.891,w.w-2.339,0.).xy,.837,.401)
        self.hedge(w.p(2.925,w.w-.643,0.).xy,w.p(5.193,w.w-.643,0.).xy,1.048,.301)


def build(scene):
    frame = scene.objects['EPSG 32610 · Garden frame']
    grade = Grade(scene)
    col = group(scene, '399 | Birney Avenue · Laureates finishes', MODULE)
    col['sources'] = 'VBL10241 VBL10261, August 2024 street, elevated view, MLS R2578018.'
    records = json.loads((ROOT/'Build/Phase1/buildings.json').read_text(encoding='utf8'))
    palette()
    gm.materials['prom_guard'] = bpy.data.materials['Bosque | Patio guard glass']
    gm.meters['prom_guard'] = 1.
    gm.materials['ws_water'] = bpy.data.materials.get('Village | Reflected sky',gm.materials['la_glass2'])
    gm.meters['ws_water'] = 1.
    gm.basic('be_orange',(.534,.094,.021),.487,.063,'Birney | Terracotta band')
    report = dict(cameras=VIEWS, walks=[])
    for code in SITES:
        record, = [r for r in records if r['code'] == code]
        house = Place(frame, grade, col, record)
        if code=='LAR1':
            house.tower()
        else:
            house.lowrise()
        house.finish(MODULE)
        report[code] = house.stats
        report['walks'].extend(house.walks)
    for name,eye,target,lens in [
            ('LaureatesSouth',(782.277,-2127.349),(777.182,-2102.571,105.583),20.071),
            ('LowRiseGarden',(737.494,-2027.655),(732.671,-2037.778,81.083),24.791),
            ('BirneyEdge',(799.795,-2098.579),(783.174,-2097.499,89.325),21.517)]:
        camera(col,name,(*eye,house.ground(eye)+1.633),target,lens).parent = frame
    bpy.context.view_layer.update()
    return report
