"""Acadia Park highrise, Commonsblock, Acadia House and Sopron House."""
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
MODULE = 'AcadiaHomeMall'
VIEWS = ['AcadiaTower', 'AcadiaCommons', 'AcadiaHouse', 'SopronCourt']
SITES = {'APRH': ('VBL10260', (816.40246, -1059.33834)),
         'ACOM': ('VBL10185', (806.10129, -1016.61859)),
         'ACAH': ('VBL10308', (909.32008, -1045.66107)),
         'SOPR': ('VBL10075', (907.23394, -1136.09476))}
PALE, WHITE = 'lg_Shake', 'la_paint'


class Place(Dwelling):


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

    def ribbon(self, w, t, z, width, height, n, tower=False):
        mat = DARK if tower else WHITE
        left = t-width*.5
        for i in range(n):
            a = left+i*width/n
            b = a+width/n
            panel(self.glazing, w, .121, a, b, z, z+height,
                  'la_glass'+str(self.rng.randrange(5)))
            if self.rng.random() < .327:
                drop = self.rng.uniform(.079, .912)*height
                panel(self.glazing, w, .126, a+.023, b-.023, z+height-drop, z+height, 'la_shade')
            if not tower or i%4 in (1, 2):
                w.box(self.glazing, .164, (a+b)*.5,z+height*(.714 if not tower else .283),
                      .061,b-a,.042,mat)
        for i in range(n+1):
            w.box(self.glazing, .168, left+i*width/n,z+height/2,.084,.062,height+.102,mat)
        for h in (z, z+height):
            w.box(self.glazing,.173,t,h,.112,width+.176,.094,mat)
        self.stats['windows'] += 1
        return left-.065, left+width+.065, z-.061, z+height+.067

    def tower(self):
        z, ring = self.base, self.ring
        lo = z+3.479
        CampusHouse.lid(self,ring,lo,1)
        for j,w in enumerate(self.walls):
            gaps = []
            if j == 19:
                depth,t = opening(w,self.entry)
                gaps.append(self.portal(w,depth,t,z,5.217,2.896,.036))
                for side in (-1,1):
                    w.box(self.body,.332,t+3.124*side,z+1.66,.751,.648,3.578,'lg_Cinder')
                    w.rod(self.rail,1.172,t+3.174*side,z,1.172,t+3.174*side,z+.958,.092,'tp_Steel')
            elif w.w > 3.1:
                self.ribbon(w,w.w*.5,z+.794,w.w-.855,1.578,round(w.w/1.256),True)
            CampusHouse.wall_field(self,w,lo,[],gaps,True,.396)
            w.box(self.trim,.091,w.w*.5,lo-.415,.385,w.w+.053,.766,'lg_Cinder')
        self.walk('Tower porch',(816.431,-1047.303),self.entry,3.518)
        # Remove low east and west service annexes from the upper plate.
        # The DSM separates the high roof from the podium cap.
        upper = [ring[i] for i in [11,14,15,16,17,18,19,20,21,22,23,24,26,31,32,34,35,36,
                                    43,44,45,46,47,48,49,50,51,52,53,54,55,57,60,62,63,
                                    65,66,67,69,70,71,72,73,74,75,76,77]]
        self.wing(upper)
        high = z+42.136
        floor = (high-lo)/12.
        CampusHouse.lid(self, upper, high, 13)
        for j,w in enumerate(self.walls):
            mid = w.w/2
            panel(self.body,w,0.,0,w.w,lo-.096,high,INK)
            panel(self.skin,w,.08,0,w.w,lo-.096,high,PALE)
            w.box(self.trim, .092, mid, high-.238,.422,w.w+.136,.501,PALE)
            if j in (6,30) or (w.w>6.65 and j not in (13,46)):
                for k in range(12):
                    h = lo+k*floor
                    if k == 11:
                        w.box(self.roof,1.191,mid,high-.231,2.558,w.w,.483,PALE)
                        w.box(self.rail,1.81,mid,h+.528,.151,w.w,1.075,'lg_Bracken')
                        w.box(self.trim,1.024,mid,h,2.122,w.w,.205,PALE)
                        self.stats['balconies'] += 1
                    self.ribbon(w,mid,h+.858,w.w-.267,1.805,8,True)
                    w.box(self.trim,.116,mid,h+.212,.083,w.w,.948,'lg_Cinder')
                    for i in range(1,4):
                        w.box(self.trim,.168,w.w*i/4,h+.204,.021,.025,.964,'tp_Steel')
                for side in (-1,1):
                    w.box(self.body,.63,mid+side*(mid+.197),(high+lo)/2,1.471,.617,high-lo+1.378,PALE)
            elif w.w>2.412 and j not in (4,8,13,18,28,32,45):
                count = max(1, round(w.w/3.17))
                for k in range(12):
                    h = lo+k*floor
                    for i in range(count):
                        self.ribbon(w,w.w*(i+.5)/count,h+.958,w.w/count-.583,1.627,3,True)
            elif w.w>1.4:
                for k in range(12):
                    w.box(self.trim,.086,mid,lo+floor*k,.037,w.w,.022,'lg_Cinder')
                    for offset in (-.29,.29):
                        u = mid+w.w*offset
                        w.rod(self.trim,.088,u,lo+floor*(k+.727),.118,u,lo+floor*(k+.727),.026,'lg_Bracken',6)
        CampusHouse.lift(self,816.294,-1070.822,high,high+4.092,7.446,9.167)
        for x,y in ((813.645,-1064.118),(820.53,-1063.983),(815.917,-1074.526)):
            self.rail.stem((x,y,high),(x,y,high+5.882),.087,.034,SILVER,8)
            self.rail.box((x,y,high+5.265),(.207,.38,1.262),PALE)

    def commons(self):
        z = self.base
        top = z+3.458
        # Curved white fascia above a recessed glazed wall and round piers.
        for j in [*range(11,18),*range(32,42)]:
            w = self.walls[j]
            w.box(self.roof,0.,w.w*.5,top+.451,.411,w.w+.117,1.489,WHITE)
            w.box(self.trim,.141,w.w*.5,top+1.108,.287,w.w+.084,.163,SILVER)
            if j%3 == 0:
                w.rod(self.body,-.187,.063,z-.145,-.187,.063,top+.296,.181,PALE,16)
        self.hip(785.1,810.374,-1045.821,-999.627,top,106.003)
        self.stats['levels'].append(1)
        self.stats['roof_z_m'].append(106.003)
        for side in (-1,1):
            east = side == 1
            x = 806.81 if east else 788.493
            w = Wall((x,-1045.204),(x,-1000.223)) if east else Wall((x,-1000.223),(x,-1045.204))
            entry = self.entry if east else (789.07879,-1017.14061)
            service = (805.94247,-1041.34603) if east else (788.37528,-1041.53903)
            gaps, cuts = [], []
            for point in (entry, service):
                d,t = opening(w,point)
                gaps.append(self.portal(w,min(-.31,d),t,z,2.287,2.633,.021))
                if point == entry:
                    self.gable(w,1.656,t,10.452,top+.213,z+5.623,8.497,PALE)
                    self.gable(w,1.927,t,2.202,z+2.622,z+3.691,2.373,WHITE)
                    w.box(self.trim,1.997,t,z+3.851,.09,.867,.324,DARK)
                    self.walk('Commons porch',(811.209 if east else 784.128,point[1]),point,2.435)
            for i in range(14):
                t = (i+.5)*w.w/14
                if all(t+1.476<a or t-1.476>b for a,b,_ in gaps):
                    cuts.append(self.ribbon(w,t,z+.297,2.828,2.387,3))
                if i%2 == 0 and all(abs(t-(a+b)/2)>1.767 for a,b,_ in gaps):
                    w.rod(self.body,1.522,t,z-.269,1.522,t,top,.198,PALE,14)
            self.wall(w,top,z+.23,cuts,gaps,PALE)
        for s,y in ((1,-1000.181),(-1,-1045.235)):
            w = Wall((797.653+9.18*s,y),(797.653-9.18*s,y))
            cuts = [self.ribbon(w,2.298+j*4.58,z+.964,3.416,1.527,4) for j in range(4)]
            self.wall(w,top,z+.237,cuts,[],PALE)
            self.gable(w,.051,w.w/2,13.036,top,z+6.012,8.282,PALE)

    def apartments(self):
        sopron = self.code == 'SOPR'
        for wing, ring in enumerate(self.rings):
            if len(ring)<3:
                continue
            self.wing(ring)
            levels = 3 if sopron else 2
            z = self.base if sopron or wing else self.base+.419
            eave = z+levels*2.871+.243
            ridge = z+(13.589 if sopron else 7.605)
            self.stats['levels'].append(levels)
            self.stats['roof_z_m'].append(ridge)
            if sopron:
                self.hip(891.21,913.37,-1168.943,-1103.574,eave,ridge)
                for y in (-1162.861,-1110.368):
                    self.hip(882.881,923.533,y-12.464,y+12.479,eave+.014,ridge-.818)
            else:
                y = -1081.637 if wing else -1013.583
                self.hip(882.221,923.883,y-9.184,y+9.127,eave,ridge-.218)
                self.hip(894.053,914.106,*((-1076.193,-1048.187) if wing else
                                          (-1047.38,-1019.13)),eave+.053,ridge)
            for j,w in enumerate(self.walls):
                cuts,gaps = [],[]
                gate = (sopron and j == 90) or (not sopron and not wing and j == 37)
                balcony = j in ((1,6,18,23,27,50,54,59,72,77,81,98) if sopron else
                                (0,4,7,19,22,26) if not wing else (18,22,25,37,40,44))
                if gate:
                    d,t = opening(w,self.entry)
                    gaps.append(self.portal(w,min(d,-.597),t,self.base,3.547,2.612,.01))
                    if sopron:
                        self.gable(w,1.817,t,6.444, self.base+3.081,self.base+4.723,3.368,PALE)
                        self.walk('Sopron porch',(921.113,-1136.17),self.entry,2.627)
                    else:
                        self.walk('Acadia entrance',(923.476,-1047.986),(909.32,-1047.986),1.385)
                        self.walk('Acadia landing',(909.32,-1047.986),self.entry,1.385)
                if w.w>2.334:
                    n = max(1,round(w.w/3.153))
                    for k in range(levels):
                        if gate and k==0:
                            continue
                        h = z+2.871*k
                        for m in range(n):
                            t = w.w*(m+.5)/n
                            cuts.append(self.ribbon(w,t,h+(.264 if balcony else .696),
                                                    w.w/n-.686,2.113 if balcony else 1.658,3))
                        if balcony and k:
                            span = w.w*.789
                            w.box(self.trim,.624,w.w/2,h,1.395,span,.177,PALE)
                            for i in range(round(span/.133)+1):
                                w.box(self.rail,1.276,w.w/2+span*(i/round(span/.133)-.5),h+.582,
                                      .034,.032,1.07,INK)
                            w.box(self.rail,1.276,w.w/2,h+1.113,.081,span+.081,.077,INK)
                            for sign in (-1,1):
                                w.box(self.rail,.734,w.w/2+span/2*sign,h+1.113,1.146,.077,.077,INK)
                            self.stats['balconies'] += 1
                self.wall(w,eave,z+.489,cuts,gaps,'lg_Shake')
                if balcony:
                    self.gable(w,.483,w.w/2,w.w+.407,eave,eave+1.563,3.567,PALE)


