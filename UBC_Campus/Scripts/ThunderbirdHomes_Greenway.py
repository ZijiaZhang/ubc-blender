"""Hawthorn Green and Reflections exterior studies. Garden metres, absolute Z.

The common frames, gables, planting and signs use the Larkin Drive library.
See Documentation/Research/ThunderbirdHomes_Greenway.md for calibration.
"""
from math import ceil
import json
import random

import bpy
from mathutils import Vector
from Campus_Access import group, Grade, camera
from Mall_Residence import Wall
from Maquette import Form
import Garden_Materials as gm
from ThunderbirdHomes_Larkin import (Exterior, SCANS as PREV_SCANS, ROOT, TRIM, INK,
                                     SLATE, ROOF, slope, opening, panel, patch)


MODULE = 'GreenwayMall'
VIEWS = ['HawthornGreen', 'GreenTerraces', 'EaglesBridge', 'ReflectionsMall']
SITES = {'HAWT': ('VBL10144', (-136.20539, -1066.79802), 46),
         'REFL': ('VBL10148', (-32.62274, -1123.74874), 132)}
TINTS = {
    'Mica': [1.014, 1.029, 1.002], 'Grey': [.787, .849, .852],
    'Pitch': [.346, .284, .238], 'Walnut': [.59, .431, .297],
    'Cream': [1.681, 1.519, 1.194], 'Pale': [1.474, 1.489, 1.484],
    'Clay paver': [.668, .449, .378], 'Sand paver': [.706, .575, .491],
    'Edge paver': [1.369, 1.202, .997]}
SCANS = {**PREV_SCANS, **{'Greenway | '+k: ('Architecture/concrete_wall_007_base.jpg', tint)
                          for k, tint in TINTS.items()}}


def palette():
    for key in TINTS:
        mat = bpy.data.materials['Garden | Coping'].copy()
        mat.name = 'Greenway | '+key
        node = next(n for n in mat.node_tree.nodes if n.type == 'MIX_RGB'
                    and n.blend_type == 'MULTIPLY' and not n.inputs[2].is_linked)
        node.inputs[2].default_value = (*TINTS[key], 1.)
        gm.materials['gr_'+key], gm.meters['gr_'+key] = mat, 2.47
    for label in PREV_SCANS:
        k = 'la_'+label.split(' | ')[1]
        gm.materials[k], gm.meters[k] = bpy.data.materials[label], 2.26
    keys = {'seal': 'Street | Black gasket', 'lamp': 'Barber | Opal',
            'metal': 'Garden | Aluminium', 'shade': 'IBLC | Blind',
            'oak': 'Garden | Cedar', 'paint': 'Campus skin | White'}
    keys.update({'glass'+str(j): 'Street | Reflected daylight '+str(j) for j in range(5)})
    for key, label in keys.items():
        gm.materials['la_'+key], gm.meters['la_'+key] = bpy.data.materials[label], 1.41


