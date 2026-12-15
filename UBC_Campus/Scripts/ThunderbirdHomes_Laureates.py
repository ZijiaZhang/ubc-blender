"""The Laureates, 5628 and 5638 Birney Avenue."""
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

MODULE = 'LaureatesMall'
VIEWS = ['LaureateTower','LaureateApartments','LaureateCourt']
SITES = {'LAR1': ('VBL10241',(768.361,-2069.57372)),
         'LAR2': ('VBL10261',(744.42270,-2055.18108))}
POOL = [[(761.567,-2066.864),(760.167,-2066.041),(760.715,-2063.122),
         (758.829,-2062.051),(751.919,-2064.889),(752.412,-2065.34),
         (754.441,-2064.8),(755.605,-2065.488),(756.47,-2066.465),
         (756.28,-2068.886),(759.28,-2070.935)],
        [(757.835,-2061.391),(746.167,-2054.538),(743.654,-2058.877),(751.035,-2064.354)]]


class Place(Berton):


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

    def wave(self,w,first,last,z,depth,brown):
        # Each tangent gets a different outer normal. Average the end
        # offsets of adjacent spans so the curved slab and glass meet.
        a,b = w.p(depth,0.,z),w.p(depth,w.w,z)
        if first is not None:
            a = a.lerp(first.p(depth,first.w,z),.5)
        if last is not None:
            b = b.lerp(last.p(depth,0.,z),.5)
        slope(self.rail,[w.p(0.,0.,z),a,b,w.p(0.,w.w,z)],.216,'lg_Walnut' if brown else PALE)
        edge = Wall(a.xy,b.xy)
        edge.box(self.trim,0.,edge.w/2,z-.113,.101,edge.w+.061,.228,'la_paint')
        edge.box(self.rail,.013,edge.w/2,z+.518,.018,edge.w,.981,'prom_guard')
        edge.box(self.rail,.013,edge.w/2,z+1.063,.061,edge.w+.044,.057,SILVER)
        for k in range(max(1,ceil(edge.w/1.41))):
            edge.box(self.rail,.013,edge.w*k/ceil(edge.w/1.41),z+.528,.042,.058,1.087,DARK)

    def canopies(self):
        for p in POOL:
            h = max(self.ground(q) for q in p)+.086
            patch(self.entrywork,[(*q,h) for q in p],'ws_water')
            for a,b in zip(p,p[1:]+p[:1]):
                w = Wall(a,b)
                w.box(self.body,.106,w.w/2,h-.203,.312,w.w+.144,.584,'lg_Cinder')
                w.box(self.trim,.106,w.w/2,h+.109,.424,w.w+.184,.097,PALE)
        a,b = (743.883,-2054.937),(764.514,-2068.402)
        w = Wall(a,b)
        h = self.ground(a)
        self.walk('Covered court',a,b,3.882)
        for j in range(6):
            t = .216+j*(w.w-.432)/5
            for side in (-1,1):
                self.stone_pier(w,1.594*side,t,.603,2.989)
            for s in (-1,1):
                u = t+s*.19
                for k in range(10):
                    r = k/10
                    z1 = h+3.311+.539*(2*r-1)**2
                    z2 = h+3.311+.539*(2*(r+.1)-1)**2
                    w.rod(self.trim,(r-.5)*5.114,u,z1,(r-.4)*5.114,u,z2,.131,WOOD,4)
            if j:
                length = (w.w-.432)/5
                for i in range(9):
                    d = (i/8-.5)*4.952
                    z = h+3.491+.539*(i/4-1)**2
                    w.box(self.trim,d,t-length*.5,z,.083,length,.091,SILVER)
                    if i!=8:
                        next_z = h+3.491+.539*((i+1)/4-1)**2
                        slope(self.roof,[w.p(d,t,z+.046),w.p(d,t-length,z+.046),
                                         w.p(d+.618,t-length,next_z+.046),w.p(d+.618,t,next_z+.046)],
                              .024,'prom_guard')
                    w.rod(self.trim,d,t,z,d,t,z+.135,.028,SILVER,6)

    def blockwork(self,tower):
        self.wing(self.rings[0])
        z = self.base
        high,levels,lobby = (143.279,21,z+4.534) if tower else (94.779,5,z+3.712)
        pitch = (high-lobby)/(levels-1)
        CampusHouse.lid(self,self.ring,high,levels)
        if tower:
            CampusHouse.lift(self,769.142,-2081.873,high,148.554,12.441,9.865)
            self.canopies()
        else:
            CampusHouse.lift(self,715.274,-2040.076,high,96.105,8.667,5.231)
        for j,w in enumerate(self.walls):
            if w.w<.08:
                continue
            gaps = []
            if j==(6 if tower else 33):
                d,t = opening(w,self.entry)
                t = max(1.982,min(w.w-1.982,t))
                gaps.append(self.portal(w,min(d,-.489),t,z,3.281,3.179,.008))
                self.porte(w,t,z,6.478,3.576,3.472,True)
                self.walk('Birney portal' if tower else 'West lobby',
                          (776.09,-2055.79) if tower else (745.89,-2054.32),w.p(-.421,t,0.).xy,2.658)
            wave = tower and (1<=j<=9 or 22<=j<=32)
            mat = DARK if wave or j%3==0 else STONE
            self.shell(w,z+.433,high,gaps,mat)
            if w.w<1.063:
                continue
            n = max(1,round(w.w/3.621))
            span = w.w/n
            for i in range(n):
                t = (i+.5)*span
                if all(abs(t-(a+b)*.5)>span*.5+(b-a)*.5 for a,b,_ in gaps):
                    self.aluminum_window(w,t,z+.22,span-.442,lobby-z-.512,3,True)
                for k in range(levels-1):
                    floor = lobby+k*pitch
                    self.aluminum_window(w,t,floor+.17,span-(.277 if wave else .613),
                                         pitch-.426,max(1,round(span/1.277)),False)
                    if not wave:
                        w.box(self.trim,.162,t,floor-.061,.218,span,.181,PALE)
                        if (j in (12,14,15,17,19,39) if tower else
                            j in (0,4,10,14,18,22,26,30,35,38)):
                            self.glass_balcony(w,t,floor,span-.115,1.476)
            if wave:
                for k in range(levels-1):
                    floor = lobby+k*pitch
                    depth = 1.668 if k%2 else 1.321
                    self.wave(w,None if j in (1,22) else self.walls[j-1],
                              None if j in (9,32) else self.walls[j+1],floor,depth,k%2==1)
                self.stats['balconies'] += levels-1
            if tower and wave:
                w.box(self.roof,.789,w.w/2,high+.131,2.421,w.w+.37,.217,PALE)
            if not tower and j in (5,9,31,35):
                w.box(self.skin,.291,w.w*.524,(high+lobby)/2,.288,w.w*.367,
                      high-lobby-.816,'la_Hearth')
            if tower and j in (14,15,17,19):
                for i in range(ceil(w.w/.594)):
                    w.box(self.trim,.669,i*.594,high+.157,2.399,.129,.168,SILVER)


def build(scene):
    frame = scene.objects['EPSG 32610 · Garden frame']
    grade = Grade(scene)
    col = group(scene, '267 | Birney Avenue · The Laureates', MODULE)
    col['sources'] = 'UBC VBL10241 VBL10261 and VWF10065, HRDEM, Birney Avenue photographs.'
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
        house.blockwork(code=='LAR1')
        house.emit()
        report[code] = house.stats
        report['walks'].extend(house.walks)
    for name,eye,target,lens in [
            ('LaureateTower',(779.126,-2055.429),(769.873,-2066.078,87.694),19.784),
            ('LaureateApartments',(749.917,-2045.373),(741.344,-2055.622,83.455),21.364),
            ('LaureateCourt',(753.767,-2055.683),(754.257,-2061.747,81.18),20.803)]:
        camera(col,name,(*eye,house.ground(eye)+1.633),target,lens).parent = frame
    bpy.context.view_layer.update()
    return report
