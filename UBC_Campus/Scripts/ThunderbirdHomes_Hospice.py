"""St John Hospice and four neighbouring garden structures.

Absolute elevation, metre scale, Garden frame. References and uncertainties
in Documentation/Research/ThunderbirdHomes_Hospice.md.
"""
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
MODULE = 'HospiceMall'
VIEWS = ['HospiceCourt', 'HospiceRoad', 'ScholarsRetreat', 'GardenPavilion', 'AlpineHouse']
SITES = {'STJN': ('VBL10156', (-219.70354, -1399.82944)),
         'BOT4': ('VBL10003', (-314.86677, -1605.85013)),
         'BOT5': ('VBL10004', (-208.77901, -1440.21254)),
         'BOT6': ('VBL10005', (-269.70915, -1443.91313)),
         'BOT8': ('VBL10431', (-222.49040, -1608.03834))}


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

    def ramp(self, points, width):
        for (a, z0), (b, z1) in zip(points, points[1:]):
            w = Wall(a, b)
            n = max(1, ceil(w.w/1.206))
            for j in range(n):
                corners = []
                for d, k in ((1, j), (1, j+1), (-1, j+1), (-1, j)):
                    corners.append(w.p(d*width/2, w.w*k/n, z0+(z1-z0)*k/n))
                slope(self.paths, corners, .161, 'la_Paver')
                w.box(self.trim, 0., w.w*j/n, z0+(z1-z0)*j/n, width, .011, .014, 'lg_Bracken')

    def porch(self, w):
        d, t = opening(w, self.entry)
        self.stats['recess_m'] = round(-d, 4)
        z = 80.731
        gap = self.portal(w, d, t, z, 3.373, 3.017, .008)
        centre = t-.937
        w.box(self.body, 1.029, centre, z-.671, 4.482, 5.906, 1.321, 'lg_Cinder')
        w.box(self.trim, 1.013, centre, z-.069, 4.62, 6.033, .142, 'la_Paver')
        w.box(self.roof, 1.337, centre, z+3.414, 5.264, 6.157, .314, DARK)
        for h in (3.331, 3.482, 3.636):
            w.box(self.trim, 3.996, centre, z+h, .134, 6.283, .134, 'lg_Ink')
        for j in range(34):
            w.box(self.trim, 1.318, centre+(j-16.5)*.176, z+3.229, 5.192, .161, .093, 'la_oak')
        for side in (-1, 1):
            u = centre+side*2.217
            w.box(self.body, 2.718, u, z+.163, .686, .676, .511, 'la_Paver')
            for v in (-.148, .148):
                w.box(self.body, 2.718, u+v, z+1.797, .446, .279, 2.878, 'lg_Walnut')
                for h in (.558, .709, 3.061):
                    w.rod(self.trim, 2.471, u+v, z+h, 2.965, u+v, z+h, .023, METAL, 8)
            w.rod(self.trim, 2.719, u, z+2.655, 3.312, u, z+3.249, .114, 'la_oak', 6)
            w.box(self.trim, .188, t+side*1.984, z+2.089, .173, .126, .559, 'la_lamp')
        w.box(self.trim, 4.028, centre, z+3.248, .104, 3.827, .294, 'la_Paver')
        self.address(w, 4.089, centre, z+3.246, 'ST. JOHN HOSPICE', .228)
        # Stair run and the offset arrival from the parking lot are separate
        # parts of the same approach in pedestrian hardscape 796.
        self.flight((-221.192, -1406.239), (-221.177, -1404.125), 2.529, 79.672, z, 7)
        self.ramp([((-218.337, -1403.353), z), ((-214.233, -1403.353), 80.578),
                   ((-214.113, -1406.128), 80.436), ((-204.419, -1406.17), 79.932)], 1.496)
        for x, y, span, h in [(-225.125, -1404.204, 4.726, .869),
                              (-217.791, -1404.688, 4.109, .816)]:
            low = self.ground((x, y))
            self.body.box((x, y, low+h*.5-.127), (span, .428, h+.256), 'lg_Cinder')
            n = ceil(span/.493)
            for j in range(n):
                for k in range(4):
                    self.brick.box((x+span*((j+.5)/n-.5), y-.231, low+h*(k+.5)/4),
                                   (span/n-.011, .046, h/4-.012),
                                   self.rng.choice(['lg_Cinder', 'la_Paver', 'lg_Bracken']))
                    self.stats['bricks'] += 1
            self.trim.box((x, y, low+h+.078), (span+.179, .566, .151), 'la_Paver')
        for x in (-225.662, -228.219, -214.949, -211.723):
            p = Vector((x, -1402.117, self.ground((x, -1402.117))))
            self.trim.crown(p, (.642, .424, .643), 'lg_Cinder', self.rng, 2)
            self.spray(p+Vector((.592, -.294, .491)), .654, 319)
        return gap

    def hospice(self):
        # The northern and western ridges join above the inside corner.
        # The entry hip is lower. Keep the garden recess below the eaves open.
        self.hip(-235.458, -191.243, -1376.166, -1357.067, 83.947, 86.907)
        self.hip(-237.063, -216.826, -1396.742, -1357.473, 83.929, 86.913)
        self.hip(-234.614, -206.012, -1401.747, -1387.675, 83.825, 85.913)
        self.hip(-240.668, -234.862, -1383.791, -1373.216, 83.963, 84.992)
        self.hip(-204.161, -191.313, -1380.38, -1373.066, 83.856, 84.991)
        self.stats.update(ridges_m=[86.907, 86.913, 85.913], main_landing_m=80.731)
        for i, w in enumerate(self.walls):
            cuts, gates = [], []
            if i == 23:
                gates.append(self.porch(w))
            if i in (1, 5, 6, 22):
                t = {1: 5.632, 5: 3.726, 6: 1.464, 22: 2.919}[i]
                bottom = self.ground(w.p(.139, t, 0.).xy)+.073
                gates.append(self.portal(w, -.378, t, bottom, 1.489, 2.612, .013))
                w.box(self.roof, .481, t, bottom+2.783, 1.627, 2.057, .13, DARK)
            if w.w > 2.917:
                n = max(1, round(w.w/(4.516 if i in (7, 6, 2) else 3.931)))
                span = w.w/n
                for j in range(n):
                    t = span*(j+.5)
                    width = min(2.758, span-.863)
                    if any(a-width*.53 < t < b+width*.53 for a, b, _ in gates):
                        continue
                    z = self.ground(w.p(.182, t, 0.).xy)
                    if z < 78.756:
                        cuts.append(self.window(w, -.042, t, z+.344, width-.342, 1.317, 3, .729))
                    cuts.append(self.window(w, -.046, t, 81.183, width, 1.896, 3, .668))
                    for side in (-1, 1):
                        w.box(self.trim, .166, t+side*width*.5, 82.131, .189, .104, 2.026, DARK)
                    w.box(self.trim, .166, t, 83.134, .246, width+.214, .132, DARK)
                    if i in (7, 2, 3) and j%3 == 1:
                        w.box(self.trim, .409, t, 83.449, 1.217, width+.639, .181, 'lg_Bracken')
            self.wall(w, 83.898, 80.811, cuts, gates, 'lg_Bracken')
        self.court()
        for x, y in [(-210.853, -1385.481), (-214.241, -1379.838), (-207.255, -1377.629)]:
            self.tree(x, y, self.rng.uniform(3.636, 5.324), .089)
        self.hedge((-233.428, -1356.631), (-195.54, -1356.708), .957, .401)
        self.walk('Hospice east walk', (-187.673, -1364.943), (-189.521, -1377.025))
        self.walk('Hospice garden link', (-200.13, -1380.742), (-207.984, -1380.013))
        self.walk('Hospice west side', (-240.404, -1397.714), (-234.226, -1397.701))

    def pavilion(self):
        # The pavilion is almost flat at the roof, unlike the taller
        # GIS height maximum. Deep rafters shelter wrap-around glazing.
        self.roof.box((-320.557, -1605.476, 80.637), (8.731, 9.407, .187), 'lg_Bracken')
        outer = [(-328.165, -1614.392), (-312.949, -1614.392), (-312.949, -1596.56), (-328.165, -1596.56)]
        inner = [(-324.882, -1610.183), (-316.236, -1610.183), (-316.236, -1600.772), (-324.882, -1600.772)]
        for j in range(4):
            k = (j+1)%4
            slope(self.roof, [(*outer[j], 80.379), (*outer[k], 80.379), (*inner[k], 80.708),
                              (*inner[j], 80.708)], .043, 'bg_guard')
            for n in range(23):
                a = Vector(outer[j]).lerp(Vector(outer[k]), n/23)
                b = Vector(inner[j]).lerp(Vector(inner[k]), n/23)
                self.trim.stem((*a, 80.383), (*b, 80.718), .045, .045, TRIM, 6)
        for j in range(15):
            self.trim.box((-327.541+j*.997, -1605.441, 80.207), (.141, 18.144, .233), 'lg_Bracken')
        for i, w in enumerate(self.walls):
            cuts, gates = [], []
            if i in (0, 2, 3):
                d, t = opening(w, self.entry) if i == 3 else (-.368, w.w*.5)
                gates.append(self.portal(w, d, t, 76.839, 2.017, 2.761, .006, True))
                if i == 3:
                    self.stats['door_recess_m'] = round(-d, 4)
            count = max(3, round(w.w/2.409))
            span = w.w/count
            for j in range(count):
                t = span*(j+.5)
                if any(a-span*.5 < t < b+span*.5 for a, b, _ in gates):
                    continue
                if i in (0, 1) or j%4:
                    cuts.append(self.window(w, -.041, t, 77.458, span-.254, 1.885, 2, .821))
                w.box(self.trim, .122, t-span*.5, 78.379, .333, .209, 3.653, 'lg_Bracken')
                for k in range(4):
                    w.box(self.trim, .164, t, 79.621+.074*k, .107, span-.123, .054, 'la_oak')
            self.wall(w, 80.327, 77.133, cuts, gates, 'lg_Cinder')
            w.box(self.trim, .774, w.w*.5, 80.411, .161, w.w+1.712, .263, 'lg_Forest')
        self.flight((-320.734, -1594.219), (-320.734, -1596.809), 2.089, 75.872, 76.814, 6)
        self.flight((-320.587, -1616.129), (-320.587, -1614.067), 2.417, 75.843, 76.814, 6)
        self.ramp([((-309.951, -1605.01), 75.988), ((-313.843, -1605.831), 76.818),
                   (self.entry, 76.819)], 1.664)
        self.walk('Garden pavilion', (-309.951, -1605.01), self.entry)
        for x, y in [(-324.151, -1596.235), (-315.721, -1614.741)]:
            z = self.ground((x, y))
            self.trim.crown((x, y, z+.201), (.944, .592, .562), 'lg_Cinder', self.rng, 2)
            self.spray(Vector((x+.73, y, z+.359)), .679, 361)

    def court(self):
        for x, y in [(-207.318, -1367.298), (-215.482, -1364.523), (-222.086, -1366.859),
                     (-226.451, -1376.122), (-228.589, -1384.141), (-219.445, -1394.883)]:
            z = 86.987 if y > -1387 else 86.061
            self.trim.stem((x, y, z-1.168), (x, y, z+.148), .111, .111, METAL, 12)
            self.trim.stem((x, y, z+.156), (x, y, z+.231), .179, .179, 'lg_Cinder', 12)
        for x, y in [(-214.494, -1385.748), (-207.252, -1380.227)]:
            z = self.ground((x, y))
            for side in (-1, 1):
                for u in (-1.516, 1.516):
                    self.body.box((x+u, y+side*1.118, z+1.218), (.146, .132, 2.779), 'lg_Walnut')
                self.trim.box((x, y+side*1.118, z+2.661), (3.571, .122, .214), 'lg_Walnut')
            for j in range(11):
                self.trim.box((x+(j-5)*.338, y, z+2.834), (.083, 2.926, .166), 'la_oak')
        for j in range(8):
            x, y = -190.764, -1374.162+1.172*j
            z = self.ground((x, y))
            for k in range(18):
                p = Vector((x+self.rng.uniform(-.399,.372), y+self.rng.uniform(-.534,.538), z+.049))
                self.trim.crown(p, (.149, .13, .089), self.rng.choice([METAL, 'lg_Cinder']), self.rng, 1)

    def small_building(self, trailer=False):
        eave = 80.739 if trailer else 82.408
        if trailer:
            w = self.walls[2]
            for d in (.312, -8.058):
                slope(self.roof, [w.p(v, t, z) for v, t, z in [(d, -.411, eave), (d, w.w+.411, eave),
                      (-3.857, w.w+.411, eave+.368), (-3.857, -.411, eave+.368)]], .127, 'lg_Cinder')
        else:
            for axis, width, peak in [(Wall((-219.191, -1452.798), (-219.191, -1435.584)), 5.127, 83.894),
                                      (Wall((-219.103, -1441.583), (-208.21, -1441.583)), 4.272, 83.449)]:
                for d in (-width, width):
                    slope(self.roof, [axis.p(d, 0., eave), axis.p(d, axis.w, eave),
                          axis.p(0., axis.w, peak), axis.p(0., 0., peak)], .148, 'lg_Bracken')
                for t, sign in ((.493, 1.), (axis.w-.496, -1.)):
                    patch(self.roof, [axis.p(-sign*width, t, eave-.091), axis.p(sign*width, t, eave-.091),
                                      axis.p(0., t, peak-.09)], 'lg_Bracken')
        for i, w in enumerate(self.walls):
            cuts, gates = [], []
            if i == (2 if trailer else 3):
                d, t = opening(w, self.entry)
                self.stats['control_offset_m'] = round(d, 4)
                gates.append(self.portal(w, min(-.272, d), t, self.base, 1.353, 2.475, .016, True))
                w.box(self.roof, .411, t, self.base+2.697, 1.832, 2.412, .114, ROOF)
                if trailer:
                    for u in (1.926, 5.757):
                        gates.append(self.portal(w, -.278, u, self.base, 1.209, 2.363, .016, True))
                start = (-270.28, -1445.29) if trailer else (-198.42, -1431.02)
                self.walk('Workshop' if trailer else 'Retreat', start, self.entry, 1.131)
            if w.w > 3.501:
                n = max(1, round(w.w/(4.138 if trailer else 3.294)))
                span = w.w/n
                for j in range(n):
                    t = (j+.5)*span
                    if any(a-span*.49 < t < b+span*.49 for a, b, _ in gates):
                        continue
                    if trailer and i == 0 and j == 1:
                        continue
                    cuts.append(self.window(w, -.014, t, self.base+.884,
                                            min(1.969, span-.399), 1.302 if trailer else 1.582, 2))
            self.wall(w, eave, self.base+.414, cuts, gates, 'lg_Cinder' if trailer else 'lg_Bracken')
        if not trailer:
            self.tree(-224.501, -1436.713, 9.359, .194)
            self.hedge((-222.717, -1453.793), (-217.593, -1453.792), .857, .366)
        else:
            w = self.walls[2]
            for j in range(14):
                w.box(self.trim, .139, 1.091, self.base+.989+j*.059, .118, 1.107, .034, 'tp_Steel')

    def alpine(self):
        # Very narrow glasshouse aligned to the surveyed 12 m diagonal.
        # The LiDAR samples rise about 2 m above ground at the centre.
        w = self.walls[1]
        end = self.walls[0]
        width = end.w
        floor = self.base
        eave, peak = floor+1.663, floor+2.293
        self.stats.update(eave_m=eave, ridge_m=peak)
        n = max(1, round(w.w/.594))
        step = w.w/n
        for side in (0., -width):
            for j in range(n):
                t = step*(j+.5)
                w.box(self.brick, side, t, floor+.035, .142, step-.009, .539, 'lg_Cinder')
                edge = side+(.152 if side == 0. else -.152)
                patch(self.glazing, [w.p(d, v, h) for d, v, h in
                      [(edge, t-step*.5, floor+.254), (edge, t+step*.5, floor+.254),
                       (side, t+step*.5, eave), (side, t-step*.5, eave)]], 'bg_guard')
                w.box(self.skin, edge, t, floor+.244, .067, step, .083, METAL)
                slope(self.glazing, [w.p(d, u, z) for d, u, z in
                      [(side, t-step/2, eave), (side, t+step/2, eave),
                       (-width/2, t+step/2, peak), (-width/2, t-step/2, peak)]], .021, 'bg_guard')
                self.stats['windows'] += 1
            for j in range(n+1):
                t = j*step
                w.box(self.rail, side, t, (self.toe+eave)*.5, .061, .057, eave-self.toe, METAL)
                w.rod(self.rail, side, t, eave, -width*.5, t, peak, .039, METAL, 6)
            w.box(self.body, side, w.w*.5, floor+.456, .116, w.w, .096, METAL)
            w.box(self.roof, side, w.w*.5, eave, .167, w.w+.101, .086, SILVER)
            self.block('Glass wall', w, side, w.w*.5, floor+.776, .067, w.w, 1.786)
        w.box(self.roof, -width/2, w.w*.5, peak, .121, w.w+.117, .094, METAL)
        for edge in (self.walls[0], self.walls[2]):
            u = edge.w*.5
            patch(self.glazing, [edge.p(0., x, z) for x, z in
                  [(0., floor), (edge.w, floor), (edge.w, eave), (u, peak), (0., eave)]], 'bg_guard')
            edge.box(self.body, 0., u, floor+.084, .158, edge.w, .272, 'lg_Cinder')
            self.block('Glass end', edge, 0., u, floor+.979, .081, edge.w, 2.158)
        t = end.w*.5
        for v in (t-.48, t+.48):
            end.box(self.entrywork, .021, v, floor+.998, .107, .083, 2.012, SILVER)
        for h in (.151, .975, 1.965):
            end.box(self.entrywork, .034, t, floor+h, .115, 1.029, .072, SILVER)
        end.rod(self.entrywork, .126, t+.379, floor+.778, .126, t+.379, floor+1.129, .021, METAL)
        self.stats['doors'] = 1
        self.stats['control_offset_m'] = round(opening(end, self.entry)[0], 4)
        self.walk('Alpine approach', (-225.65, -1604.42), tuple(end.p(.053, t, 0.).xy), 1.128)
        for k in range(11):
            p = w.p(.688+self.rng.uniform(-.12,.45), w.w*(k+.441)/11., 0.)
            p.z = self.ground(p.xy)
            self.trim.crown(p, (.519, .383, .393), 'lg_Cinder', self.rng, 1)
            self.spray(p+Vector((.36, .215, .223)), .388, 101)



