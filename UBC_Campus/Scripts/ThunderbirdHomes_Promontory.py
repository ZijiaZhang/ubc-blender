"""Promontory and the nine Somerset buildings, Hawthorn Place.

Exterior modelling in the project Garden frame. See the research notes for
camera references, hardscape controls and the distinction between measured
and inferred parts of the gates, podium and roof geometry.
"""
from math import ceil
import json
import random
import bpy
from mathutils import Vector
from Mall_Residence import Wall
from Campus_Access import Grade, group, camera
from Maquette import Form
from ThunderbirdHomes_Larkin import TRIM, INK, ROOF, opening, panel, slope
from ThunderbirdHomes_Legacy import Dwelling, palette, ROOT, SCANS, CampusHouse, DARK, METAL
import Garden_Materials as gm


MODULE = 'PromontoryMall'
VIEWS = ['SommersetGate', 'SommersetDrive', 'PromontoryEntry', 'PromontoryTower']
SITES = {'SOMS': ('VBL10147', (-195.83089, -1212.42854)),
         'PROM': ('VBL10149', (-231.13942, -1320.71770))}
CAST, SILVER = 'gr_Pale', 'tp_Satin'


class Home(Dwelling):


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

    def trellis(self, a, b, short=False):
        # Concrete portal frames topped by weathered timber lattice and
        # thin glazed panels. Follow the mild rise to the north-facing doors.
        w = Wall(a, b)
        n = max(1, round(w.w/3.868))
        width = w.w/n
        for j in range(n+1):
            t = j*width
            z = self.ground(w.p(0., t, 0.).xy)
            for sign in (-1, 1):
                u = 1.038*sign
                if not short or j == n:
                    w.box(self.body, u, t, z+1.48, .19, .211, 3.258, 'lg_Grain')
                    w.box(self.trim, u, t, z+.299, .201, .222, .791, 'la_Paver')
                    for h in (.753, .859, 2.863, 2.976):
                        w.rod(self.trim, u-.118, t, z+h, u+.118, t, z+h, .018, DARK, 7)
            w.box(self.trim, 0., t, z+3.119, 2.654, .199, .214, 'lg_Grain')
            if j == n:
                continue
            z2 = self.ground(w.p(0., t+width, 0.).xy)
            for k in range(7):
                d = (k-3)*.348
                w.box(self.trim, d, t+width*.5, (z+z2)*.5+3.263, .073 if k%6 else .194, width+.043,
                      .151 if k%6 else .247, 'lg_Grain')
            for k in range(4):
                u = (k+.5)*.25
                w.box(self.trim, 0., t+width*u, z+(z2-z)*u+3.252, 2.149, .055, .079, 'lg_Cinder')
            for k in range(2):
                u = (k+.5)*.5
                w.box(self.glazing, 0., t+width*u, z+(z2-z)*u+3.422, 2.687,
                      width*.5-.014, .031, 'prom_guard')
            w.box(self.trim, 0., t+width*.5, (z+z2)*.5+3.127, .179, .176, .143, DARK)
            w.box(self.trim, 0., t+width*.5, (z+z2)*.5+3.046, .139, .132, .034, 'la_lamp')
        self.walk('Promontory lobby' if short else 'Promontory trellis', a, b, 1.941)

    def monument(self):
        w = Wall((-257.699, -1312.428), (-257.699, -1313.428))
        z = self.ground(w.o.xy)
        w.box(self.body, 0., 0., z+1.267, .339, .574, 2.943, 'la_Paver')
        w.box(self.body, -.058, .571, z+.904, .286, .907, 1.811, 'la_Paver')
        w.box(self.trim, .194, .379, z+1.048, .057, 1.248, .566, 'la_metal')
        self.address(w, .229, .378, z+1.127, 'Promontory', .136)
        self.address(w, .228, .378, z+.929, '2688 West Mall', .084)
        for i, letter in enumerate('2688'):
            self.address(w, .177, 0., z+2.304-.195*i, letter, .21)
        for j in range(16):
            p = w.p(.306, self.rng.uniform(-.48, 1.054), z+.414)
            self.spray(p, self.rng.uniform(.237, .459), 89)
        self.hedge((-256.738, -1316.997), (-256.677, -1327.803), 1.332, .604)
        for x, y, h in [(-253.733, -1319.718, 8.893), (-247.694, -1318.371, 9.461),
                         (-251.104, -1323.776, 8.893), (-242.464, -1320.843, 9.023),
                         (-235.958, -1325.473, 7.1), (-250.719, -1303.927, 9.754)]:
            self.tree(x, y, h, .186)

    def parkade(self):
        # The east stop of driveway 47 is seven metres wide. Its parking
        # grille and retaining edge lie outside the residential ring.
        w = Wall((-224.724, -1306.606), (-224.758, -1313.637))
        t = w.w*.5
        z = self.ground(w.p(.448, t, 0.).xy)
        w.box(self.body, -1.511, t, z+1.133, .217, w.w, 3.118, DARK)
        w.box(self.roof, -2.683, t+.771, z+2.837, 6.219, w.w+3.299, .663, CAST)
        w.box(self.trim, .392, t+.766, z+3.236, .187, w.w+3.603, .154, 'la_Paver')
        for side in (-1, 1):
            w.box(self.body, -2.681, t+side*3.527, z+1.054, 6.154, .589, 3.232, CAST)
        for j in range(62):
            w.box(self.entrywork, -.971, t+(j-30.5)*.102, z+1.198, .032, .027, 2.616, 'la_metal')
        for j in range(7):
            w.box(self.entrywork, -.918, t, z+.125+.38*j, .066, 6.423, .056, 'la_metal')
        w.box(self.entrywork, -.886, t, z+2.284, .168, 3.141, .197, 'tp_Buff')

    def glass_balcony(self, w, t, z, width, depth):
        self.stats['balconies'] += 1
        w.box(self.rail, depth*.5, t, z-.097, depth+.049, width, .217, CAST)
        w.box(self.rail, depth, t, z-.123, .136, width+.084, .209, TRIM)
        n = max(2, ceil(width/1.323))
        for i in range(n):
            u = t+width*((i+.5)/n-.5)
            w.box(self.rail, depth, u, z+.577, .015, width/n-.022, .974, 'prom_guard')
        for i in range(n+1):
            w.box(self.rail, depth+.027, t+width*(i/n-.5), z+.569, .054, .052, 1.126, SILVER)
        for h in (.134, .317, 1.086):
            w.box(self.rail, depth+.024, t, z+h, .061, width+.104, .049, SILVER)
        for sign in (-1, 1):
            u = t+sign*width/2
            w.box(self.rail, depth*.5, u, z+.581, depth-.034, .016, .987, 'prom_guard')
            for h in (.134, 1.086):
                w.box(self.rail, depth*.5, u, z+h, depth, .061, .047, SILVER)

    def aluminum_window(self, w, t, z, width, height, parts, accent):
        # Narrow silver mullions and low transoms on the stepped glass bays.
        panel(self.glazing, w, .104, t-width/2, t+width/2, z, z+height, INK)
        pitch = width/parts
        for k in range(parts):
            a = t+pitch*k-width/2
            b = a+pitch
            pane = 'la_glass'+str(self.rng.choice((2, 3, 4)) if accent else self.rng.randrange(5))
            panel(self.glazing, w, .111, a, b, z, z+height, pane)
            if self.rng.random() < .217:
                lower = z+height*self.rng.uniform(.144, .878)
                panel(self.glazing, w, .123, a+.011, b-.011, lower, z+height, 'la_shade')
                w.box(self.trim, .146, (a+b)/2, lower, .023, pitch-.017, .041, METAL)
        for k in range(parts+1):
            w.box(self.trim, .154, t+pitch*k-width/2, z+height*.5, .137,
                  .066 if k in (0, parts) else .044, height+.093, SILVER)
        for h in (0., height-.467, height):
            w.box(self.trim, .156, t, z+h, .127, width+.065, .052, SILVER)
        self.stats['windows'] += 1

    def tower(self):
        self.wing(self.rings[0])
        top = 134.018
        CampusHouse.lid(self, self.ring, top, 18)
        CampusHouse.lift(self, -203.913, -1324.158, top, 139.446, 13.663, 8.596)
        for i, w in enumerate(self.walls):
            gates = []
            if i == 20:
                d, t = opening(w, self.entry)
                self.stats['recess_m'] = round(-d, 4)
                # The surveyed control falls to the left of the canopy axis.
                # Centre the two door leaves between the narrow returns.
                t = w.w*.5
                gates.append(self.portal(w, d, t, self.base, w.w-.105, 3.174, .002))
                for side in (-1, 1):
                    w.box(self.trim, .146, t+side*(w.w*.5-.062), self.base+1.641,
                          .214, .132, 3.302, SILVER)
                w.box(self.trim, .089, t, self.base+3.294, .209, w.w, .207, SILVER)
            if i in (1, 42):
                t = w.w*.756 if i == 1 else w.w*.726
                z = self.ground(w.p(.069, t, 0.).xy)
                gates.append(self.portal(w, -.393, t, z, 1.754, 2.564, .006))
            left = 0.
            for a, b, h in gates+[(w.w, w.w, self.toe)]:
                panel(self.body, w, 0., left, a, self.toe, top, CAST)
                panel(self.body, w, 0., a, b, h, top, CAST)
                left = b
            balcony = i in (1, 4, 8, 16, 18, 23, 28, 34, 38, 42, 47)
            slot = i in (3, 6, 12, 14, 21, 22, 25, 32, 36, 46, 48)
            if w.w > 1.65 and i != 20:
                n = max(1, round(w.w/4.427))
                span = w.w/n
                for level in range(18):
                    floor = 79.132 if level == 0 else 82.678+(level-1)*3.003
                    h = 2.718 if level else 3.012
                    for j in range(n):
                        t = span*(j+.5)
                        if not level and (gates or floor+1.047 < self.ground(w.p(.148, t, 0.).xy)):
                            continue
                        deck = balcony and level and (j == 0 or i == 47)
                        if deck:
                            self.glass_balcony(w, t, floor, span-.046, 1.718 if i in (28, 47, 4) else 1.418)
                        width = span-(.213 if slot or deck else .488)
                        self.aluminum_window(w, t, floor+.144, width, h, max(2, round(width/1.147)), slot)
                    if not balcony:
                        w.box(self.trim, .156, w.w*.5, floor-.033, .413, w.w+.033, .207, SILVER)
                    if level == 0:
                        w.box(self.trim, .148, .083, floor+1.395, .527, .277, 3.882, CAST)
            w.box(self.trim, .157, w.w*.5, top-.091, .544, w.w+.167, .281, TRIM)
            if balcony:
                w.box(self.roof, .917, w.w*.5, top+.053, 2.789, w.w+.447, .169, CAST)
            w.box(self.skin, .041, 0., (self.toe+top)*.5, .163, .139, top-self.toe, SILVER)
        self.parkade()
        self.trellis((-257.739, -1314.698), (-231.229, -1316.073))
        self.trellis((-231.229, -1316.073), self.entry, True)
        self.walk('Tower approach', (-259.303, -1314.609), (-257.739, -1314.698), 1.949)
        self.monument()
        # Low raised beds on the trellis side, with staggered slab joints.
        for j in range(16):
            x = -252.423+j*1.138
            y = -1316.942-j*.061
            z = self.ground((x, y))
            self.body.box((x, y, z+.124), (1.139, .334, .563), 'la_Paver')
            self.brick.box((x, y, z+.439), (1.129, .397, .098), CAST)
            for k in range(4):
                self.spray(Vector((x-.396+.26*k, y-.41, z+.569)), .33, 41)

    def villa_door(self, w, t, west=False, main=False):
        if main:
            d, t = opening(w, self.entry)
            self.stats['door_recess_m'] = round(-d, 4)
        else:
            d = -.701
        z = self.ground(w.p(.089, t, 0.).xy)+.107
        gate = self.portal(w, d, t, z, 1.497, 2.878, .166, True)
        w.box(self.entrywork, d+.163, t, z+1.123, .171, 1.138, 2.238, 'lg_Bracken')
        for side in (-1, 1):
            for h in (.612, 1.529):
                w.box(self.entrywork, d+.258, t+side*.25, z+h, .055, .401, .751, 'lg_Walnut')
            u = t+side*.897
            w.box(self.body, .215, u, z+1.23, .543, .369, 3.139, 'lg_Grain')
            w.box(self.trim, .226, u, z+2.598, .691, .483, .212, TRIM)
            w.box(self.trim, .221, u, z+.312, .623, .479, .892, 'lg_Cinder')
        w.box(self.roof, .326, t, z+3.044, 2.049, 2.492, .196, ROOF)
        w.box(self.trim, .339, t, z+2.914, 1.923, 2.257, .089, TRIM)
        if main:
            self.walk('Somerset main gate', (-203.59, -1212.24), self.entry, 1.441)
        elif west:
            p = w.p(-.11, t, 0.)
            self.walk('West Mall path '+str(self.stats['doors']), (-259.287, p.y), tuple(p.xy), 1.359)
        return gate

    def garage_doors(self, w, count):
        width = min(5.513, w.w/count-.319)
        gaps = []
        for j in range(count):
            t = (j+.5)*w.w/count
            z = self.ground(w.p(.057, t, 0.).xy)
            gaps.append((t-width/2, t+width/2, z+2.462))
            w.box(self.body, -.269, t, z+.969, .184, width+.19, 3.024, 'lg_Bracken')
            for side in (-1, 1):
                u = t+side*width/2
                w.box(self.body, -.061, u, z+.926, .713, .228, 3.061, 'lg_Cinder')
                for k in range(13):
                    w.box(self.brick, .268, u, z+.1+k*.177, .108, .321, .165,
                          self.rng.choice(['lg_Cinder', 'lg_Bracken', 'la_Paver']))
                    self.stats['bricks'] += 1
                w.box(self.trim, .319, u, z+2.011, .184, .154, .367, 'la_lamp')
            for i in range(4):
                w.box(self.entrywork, -.127, t, z+.244+i*.521, .139, width-.097, .503, 'lg_Grain')
                for k in range(6):
                    x = t+width*((k+.5)/6-.5)
                    w.box(self.entrywork, -.039, x, z+.243+i*.521, .079, width/6-.124, .366,
                          'la_glass3' if i == 3 else 'lg_Cinder')
            w.box(self.trim, .063, t, z+2.284, .414, width+.071, .466, TRIM)
            w.box(self.trim, .342, t, z+2.596, 1.469, width+.362, .204, ROOF)
        self.stats['garage_bays'] = self.stats.get('garage_bays', 0)+count
        return gaps

    def somerset(self):
        # The six West Mall entrances align to the spurs in hardscape 797.
        # The interior homes are grouped around either arm of driveway 50.
        # Each tuple gives eaves, peak, front edges, garage edges and the
        # principal bearing for its hip. The two end homes turn diagonally.
        layout = [(87.213, 90.994, {6: 1}, {10: 1}, 9),
                  (86.394, 90.021, {9: 1, 13: 1}, {23: 2}, 23),
                  (86.293, 89.847, {10: 1, 14: 1}, {24: 2}, 24),
                  (88.252, 91.954, {5: 1, 11: 1}, {9: 2}, 9),
                  (85.977, 89.493, {12: 1, 16: 1}, {26: 2}, 26),
                  (88.453, 92.013, {0: 1, 4: 1}, {2: 2}, 2),
                  (88.626, 92.271, {0: 1, 4: 1}, {2: 2}, 2),
                  (89.129, 92.732, {10: 1, 14: 1}, {12: 2}, 12),
                  (89.084, 92.611, {12: 1, 18: 1, 26: 1}, {14: 1, 24: 2}, 24)]
        for idx, (ring, spec) in enumerate(zip(self.rings, layout)):
            self.wing(ring)
            eave, peak, entries, garages, front = spec
            self.stats['blocks'][-1].update(doors=sum(entries.values()), eave_m=eave, ridge_m=peak)
            self.low_hip(self.walls[front], eave, peak)
            for i, w in enumerate(self.walls):
                gaps, cuts = [], []
                if i in entries:
                    gaps.append(self.villa_door(w, w.w*.5, idx in (1, 2, 4), idx == 7 and i == 10))
                if i in garages:
                    gaps.extend(self.garage_doors(w, garages[i]))
                if w.w > 2.042:
                    count = max(1, round(w.w/4.071))
                    span = w.w/count
                    for j in range(count):
                        t = span*(j+.5)
                        width = min(2.641, span-.354)
                        if i in garages:
                            # Wide dormer over the timber-panel garage doors.
                            base = eave-2.513
                            w.box(self.skin, .194, t, base+1.347, .562, span-.099, 2.766, 'lg_Grain')
                            self.window(w, .488, t, base+.267, width, 1.699, 4, .716)
                            slope(self.roof, [w.p(d, t+u, eave+.711-.276*d) for d, u in
                                  [(-1.023, -span/2), (1.317, -span/2),
                                   (1.317, span/2), (-1.023, span/2)]], .147, ROOF)
                            w.box(self.trim, 1.296, t, eave+.254, .156, span+.011, .194, DARK)
                        else:
                            cuts.append(self.window(w, -.021, t, eave-2.408, width, 1.749, 4, .724))
                        if not any(a-width*.56 < t < b+width*.56 for a, b, _ in gaps):
                            bottom = self.ground(w.p(.219, t, 0.).xy)
                            sill = max(bottom+.454, eave-5.786)
                            if bottom < eave-8.139:
                                cuts.append(self.window(w, -.021, t, bottom+.182, width-.326, 1.246, 3))
                            cuts.append(self.window(w, -.029, t, sill, width, 2.046, 4, .73))
                        if j == 0 and i not in entries and w.w > 8.721:
                            w.box(self.trim, .122, t, eave-3.161, .461, width+.497, .228, TRIM)
                self.wall(w, eave, eave-6.123, cuts, gaps, 'lg_Grain' if idx%3 else 'lg_Shake')
        # The gate halves are folded along the returns, leaving a clear
        # entrance between the stone supports at the mouth of driveway 50.
        lane = Wall((-205.362, -1207.873), (-200.716, -1207.883))
        for t, side in [(-.052, 1.), (lane.w+.048, -1.)]:
            z = self.stone_pier(lane, 0., t, .671, 1.792)
            for j in range(17):
                lane.box(self.rail, .414+j*.122, t+.151*side, z+.903, .022, .026, 1.665, DARK)
            for h in (.146, 1.482, 1.737):
                lane.box(self.rail, 1.387, t+.151*side, z+h, 2.109, .042, .046, DARK)
            self.block('Gate return', lane, 1.392, t+.151*side, z+.918, 2.11, .069, 1.703)
        self.walk('Somerset inner drive', (-203.47, -1204.15), (-203.97, -1236.75))
        self.walk('Somerset south leg', (-203.97, -1236.75), (-203.48, -1269.56))
        self.walk('West Mall outside Somerset', (-259.32, -1205.), (-259.43, -1297.88))
        for j in range(3):
            y = -1227.691-j*26.123
            self.hedge((-257.447, y), (-257.437, y-6.031), 1.296, .448)
            self.tree(-261.441, y, 6.141+j*.32, .149)
            self.tree(-261.452, y-13.041, 6.76-j*.126, .138)
        self.hedge((-208.313, -1206.733), (-225.419, -1206.693), 1.473, .517)
        self.hedge((-198.312, -1205.948), (-180.446, -1205.919), 1.342, .495)


