"""Gatehouse, administration and the Reception Centre with Ting Lookout."""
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
MODULE = 'GardenGateMall'
VIEWS = ['GardenShop', 'CampbellHouse', 'GardenReception', 'TingLookout']
SITES = {'BOT1': ('VBL10419', (-503.79601, -1407.71548)),
         'BOT2': ('VBL10006', (-537.03042, -1400.71812)),
         'BOT3': ('VBL10008', (-534.69965, -1385.43616)),
         'BOT7': ('VBL10007', (-565.29274, -1370.53620))}
CEDAR = 'lg_Dark wood'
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

    def timber_bridge(self, a, b, width, za, zb):
        w = Wall(a, b)
        n = max(4, ceil(w.w/.151))

        def deck(d, u, z):
            p = w.p(d, u, za+(zb-za)*u/w.w+z)
            p.z = max(p.z, self.ground(p.xy)+.053+z)
            return p

        def plank(d, t, h, length, breadth, depth, f, mat):
            corners = [deck(d+sign*breadth/2, t+s*length/2, h) for sign, s in
                       [(-1, -1), (1, -1), (1, 1), (-1, 1)]]
            slope(f, corners, depth, mat)
        for i in range(n):
            t = (i+.5)*w.w/n
            plank(0., t, -.018, w.w/n, width, .161, self.paths, CEDAR)
            plank(0., t, 0., w.w/n-.009, width, .029, self.entrywork,
                  self.rng.choice(('lg_Bracken', 'lg_Cinder', 'lg_Bracken')))
        for side in (-1, 1):
            d = side*(width-.1)/2
            m = max(1, round(w.w/1.556))
            for j in range(m+1):
                t = w.w*j/m
                z = deck(d, t, 0.).z
                w.box(self.body, d, t, z+.467, .135, .137, 1.173, CEDAR)
                if j:
                    plank(d, t-w.w/m/2, 1.083, w.w/m+.012, .175, .131, self.rail, 'la_oak')
                    points = [deck(d, x, h) for x, h in [(t-w.w/m, .087), (t, .087),
                                                          (t, .966), (t-w.w/m, .966)]]
                    patch(self.paths, points, 'bg_guard')
                    for k in range(9):
                        u = t-(k+.5)*w.w/(9*m)
                        w.box(self.rail, d, u, deck(d, u, .22).z, .021, .094, .109, 'la_paint')

    def ring_roof(self, w, outer, inner, low, high, mat=GREEN):
        def points(rect, z):
            x1, x2, y1, y2 = rect
            return [w.p(x, y, z) for x, y in [(x1,y1), (x2,y1), (x2,y2), (x1,y2)]]
        a, b = points(outer, low), points(inner, high)
        for j in range(4):
            slope(self.roof, (a[j-1], a[j], b[j], b[j-1]), .142, mat)
            self.trim.stem(a[j-1], b[j-1], .066, .048, CEDAR, 8)
            span = (a[j]-a[j-1]).length
            count = round(span/.476)
            for k in range(1, count):
                p = a[j-1].lerp(a[j], k/count)
                q = b[j-1].lerp(b[j], k/count)
                self.trim.stem(p, q, .019, .018, mat, 6)
            r = Wall(a[j-1].xy, a[j].xy)
            for h, m in ((-.143, CEDAR), (-.027, GREEN)):
                r.box(self.trim, 0., r.w/2, low+h, .175, r.w+.079, .118, m)

    def visitor(self):
        w = self.walls[0]
        admin, shop = self.code == 'BOT2', self.code == 'BOT1'
        z = self.base
        dep = {'BOT1': 13.67, 'BOT2': 17.87, 'BOT3': 17.87}[self.code]
        eave = z+(4.126 if admin else 3.228)
        crown = z+(6.143 if admin else 5.986 if not shop else 5.474)
        self.stats['roof_z_m'].append(crown)
        self.stats['levels'].append(2 if admin else 1)
        if self.code == 'BOT3':
            corners = [self.ring[k] for k in (0, 1, 2, 7)]
            walls = [Wall(a,b) for a,b in zip(corners, corners[1:]+corners[:1])]
        else:
            walls = self.walls
        main = 3 if admin else 0
        for j, r in enumerate(walls):
            cuts, doors = [], []
            deck = self.code == 'BOT3' and j == 2
            position = self.entry if j == main else (
                (-544.79817, -1383.03232) if self.code == 'BOT3' and j == 3 else None)
            if position or deck:
                d, t = opening(r, position) if position else (-.378, r.w*.5)
                doors.append(self.portal(r, min(d, -.482), t, z, 2.458, 2.528, .01))
                for s in (-1, 1):
                    r.box(self.body, .272, t+1.447*s, z+1.48, .235, .225, 3.183, CEDAR)
                r.box(self.trim, .318, t, z+2.816, .217, 3.487, .281, GREEN)
                if shop or (j == 3 and not admin):
                    r.box(self.trim, .435, t, z+2.817, .04, 2.678, .227, 'la_Pine')
            n = 6 if admin or deck else 5
            for k in range(n):
                t = (k+.5)*r.w/n
                span = r.w/n-(.411 if deck else .709)
                if any(a-span*.55<t<b+span*.55 for a,b,_ in doors):
                    continue
                if deck or admin or j == main or k%3:
                    base = z+(.208 if deck else .812)
                    cuts.append(self.window(r, -.021, t, base, span, z+2.463-base, 3, .762))
                    if admin and self.ground(r.p(.147,t,0.).xy)<z-1.023:
                        cuts.append(self.window(r, -.017, t, z-.829, span*.836, .671, 2, 0.))
            for k in range(n+1):
                t = r.w*k/n
                if not any(a-.125<t<b+.125 for a,b,_ in doors):
                    r.box(self.trim, .153, t, z+1.547, .163, .157, 3.046, CEDAR)
            self.wall(r, eave+.079, z+.227, cuts, doors, 'lg_Grain')
            r.box(self.trim, .207, r.w/2, z+2.718, .222, r.w+.297, .165, CEDAR)
        mx, my = -dep/2, w.w/2
        half = 4.287 if admin else 1.943 if shop else 2.576
        inner = (mx-half, mx+half, my-half, my+half)
        top = crown if admin else crown-1.257
        self.ring_roof(w, (-dep-.653, .672, -.67, w.w+.67), inner, eave, top)
        if admin:
            # The Campbell roof turns in around a square, open court.
            void = (mx-2.323, mx+2.323, my-2.442, my+2.442)
            self.ring_roof(w, inner, void, top, eave+.918)
            for sign in (-1, 1):
                for x,y,a,b in [(mx+sign*2.323, my, .146, 4.884),
                                (mx, my+sign*2.442, 4.646, .146)]:
                    w.box(self.body, x, y, (z+eave+.952)/2, a, b, eave+.952-z, 'lg_Grain')
            w.box(self.paths, mx, my, z-.123, 4.663, 4.914, .239, 'la_Paver')
        else:
            w.box(self.roof, mx, my, top+.205, half*2, half*2, .495, CEDAR)
            for s in (-1, 1):
                for i in range(-4,5):
                    for x,y,a,b in [(mx+s*half, my+i*half*.212, .033, half*.166),
                                    (mx+i*half*.212, my+s*half, half*.166, .033)]:
                        w.box(self.glazing, x, y, top+.193, a, b, .297, 'la_glass2')
            cap = (mx-half-.35, mx+half+.35, my-half-.35, my+half+.35)
            self.ring_roof(w, cap, (mx-.292,mx+.292,my-.292,my+.292), top+.561, crown)
            w.box(self.trim, mx, my, crown+.136, .632, .632, .36, CEDAR)
            w.box(self.trim, mx, my, crown+.374, .756, .756, .133, GREEN)
        if admin:
            self.walk('Campbell', (-533.68,-1396.44), self.entry, 2.17)
        elif shop:
            p = (-511.5,-1402.1)
            self.timber_bridge(self.entry, p, 2.246, z, self.ground(p)+.069)
        else:
            self.reception(w)

    def reception(self, w):
        # The offset rear four vertices describe a sheltered gallery. Keep it
        # outside the enclosed wall line and carry the lean-to on wood posts.
        z = self.base
        w.box(self.paths, -20.02, 8.914, z-.129, 4.331, 16.242, .224, 'lg_Bracken')
        for j in range(106):
            w.box(self.entrywork, -20.02, .793+(j+.5)*.153, z-.005,
                  4.331, .144, .024, 'lg_Cinder' if j%4 else 'lg_Bracken')
        slope(self.roof, [w.p(d,t,h+z) for d,t,h in [(-22.491,.421,2.68),(-17.6,.421,3.258),
                                                     (-17.6,17.376,3.258),(-22.491,17.376,2.68)]],
              .106, GREEN)
        for k in range(26):
            t = .518+k*.667
            w.rod(self.trim, -22.475,t,z+2.531, -17.61,t,z+3.076,.093,CEDAR,4)
        for k in range(7):
            t = .86+2.686*k
            w.box(self.body, -22.021, t, z+1.216, .171, .182, 2.621, 'lg_Bracken')
            if k not in (0, 3, 4):
                w.box(self.body, -22.021, t-1.343, z+.529, .025, 2.562, .962, 'bg_guard')
                w.box(self.rail, -22.021, t-1.343, z+1.021, .184, 2.717, .117, 'la_oak')
        w.box(self.trim, -22.021,8.917,z+2.434,.208,16.637,.228,CEDAR)
        corner = (-528.824,-1389.758)
        self.timber_bridge(self.entry, corner, 2.187, z, self.ground(corner)+.082)
        self.walk('Reception', corner, (-517.84,-1397.85), 2.229)
        self.walk('Reception terrace', (-551.981,-1367.866), (-561.93,-1372.98), 2.317)

    def ting(self):
        w = self.walls[0]
        x,y = -4.201,1.733
        z = max(self.base, max(self.ground(p) for p in self.ring)+.064)
        self.stats['levels'].append(1)
        self.stats['roof_z_m'].append(z+7.146)
        w.box(self.body, x,y,z-.2,7.04,6.317,.362,'lg_Bracken')
        for j in range(21):
            for k in range(19):
                w.box(self.brick, x+(j-10)*.334, y+(k-9)*.331, z-.01,
                      .326,.324,.021,self.rng.choice(('la_Russet','la_Clay','la_Kiln')))
        for a in (-1,1):
            for b in (-1,1):
                d,t = x+a*2.324,y+b*2.337
                w.box(self.body, d,t,z+.064,.59,.59,1.742,'lg_Cinder')
                w.box(self.skin, d,t,z+.951,.635,.635,.128,'gr_Pale')
                for o in (-.134,.134):
                    w.box(self.body,d+o,t,z+2.496,.203,.279,3.081,CEDAR)
                    w.box(self.trim,d+o,t,z+3.226,.266,.355,.174,'lg_Walnut')
                for i in range(4):
                    h = z+3.216+i*.239
                    width = 5.431+i*.521
                    if b > 0:
                        w.box(self.trim,d,y,h,.246,width,.224,CEDAR)
                    if a > 0:
                        w.box(self.trim,x,t,h+.117,width,.231,.218,CEDAR)
            for d,t,span in [(x+a*3.44,y,6.187),(x,y+a*3.051,6.902)]:
                side = t == y
                for j in range(4):
                    if side and a>0 and j in (1,2):
                        continue
                    offset = ((j+.5)/4-.5)*span
                    u,v = d+(0 if side else offset), t+(offset if side else 0)
                    b,c = (.034,span/4) if side else (span/4,.034)
                    w.box(self.body,u,v,z+.519,b,c,.932,'bg_guard')
                    w.box(self.rail,u,v,z+1.045,b+.112,c+.112,.124,'la_oak')
                    w.box(self.glazing,u,v,z+.087,b+.074,c+.074,.083,SILVER)
                    for s in (-1,1):
                        w.box(self.rail,u+(0 if side else s*span/8),
                              v+(s*span/8 if side else 0),z+.493,.093,.097,1.074,CEDAR)
        def edges(radius):
            return x-radius,x+radius,y-radius,y+radius
        self.ring_roof(w, edges(4.231), edges(3.358),z+3.882,z+4.038)
        self.ring_roof(w, edges(3.358), edges(1.515),z+4.038,z+5.539)
        w.box(self.roof,x,y,z+5.778,3.043,3.043,.623,CEDAR)
        for sign in (-1,1):
            for height in (5.628,5.827,6.026):
                w.box(self.trim,x+sign*1.541,y,z+height,.164,3.125,.134,'lg_Walnut')
                w.box(self.trim,x,y+sign*1.541,z+height,3.125,.164,.134,'lg_Walnut')
            slope(self.roof,[w.p(x+d,y+t,z+h) for d,t,h in
                  [(-2.006,sign*1.999,6.124),(2.006,sign*1.999,6.124),
                   (2.006,0.,7.112),(-2.006,0.,7.112)]],.132,GREEN)
            patch(self.skin,[w.p(x+sign*1.511,y+t,z+h) for t,h in
                             [(-1.519,6.017),(0.,7.064),(1.519,6.017)]],CEDAR)
        w.box(self.trim,x,y,z+7.129,4.245,.178,.146,CEDAR)
        b = (-561.92,-1372.99)
        self.timber_bridge(w.p(-.854,y,0.).xy, b,2.641,z,self.ground(b)+.058)