def build(scene):
    frame = scene.objects['EPSG 32610 · Garden frame']
    grade = Grade(scene)
    col = group(scene, '201 | Stadium Road · St John and Botanical Garden', MODULE)
    col['sources'] = 'VBL10156 VBL10003 VBL10004 VBL10005 VBL10431. HRDEM, 345 358 795 796, VanMar, DP10019 and UBC Botanical Garden.'
    records = json.loads((ROOT/'Build/Phase1/buildings.json').read_text(encoding='utf8'))
    palette()
    gm.materials['bg_guard'] = bpy.data.materials['Bosque | Patio guard glass']
    gm.meters['bg_guard'] = 1.
    report = dict(cameras=VIEWS, walks=[])
    for code in SITES:
        record, = [r for r in records if r['code'] == code]
        house = Place(frame, grade, col, record)
        house.wing(house.rings[0])
        if code == 'STJN':
            house.hospice()
        elif code == 'BOT4':
            house.pavilion()
        elif code == 'BOT8':
            house.alpine()
        else:
            house.small_building(code == 'BOT6')
        house.emit()
        report[code] = house.stats
        report['walks'].extend(house.walks)
    for name, eye, target, lens in [
            ('HospiceCourt', (-216.519, -1409.326), (-220.939, -1400.489, 82.466), 21.843),
            ('HospiceRoad', (-184.128, -1350.518), (-205.877, -1360.181, 82.771), 22.133),
            ('ScholarsRetreat', (-201.466, -1433.021), (-211.164, -1441.214, 81.396), 21.384),
            ('GardenPavilion', (-308.927, -1597.119), (-315.384, -1604.873, 78.781), 19.486),
            ('AlpineHouse', (-226.157, -1603.617), (-220.174, -1610.112, 80.861), 21.777)]:
        camera(col, name, (*eye, house.ground(eye)+1.633), target, lens).parent = frame
    bpy.context.view_layer.update()
    return report
