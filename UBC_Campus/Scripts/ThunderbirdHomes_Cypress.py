"""Cypress and Dahlia at Gray Avenue."""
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

from ThunderbirdHomes_Magnolia import Place as Parent

MODULE = 'CypressMall'
VIEWS = ['CypressHouse','DahliaHouse','CypressLane']
SITES = {'CYPR': ('VBL10322',(400.04672,-2151.01617)),
         'DAHL': ('VBL10096',(480.79551,-2157.68504))}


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

    def cypress(self):
        roof = self.base+19.976
        self.grove(True,9,(399.0867,-2146.14952),'5988',roof)
        CampusHouse.lift(self,407.398,-2158.423,roof,roof+1.048,8.112,5.519)
        # Building photograph shows a round accent light at the court-facing wall.
        w = self.walls[21]
        t = w.w*.397
        z = self.ground(w.p(.077,t,0.).xy)+4.712
        w.rod(self.entrywork,.121,t,z,.224,t,z,.598,PALE,24)
        w.rod(self.glazing,.223,t,z,.263,t,z,.489,'la_glass1',24)
        w.box(self.trim,.292,t,z,.058,.044,.942,DARK)
        w.box(self.trim,.292,t,z,.058,.96,.042,DARK)
        # Shared light trellis across the lane between Cypress and Pine.
        axis = Wall((391.66,-2191.658),(404.022,-2189.314))
        u = axis.w*.626
        top = self.ground(axis.p(0.,u,0.).xy)+3.316
        for side in (-1,1):
            for dx in (-1,1):
                d,t = side*2.026,u+dx*1.376
                z = self.ground(axis.p(d,t,0.).xy)
                axis.box(self.body,d,t,(top+z)/2-.144,.472,.473,top-z+.218,STONE)
                axis.box(self.trim,d,t,top-.314,.539,.537,.141,PALE)
            axis.box(self.trim,side*2.026,u,top-.122,.204,3.988,.276,WOOD)
        for k in range(13):
            axis.box(self.trim,0.,u+(k-6)*.274,top+.071,5.273,.136,.204,'la_oak')
        self.walk('Garden trellis',axis.p(0.,u-5.847,0.).xy,axis.p(0.,u+6.514,0.).xy,2.383)

    def dahlia(self):
        roof = 90.11
        self.grove(False,69,(485.67041,-2158.1175),'3515',roof)
        self.hip_range((443.028,-2151.625),(484.414,-2154.939),22.277,roof+.127,2.514)
        self.hip_range((467.837,-2203.491),(472.149,-2155.353),22.528,roof+.119,2.298)
        self.roof.box((470.782,-2179.126,92.262),(5.043,4.467,1.332),'tp_Buff')
        self.hip_range((467.729,-2179.126),(473.863,-2179.126),5.507,92.974,.749)
        # Dark returned rails on the two projecting sides of the corner units.
        for j in (5,17,23,41,47):
            w = self.walls[j]
            z = self.ground(w.p(.03,w.w/2,0.).xy)
            for k in range(1,4):
                h = z+(roof-z)*k/4
                w.box(self.trim,.176,w.w/2,h,.361,w.w,.173,PALE)
                for u in (.176,w.w-.176):
                    w.box(self.trim,.172,u,h+(roof-z)/8,.228,.119,(roof-z)/4,DARK)


def build(scene):
    frame = scene.objects['EPSG 32610 · Garden frame']
    grade = Grade(scene)
    col = group(scene, '385 | Cypress House and Dahlia House', MODULE)
    col['sources'] = 'VBL10322 VBL10096, UBC Properties Trust, Ventana Construction, UBC access routes.'
    records = json.loads((ROOT/'Build/Phase1/buildings.json').read_text(encoding='utf8'))
    palette()
    gm.materials['prom_guard'] = bpy.data.materials['Bosque | Patio guard glass']
    gm.meters['prom_guard'] = 1.
    gm.materials['ws_water'] = bpy.data.materials.get('Village | Reflected sky',gm.materials['la_glass2'])
    gm.meters['ws_water'] = 1.
    gm.materials['mh_milk'] = bpy.data.materials['Mundell | Opal screen']
    gm.meters['mh_milk'] = 1.
    report = dict(cameras=VIEWS, walks=[])
    for code in SITES:
        record, = [r for r in records if r['code'] == code]
        house = Place(frame, grade, col, record)
        if code=='CYPR':
            house.cypress()
        else:
            house.dahlia()
        house.emit()
        report[code] = house.stats
        report['walks'].extend(house.walks)
    for name,eye,target,lens in [
            ('CypressHouse',(396.384,-2130.724),(399.812,-2150.364,85.362),22.358),
            ('DahliaHouse',(499.813,-2156.271),(482.633,-2157.154,83.118),22.178),
            ('CypressLane',(390.291,-2191.648),(404.366,-2187.192,80.446),22.354)]:
        camera(col,name,(*eye,house.ground(eye)+1.633),target,lens).parent = frame
    bpy.context.view_layer.update()
    return report
