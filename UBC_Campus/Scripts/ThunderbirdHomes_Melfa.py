"""Melfa and Pearkes lanes, Montgomery Place and Presidents Row."""
from math import ceil, cos, sin, radians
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
from ThunderbirdHomes_Tennis import Place as Tennis

MODULE = 'MelfaMall'
VIEWS = ['MelfaLane','MontgomeryPlace','PearkesLane','PresidentsRow']
SITES = {'APR1': ('VBL10258', (888.674,-975.948)),
         'APR2': ('VBL10439', (827.404,-779.26794)),
         'APR4': ('VBL10440', (762.794,-799.481)),
         'APRP': ('VBL10295', (906.69983,-707.8899))}
ROTATIONS = {'APR1': (91.,1.4,80.3,88.7,89.5,89.7,90.2,90.1,89.8,90.,100.1,84.3),
             'APR2': (0.,179.7,1.1,179.4,177.1,0.,0.,.2,7.,18.4),
             'APR4': (177.3,89.9,82.3,94.2)}
GREEN = 'lg_Forest'


class Place(Tennis):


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

    def surface(self,w,a,b,z,high,mat,cuts,courses=False):
        if self.code == 'APRP' and not courses:
            # Continuous brick around tall white panel pairs on Toronto Road.
            for k in range(ceil((high-z)/.083)):
                h = z+k*.083
                end = min(h+.083,high)
                start = a
                for left,right,sill,head in sorted(cuts)+[(b,b,z,high)]:
                    if sill>=end or head<=h:
                        continue
                    panel(self.skin,w,.079,start,min(b,left),h,end,'la_Hearth')
                    panel(self.brick,w,.082,start,min(b,left),h,h+.008,'la_Mortar')
                    start = max(start,right)
            return
        super().surface(w,a,b,z,high,mat,cuts,courses)

    def archway(self, w, depth, j):
        z = self.base
        # This wing adjoins Fairview. Keep the opening continuous through
        # the ground floor to the recessed APR3 portal behind the party wall.
        if j == 4:
            _, t = opening(w,(881.003,-975.961))
        else:
            t = w.w*.5
        left,right = t-1.691,t+1.691
        if j == 9:
            for s in (-1,1):
                side = t+1.741*s
                w.box(self.body,depth*.5,side,z+1.289,-depth,.154,3.104,'la_Hearth')
                w.box(self.trim,.245,side,z+1.447,.252,.228,.165,TRIM)
                w.rod(self.trim,.997,side,z+6.314,.997,t,z+8.732,.135,GREEN,6)
            w.box(self.body,depth/2,t,z+2.729,-depth,3.554,.143,'la_Soot')
            for k in range(24):
                p = []
                for i in (k,k+1):
                    u = (i/12-1)
                    h = (1.-u*u)**.5
                    p += [w.p(.147,t+1.704*u,z+1.466+1.162*h),
                          w.p(.147,t+1.704*u,z+2.759)]
                    w.rod(self.trim,.198,t+1.704*u,z+1.466+1.162*h,
                          .198,t+1.774*u,z+1.475+1.308*h,.061,TRIM,4)
                patch(self.entrywork,[p[i] for i in (0,2,3,1)],'la_Hearth')
            self.gable(w,.876,t,4.671,z+6.322,z+8.915,4.367,'la_Pine')
            self.window(w,.071,t,z+6.237,1.977,1.564,2,.75)
            self.balcony(w,t,z+3.063,4.143,1.021)
            self.balcony(w,t,z+5.917,4.143,1.021)
        return left,right,z+2.685

    def houses(self):
        for index,ring in enumerate(self.rings):
            if len(ring)<3:
                continue
            self.wing(ring)
            z = sorted(self.ground(p) for p in ring)[len(ring)//2]+.042
            eave = z+5.978
            crown = z+(10.237 if self.code == 'APR1' and index in (0,2,8,9) else 8.912)
            self.roof_spine(ROTATIONS[self.code][index],eave,crown)
            for j,w in enumerate(self.walls):
                cuts,gaps = [],[]
                if w.w<.035:
                    continue
                t = w.w*.5
                entry = self.code=='APR1' and index==0 and j in (4,9)
                landing = (self.code == 'APR2' and (index,j) in [(8,13),(9,3)])
                bay = 4.616<w.w<6.633 and j%3 != 1
                exact = (self.code=='APR2' and (index,j) in [(8,17),(9,27)]) or (
                    self.code=='APR4' and (index,j)==(1,12))
                door = (w.w>5.32 and j%3==1) or entry or exact
                if entry:
                    gaps.append(self.archway(w,-7.587,j))
                elif door and not landing:
                    gaps.append(self.entrance(w,t,z,entry))
                if landing:
                    self.terrace(w,z)
                if w.w>2.118:
                    n = max(1,round(w.w/2.727))
                    for level in range(2):
                        for m in range(n):
                            u = (m+.5)*w.w/n
                            width = w.w/n-.661
                            if door and (not level or entry) and abs(u-t)<width/2+(2.145 if entry else 1.07):
                                continue
                            if landing and level and abs(u-t)<width/2+.695:
                                continue
                            h = z+level*2.946+.819
                            cuts.append(self.window(w,-.019,u,h,width,1.497,2,.421))
                            for s in (-1,1):
                                w.box(self.trim,.233,u+s*width*.5,h+.761,.084,.087,1.652,GREEN)
                            w.box(self.trim,.246,u,h-.054,.109,width+.178,.134,GREEN)
                    if bay and not entry:
                        self.gable(w,.136,t,w.w+.082,eave,crown-.425,3.518,
                                   'la_Hearth' if self.code == 'APR4' else 'la_Pine')
                        if not door:
                            self.window(w,.177,t,eave+.098,1.182,.906,2,0.)
                        if w.w>5.21 and not door and not landing and j%2==0:
                            self.lattice(w,1.267,t,z+.043,w.w-.412,1.133)
                self.wall(w,eave+.021,z+.544,cuts,gaps,'lg_Grain')
                w.box(self.trim,.184,t,z+2.821,.24,w.w+.046,.143,
                      'tp_Buff' if self.code=='APR4' else TRIM)
                w.box(self.trim,.198,t,eave-.045,.213,w.w+.071,.161,GREEN)
        if self.code=='APR1':
            self.walk('Melfa arch',(891.608,-975.921),(881.031,-975.948),2.947)
        elif self.code=='APR2':
            self.walk('Montgomery east',(821.591,-773.44),self.entry,1.792)
            self.walk('Montgomery west',(762.639,-771.768),(766.385,-774.943),1.855)
        else:
            self.walk('Pearkes entry',(759.727,-799.501),self.entry,1.867)


    def presidents(self):
        # The three President's Row rings share the same two stepped party
        # walls. Split at the two returns, keeping their individual grade.
        for index,ring in enumerate(self.rings):
            if len(ring)<3:
                continue
            a,b = min(p.x for p in ring),max(p.x for p in ring)
            x1,x2 = ((763.038,784.813),(818.44,840.265),(874.082,895.709))[index]
            for wing,(west,east) in enumerate(((a,x1),(x1,x2),(x2,b))):
                tall = wing==1
                low,high = (-705.628,-696.539) if tall else (-708.566,-699.243)
                centre = (west+east)*.5
                z = self.ground((centre,low))+.083
                levels = 2 if tall else 1
                cap = z+(5.791 if tall else 3.144)
                corners = [Vector(p) for p in ((west,low),(east,low),(east,high),(west,high))]
                self.wing(corners)
                self.stats['levels'].append(levels)
                self.stats['roof_z_m'].append(cap)
                self.roof.box((centre,(low+high)*.5,cap-.082),(east-west+.466,high-low+.68,.211),'lg_Dark wood')
                for j,w in enumerate(self.walls):
                    cuts,gaps = [],[]
                    count = (4 if tall else 2 if wing else 1) if j%2==0 else 1
                    span = w.w/count
                    for i in range(count):
                        start = i*span
                        tx = start+1.067
                        width = min(span-2.633,3.714)
                        x = start+2.246+width*.5
                        if j==0:
                            door_z = self.ground(w.p(.127,tx,0.).xy)+.061
                            gaps.append(self.portal(w,-.476,tx,door_z,1.433,2.199,.013,True))
                            w.box(self.roof,.676,tx,z+2.487,1.672,2.139,.157,'lg_Cinder')
                            w.box(self.trim,1.491,tx,z+2.471,.156,2.257,.211,TRIM)
                            w.rod(self.rail,1.24,tx+.88,door_z,1.24,tx+.88,z+2.461,.043,DARK)
                            if i%2==0:
                                self.walk('Presidents Row walk',w.p(3.383,tx,0.).xy,w.p(-.231,tx,0.).xy,1.338)
                        if j in (0,2):
                            if j==2:
                                x = start+span*.5
                                width = min(4.498,span-.882)
                            if tall:
                                x = start+span*(.648 if j==0 else .5)
                                for s in (-1,1):
                                    centre_light = x+s*.596
                                    cuts.append(self.window(w,-.009,centre_light,z+.581,.982,1.623,1,.672))
                                    cuts.append(self.window(w,-.009,centre_light,z+3.437,.982,1.735,1,.672))
                                w.box(self.trim,.137,x,z+2.832,.092,2.361,1.162,'la_paint')
                            else:
                                cuts.append(self.window(w,-.009,x,z+.721,width,1.425,4,.712))
                    self.wall(w,cap-.09,z+.264,cuts,gaps,'lg_Grain')
                    w.box(self.trim,.281,w.w/2,cap-.118,.18,w.w+.54,.279,'la_paint')
                self.trim.box((west+.872,low+4.327,cap+.268),(.344,.344,.606),SILVER)
                self.trim.box((west+.872,low+4.327,cap+.589),(.501,.493,.079),DARK)
        self.walk('Presidents Row',(906.69,-719.779),self.entry,1.645)


def build(scene):
    frame = scene.objects['EPSG 32610 · Garden frame']
    grade = Grade(scene)
    col = group(scene, '234 | Acadia Park · Montgomery, Melfa, Pearkes and Presidents', MODULE)
    col['sources'] = 'VBL10258 VBL10439 VBL10440 VBL10295, routes, HRDEM, UBC Housing Acadia Park, Garden frame.'
    records = json.loads((ROOT/'Build/Phase1/buildings.json').read_text(encoding='utf8'))
    palette()
    gm.materials['bg_guard'] = bpy.data.materials['Bosque | Patio guard glass']
    gm.meters['bg_guard'] = 1.
    report = dict(cameras=VIEWS, walks=[])
    for code in SITES:
        record, = [r for r in records if r['code'] == code]
        house = Place(frame, grade, col, record)
        if code == 'APRP':
            house.presidents()
        else:
            house.houses()
        house.emit()
        report[code] = house.stats
        report['walks'].extend(house.walks)
    for name, eye, target, lens in [
            ('MelfaLane',(896.369,-975.921),(888.7,-975.931,104.795),19.476),
            ('MontgomeryPlace',(820.974,-769.76),(827.409,-779.264,102.816),21.555),
            ('PearkesLane',(758.563,-804.028),(763.064,-799.678,101.871),19.925),
            ('PresidentsRow',(895.664,-721.067),(888.953,-705.635,100.821),23.717)]:
        camera(col,name,(*eye,house.ground(eye)+1.633),target,lens).parent = frame
    bpy.context.view_layer.update()
    return report
