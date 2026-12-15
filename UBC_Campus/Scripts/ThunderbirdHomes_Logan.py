"""Clement's Green and the five Logan Lane wings. Exterior work only.

The principal controls are the Phase 1 perimeter loops and entrance survey.
The orthogonal roof construction follows the local HRDEM profiles. Material
and photographic notes in Documentation/Research/ThunderbirdHomes_Logan.md.
"""
from pathlib import Path
import json
import random
from math import ceil
import bpy
from mathutils import Vector
from Maquette import Form
from Campus_Access import Grade, group, camera
from Mall_Residence import Wall
import Garden_Materials as gm
from ThunderbirdHomes_Larkin import Exterior, panel, patch, opening, slope, TRIM, ROOF, INK
from ThunderbirdHomes_Greenway import SCANS as PREVIOUS


ROOT = Path(__file__).resolve().parents[1]
MODULE = 'LoganMall'
VIEWS = ['ClementsEntry', 'ClementsPark', 'LoganCourt', 'LoganEast']
SITES = {'CLEM': ('VBL10143', (-2.83458, -1172.01049)), 'LOGN': ('VBL10226', (95.84204, -1063.72090))}
FINISH = {'Forest': [.112, .195, .157], 'Dark wood': [.184, .133, .09], 'Bracken': [.312, .299, .26],
          'Russet': [.802, .346, .234], 'Walnut': [.478, .252, .127], 'Cinder': [.509, .519, .481],
          'Shake': [1.029, 1.018, .926], 'Grain': [1.293, 1.207, 1.081], 'Ink': [.112, .126, .156]}
SCANS = {**PREVIOUS, **{'Logan | '+k: ('Architecture/concrete_wall_007_base.jpg', t) for k, t in FINISH.items()}}


def palette():
    labels = {'la_seal': 'Street | Black gasket', 'la_lamp': 'Barber | Opal',
              'la_metal': 'Garden | Aluminium', 'la_shade': 'IBLC | Blind',
              'la_oak': 'Garden | Cedar', 'la_paint': 'Campus skin | White'}
    labels.update({'la_glass'+str(j): 'Street | Reflected daylight '+str(j) for j in range(5)})
    for k, tint in FINISH.items():
        mat = bpy.data.materials['Garden | Coping'].copy()
        mat.name = 'Logan | '+k
        n = next(n for n in mat.node_tree.nodes if n.type == 'MIX_RGB'
                 and n.blend_type == 'MULTIPLY' and not n.inputs[2].is_linked)
        n.inputs[2].default_value = (*tint, 1.)
    for label in SCANS:
        family, k = label.split(' | ')
        labels[{'Larkin': 'la_', 'Greenway': 'gr_', 'Logan': 'lg_'}[family]+k] = label
    for k, name in labels.items():
        gm.materials[k], gm.meters[k] = bpy.data.materials[name], 2.17


def bounds(points):
    return min(p.x for p in points), max(p.x for p in points), min(p.y for p in points), max(p.y for p in points)


