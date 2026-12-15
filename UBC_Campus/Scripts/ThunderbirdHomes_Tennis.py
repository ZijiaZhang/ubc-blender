"""Family housing on Tennis Crescent, Fairview Place and Yalta Place."""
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
MODULE = 'TennisLaneMall'
VIEWS = ['TennisLane', 'FairviewPlace', 'YaltaEast', 'YaltaWest']
SITES = {'APR3': ('VBL10437', (881.11, -976.077)),
         'APR5': ('VBL10436', (802.30012, -984.90725)),
         'APR6': ('VBL10438', (879.77520, -861.42920))}
ROTATIONS = {'APR3': (.9,), 'APR5': (91.4,86.3,78.5,90.6,99.3),
             'APR6': (178.,170.7,172.1,15.,179.2,173.6,174.6)}
GREEN = 'lg_Forest'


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

    def roof_spine(self, angle, eave, high):
        # Local orthogonal construction for differently rotated groups.
        v = Vector((cos(radians(angle)), sin(radians(angle))))
        w = Wall(self.ring[0],self.ring[0]+v)
        points = [opening(w,p) for p in self.ring]
        a,b = zip(*points)
        left,right = min(a)-.318, max(a)+.318
        start,end = min(b)-.281, max(b)+.281
        centre = (left+right)/2
        setback = min((end-start)*.283, (right-left)*.421)
        r1,r2 = start+setback,end-setback
        for d in (left,right):
            slope(self.roof,[w.p(d,start,eave),w.p(d,end,eave),w.p(centre,r2,high),
                             w.p(centre,r1,high)],.182)
            w.box(self.trim,d,(start+end)/2,eave-.112,.15,end-start,.226,GREEN)
            for t,r in ((start,r1),(end,r2)):
                w.rod(self.trim,d,t,eave,centre,r,high,.061,ROOF,8)
        for t,r in ((start,r1),(end,r2)):
            slope(self.roof,[w.p(left,t,eave),w.p(right,t,eave),w.p(centre,r,high)],.182)
            w.box(self.trim,centre,t,eave-.112,right-left,.162,.222,GREEN)
        w.box(self.trim,centre,(r1+r2)*.5,high,.123,r2-r1,.103,ROOF)
        for i in range(round((r2-r1)/4.169)):
            t = r1+1.014+i*4.169
            w.rod(self.trim,centre-.722,t,high-.511,centre-.722,t,high+.353,.088,DARK)
            w.rod(self.trim,centre-.722,t,high+.342,centre-.722,t,high+.425,.139,SILVER)
        self.stats['roof_z_m'].append(high)
        self.stats['levels'].append(3)
        w.box(self.roof,centre,(start+end)*.5,eave-.192,
              right-left-.097,end-start-.079,.086,'lg_Grain')

    def lattice(self, w, d, t, z, width, height):
        for k in (-1,1):
            count = ceil((width+height)/.243)
            for i in range(1,count):
                a = i*(width+height)/count
                y1,y2 = max(0.,a-width),min(height,a)
                x1,x2 = t+k*(a-y1-width/2),t+k*(a-y2-width/2)
                w.rod(self.rail,d+.017*k,x1,z+y1,d+.017*k,x2,z+y2,.027,'la_oak',4)
            w.box(self.rail,d,t+k*width/2,z+height/2,.142,.128,height+.139,'lg_Bracken')
        for level in (0.,height):
            w.box(self.rail,d,t,z+level,.113,width+.098,.099,'la_oak')

    def entrance(self,w,t,base,gate=False):
        z = self.ground(w.p(0.,t,0.).xy)+.058
        width = 3.47 if gate else 1.548
        door = self.portal(w,-1.737 if gate else -.427,t,z,width,2.524,
                           1.082 if gate else .011,not gate)
        if gate:
            for s in (-1,1):
                w.box(self.body,.404,t+s*1.863,z+1.432,.938,.349,3.053,'la_Hearth')
                w.box(self.trim,.411,t+s*1.863,z+1.384,.983,.427,.197,TRIM)
                w.rod(self.trim,.968,t+s*1.937,z+7.232,.968,t,z+9.813,.139,GREEN,6)
            self.gable(w,.916,t,4.257,z+7.386,z+9.83,4.601,'la_Pine')
            self.balcony(w,t,z+3.094,3.942,1.048)
            self.balcony(w,t,z+5.779,3.942,1.048)
            self.window(w,.032,t,z+6.111,2.807,1.841,3,.732)
            self.lattice(w,1.042,t,z+3.213,3.852,.857)
        else:
            self.gable(w,.684,t,1.954,z+2.69,z+3.493,1.457,GREEN)
            for side in (-1,1):
                w.box(self.body,.971,t+.918*side,z+1.33,.144,.146,2.729,TRIM)
        return door

    def terrace(self, w, z):
        t = w.w*.5
        floor = z+2.969
        w.box(self.body, .913, t, floor-.126, 1.639, w.w-.162, .242, 'lg_Cinder')
        w.box(self.rail, 1.678, t, floor+1.021, .092, w.w-.186, .087, TRIM)
        n = round(w.w/.133)
        for j in range(n):
            w.box(self.rail,1.678,.133+j*(w.w-.266)/n,floor+.524,.027,.031,1.046,TRIM)
        side = t-w.w*.5+.787
        a,b = w.p(5.962,side,0.).xy, w.p(1.69,side,0.).xy
        self.flight(a,b,1.271,self.ground(a)+.044,floor,17)
        self.stats['balconies'] += 1
        w.box(self.entrywork,.14,t,floor+1.096,.108,1.071,2.172,'lg_Dark wood')
        w.box(self.entrywork,.183,t+.361,floor+.971,.121,.104,.179,SILVER)

    def flight(self, a, b, width, bottom, top, count):
        w = Wall(a, b)
        pitch = w.w/count
        for j in range(count):
            rise = (top-bottom)*(j+1)/count
            t = pitch*(j+.5)
            w.box(self.trim, 0., t, bottom+rise*.5-.176, width, pitch+.004, rise+.338, 'la_Paver')
            w.box(self.trim, 0., t-pitch*.5, bottom+rise-.056, width+.033, .053, .073, 'lg_Cinder')
        slope(self.paths, [w.p(d, t, z) for d, t, z in [(width*.5, 0., bottom+.015),
              (width*.5, w.w, top-.018), (-width*.5, w.w, top-.018),
              (-width*.5, 0., bottom+.015)]], .103, 'lg_Cinder')
        for side in (-1, 1):
            d = side*(width*.5-.117)
            for u in (.073, .506, .919):
                z = bottom+u*(top-bottom)
                w.rod(self.rail, d, u*w.w, z-.143, d, u*w.w, z+.956, .031, INK)
            w.rod(self.rail, d, -.174, bottom+.906, d, w.w+.181, top+1.016, .033, INK)
        self.stats['steps'] = self.stats.get('steps', 0)+count

    def surface(self,w,a,b,z,high,mat,cuts,courses=False):
        if courses:
            super().surface(w,a,b,z,high,mat,cuts,True)
        else:
            split = z+2.206
            super().surface(w,a,b,z,min(high,split),'la_Hearth',cuts)
            super().surface(w,a,b,split,high,mat,cuts)

    def houses(self):
        fair = self.code == 'APR3'
        for index,ring in enumerate(self.rings):
            if len(ring)<3:
                continue
            self.wing(ring)
            z = sorted(self.ground(p) for p in ring)[len(ring)//2]+.042
            eave = z+5.978
            crown = z+(9.926 if self.code == 'APR6' else 8.739)
            self.roof_spine(ROTATIONS[self.code][index],eave,crown)
            for j,w in enumerate(self.walls):
                cuts,gaps = [],[]
                if w.w<.035:
                    continue
                t = w.w*.5
                entry = fair and j==2
                landing = (self.code == 'APR6' and (index,j) in [(0,25),(1,31),(2,29),(6,21)])
                bay = 4.616<w.w<6.633 and j%3 != 1
                door = (w.w>5.32 and j%3==1) or entry or (self.code=='APR5' and index==0 and j==17)
                if door and not landing:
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
                        self.gable(w,.136,t,w.w+.082,eave,crown-.425,3.518,'la_Pine')
                        if not door:
                            self.window(w,.177,t,eave+.098,1.182,.906,2,0.)
                        if w.w>5.21 and not door and not landing and j%2==0:
                            self.lattice(w,1.267,t,z+.043,w.w-.412,1.133)
                self.wall(w,eave+.021,z+.544,cuts,gaps,'lg_Grain')
                w.box(self.trim,.184,t,z+2.821,.24,w.w+.046,.143,TRIM)
                w.box(self.trim,.198,t,eave-.045,.213,w.w+.071,.161,GREEN)
        if fair:
            self.walk('Fairview Place',(891.428,-976.077),self.entry,3.314)
            for y in (-980.387,-979.312,-978.321,-973.91,-972.622):
                pos = (887.578,y)
                z = self.ground(pos)
                self.body.stem((*pos,z-.272),(*pos,z+.803),.136,.13,'lg_Walnut',10)
                self.rail.stem((*pos,z+.625),(*pos,z+.769),.141,.139,TRIM,10)
        elif self.code == 'APR5':
            self.walk('Tennis Crescent',(801.288,-994.647),(801.019,-988.297),1.953)
        else:
            self.walk('Yalta Place',(884.841,-851.262),self.entry,1.928)


def build(scene):
    frame = scene.objects['EPSG 32610 · Garden frame']
    grade = Grade(scene)
    col = group(scene, '226 | Acadia Park · Tennis, Fairview and Yalta', MODULE)
    col['sources'] = 'VBL10437 VBL10436 VBL10438, routes, HRDEM, UBC Housing Acadia Park, Garden frame.'
    records = json.loads((ROOT/'Build/Phase1/buildings.json').read_text(encoding='utf8'))
    palette()
    gm.materials['bg_guard'] = bpy.data.materials['Bosque | Patio guard glass']
    gm.meters['bg_guard'] = 1.
    report = dict(cameras=VIEWS, walks=[])
    for code in SITES:
        record, = [r for r in records if r['code'] == code]
        house = Place(frame, grade, col, record)
        house.houses()
        house.emit()
        report[code] = house.stats
        report['walks'].extend(house.walks)
    for name, eye, target, lens in [
            ('TennisLane',(818.483,-966.559),(807.427,-973.735,102.872),22.693),
            ('FairviewPlace',(893.437,-975.92),(881.079,-976.384,104.798),21.44),
            ('YaltaEast',(892.083,-876.31),(890.16,-869.951,105.039),19.84),
            ('YaltaWest',(781.619,-840.363),(790.893,-833.684,102.917),21.57)]:
        camera(col,name,(*eye,house.ground(eye)+1.633),target,lens).parent = frame
    bpy.context.view_layer.update()
    return report