class Frontage(Exterior):
    def __init__(self, scene, col, frame, grade, record):
        self.col, self.frame, self.grade = col, frame, grade
        world = frame.matrix_world.copy()
        inv = world.inverted()
        self.ground = lambda p: grade(*(world @ Vector((*p, 0.))).xy)
        self.code = code = record['code']
        uid, self.entry, count = SITES[code]
        src, = [o for o in scene.objects if o.name.startswith('BLD_'+code+'_')]
        assert src['uid'] == uid and record['attributes']['uid'] == uid
        pts = [inv @ Vector(p) for p in record['vertices']]
        original = [inv @ src.matrix_world @ v.co for v in src.data.vertices]
        delta = max(min((p-q).length for q in original) for p in pts)
        assert delta < .002
        edges = {a: b for a, b, c in record['faces'] if pts[a].z == pts[b].z < pts[c].z}
        k = next(iter(edges))
        self.ring = []
        while k in edges:
            self.ring.append(pts[k].xy.copy())
            k = edges.pop(k)
        assert not edges and len(self.ring) == count
        self.walls = [Wall(a, b) for a, b in zip(self.ring, self.ring[1:]+self.ring[:1])]
        self.base = self.ground(self.entry)+.028
        self.toe = min(self.ground(p) for p in self.ring)-.496
        self.stats = dict(uid=uid, max_xyz_m=round(delta, 6), entry=[*self.entry, round(self.base, 4)],
                          reference_top_m=round(max(p.z for p in pts), 4),
                          windows=0, doors=0, bricks=0, balconies=0, gables=0)
        self.rng = random.Random(int(uid[3:]))
        self.body, self.skin, self.brick, self.roof = Form(), Form(), Form(), Form()
        self.glazing, self.trim, self.rail, self.entrywork = Form(), Form(), Form(), Form()
        self.paths, self.walks = Form(), []
        self.leaves, self.faces, self.colors = [], [], []

    def flight(self, w, t, d, u, z, top, width, name):
        # Top and bottom landings are horizontal. The visual noses sit
        # directly over the continuous, upward-facing collision ramp.
        rise = top-z
        n = max(2, round(rise/.153))
        depth = (d-u)/n
        assert 0 < rise/n < .192 and depth > .178, (name, rise, depth)
        r = width*.5
        patch(self.paths, [w.p(x, t+y, h) for x, y, h in (
            (u, -r, top), (d, -r, z), (d, r, z), (u, r, top))], 'la_Paver')
        for j in range(n):
            a = d-depth*(j+1)
            h = z+rise*(j+1)/n
            w.box(self.entrywork, a+depth*.5, t, h-.21, depth-.004, width+.015, .417, 'gr_Grey')
            w.box(self.entrywork, a+depth-.011, t, h-.026, .063, width+.048, .052, 'gr_Pale')
        for side in (-1, 1):
            v = t+r*side
            for x, h in ((u, top), (d, z)):
                w.rod(self.rail, x, v, h-.144, x, v, h+.923, .034, INK)
            w.rod(self.rail, u, v, top+.942, d+.167, v, z+.899, .029, INK)
            if self.code == 'HAWT':
                # Brick stair cheeks with a sloping stone coping.
                for x, h in ((u, top), (d, z)):
                    w.box(self.trim, x, v, h+.337, .258, .208, .879, 'la_Hearth')
                slope(self.trim, [w.p(x, v+y, h) for x, y, h in (
                    (u, -.138, top+.779), (d, -.138, z+.779),
                    (d, .138, z+.779), (u, .138, top+.779))], .093, 'gr_Cream')
                for j in range(n):
                    a = d-depth*(j+.5)
                    h = z+rise*(j+.5)/n+.737
                    w.box(self.trim, a, v, (h+z-.47)*.5, depth+.009, .215, h-z+.47, 'la_Hearth')
            else:
                for j in range(n):
                    x = u+(j+.5)*depth
                    h = top-rise*(j+.5)/n
                    w.rod(self.rail, x, v, h-.044, x, v, h+.913, .013, INK)
            # Divide the stop for each rail to avoid crossing a sloped walk
            # with a single deep box near the top landing.
            for j in range(3):
                x = u+(j+.5)*(d-u)/3
                h = top-rise*(j+.5)/3
                self.block('Rail', w, x, v, h+.426, (d-u)/3+.053, .101, 1.278)
        self.stats.setdefault('flights', []).append([name, n, round(rise/n, 4), round(depth, 4)])

    def address_rail(self, w, d, t, z, height=1.118, width=.533):
        w.box(self.entrywork, d, t, z+height*.463, width, width, height+.198, 'gr_Grey')
        for j in range(max(1, round(height/.309))):
            w.box(self.entrywork, d, t, z+.139+j*.298, width+.042, width+.042, .284,
                  self.rng.choice(['gr_Grey', 'gr_Mica']))
        w.box(self.trim, d, t, z+height, width+.147, width+.147, .123, 'gr_Pale')
        self.block('Masonry gatepost', w, d, t, z+height*.46, width+.026, width+.026, height+.116)

    def hawthorn(self):
        assert (self.ring[4]-Vector((-131.24, -1064.24))).length < .016
        ridge_y = -1073.112
        # The eastern homes sit almost two metres above the western pair.
        bands = [(-182.638, -172.208, 96.877), (-172.208, -162.491, 97.354),
                 (-162.491, -143.026, 98.191), (-143.026, -129.484, 98.69)]
        def peak(x):
            return next((h for a, b, h in bands if a-.03 <= x <= b+.03), 96.877)
        self.stats['ridge_steps_m'] = [h for _, _, h in bands]
        for a, b, h in bands:
            for y, eave in ((-1063.815, h-3.741), (-1083.551, h-4.361)):
                slope(self.roof, [(a, y, eave), (b, y, eave), (b, ridge_y, h), (a, ridge_y, h)])
                self.trim.box(((a+b)*.5, y, eave-.103), (b-a, .123, .198), ROOF)
            for t, s in ((a, 1), (b, -1)):
                patch(self.roof, [(t, ridge_y+s*9.812, h-4.568), (t, ridge_y, h-.068),
                                  (t, ridge_y-s*9.812, h-4.568)], 'la_Hearth')
            for j in range(round((b-a)/3.91)):
                self.trim.box((a+1.99+j*3.826, -1071.071, h-.822), (.468, .424, .245), INK)
        for x in (-176.036, -166.181, -156.43, -146.906, -137.112):
            z = peak(x)
            self.roof.box((x, -1077.02, z-.626), (.875, 1.154, 2.682), 'gr_Cream')
            self.trim.box((x, -1077.02, z+.748), (.99, 1.229, .139), ROOF)
            for s in (-.278, .278):
                self.trim.box((x, -1077.02+s, z+.989), (.297, .279, .422), INK)
        # The path and door at 6318 are surveyed. The remaining nine
        # entrances follow the cadence of the photographed pairs.
        doors = {4: [None], 6: [2.086, 6.333], 8: [3.126, 8.613], 10: [4.05],
                 12: [1.874, 5.995], 16: [2.111, 6.281]}
        marker = 0
        for i, w in enumerate(self.walls):
            gaps, cuts = [], []
            x = w.p(0, w.w*.5, 0).x
            eave = peak(x)-3.652
            if i in doors:
                for t in doors[i]:
                    marker += 1
                    if t is None:
                        recess, t = opening(w, self.entry)
                        self.stats['recess_m'] = round(-recess, 5)
                    else:
                        recess = -1.147
                    d = -w.o.y-1060.66
                    lo = self.ground(w.p(d, t, 0).xy)+.026
                    top = max(lo+1.174, eave-5.868)
                    top = min(top, lo+1.877)
                    gaps.append(self.portal(w, recess, t, top, 1.798, 2.635, .094, True))
                    self.flight(w, t, d, -.116, lo, top, 1.639, 'Hawthorn '+str(marker))
                    w.box(self.paths, (recess-.116)*.5, t, top-.132, -recess-.102, 1.616, .264, 'gr_Grey')
                    w.box(self.entrywork, .226, t, top+2.726, .936, 2.337, .179, 'gr_Cream')
                    w.box(self.entrywork, .273, t+.725, top+2.449, .167, .182, .339, 'la_lamp')
                    cuts.append(self.window(w, -.021, t, eave-2.248, 1.018, 1.644, 2, .6))
                    if marker == 1:
                        self.walk('Hawthorn 6318 approach', (-127.41, -1059.48),
                                  (self.entry[0], -1059.531))
                        a, b = (self.entry[0], -1059.531), tuple(w.p(recess+.757, t, 0.).xy)
                        self.walks.append(['Hawthorn 6318 stairs', *a, *b, 0., round(self.ground(a), 4), round(top, 4)])
                        w.box(self.entrywork, d+.111, t+1.031, lo+.547, .448, .413, 1.356, 'la_Hearth')
                        w.box(self.entrywork, d+.111, t+1.031, lo+1.234, .532, .526, .097, 'gr_Cream')
                        w.box(self.entrywork, d+.342, t+1.031, lo+.931, .047, .351, .224, 'gr_Pale')
                        self.address(w, d+.369, t+1.031, lo+.936, '6318', .115)
                free = 0.
                for a, b, z in sorted(gaps)+[(w.w, w.w, 0.)]:
                    if a-free > 1.677:
                        t = (a+free)*.5
                        span = min(2.78, a-free-.318)
                        w.box(self.trim, .338, t, eave-2.917, .709, span+.221, 5.944, 'gr_Cream')
                        for j in range(2):
                            self.window(w, .683, t, eave-5.457+j*2.946, span-.121, 2.046, 3, .465)
                        for k in range(4):
                            w.box(self.trim, .702, t, eave-3.283+k*.167, .049, span+.158, .018, 'gr_Pale')
                        z0 = self.ground(w.p(.32, t, 0).xy)+.167
                        if eave-6.21-z0 > .47:
                            cuts.append(self.window(w, -.025, t, z0, span-.294, eave-6.21-z0, 2))
                    free = b
                self.gable(w, .711, w.w*.5, w.w-.073, eave-.132, peak(x)-.369, 8.241,
                           'gr_Cream' if i in (4, 10) else 'la_Hearth')
            elif w.w > 2.35:
                rear = 20 <= i <= 44
                n = max(1, round(w.w/3.619))
                if rear and i in (24, 30, 34, 38, 44):
                    self.gable(w, .362, w.w*.5, w.w-.167, eave-.151, peak(x)-.732, 6.981, 'la_Hearth')
                if i in (3, 17):
                    self.gable(w, .121, w.w*.5, w.w-.096, eave-.169, peak(x)-.336, 6.148, 'gr_Cream')
                for j in range(n):
                    width = min(2.536, w.w/n-.648)
                    t = (j+.5)*w.w/n
                    for k in range(2):
                        cuts.append(self.window(w, -.021, t, eave-5.458+2.941*k, width, 1.977, 3, .627))
                    base = self.ground(w.p(.112, t, 0.).xy)+.227
                    if eave-6.144-base > .47:
                        cuts.append(self.window(w, -.017, t, base, width-.182, eave-6.144-base, 2))
                    if rear and i in (28, 32, 36, 40, 44):
                        self.balcony(w, t, eave-5.611, width+.139, 1.217)
                    elif rear and i in (24, 30, 34, 38):
                        w.box(self.trim, 1.057, t, eave-3.176, 2.331, width+.554, .137, ROOF)
                        for side in (-1, 1):
                            u = t+side*(width*.5+.157)
                            z = self.ground(w.p(1.944, u, 0.).xy)
                            w.box(self.trim, 1.944, u, (eave-3.197+z)*.5, .153, .153, eave-2.861-z, 'gr_Cream')
            self.wall(w, eave, eave if i <= 19 else eave-5.869, cuts, gaps, 'gr_Cream')
        self.walk('Hawthorn Green sidewalk', (-185.76, -1059.75), (-127.41, -1059.48))
        self.walk('Hawthorn to Azalea', (-185.76, -1059.75), (-199.93, -1059.85))
        self.walk('Hawthorn to Gardenia', (-127.41, -1059.48), (-127.39, -1042.136))
        self.walk('Hawthorn Larkin return', (-127.41, -1059.48), (-127.65, -1081.99))
        self.walk('Hawthorn west path', (-185.76, -1059.75), (-185.804, -1085.976))
        for a, b in zip([-181.731, -180.484, -176.333, -170.629, -166.508, -161.862, -154.704,
                         -149.216, -144.302, -140.056], [-180.484, -176.333, -170.629, -166.508,
                         -161.862, -154.704, -149.216, -144.302, -140.056, -136.205]):
            if b-a > 2.832:
                self.hedge((a+1.411, -1061.194), (b-1.425, -1061.194), .938, .374)
        for x, y in [(-180.726, -1058.046), (-171.587, -1058.084), (-162.811, -1058.041),
                     (-152.174, -1058.084), (-141.779, -1058.128), (-133.247, -1058.201)]:
            self.tree(x, y, self.rng.uniform(5.211, 6.342), .132)
        # The south patios are raised above the park. Narrow hedges and
        # masonry returns enclose each one without crossing the public paths.
        for i in range(5):
            x = -177.11+i*9.18
            y = -1088.286+.227*i
            self.hedge((x, y), (x+7.516, y), 1.126, .443)
            for t in (.191, 7.293):
                w = Wall((x+t, y), (x+t, y+1))
                z = self.ground(w.o.xy)
                self.address_rail(w, 0, 0, z, 1.117, .511)
            self.tree(x+4.373, y-.977, self.rng.uniform(4.769, 6.381), .116, i == 3)

    def terrace(self, w, u, base, span, stairs=False):
        width = span-.737
        for j in range(3):
            z = base+j*3.086
            if j or not stairs:
                self.balcony(w, u, z+.038, width, 1.486)
            else:
                w.box(self.body, .732, u, z-.096, 1.461, width, .244, 'gr_Grey')
                for sign in (-1, 1):
                    t = u+sign*(width*.25+.583)
                    w.box(self.rail, 1.433, t, z+.952, .073, width*.5-1.164, .069, INK)
                    for i in range(19):
                        w.box(self.rail, 1.433, t+(i/18-.5)*(width*.5-1.164), z+.474,
                              .026, .027, .937, INK)
        w.box(self.trim, .968, u, base+9.064, 2.291, width+.727, .213, 'gr_Pale')
        w.box(self.trim, .946, u, base+9.213, 2.391, width+.785, .091, ROOF)
        for side in (-1, 1):
            t = u+side*(width*.5-.216)
            z = self.ground(w.p(1.462, t, 0).xy)
            cap = base+3.353
            w.box(self.body, 1.483, t, (cap+z)*.5-.207, .641, .683, cap-z+.414, 'gr_Grey')
            for k in range(int((cap-z)/.264)):
                w.box(self.brick, 1.483, t, cap-.137-.264*k, .676, .711, .247,
                      self.rng.choice(['gr_Mica', 'gr_Grey', 'gr_Pale']))
            w.box(self.trim, 1.473, t, cap+.039, .838, .841, .122, 'gr_Pale')
            for dt in (-.181, .181):
                w.box(self.trim, 1.484, t+dt, cap+2.795, .421, .147, 5.688, 'gr_Pale')

    def bridge(self, w):
        # The covered outdoor lobby opens at both ends. The eastern gates
        # stand open in the reference. A transom and boarded walk sit above.
        d, u = opening(w, self.entry)
        self.stats['recess_m'] = round(-d, 6)
        self.stats['doors'] = 1
        assert -2.57 < d < -2.56
        z = self.base
        self.walk('Reflections gate', (-25.39, -1123.83), (-32.6227, -1123.7487), 2.391)
        self.walk('Reflections underpass', (-32.6227, -1123.7487), (-46.786, -1123.488), 2.458)
        for side in (-1, 1):
            # Matching stone address posts with inset dark plaques.
            t = u+side*1.717
            gate_z = self.ground(w.p(2.755, t, 0.).xy)
            self.address_rail(w, 2.755, t, gate_z, 1.357, .758)
            w.box(self.entrywork, 3.176, t, gate_z+.961, .064, .659, .252, INK)
            caption = '6279' if side < 0 else 'REFLECTIONS'
            # The lettering catches the skylight from the white stone cap.
            self.address(w, 3.212, t, gate_z+.949, caption, .137 if side < 0 else .065)
            self.col.objects[self.code+' | '+caption].data.materials[0] = gm.materials[TRIM]
            for h in (.067, 1.159):
                w.box(self.rail, 2.012, u+1.321*side, gate_z+h, 1.261, .043, .043, INK)
            for j in range(10):
                w.box(self.rail, 1.384+j*.133, u+1.321*side, gate_z+.647, .018, .022, 1.245, INK)
            self.block('Open gate leaf', w, 2.009, u+1.322*side, gate_z+.618, 1.263, .051, 1.241)
            # Planters and stone perimeter return outside the walking line.
            for r, h in ((.458, .677), (.498, .799)):
                self.trim.stem(w.p(2.71, u+side*2.814, gate_z+h-.174),
                               w.p(2.71, u+side*2.814, gate_z+h), r-.066, r, 'gr_Pitch', 16)
            self.trim.stem(w.p(2.71, u+side*2.814, gate_z-.064),
                           w.p(2.71, u+side*2.814, gate_z+.64), .284, .414, 'gr_Pitch', 16)
            self.spray(w.p(2.71, u+side*2.814, gate_z+.866), .405, 163)
            self.block('Entry planter', w, 2.71, u+side*2.814, gate_z+.376, .824, .824, .807)
            for r in (.8, -3.3, -7.55, -11.45):
                t = u+side*1.994
                ground = self.ground(w.p(r, t, 0.).xy)
                self.address_rail(w, r, t, ground, 2.148, .679)
                for dt in (-.142, .142):
                    w.box(self.trim, r, t+dt, z+2.663, .207, .136, 1.566, TRIM)
            w.box(self.trim, -5.437, u+side*2.052, z+3.288, 14.298, .188, .255, 'gr_Pale')
        for i in range(9):
            w.box(self.trim, 1.212-i*1.586, u, z+3.305, .188, 4.304, .191, 'gr_Pale')
            if i%2 == 1:
                w.box(self.entrywork, 1.212-i*1.586, u, z+3.136, .517, .583, .132, 'la_lamp')
        w.box(self.roof, -5.416, u, z+3.569, 14.543, 5.796, .177, 'gr_Pale')
        w.box(self.roof, -5.407, u, z+3.694, 14.776, 5.939, .086, ROOF)
        # Glazed bridge set back from the entrance hood. The short west end
        # of the bridge faces the Greenway across the landscaped court.
        w.box(self.body, -6.419, u+.136, z+7.584, 9.331, 6.819, 7.807, 'gr_Walnut')
        for side in (-1, 1):
            wall = Wall(w.p(-6.419+side*4.666, u+.136, 0).xy,
                        w.p(-6.419+side*4.666, u+.136+side, 0).xy)
            for i in range(3):
                self.window(wall, -.031, 0, z+4.017+i*2.611, 4.928, 1.782, 6, .774)
                wall.box(self.trim, .081, 0, z+3.798+i*2.611, .193, 6.974, .18, 'gr_Pale')
        w.box(self.roof, -6.419, u+.136, z+11.686, 10.889, 7.824, .304, 'gr_Pale')
        w.box(self.roof, -6.419, u+.136, z+11.864, 10.984, 7.92, .106, ROOF)

    def reflections(self):
        assert (self.ring[104]-Vector((-30.06, -1126.42))).length < .021
        floor = 92.687
        cornice = floor+9.308
        # Main roofs have a shallow hip and a recessed fourth tier. Outer
        # corners rise through the cornice as glazed lanterns.
        self.stats.update(cornice_m=cornice, ridge_m=106.892)
        for a, b in [(-1181.269, -1126.527), (-1119.546, -1067.54)]:
            length = b-a
            x = -43.968
            y = (a+b)*.5
            self.roof.box((x, y, cornice+.021), (20.151, length, .239), 'gr_Grey')
            self.body.box((x, y, cornice+1.487), (15.273, length, 3.033), 'gr_Cream')
            for side in (-1, 1):
                wall = Wall((x+side*7.642, y-side*length/2), (x+side*7.642, y+side*length/2))
                n = round(length/4.617)
                for j in range(n):
                    self.window(wall, -.002, wall.w*(j+.5)/n, cornice+.435, 3.279, 2.139, 4, .776)
                edge = x+side*9.023
                slope(self.roof, [(edge, a-.908, 105.12), (edge, b+.908, 105.12),
                                  (x, b-6.933, 106.892), (x, a+6.933, 106.892)])
                self.trim.box((edge, y, 105.019), (.158, length+1.918, .266), 'gr_Pale')
            for end, offset in ((a-.908, a+6.933), (b+.908, b-6.933)):
                slope(self.roof, [(x-9.023, end, 105.12), (x+9.023, end, 105.12), (x, offset, 106.892)])
        self.bridge(self.walls[104])
        # Close the two exposed returns behind the colonnade while keeping
        # the passage clear from the Eagles Drive gate into the garden.
        for a, b in ((self.ring[36], self.ring[106]), (self.ring[103], self.ring[37])):
            end = Wall(a, b)
            panel(self.body, end, 0., 0., end.w, self.toe, cornice, 'gr_Walnut')
            for i in range(3):
                self.window(end, 0., end.w*(i+.5)/3., floor+.357, 2.263, 2.192, 3)
        for i, w in enumerate(self.walls):
            # The GIS perimeter includes the connector. Keep its lower
            # passage open and terminate both wings against the stone piers.
            if i in (36, 103, 104, 105):
                continue
            cuts, gaps = [], []
            garage = i == 84
            tower = i in (5, 10, 22, 34, 44, 54, 66, 71, 79, 88, 98, 110, 114, 122)
            deck = i in (5, 14, 18, 30, 34, 44, 58, 62, 71, 79, 88, 94, 96, 110, 118, 122)
            if garage:
                t = w.w*.5
                z = self.ground(w.p(.163, t, 0).xy)
                gaps.append((t-2.931, t+2.931, z+2.849))
                w.box(self.body, -1.214, t, z+1.247, .131, 6.021, 3.258, INK)
                for u in (t-2.931, t+2.931):
                    w.box(self.body, -.525, u, z+1.214, 1.638, .127, 3.404, 'gr_Grey')
                for j in range(17):
                    w.box(self.trim, -1.128, t, z+.104+j*.158, .061, 5.774, .128, SLATE)
                w.box(self.roof, -.131, t, z+2.791, 2.617, 6.333, .218, 'gr_Pale')
            if tower:
                w.box(self.roof, -2.647, w.w*.5, cornice+1.46, 6.089, w.w, 3.121, 'gr_Cream')
                w.box(self.roof, -2.661, w.w*.5, 105.018, 8.493, w.w+1.906, .228, 'gr_Pale')
                w.box(self.roof, -2.661, w.w*.5, 105.183, 8.557, w.w+1.965, .129, ROOF)
                self.window(w, .409, w.w*.5, cornice+.386, w.w-.927, 2.143, round(w.w/1.163), .773)
            if w.w > 2.001:
                n = max(1, round(w.w/3.679))
                span = w.w/n
                for j in range(n):
                    t = (j+.5)*span
                    for k in range(3):
                        if garage and k == 0:
                            continue
                        sill = floor+k*3.086+(.182 if deck else .632)
                        cuts.append(self.window(w, -.024, t, sill, min(2.687, span-.667),
                                                2.194 if deck else 1.865, 3 if span > 3 else 2, .769))
                if deck:
                    self.terrace(w, w.w*.5, floor, w.w, stairs=i == 71)
                # Vary the two horizontal siding tones, preserving the
                # characteristic white mullions and cornice moulding.
                if not garage:
                    w.box(self.trim, .121, w.w*.5, floor-.109, .257, w.w+.125, .218, 'gr_Pale')
                if w.w > 5.:
                    w.rod(self.trim, .16, .162, floor-.21, .16, .162, cornice, .047, 'gr_Pitch')
            for side in (0., w.w):
                w.box(self.trim, .116, side, floor+4.635, .226, .161, 9.294, 'gr_Pale')
            # Keep wing ends closed on both sides of the outdoor lobby.
            base = min(self.ground(w.o.xy), self.ground(w.p(0, w.w, 0.).xy))
            left = 0.
            for a, b, high in gaps+[(w.w, w.w, self.toe)]:
                panel(self.body, w, 0., left, a, self.toe, cornice, 'gr_Grey')
                panel(self.body, w, 0., a, b, high, cornice, 'gr_Grey')
                left = b
                cuts.append((a, b, self.toe, high))
            for j in range(max(0, int((floor-base)/.316)) if not garage else 0):
                low = base+j*.316
                panel(self.brick, w, .112, 0., w.w, low, low+.302, 'gr_Mica' if j%3 else 'gr_Grey')
            self.surface(w, 0., w.w, floor-.103, cornice, 'gr_Walnut' if i%3 else 'gr_Cream', cuts)
            for z, depth, height in ((cornice-.173, .354, .174), (cornice, .546, .225)):
                w.box(self.trim, .113, w.w*.5, z, depth, w.w+.214, height, 'gr_Pale')
            if w.w > 1.9:
                w.box(self.roof, -1.746, w.w*.5, cornice+.036, 4.042, w.w+.116, .141, 'gr_Grey')
        # The southwest entry steps connect the raised terrace to planted
        # ground east of Main Mall Greenway. Both ends stay in loaded tiles.
        w = self.walls[71]
        t = w.w*.5
        low = self.ground(w.p(6.767, t, 0).xy)+.021
        self.flight(w, t, 6.767, 1.427, low, floor+.026, 2.119, 'South terrace')
        self.walk('Eagles north', (-25.54, -1074.46), (-25.39, -1123.83))
        self.walk('Eagles south', (-25.39, -1123.83), (-25.18, -1196.85))
        self.walk('Main Mall north', (-67.87, -1061.11), (-68.03, -1125.32))
        self.walk('Main Mall south', (-68.03, -1125.32), (-68.18, -1181.88))
        self.greenway()

    def greenway(self):
        # The path is a 4 m-wide strip of pedestrian paving. Use a single
        # painted course width inside two light curbs, with regular crossbands.
        w = Wall((-68.18, -1181.88), (-67.87, -1061.11))
        n = round(w.w/.259)
        self.stats['pavers'] = 0
        for i in range(n):
            y = i*w.w/n
            d = -1.974
            j = 0
            while d < 1.968:
                stripe = i%19 in (0, 1)
                if j == 0 or d >= 1.731:
                    width = .236
                else:
                    width = min(1.738-d, .169 if i%2 and j == 1 else .334)
                tile = 'gr_Edge paver' if not j or d >= 1.731 or stripe else self.rng.choice(
                       ('gr_Clay paver', 'gr_Sand paver', 'gr_Sand paver'))
                pts = []
                for side, end in [(0, 0), (1, 0), (1, 1), (0, 1)]:
                    p = w.p(d+.004+side*(width-.008), y+.004+end*(w.w/n-.008), 0.)
                    p.z = self.ground(p.xy)+.014
                    pts.append(p)
                patch(self.entrywork, pts, tile)
                self.stats['pavers'] += 1
                d += width
                j += 1
        for x, sign in [(-64.524, 1), (-71.69, -1)]:
            for i in range(12):
                y = -1066.54-i*9.732+sign*.874
                self.tree(x+self.rng.uniform(-.204, .242), y, self.rng.uniform(5.478, 7.972), .127)
        for i in range(6):
            x, y = -65.21, -1072.028-i*20.46
            z = self.ground((x, y))
            post = Wall((x, y), (x, y+1))
            post.rod(self.rail, 0, 0, z-.101, 0, 0, z+.466, .121, INK, 12)
            post.rod(self.rail, 0, 0, z+.358, 0, 0, z+3.271, .062, INK, 10)
            for low, high, r1, r2, mat in [(3.139, 3.266, .088, .21, INK),
                                         (3.266, 3.414, .191, .244, 'la_lamp'),
                                         (3.414, 3.539, .244, .189, 'la_lamp'),
                                         (3.539, 3.667, .248, .067, INK)]:
                self.rail.stem((x, y, z+low), (x, y, z+high), r1, r2, mat, 14)
            self.block('Globe lamp', post, 0, 0, z+.983, .203, .207, 2.336)
        for x, y in [(-23.371, -1085.322), (-23.298, -1099.418), (-23.408, -1114.716),
                     (-23.488, -1131.161), (-23.425, -1147.861), (-23.302, -1163.073)]:
            self.tree(x, y, 6.187, .118, True)
        # Retaining walls against the lowered western frontage. Break them
        # at the gap between the wings rather than sealing the covered walk.
        for a, b in ((-1182.382, -1168.352), (-1168.325, -1149.277),
                     (-1149.258, -1125.873), (-1120.246, -1095.491), (-1095.467, -1063.391)):
            w = Wall((-60.24, b), (-60.24, a))
            n = ceil(w.w/.965)
            for j in range(n):
                t = (j+.5)*w.w/n
                z = self.ground(w.p(.1, t, 0.).xy)
                h = max(.639, min(1.413, 91.497-z))
                w.box(self.body, 0., t, z+h*.5-.316, .409, w.w/n, h+.632, 'gr_Grey')
                for k in range(4):
                    w.box(self.brick, .219, t, z+(k+.5)*h/4, .073, w.w/n-.012,
                          h/4-.011, self.rng.choice(['gr_Grey', 'gr_Mica']))
                w.box(self.trim, .027, t, z+h+.039, .625, w.w/n-.007, .123, 'gr_Pale')