class Housing(Exterior):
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
                          original_cap_m=round(max(p.z for p in points), 4))
        self.body, self.skin, self.brick, self.roof = Form(), Form(), Form(), Form()
        self.glazing, self.trim, self.rail, self.entrywork = Form(), Form(), Form(), Form()
        self.paths, self.walks = Form(), []
        self.leaves, self.faces, self.colors = [], [], []
        self.rng = random.Random(int(uid[3:]))

    def wing(self, ring):
        self.ring = ring
        self.walls = [Wall(a, b) for a, b in zip(ring, ring[1:]+ring[:1])]
        self.toe = min(self.ground(p) for p in ring)-.384
        self.stats['blocks'].append(dict(corners=len(ring), bounds=[round(x, 3) for x in bounds(ring)]))

    def hip(self, x1, x2, y1, y2, eave, ridge):
        # Two short hips and broad projecting fascias over a timber soffit.
        wide = (x2-x1) > (y2-y1)
        start, stop = (x1, x2) if wide else (y1, y2)
        lo, hi = (y1, y2) if wide else (x1, x2)
        centre = (lo+hi)/2
        def pt(x, y, h):
            return (x, y, h) if wide else (y, x, h)
        hip = min((hi-lo)*.461, (stop-start)*.401)
        for edge in (lo, hi):
            slope(self.roof, [pt(start, edge, eave), pt(stop, edge, eave), pt(stop-hip, centre, ridge),
                              pt(start+hip, centre, ridge)], .167)
            self.trim.box(pt((start+stop)*.5, edge, eave-.103),
                          (stop-start, .126, .219) if wide else (.126, stop-start, .219), 'lg_Ink')
        for a, b in ((start, start+hip), (stop, stop-hip)):
            slope(self.roof, [pt(a, lo, eave), pt(a, hi, eave), pt(b, centre, ridge)], .167)
            self.trim.box(pt(a, centre, eave-.103),
                          (.126, hi-lo, .219) if wide else (hi-lo, .126, .219), 'lg_Ink')
        self.roof.box(((x1+x2)/2, (y1+y2)/2, eave-.192), (x2-x1-.087, y2-y1-.087, .141), 'lg_Grain')

    def gallery(self, w, u, floor, span, depth, height):
        # Narrow black frames with infill panels and a timber floor edge.
        width = span-.179
        w.box(self.rail, depth/2, u, floor-.117, depth, span, .224, 'lg_Bracken')
        w.box(self.rail, depth, u, floor-.085, .128, span+.043, .185, 'lg_Ink')
        for sign in (-1, 1):
            v = u+sign*width*.5
            w.box(self.rail, depth-.146, v, floor+height*.5, .143, .153, height+.075, 'lg_Bracken')
            for h in (.102, .531, 1.071):
                w.box(self.rail, depth*.5, v, floor+h, depth, .045, .053, INK)
            w.box(self.rail, depth*.5, v, floor+.585, depth-.078, .019, .924, 'la_glass3')
        n = max(2, round(width/.947))
        for j in range(n):
            t = u+width*((j+.5)/n-.5)
            w.box(self.rail, depth, t, floor+.58, .017, width/n-.027, .92, 'la_glass4' if j%2 else 'la_glass3')
        for j in range(n+1):
            w.box(self.rail, depth+.021, u+width*(j/n-.5), floor+.544, .049, .044, 1.108, INK)
        for h in (.088, .521, 1.071):
            w.box(self.rail, depth+.018, u, floor+h, .063, width+.077, .047, INK)
        self.stats['balconies'] += 1

    def retaining(self, a, b, height):
        w = Wall(a, b)
        n = max(1, ceil(w.w/1.162))
        for j in range(n):
            t = (j+.5)*w.w/n
            z = self.ground(w.p(0, t, 0).xy)
            w.box(self.body, 0, t, z+height*.5-.128, .337, w.w/n, height+.258, 'lg_Russet')
            w.box(self.trim, 0, t, z+height+.043, .452, w.w/n-.007, .092, 'gr_Pale')
            for k in range(8):
                v = (j+(k+.5)/8)*w.w/n
                w.box(self.rail, 0, v, z+height+.543, .026, .026, .917, INK)
            for h in (.116, .971):
                w.box(self.rail, 0, t, z+height+h, .049, w.w/n+.014, .044, INK)

    def clements(self):
        self.wing(self.rings[0])
        # Intersecting hips follow the western and southern arms around
        # the park. The roof at each lantern projects beyond the main eave.
        floor, pitch, top = 93.117, 3.101, 105.737
        self.hip(-6.794, 20.776, -1184.479, -1129.521, top+.182, 108.517)
        self.hip(-5.477, 64.858, -1185.941, -1158.038, top+.064, 108.736)
        self.stats['blocks'][-1].update(floor_m=floor, eaves_m=top, ridge_m=108.736)
        towers = {4, 9, 16, 20, 24, 28, 33, 37, 41, 45, 49, 52, 63, 67, 71}
        for i, w in enumerate(self.walls):
            mid = w.w*.5
            lobby, garage = i == 26, i == 7
            cuts, gaps = [], []
            if lobby:
                # The GIS door is forward of the façade on the landing.
                # Keep that control free, and recess the entrance glazing.
                d, t = opening(w, self.entry)
                self.stats['landing_from_wall_m'] = round(d, 4)
                gaps.append(self.portal(w, -.692, t, self.base, 2.533, 3.169, .035))
                w.box(self.roof, 1.461, t, self.base+3.211, 3.906, 3.509, .221, 'lg_Bracken')
                w.box(self.trim, 1.479, t, self.base+3.36, 4.102, 3.692, .118, 'lg_Ink')
                for side in (-1, 1):
                    v = t+side*1.411
                    z = self.ground(w.p(2.638, v, 0).xy)
                    w.box(self.body, 2.638, v, (self.base+3.127+z)*.5-.131, .241, .241,
                          self.base+3.387-z, 'lg_Walnut')
                    w.box(self.trim, 2.638, v, z+.475, .488, .481, 1.191, 'lg_Russet')
                w.box(self.trim, 3.461, t, self.base+3.218, .078, 1.357, .253, TRIM)
                self.address(w, 3.506, t, self.base+3.218, '6268', .171)
                self.walk('Clements entrance', (-9.37, -1172.33), self.entry, 1.842)
            if garage:
                # Polygon 70 ends at this face on the north elevation.
                z = self.ground(w.p(.272, mid, 0.).xy)
                gaps.append((mid-2.987, mid+2.987, z+2.772))
                w.box(self.body, -1.517, mid, z+1.369, .104, 6.211, 3.048, INK)
                w.box(self.roof, -.592, mid, z+2.804, 2.247, 6.337, .211, 'gr_Grey')
                for side in (-1, 1):
                    w.box(self.body, -.613, mid+side*2.994, z+1.232, 1.922, .151, 3.491, 'lg_Russet')
                for j in range(17):
                    w.box(self.entrywork, -1.451, mid, z+.079+j*.153, .034, 5.93, .118, 'lg_Cinder')
            if w.w > 2.373:
                n = max(1, round(w.w/4.139))
                module = w.w/n
                for j in range(n):
                    u = (j+.5)*module
                    bay = i in towers and j == 0
                    deck = n > 1 and j == n-1 and i not in (7, 26)
                    if bay:
                        w.box(self.trim, .394, u, floor+6.291, .812, module-.119, 12.582, 'lg_Bracken')
                        w.box(self.roof, .779, u, top+.436, 2.446, module+.724, .263, 'lg_Ink')
                        w.box(self.trim, .805, u, top+.277, 2.356, module+.589, .099, 'lg_Grain')
                    for level in range(4):
                        if (lobby or garage) and level == 0:
                            continue
                        bottom = floor+pitch*level
                        h = 2.22 if level == 3 or bay else 1.943
                        if deck and level:
                            self.gallery(w, u, bottom+.011, module-.187, 1.511, pitch)
                            h = 2.372
                        width = min(3.497, module-.433)
                        sill = bottom+(.115 if deck and level else .438 if bay else .617)
                        cut = self.window(w, .824 if bay else -.036, u, sill, width, h, 3, .785 if level == 3 else .297)
                        if not bay:
                            cuts.append(cut)
                        if level == 3:
                            w.box(self.trim, .133, u, bottom+.062, .372, module+.114, .135, TRIM)
                    if deck:
                        w.box(self.trim, .727, u, top-.044, 2.701, module+.416, .197, 'lg_Bracken')
            self.wall(w, top, floor+pitch*3-.107, cuts, gaps, 'lg_Grain')
        # Keep the lobby approach, parking descent and public route clear.
        self.retaining((-7.087, -1130.811), (-7.042, -1168.976), .562)
        self.retaining((-7.057, -1175.228), (-7.041, -1186.141), .626)
        self.retaining((-6.93, -1186.198), (54.731, -1186.155), .59)
        for j in range(6):
            x = -1.197+10.524*j
            self.tree(x, -1187.183, self.rng.uniform(5.378, 6.931), .131)
        for y in (-1133.621, -1146.931, -1160.74, -1181.43):
            self.tree(-11.405, y, 6.127, .117)
        self.walk('Clements Eagles', (-9.29, -1119.88), (-9.37, -1172.33))
        self.walk('Eagles drive return', (-9.37, -1172.33), (-9.40, -1188.79))
        self.walk('Eagles southern walk', (-9.4, -1188.79), (74.3, -1188.83))
        self.walk('Park western leg', (25.79, -1128.72), (25.99, -1152.15))
        self.walk('Park southern leg', (25.99, -1152.15), (48.13, -1151.95))

    def townhouse_roof(self, vertical, ridge, eave, end_cut):
        x1, x2, y1, y2 = bounds(self.ring)
        start, stop = (y1, y2) if vertical else (x1, x2)
        lo, hi = (x1, x2) if vertical else (y1, y2)
        centre = (lo+hi)*.5
        def pos(t, s, z):
            return (s, t, z) if vertical else (t, s, z)
        start -= .568
        stop += .597
        for side in (-1, 1):
            u = lo-.614 if side < 0 else hi+.611
            # The western eave of the southern East Mall block steps in
            # above the diagonal return of the park walk.
            corner = start+(end_cut if side < 0 else 0.)
            slope(self.roof, [pos(corner, u, eave), pos(stop, u, eave),
                             pos(stop, centre, ridge), pos(start, centre, ridge)], .171, 'lg_Bracken')
            self.trim.box(pos((corner+stop)/2, u, eave-.147),
                          (.179, stop-corner, .231) if vertical else (stop-corner, .179, .231), 'lg_Forest')
            for i in range(3, round(stop-start)-2, 5):
                self.trim.box(pos(start+i, centre+side*2.274, ridge-.89),
                              (.453, .388, .204), 'lg_Ink')
        for t, sign in ((start, -1), (stop, 1)):
            u = t+end_cut if sign < 0 else t
            q = [pos(u, lo-.334, eave-.227), pos(t, hi+.34, eave-.227), pos(t, centre, ridge-.063)]
            if (vertical and sign == 1) or (not vertical and sign == -1):
                q.reverse()
            patch(self.roof, q, 'lg_Shake')
        length = stop-start
        for j in range(max(2, round(length/12.5))):
            t = start+length*(j+.5)/max(2, round(length/12.5))
            s = centre+.814*(-1 if j%2 else 1)
            self.roof.box(pos(t, s, ridge-.122), (.864, .941, 2.28), 'lg_Shake')
            self.trim.box(pos(t, s, ridge+.994), (.994, 1.094, .169), INK)
            for k in (-.237, .237):
                self.trim.box(pos(t+k, s, ridge+1.272), (.136, .163, .391), 'lg_Ink')

    def townhouse(self, name, vertical, ridge, eave, doors, gables, decks):
        self.stats['blocks'][-1].update(name=name, ridge_m=ridge, eave_m=eave, doors=sum(doors.values()))
        self.townhouse_roof(vertical, ridge, eave, 6.107 if name == 'East Mall south' else 0.)
        # Retain the variation in the five roof profiles from the elevation grid.
        for i, w in enumerate(self.walls):
            mid, cuts, gaps = w.w*.5, [], []
            n = doors.get(i, 0)
            if i in gables:
                count = max(1, round(w.w/6.39))
                for j in range(count):
                    u = (j+.5)*w.w/count
                    high = ridge-(.176 if j%2 else .572)
                    self.gable(w, .243, u, w.w/count-.193, eave, high, 7.143,
                               'lg_Russet' if i%3 else 'lg_Forest')
                    if w.w/count > 3.326:
                        self.window(w, .27, u, eave+.184, 1.396, min(1.208, (high-eave)*.48), 2, 0.)
            for j in range(n):
                t = (j+.5)*w.w/n
                depth = -.617
                control = name == 'Logan Lane east' and i == 1
                if control:
                    depth, t = opening(w, self.entry)
                    self.stats['survey_recess_m'] = round(-depth, 5)
                z = self.ground(w.p(.473, t, 0).xy)+.092
                gaps.append(self.portal(w, depth, t, z, 1.459, 2.684, .067, True))
                slope(self.trim, [w.p(d, t+u, z+3.031-.352*d) for d, u in
                                  ((-.093, -1.141), (1.326, -1.141), (1.326, 1.141), (-.093, 1.141))],
                      .119, 'lg_Forest')
                for sign in (-1, 1):
                    v = t+.931*sign
                    bottom = self.ground(w.p(.92, v, 0.).xy)
                    w.box(self.trim, .92, v, (bottom+z+2.673)*.5, .138, .146,
                          z+2.917-bottom, 'lg_Forest')
                w.box(self.entrywork, .182, t+.769, z+2.117, .188, .144, .253, 'la_lamp')
                w.box(self.entrywork, .401, t, z-.106, 1.449, 1.725, .213, 'gr_Grey')
                if control:
                    self.address(w, .193, t-.892, z+1.677, '6226', .111)
                    self.walk('Logan Lane entrance', (95.842, -1057.236), (95.842, -1062.954), 1.497)
            if w.w > 2.356:
                # Place lower lights between porches, with coupled upper
                # windows under the gables and occasional garden balconies.
                q = max(1, round(w.w/3.336))
                for j in range(q):
                    t = (j+.5)*w.w/q
                    width = min(2.43, w.w/q-.466)
                    deck = i in decks
                    sill = eave-(2.567 if deck else 2.352)
                    if deck:
                        self.gallery(w, t, sill-.11, width+.303, 1.214, 2.575)
                    cuts.append(self.window(w, -.025, t, sill, width, 2.024 if deck else 1.818, 3, .773))
                    w.box(self.trim, .146, t, sill-.172, .228, width+.315, .116, 'lg_Forest')
                    if not any(a-width*.53 < t < b+width*.53 for a, b, _ in gaps):
                        z = self.ground(w.p(.295, t, 0.).xy)
                        h = max(1.088, eave-3.551-z)
                        bottom = z+.492
                        if h > 3.416:
                            cuts.append(self.window(w, -.021, t, z+.236, width-.196, 1.154, 2))
                            bottom = eave-5.624
                        cuts.append(self.window(w, -.018, t, bottom, width, min(1.911, eave-3.287-bottom), 3))
                if n and w.w > 3.638:
                    w.box(self.trim, .083, mid, eave-2.789, .232, w.w, .166, 'lg_Forest')
            low = min(self.ground(w.o.xy), self.ground(w.p(0., w.w, 0.).xy))
            band = min(eave-.392, low+(2.947 if i%4 else 1.116))
            self.wall(w, eave, band, cuts, gaps, 'lg_Shake' if i%5 else 'lg_Cinder')
        # Keep shingle triangles under the stepped gable edge distinct from
        # the serviceable roof surfaces, which remain collidable.
        for p in self.ring:
            if self.rng.random() < .136:
                z = self.ground(p)+.183
                self.rail.stem((*p, z), (*p, eave), .051, .051, 'lg_Forest', 9)

    def logan(self):
        # Preserve the loop order from the cleaned Phase 1 file. Select
        # the two 40-corner wings by their physical position.
        for ring in self.rings:
            self.wing(ring)
            x1, x2, y1, y2 = bounds(ring)
            if x1 > 75 and y1 < -1150:
                self.townhouse('East Mall south', True, 106.089, 102.063,
                               {i: 1 for i in (0, 12, 14, 16, 18, 20, 40, 42, 44, 46, 48)},
                               {12, 16, 28, 33, 42, 44, 48}, {14, 46})
            elif x1 > 75:
                self.townhouse('East Mall north', True, 106.654, 102.604,
                               {i: 1 for i in (10, 12, 14, 16, 18, 28, 30, 32, 34, 36, 38)},
                               {10, 14, 18, 30, 34, 38}, {12, 16, 32})
            elif x1 < 0:
                self.townhouse('Logan Lane west', False, 104.532, 100.994,
                               {3: 1, 9: 3, 11: 3, 13: 1, 15: 1},
                               {3, 9, 15, 25, 29, 33, 37}, {27, 31, 35})
            elif y1 > -1084:
                self.townhouse('Logan Lane east', False, 106.719, 102.574,
                               {i: 1 for i in (1, 3, 5, 7, 9, 11, 13, 15, 17, 29, 31, 33, 35, 37)},
                               {3, 7, 11, 15, 29, 33, 37}, {5, 9, 31, 35})
            else:
                self.townhouse('Park row', True, 106.113, 102.217,
                               {0: 1, 2: 2, 10: 1, 14: 1, 18: 1, 22: 1, 26: 1, 30: 1, 34: 1, 38: 1,
                                52: 1, 54: 1, 56: 1, 58: 1, 60: 1},
                               {0, 14, 22, 30, 38, 48, 54, 58}, {18, 26, 34, 56, 60})
        self.walk('Logan west pavement', (-9.76, -1057.12), (43.15, -1057.85))
        self.walk('Logan drive crossing', (43.15, -1057.85), (49.29, -1057.84))
        self.walk('Logan east pavement', (49.29, -1057.84), (100.47, -1057.15))
        self.walk('East Mall east residences', (100.47, -1057.15), (101.04, -1180.49))
        self.walk('Logan green east', (44.74, -1094.59), (44.81, -1141.14))
        self.walk('Logan green north', (-3.2, -1094.37), (44.74, -1094.59))
        # The garden-facing photos show a low stone wall, timber trellis,
        # narrow lawn benches and large white flower heads on the hedge.
        for x1, x2 in ((-1.586, 16.341), (21.406, 40.919)):
            line = Wall((x1, -1091.616), (x2, -1091.616))
            for j in range(ceil(line.w)):
                t = (j+.5)*line.w/ceil(line.w)
                z = self.ground(line.p(0, t, 0.).xy)
                line.box(self.body, 0., t, z+.145, .459, line.w/ceil(line.w), .513, 'gr_Grey')
                line.box(self.trim, 0., t, z+.453, .546, line.w/ceil(line.w)-.008, .119, 'gr_Mica')
            self.hedge((x1, -1090.689), (x2, -1090.689), .984, .418)
            for j in range(12):
                p = line.p(-.925, line.w*(j+.5)/12, 0.)
                p.z = self.ground(p.xy)+.769
                first = len(self.colors)
                self.spray(p, .417, 94)
                for k in range(first, len(self.colors), 16):
                    for v in range(4):
                        self.colors[k+v] = (.696, .638, .526)
        pergola = Wall((15.976, -1091.561), (21.811, -1091.561))
        z = self.ground(pergola.o.xy)
        for t in (.319, 5.522):
            ground = self.ground(pergola.p(0., t, 0.).xy)
            pergola.box(self.body, 0., t, (ground+z+2.576)*.5, .583, .572, z+2.964-ground, 'gr_Mica')
            for j in range(9):
                pergola.box(self.trim, 0., t, z+.147+j*.273, .597, .591, .254, 'gr_Grey')
        for d in (-.488, .488):
            pergola.box(self.trim, d, 2.916, z+2.614, .168, 6.792, .266, 'lg_Dark wood')
        for j in range(14):
            pergola.box(self.trim, 0., j*.491-.279, z+2.827, 2.432, .114, .181, 'lg_Forest')
        for x, y in ((4.194, -1096.132), (36.017, -1091.33), (42.128, -1116.167), (29.336, -1149.46)):
            bench = Wall((x, y), (x+1, y))
            z = self.ground((x, y))
            for sign in (-1, 1):
                bench.box(self.body, 0, sign*.736, z+.229, .488, .133, .624, 'gr_Grey')
            for j in range(5):
                bench.box(self.entrywork, (j-2)*.105, 0., z+.518, .084, 1.947, .066, 'la_oak')
            self.block('Park bench', bench, 0., 0., z+.238, .491, 1.916, .579)
        for x in (1.336, 12.525, 23.881, 35.231, 55.878, 66.592, 79.526, 89.34):
            self.tree(x, -1055.697, self.rng.uniform(5.961, 7.217), .118)
        for y in (-1073.94, -1085.311, -1097.172, -1109.365, -1121.168, -1135.524, -1149.242, -1162.711):
            self.tree(102.934, y, self.rng.uniform(6.173, 7.133), .121)