def build(scene):
    frame = scene.objects['EPSG 32610 · Garden frame']
    grade = Grade(scene)
    col = group(scene, '207 | Marine Drive · Garden visitors and lookout', MODULE)
    col['sources'] = 'VBL10419 VBL10006 VBL10008 VBL10007, UBC Botanical Garden, HRDEM, visitor paths, Hemstra and Eng photographs.'
    records = json.loads((ROOT/'Build/Phase1/buildings.json').read_text(encoding='utf8'))
    palette()
    gm.materials['bg_guard'] = bpy.data.materials['Bosque | Patio guard glass']
    gm.meters['bg_guard'] = 1.
    report = dict(cameras=VIEWS, walks=[])
    for code in SITES:
        record, = [r for r in records if r['code'] == code]
        house = Place(frame, grade, col, record)
        house.wing(house.rings[0])
        if code == 'BOT7':
            house.ting()
        else:
            house.visitor()
        house.emit()
        report[code] = house.stats
        report['walks'].extend(house.walks)
    for name, eye, target, lens in [
            ('GardenShop', (-514.219,-1399.647), (-504.223,-1407.48,74.578), 22.89),
            ('CampbellHouse', (-529.759,-1394.737), (-536.3,-1399.795,73.468), 20.461),
            ('GardenReception', (-525.624,-1391.637), (-534.681,-1385.421,74.764), 20.704),
            ('TingLookout', (-557.824,-1375.417), (-567.438,-1368.614,73.744), 21.479)]:
        camera(col, name, (*eye, house.ground(eye)+1.633), target, lens).parent = frame
    bpy.context.view_layer.update()
    return report
