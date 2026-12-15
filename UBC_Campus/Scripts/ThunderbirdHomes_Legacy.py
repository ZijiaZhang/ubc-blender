"""Legacy, Journey and the seven Westchester footprints, UBC Hawthorn Place.

Garden frame coordinates. Research, source images and limits are recorded in
Documentation/Research/ThunderbirdHomes_Legacy.md. Exterior architecture only.
"""
import json
from math import pi, sin, cos
import random
import bpy
from mathutils import Vector
from Campus_Access import group, camera, Grade
from Mall_Residence import Wall
from Maquette import Form
from ThunderbirdHomes_Larkin import INK, TRIM, ROOF, opening, slope
from ThunderbirdHomes_Logan import Housing
from ThunderbirdHomes_Totem import ROOT, SCANS, CampusHouse, DARK, METAL
import Garden_Materials as gm


MODULE = 'LegacyMall'
VIEWS = ['JourneyDrive', 'JourneyPark', 'LegacyPorch', 'WestchesterMall', 'WestchesterNorth']
SITES = {'JOUR': ('VBL10225', (-105.24221, -1126.45516)),
         'LGCY': ('VBL10160', (-148.15102, -1183.73878)),
         'WSTR': ('VBL10220', (-253.85652, -1095.56308))}


def palette():
    labels = {'la_seal': 'Street | Black gasket', 'la_lamp': 'Barber | Opal',
              'la_metal': 'Garden | Aluminium', 'la_shade': 'IBLC | Blind',
              'la_oak': 'Garden | Cedar', 'la_paint': 'Campus skin | White'}
    labels.update({'la_glass'+str(j): 'Street | Reflected daylight '+str(j) for j in range(5)})
    family = {'Larkin': 'la_', 'Greenway': 'gr_', 'Logan': 'lg_', 'Totem': 'tp_'}
    for label in SCANS:
        prefix, name = label.split(' | ')
        if label in bpy.data.materials:
            labels[family[prefix]+name] = label
    for key, label in labels.items():
        gm.materials[key], gm.meters[key] = bpy.data.materials[label], 2.172