def build(scene):
    frame = scene.objects['EPSG 32610 · Garden frame']
    grade = Grade(scene)
    col = group(scene, '181 | Somerset and Promontory · West Mall south', MODULE)
    col['sources'] = 'VBL10147 VBL10149. HRDEM, UBC GIS, 47 50 352 357 360 362 363 364 365 797, Zealty BCS1211, EstateBlock BCS1417.'
    records = json.loads((ROOT/'Build/Phase1/buildings.json').read_text(encoding='utf8'))
    palette()
    gm.materials['prom_guard'] = bpy.data.materials['Bosque | Patio guard glass']
    gm.meters['prom_guard'] = 1.
    report = dict(cameras=VIEWS, walks=[])
    for code in SITES:
        record, = [r for r in records if r['code'] == code]
        house = Home(frame, grade, col, record)
        if code == 'SOMS':
            house.somerset()
        else:
            house.tower()
        house.emit()
        report[code] = house.stats
        report['walks'].extend(house.walks)
    for name, eye, target, lens in [
            ('SommersetGate', (-198.721, -1198.471), (-204.426, -1214.563, 85.713), 22.513),
            ('SommersetDrive', (-203.879, -1236.369), (-198.486, -1242.475, 85.618), 20.379),
            ('PromontoryEntry', (-261.942, -1314.407), (-247.316, -1315.262, 80.861), 23.817),
            ('PromontoryTower', (-263.491, -1304.681), (-216.353, -1322.757, 104.817), 17.429)]:
        camera(col, name, (*eye, house.ground(eye)+1.648), target, lens).parent = frame
    bpy.context.view_layer.update()
    return report