def build(scene):
    frame = scene.objects['EPSG 32610 · Garden frame']
    grade = Grade(scene)
    col = group(scene, '217 | Acadia Park · Highrise, Commonsblock, Acadia and Sopron', MODULE)
    col['sources'] = 'APRH ACOM ACAH SOPR, HRDEM profiles and UBC Housing Acadia Park photographs.'
    records = json.loads((ROOT/'Build/Phase1/buildings.json').read_text(encoding='utf8'))
    palette()
    gm.materials['bg_guard'] = bpy.data.materials['Bosque | Patio guard glass']
    gm.meters['bg_guard'] = 1.
    report = dict(cameras=VIEWS, walks=[])
    for code in SITES:
        record, = [r for r in records if r['code'] == code]
        house = Place(frame, grade, col, record)
        if code in ('ACAH','SOPR'):
            house.apartments()
        else:
            house.wing(house.rings[0])
            if code == 'APRH':
                house.tower()
            else:
                house.commons()
        house.emit()
        report[code] = house.stats
        report['walks'].extend(house.walks)
    for name, eye, target, lens in [
            ('AcadiaTower',(821.331,-1017.475),(815.987,-1055.541,115.016),21.38),
            ('AcadiaCommons',(820.988,-1016.326),(806.378,-1016.618,101.682),22.647),
            ('AcadiaHouse',(935.767,-1026.484),(922.131,-1016.151,104.337),23.16),
            ('SopronCourt',(928.031,-1134.556),(911.433,-1136.283,104.928),22.39)]:
        camera(col,name,(*eye,house.ground(eye)+1.633),target,lens).parent = frame
    bpy.context.view_layer.update()
    return report