class Dwelling(Housing):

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

    def stone_pier(self, w, d, t, size, height):
        z = self.ground(w.p(d, t, 0.).xy)
        w.box(self.body, d, t, z+height*.5-.147, size, size, height+.293, 'la_Soot')
        n = max(3, round(height/.208))
        for j in range(n):
            h = z+(j+.5)*height/n
            for sign in (-1, 1):
                mat = self.rng.choice(['lg_Cinder', 'la_Paver', 'gr_Grey', 'lg_Bracken'])
                w.box(self.brick, d+sign*size*.49, t, h, .047, size+.019, height/n-.012, mat)
                w.box(self.brick, d, t+sign*size*.49, h, size+.017, .047, height/n-.012, mat)
                w.box(self.brick, d+sign*(size*.5+.019), t+(-.114 if j%2 else .106), h,
                      .016, .018, height/n, 'la_Soot')
                self.stats['bricks'] += 2
        w.box(self.trim, d, t, z+height+.069, size+.17, size+.18, .142, 'gr_Pale')
        return z

    def flats_entry(self, w, journey):
        d, t = opening(w, self.entry)
        z = self.base
        self.stats['recess_m'] = round(-d, 4)
        width = 3.588 if journey else 3.274
        gate = self.portal(w, d, t, z, width, 3.341 if journey else 2.869, .003)
        if journey:
            # Twin red-stained timber frames face Larkin Drive. The deck
            # immediately over the porch is carried by the taller pair.
            for side in (-1, 1):
                u = t+side*2.045
                for x in (.238, 1.648):
                    foot = self.stone_pier(w, x, u, .574, .638)
                    w.box(self.body, x, u, (foot+z+6.216)*.5, .324, .331,
                          z+5.232-foot, 'la_Flashed')
                    w.box(self.trim, x, u, foot+.759, .379, .381, .093, DARK)
                    w.box(self.trim, x, u, z+4.782, .426, .423, .241, 'lg_Russet')
                w.box(self.trim, .611, u, z+5.615, 3.879, .271, .466, 'la_Hearth')
            for h in (3.671, 5.592):
                w.box(self.trim, 1.629, t, z+h, .321, 4.972, .331, 'la_Hearth')
            w.box(self.trim, 1.027, t, z+5.942, 3.198, 5.368, .211, 'la_oak')
            p = w.p(2.163, t+2.261, 0.)
            floor = self.ground(p.xy)
            w.box(self.body, 2.163, t+2.261, floor+.388, .429, 1.066, 1.094, 'lg_Cinder')
            self.address(w, 2.389, t+2.261, floor+.593, 'Journey', .214)
            self.address(w, 2.391, t+2.261, floor+.349, '6328', .159)
            self.walk('Journey entrance', (-112.45, -1126.45), self.entry, 2.317)
            for side in (-1, 1):
                for j in range(6):
                    p = w.p(2.987+j*.252, t+side*self.rng.uniform(1.488, 1.963), 0.)
                    p.z = self.ground(p.xy)+.079
                    self.trim.crown(p, (.285, .251, .162), 'lg_Cinder', self.rng, 1)
                    self.spray(p+Vector((0., 0., .178)), .31, 69)
        else:
            # Cedar under the entrance hood and dark metal channel fascia.
            w.box(self.roof, .724, t, z+3.183, 3.271, 3.981, .228, DARK)
            for j in range(17):
                w.box(self.trim, .741, t+(j-8)*.207, z+3.049, 3.094, .199, .071, 'la_oak')
            w.box(self.trim, 2.354, t, z+3.223, .196, 4.136, .351, METAL)
            self.address(w, 2.463, t, z+3.211, '6333', .216)
            for side in (-1, 1):
                u = t+side*1.851
                w.box(self.body, 1.626, u, z+1.411, .216, .248, 3.343, 'lg_Walnut')
                foot = self.stone_pier(w, 2.714, u, .816, 1.296)
                if side < 0:
                    w.box(self.entrywork, 3.165, u, foot+.674, .063, .734, .516, 'lg_Cinder')
                    self.address(w, 3.206, u, foot+.814, 'Legacy', .169)
                    self.address(w, 3.206, u, foot+.551, '6333', .162)
                w.box(self.rail, 1.033, u, z+.546, 2.915, .033, .989, 'la_glass3')
                for h in (.081, 1.082):
                    w.box(self.rail, 1.029, u, z+h, 2.952, .067, .054, INK)
            self.walk('Legacy entrance', (-148.15, -1189.05), self.entry, 2.636)
        return gate

    def garage(self, w, t, width):
        z = self.ground(w.p(.287, t, 0.).xy)
        top = z+2.511
        w.box(self.body, -.768, t, z+.966, .127, width+.095, 3.111, DARK)
        for j in range(19):
            w.box(self.trim, -.682, t, z+.06+j*.131, .074, width-.06, .112, 'tp_Steel')
        for side in (-1, 1):
            w.box(self.body, -.317, t+side*width*.5, z+1.124, 1.217, .201, 2.916, 'lg_Cinder')
        w.box(self.body, -.245, t, top, 1.381, width+.451, .211, 'lg_Cinder')
        w.box(self.trim, .453, t, top-.168, .134, width-.493, .198, 'tp_Buff')
        self.stats['garage_bays'] = self.stats.get('garage_bays', 0)+1
        return (t-width*.5, t+width*.5, top)

    def flats(self, journey):
        self.wing(self.rings[0])
        r = self.ring
        if journey:
            CampusHouse.lid(self, r, 102.287, 4)
            self.roof.box((-94.462, -1126.173, 103.153), (6.747, 9.211, 1.981), METAL)
            self.trim.box((-94.462, -1126.173, 104.182), (7.157, 9.488, .171), DARK)
        else:
            # The southern arm of Legacy drops a storey west of the driveway.
            CampusHouse.lid(self, r[30:55], 96.242, 4)
            CampusHouse.lid(self, r[54:]+r[:31], 99.891, 5)
            CampusHouse.riser(self, r[30], r[54], 96.242, 99.891, 'lg_Bracken')
        for i, w in enumerate(self.walls):
            cuts, gates = [], []
            doorway = i == (43 if journey else 64)
            if doorway:
                gates.append(self.flats_entry(w, journey))
            if journey and i == 109:
                point = (-84.59528, -1124.48794)
                _, t = opening(w, point)
                z = self.ground(point)+.049
                gates.append(self.portal(w, -.384, t, z, 2.626, 2.938, .008))
                w.box(self.roof, .872, t, z+3.124, 3.148, 3.846, .176, 'lg_Bracken')
                self.walk('Journey park', (-69.39, -1125.25), point, 1.736)
            if not journey and i == 8:
                _, t = opening(w, (-144.383, -1128.47))
                z = self.ground(w.p(.145, t, 0.).xy)+.034
                gates.append(self.portal(w, -.481, max(1.181, t), z, 1.831, 2.473, .052))
                self.walk('Legacy north', (-144.803, -1117.773), (-144.899, -1128.519), .922)
            if journey and i == 67:
                gates.append(self.garage(w, w.w*.5, 5.716))
            if not journey and i == 56:
                gates.append(self.garage(w, w.w*.5, w.w-.178))
            lower = not journey and 30 <= i < 54
            high = 102.287 if journey else 96.242 if lower else 99.891
            count = 4 if journey or lower else 5
            pitch = 3.168 if journey else 3.197
            floor = high-pitch*count-.301
            glazed = i in ((3, 4, 68, 78, 79) if journey else (3, 4, 45, 68, 69))
            deck = i in ((19, 27, 35, 43, 47, 53, 59, 67, 79, 93, 99, 107, 111, 119, 127)
                          if journey else (1, 8, 11, 17, 26, 34, 46, 52, 56, 58, 68, 71, 75))
            if w.w > 2.18:
                n = max(1, round(w.w/(4.338 if not deck else 5.469)))
                span = w.w/n
                for j in range(n):
                    t = (j+.5)*span
                    available = min(4.686, span-.422)
                    balcony = deck and (n < 3 or j != 1)
                    for level in range(count):
                        bottom = floor+pitch*level
                        terrace = balcony and level > 0
                        low = self.ground(w.p(.291, t, 0.).xy)
                        if bottom+1.29 < low or any(a-available/2 < t < b+available/2 and head > bottom+.23
                                                  for a, b, head in gates):
                            continue
                        if doorway and journey and level < 2:
                            if level:
                                cuts.append(self.window(w, -.031, t, bottom+.387, available, 2.264, 4, .811))
                            continue
                        width = min(available, 2.717 if not glazed and not balcony else 4.144)
                        if terrace:
                            depth = 1.617 if journey else 1.464
                            self.gallery(w, t, bottom+.044, available, depth, pitch)
                            if not journey:
                                w.box(self.trim, depth*.5, t, bottom-.244, depth+.047, available, .057, 'la_oak')
                            elif level == 3:
                                for sign in (-1, 1):
                                    w.box(self.trim, depth-.114, t+sign*(available*.5-.136), bottom+1.447,
                                          .193, .238, pitch, 'la_Flashed')
                        tall = terrace or level == count-1 or glazed
                        sill = bottom+(.231 if terrace else .437 if tall else .747)
                        cuts.append(self.window(w, -.037, t, sill, width, 2.357 if tall else 1.884,
                                                4 if width > 3.58 else 3, .766))
                    if deck or glazed:
                        w.box(self.roof, .564, t, high+.182, 3.47, span+.629, .186, 'lg_Bracken')
                        w.box(self.trim, .612, t, high+.058, 3.178, span+.38, .105, 'la_oak')
                    if journey and deck:
                        w.box(self.skin, .157, t, high+.354, .327, span-.149, .961, 'lg_Grain')
                        w.box(self.trim, .372, t, high+.862, 2.209, span+.421, .144, 'lg_Bracken')
            brick = not journey and i in (1, 3, 4, 8, 17, 34, 45, 46, 52, 56, 58, 64, 68, 69, 71, 75)
            self.wall(w, high, high-.117 if brick else floor+1.018, cuts, gates,
                      'lg_Grain' if journey else 'lg_Cinder')
        if journey:
            self.walk('Larkin east sidewalk', (-112.45, -1060.28), (-112.4, -1188.993))
            for y in (-1072.85, -1099.036, -1115.443, -1138.164, -1155.812, -1184.829):
                self.tree(-114.072, y, self.rng.uniform(5.103, 7.223), .149, y > -1130.)
            self.hedge((-109.184, -1123.282), (-109.153, -1105.721), 1.035)
            self.hedge((-109.151, -1129.358), (-109.154, -1147.227), 1.029)
        else:
            self.walk('Legacy Larkin east', (-127.608, -1128.581), (-127.474, -1189.019))
            self.walk('Legacy Larkin south', (-127.474, -1189.019), (-225.816, -1189.123))
            for y in (-1132.611, -1143.197, -1157.514, -1170.228, -1181.737):
                self.tree(-125.048, y, self.rng.uniform(6.895, 8.441), .157)
            for x in (-136.131, -154.276, -177.581, -190.621):
                self.tree(x, -1191.174, self.rng.uniform(6.139, 7.469), .14)
            for x1, x2 in ((-196.973, -171.637), (-160.761, -151.743), (-144.823, -134.816)):
                self.hedge((x1, -1187.379), (x2, -1187.358), 1.098)
            self.hedge((-129.633, -1183.136), (-129.49, -1130.862), .947)

    def low_hip(self, front, eave, peak):
        # Use the street bearing of each building. The southeast group is
        # turned toward the diagonal section of Larkin Drive.
        xy = [opening(front, p) for p in self.ring]
        a = min(p[0] for p in xy)-.557
        b = max(p[0] for p in xy)+.581
        u = min(p[1] for p in xy)-.427
        v = max(p[1] for p in xy)+.461
        mid = a+(b-a)*.517
        length = min((v-u)*.371, (b-a)*.344)
        for side in (a, b):
            slope(self.roof, [front.p(side, u, eave), front.p(side, v, eave),
                              front.p(mid, v-length, peak), front.p(mid, u+length, peak)], .151, ROOF)
            front.box(self.trim, side, (u+v)/2, eave-.124, .119, v-u+.148, .233, DARK)
            front.box(self.trim, (side+mid)*.5, (u+v)/2, eave-.199,
                      abs(side-mid), v-u, .098, TRIM)
        for corner, end in ((u, u+length), (v, v-length)):
            slope(self.roof, [front.p(a, corner, eave), front.p(b, corner, eave),
                              front.p(mid, end, peak)], .151, ROOF)
            front.box(self.trim, (a+b)/2, corner, eave-.126, b-a+.036, .108, .225, DARK)
        for j in range(2):
            t = u+length+(v-u-2*length)*(.179+.632*j)
            front.box(self.roof, mid-.718, t, peak-.063, .611, .594, .871, 'lg_Bracken')
            front.box(self.trim, mid-.718, t, peak+.372, .829, .756, .116, METAL)

    def front_door(self, w, t, d, east):
        level = self.ground(w.p(2.011, t, 0.).xy)
        rise = .27 if east else 1.128
        floor = level+rise
        gate = self.portal(w, d, t, floor, 1.297, 2.764, .019, True)
        w.box(self.entrywork, d+.173, t, floor+1.104, .139, 1.013, 2.211, 'lg_Ink')
        for side in (-1, 1):
            for z in (.549, 1.316, 1.865):
                w.box(self.entrywork, d+.254, t+.225*side, floor+z, .042, .326,
                      .778 if z < 1. else .408, DARK)
        self.window(w, d+.104, t, floor+2.34, .991, .296, 4, 0.)
        w.box(self.body, .171, t, floor-.311, 1.296-d, 1.748, .592, 'lg_Cinder')
        n = 2 if east else 7
        run = .312 if east else .263
        start = .581-d*.5
        for j in range(n):
            z = level+rise*(n-j)/n
            w.box(self.trim, start+run*(j+.5), t, (level+z)/2-.116, run+.017, 1.613,
                  z-level+.211, 'la_Paver')
            w.box(self.trim, start+run*(j+.95), t, z-.041, .072, 1.628, .063, 'lg_Bracken')
        dist = start+n*run
        slope(self.paths, [w.p(x, t+y, z) for x, y, z in [(start-.056, -.793, floor-.012),
              (dist, -.793, level+.017), (dist, .793, level+.017), (start-.056, .793, floor-.012)]],
              .087, 'lg_Cinder')
        for side in (-1, 1):
            u = t+side*.836
            for j in range(2*n+1):
                k = j/(2*n)
                z = floor-k*rise
                w.box(self.rail, start+run*n*k, u, z+.399, .024, .024, 1.033, INK)
            for h in (.092, .956):
                w.rod(self.rail, start, u, floor+h, dist, u, level+h, .024, INK, 8)
            self.stone_pier(w, dist+.18, t+side*1.018, .353, 1.176)
        w.box(self.trim, .478, t, floor+2.951, 1.994, 2.356, .154, DARK)
        w.box(self.trim, .492, t, floor+2.838, 1.967, 2.268, .093, TRIM)
        w.box(self.entrywork, .141, t+.779, floor+2.123, .157, .157, .336, 'la_lamp')
        return gate

    def westchester(self):
        # A total of 28 fronts distributed across the seven independent loops.
        design = [
            (89.091, 92.817, {4: 1, 6: 1}, (0, 20)),
            (90.749, 93.846, {2: 1, 30: 2, 26: 1}, (8, 12, 16, 20)),
            (90.241, 93.469, {2: 1, 32: 2, 28: 1}, (8, 12, 16, 20)),
            (89.362, 92.798, {4: 1, 6: 2, 8: 1}, (0, 14, 18, 22)),
            (89.091, 92.563, {4: 1, 6: 2, 8: 1}, (0, 14, 18, 22)),
            (89.964, 93.061, {25: 1, 27: 1, 29: 1, 31: 1}, (5, 9, 13, 17)),
            (88.883, 92.137, {6: 1, 8: 1, 14: 1, 16: 1, 18: 1, 20: 1}, (0, 24, 26, 28, 30, 32))]
        for idx, (ring, item) in enumerate(zip(self.rings, design)):
            eave, peak, doors, garages = item
            self.wing(ring)
            self.stats['blocks'][-1].update(doors=sum(doors.values()), ridge_m=peak, eave_m=eave)
            self.low_hip(self.walls[next(iter(doors))], eave, peak)
            east = idx in (1, 2, 5)
            for i, w in enumerate(self.walls):
                gaps, cuts = [], []
                for j in range(doors.get(i, 0)):
                    t = w.w*(j+.5)/doors[i]
                    d = -.449
                    if idx == 3 and i == 4:
                        d, t = opening(w, self.entry)
                        self.stats['control_recess_m'] = round(-d, 4)
                        self.walk('Westchester north gate', (-259.48, -1095.47), self.entry, 1.411)
                    gaps.append(self.front_door(w, t, d, east))
                if i in garages:
                    gaps.append(self.garage(w, w.w*.5, min(w.w-.23, 3.63)))
                if w.w >= 2.083:
                    # Keep the short party wall reveals blank where the
                    # two eastern buildings nearly touch at the side return.
                    side = w.w > 11.63
                    n = max(1, round(w.w/(5.623 if side else 3.377)))
                    span = w.w/n
                    for j in range(n):
                        t = (j+.5)*span
                        width = min(2.349, span-.596)
                        high = eave-2.698
                        if not side and i not in garages:
                            w.box(self.skin, .268, t, high+.934, .483, width+.319, 3.041, 'lg_Grain')
                            self.window(w, .509, t, high, width, 1.911, 4, .732)
                            w.box(self.trim, .426, t, eave-.096, 1.408, width+.877, .182, DARK)
                            w.box(self.trim, .524, t, high-.359, .326, width+.431, .201, TRIM)
                            # Small white-rimmed oval on the shingle return.
                            if j == 0 and i not in doors and w.w > 3.782:
                                u = t-width*.5-.349
                                for k in range(22):
                                    a, b = k*2*pi/22, (k+1)*2*pi/22
                                    w.rod(self.trim, .146, u+.209*cos(a), high+.648+.314*sin(a),
                                          .146, u+.209*cos(b), high+.648+.314*sin(b), .029, TRIM, 6)
                        else:
                            cuts.append(self.window(w, -.026, t, high, width, 1.863, 3))
                        if any(a-width*.54 < t < b+width*.54 for a, b, _ in gaps):
                            continue
                        low = self.ground(w.p(.125, t, 0.).xy)
                        if low < eave-8.018:
                            cuts.append(self.window(w, -.023, t, low+.323, width-.29, 1.153, 3))
                        cuts.append(self.window(w, -.029, t, eave-5.771, width, 1.972, 4, .768))
                self.wall(w, eave, eave-6.317, cuts, gaps, 'lg_Grain' if idx%2 else 'lg_Shake')
        self.walk('Westchester West Mall', (-259.48, -1095.47), (-259.38, -1189.02))
        self.walk('Westchester return', (-259.38, -1189.02), (-234.67, -1189.19))
        for y in (-1099.877, -1113.813, -1127.507, -1141.48, -1156.737, -1170.994, -1183.618):
            self.tree(-261.447, y, self.rng.uniform(5.821, 7.318), .131)
        for y in (-1096.931, -1109.463, -1120.272, -1131.806):
            self.hedge((-200.642, y), (-200.611, y+2.479), 1.253, .392)