def build(scene):
    frame = scene.objects['EPSG 32610 · Garden frame']
    grade = Grade(scene)
    col = group(scene, '147 | Logan Lane and Clement’s Green', MODULE)
    col['sources'] = 'VBL10143 VBL10226. Hardscape 70 73 78 452 457. UBC Facilities, Logan Lane Strata, VanMar, Living in UBC.'
    records = json.loads((ROOT/'Build/Phase1/buildings.json').read_text(encoding='utf8'))
    palette()
    report = dict(cameras=VIEWS, walks=[])
    for code in SITES:
        record, = [r for r in records if r['code'] == code]
        house = Housing(frame, grade, col, record)
        if code == 'CLEM':
            house.clements()
        else:
            house.logan()
        house.emit()
        report[code] = house.stats
        report['walks'].extend(house.walks)
    for name, eye, target, lens in [
            ('ClementsEntry', (-20.163, -1180.317), (-2.311, -1170.231, 97.177), 21.931),
            ('ClementsPark', (33.446, -1131.917), (24.548, -1160.873, 98.387), 22.741),
            ('LoganCourt', (24.884, -1109.711), (18.141, -1080.724, 98.612), 22.119),
            ('LoganEast', (111.237, -1071.846), (89.439, -1097.218, 98.713), 24.407)]:
        camera(col, name, (*eye, house.ground(eye)+1.641), target, lens).parent = frame
    bpy.context.view_layer.update()
    return report