def build(scene):
    assert scene.unit_settings.scale_length == 1.
    frame = scene.objects['EPSG 32610 · Garden frame']
    tin = Grade(scene)
    col = group(scene, '135 | Hawthorn Green and Reflections · Main Mall Greenway', MODULE)
    col['sources'] = 'VBL10144 VBL10148, UBC hardscape 435/458/58, entrance markers, HRDEM, Integra Architecture'
    palette()
    records = json.loads((ROOT/'Build/Phase1/buildings.json').read_text(encoding='utf8'))
    report = dict(cameras=VIEWS, walks=[])
    for code in SITES:
        rec, = [r for r in records if r['code'] == code]
        house = Frontage(scene, col, frame, tin, rec)
        if code == 'HAWT':
            house.hawthorn()
        else:
            house.reflections()
        house.emit()
        report[code] = house.stats
        report['walks'].extend(house.walks)
    for label, eye, target, lens in [
            ('HawthornGreen', (-124.209, -1049.316), (-143.462, -1064.661, 91.749), 21.168),
            ('GreenTerraces', (-156.767, -1106.817), (-161.724, -1082.336, 92.587), 22.608),
            ('EaglesBridge', (-16.278, -1124.628), (-32.942, -1123.421, 96.927), 20.414),
            ('ReflectionsMall', (-69.331, -1142.129), (-56.084, -1163.311, 96.104), 21.731)]:
        camera(col, label, (*eye, house.ground(eye)+1.656), target, lens).parent = frame
    bpy.context.view_layer.update()
    return report