def build(scene):
    frame = scene.objects['EPSG 32610 · Garden frame']
    grade = Grade(scene)
    col = group(scene, '171 | Hawthorn Place · Legacy, Journey and Westchester', MODULE)
    col['sources'] = 'VBL10160 VBL10225 VBL10220. Entrances, routes, HRDEM, hardscape 52 53 54 435 458 798, UBC Facilities, EstateBlock.'
    records = json.loads((ROOT/'Build/Phase1/buildings.json').read_text(encoding='utf8'))
    palette()
    report = dict(cameras=VIEWS, walks=[])
    for code in SITES:
        record, = [r for r in records if r['code'] == code]
        house = Dwelling(frame, grade, col, record)
        if code == 'WSTR':
            house.westchester()
        else:
            house.flats(code == 'JOUR')
        house.emit()
        report[code] = house.stats
        report['walks'].extend(house.walks)
    for name, eye, target, lens in [
            ('JourneyDrive', (-123.815, -1126.177), (-106.334, -1126.431, 94.837), 21.317),
            ('JourneyPark', (-64.621, -1115.247), (-82.317, -1126.176, 94.387), 22.719),
            ('LegacyPorch', (-153.792, -1196.937), (-147.517, -1184.118, 89.107), 20.378),
            ('WestchesterMall', (-268.234, -1146.397), (-255.613, -1154.627, 84.471), 22.451),
            ('WestchesterNorth', (-268.394, -1089.319), (-254.318, -1097.628, 84.619), 23.916)]:
        camera(col, name, (*eye, house.ground(eye)+1.64), target, lens).parent = frame
    bpy.context.view_layer.update()
    return report
