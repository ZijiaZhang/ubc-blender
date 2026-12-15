"""Totem Park Commonsblock, paired courts and 2011 West Mall infill.

Garden frame metres. Exterior architecture only. Sources, address controls
and estimated roof levels in Documentation/Research/ThunderbirdHomes_Totem.md.
"""
from pathlib import Path
import json
import random
from math import ceil
import bpy
from mathutils import Vector
from mathutils.geometry import tessellate_polygon
from Maquette import Form
from Campus_Access import Grade, group, camera
from Mall_Residence import Wall
import Garden_Materials as gm
from ThunderbirdHomes_Larkin import Exterior, panel, opening, TRIM, ROOF, INK
from ThunderbirdHomes_Logan import SCANS as PREVIOUS


ROOT = Path(__file__).resolve().parents[1]
MODULE = 'TotemMall'
VIEWS = ['TotemCommons', 'TotemCourt', 'WestMallInfill', 'TotemCorner']
SITES = {'TPR1': ('VBL10231', (-440.92099, -955.318)),
         'TPR3': ('VBL10127', (-323.86560, -834.18462)),
         'TPR4': ('VBL10016', (-284.82861, -889.63544)),
         'TPR5': ('VBL10128', (-285.97431, -907.77924))}
FINISH = {'Buff': [1.512, 1.189, .659], 'Straw': [1.431, 1.068, .564],
          'Marl': [1.379, 1.125, .637], 'Ash': [1.374, 1.203, .811],
          'Matt': [.427, .493, .534], 'Moss': [.228, .469, .096],
          'Satin': [1.179, 1.182, 1.176], 'Steel': [.272, .296, .308],
          'Graphite': [.153, .149, .172], 'Silt': [.294, .262, .215]}
SCANS = {**PREVIOUS, **{'Totem | '+k: ('Architecture/concrete_wall_007_base.jpg', t) for k, t in FINISH.items()}}
SILVER, METAL, DARK = 'tp_Satin', 'tp_Matt', 'tp_Graphite'
BUFF = ('tp_Buff', 'tp_Straw', 'tp_Marl', 'tp_Buff', 'tp_Ash')
RED = ('la_Kiln', 'la_Russet', 'la_Hearth', 'la_Flashed', 'la_Russet')


def palette():
    labels = {'la_seal': 'Street | Black gasket', 'la_lamp': 'Barber | Opal',
              'la_metal': 'Garden | Aluminium', 'la_shade': 'IBLC | Blind',
              'la_oak': 'Garden | Cedar', 'la_paint': 'Campus skin | White'}
    labels.update({'la_glass'+str(j): 'Street | Reflected daylight '+str(j) for j in range(5)})
    for k, tint in FINISH.items():
        mat = bpy.data.materials['Garden | Coping'].copy()
        mat.name = 'Totem | '+k
        n = next(n for n in mat.node_tree.nodes if n.type == 'MIX_RGB'
                 and n.blend_type == 'MULTIPLY' and not n.inputs[2].is_linked)
        n.inputs[2].default_value = (*tint, 1.)
    for label in SCANS:
        family, k = label.split(' | ')
        labels[{'Larkin': 'la_', 'Greenway': 'gr_', 'Logan': 'lg_', 'Totem': 'tp_'}[family]+k] = label
    for k, name in labels.items():
        gm.materials[k], gm.meters[k] = bpy.data.materials[name], 2.24


class CampusHouse(Exterior):
    def __init__(self, frame, grade, col, record):
        self.frame, self.grade, self.col = frame, grade, col
        transform = frame.matrix_world.copy()
        inv = transform.inverted()
        self.ground = lambda p: grade(*(transform @ Vector((*p, 0.))).xy)
        self.code = record['code']
        uid, self.entry = SITES[self.code]
        pts = [inv @ Vector(p) for p in record['vertices']]
        edges = {a: b for a, b, c in record['faces'] if pts[a].z == pts[b].z < pts[c].z}
        self.ring = []
        a = next(iter(edges))
        while a in edges:
            self.ring.append(pts[a].xy.copy())
            a = edges.pop(a)
        self.walls = [Wall(p, q) for p, q in zip(self.ring, self.ring[1:]+self.ring[:1])]
        self.base = self.ground(self.entry)+.039
        self.toe = min(self.ground(p) for p in self.ring)-.469
        self.stats = dict(uid=uid, entry=[*self.entry, round(self.base, 4)], windows=0, doors=0,
                          bricks=0, corners=len(self.ring), roof_z_m=[], levels=[],
                          original_cap_m=round(max(p.z for p in pts), 4))
        self.body, self.skin, self.brick, self.roof = Form(), Form(), Form(), Form()
        self.glazing, self.trim, self.rail, self.entrywork = Form(), Form(), Form(), Form()
        self.paths, self.walks = Form(), []
        self.leaves, self.faces, self.colors = [], [], []
        self.rng = random.Random(int(uid[3:]))

    def lid(self, ring, high, levels):
        self.stats['roof_z_m'].append(high)
        self.stats['levels'].append(levels)
        points = [Vector((*p, high-.063)) for p in ring]
        self.roof.add(points, tessellate_polygon([points]), ROOF)

    def riser(self, a, b, low, high, mat):
        # Close a step between adjacent roof plates on the internal seam.
        w = Wall(a, b)
        w.box(self.roof, -.052, w.w/2, (low+high)*.5, .131, w.w, high-low+.146, mat)
        w.box(self.trim, 0., w.w/2, high, .357, w.w+.127, .121, METAL)

    def lift(self, x, y, z, top, w, d):
        self.roof.box((x, y, (z+top)*.5-.138), (w, d, top-z+.211), METAL)
        self.trim.box((x, y, top-.088), (w+.361, d+.36, .176), DARK)
        for sign in (-1, 1):
            self.trim.box((x+w*.499*sign, y, top-.911), (.116, d*.712, .841), INK)
            for k in range(7):
                self.trim.box((x+(w*.5+.074)*sign, y, top-1.264+k*.11), (.116, d*.729, .054), SILVER)

    def wall_field(self, w, high, cuts, gates, buff, relief=3.84):
        # Continuous shell except at the recessed doors. The mortar field is
        # clipped separately to each pane and lintel. The lower courses project
        # off it by a few millimetres and follow a half-brick running bond.
        left = 0.
        for a, b, head in sorted(gates)+[(w.w, w.w, self.toe)]:
            panel(self.body, w, 0., left, a, self.toe, high, INK)
            panel(self.body, w, 0., a, b, head, high, INK)
            left = b
        cuts = sorted(cuts+[(a, b, self.toe, h) for a, b, h in gates])
        base = min(self.ground(w.o.xy), self.ground(w.p(0., w.w, 0.).xy))+.103
        def spans(lo, hi):
            x = 0.
            for a, b, sill, head in cuts:
                if lo >= head or hi <= sill:
                    continue
                if a > x+.005:
                    yield x, a
                x = max(b, x)
            if x < w.w-.005:
                yield x, w.w
        heights = sorted({base, high, self.toe, base+relief, *[h for cut in cuts for h in cut[2:]]})
        for lo, hi in zip(heights, heights[1:]):
            if hi > high or lo < self.toe:
                continue
            color = ('tp_Ash' if buff else 'la_Mortar') if hi <= base+relief else (
                'tp_Buff' if buff else 'la_Hearth')
            for a, b in spans(lo, hi):
                panel(self.skin, w, .096, a, b, lo, hi, color if lo >= base else 'tp_Silt')
        for j in range(int(relief/.08)):
            z = base+j*.08
            for a, b in spans(z, z+.073):
                x = (a//.226-1)*.226+(j%2)*.113
                while x < b:
                    u, v = max(x, a)+.004, min(b, x+.226)-.004
                    if v-u > .012:
                        panel(self.brick, w, self.rng.uniform(.103, .112), u, v, z, z+.073,
                              self.rng.choice(BUFF if buff else RED))
                        self.stats['bricks'] += 1
                    x += .226
        for j in range(round(relief/.08), int((high-base)/.08), 3):
            z = base+j*.08
            for a, b in spans(z, z+.011):
                panel(self.brick, w, .101, a, b, z, z+.011, 'tp_Ash' if buff else 'la_Soot')
        w.box(self.trim, .059, w.w*.5, high-.132, .376, w.w+.141, .264, METAL)
        w.box(self.trim, .064, w.w*.5, high, .412, w.w+.192, .061, SILVER)
        w.box(self.skin, .038, .011, (self.toe+high)*.5, .139, .176, high-self.toe,
              'tp_Marl' if buff else 'la_Hearth')
        if w.w > 6.891:
            w.rod(self.rail, .202, .131, base+.134, .202, .131, high, .048, METAL)
            w.rod(self.rail, .202, .131, base+.138, .409, .131, base+.041, .048, METAL)

    def lobby(self, w, point, recess, span, h):
        d, t = opening(w, point)
        d = min(d, -recess)
        z = self.ground(point)+.039
        gap = self.portal(w, d, t, z, span, h, .009)
        self.stats.setdefault('door_recess_m', []).append(round(-d, 4))
        for side in (-1, 1):
            u = t+side*(span*.5-.088)
            w.box(self.entrywork, d*.5, u, z+h*.497, .256-d, .119, h, SILVER)
            u = t+side*.922
            w.box(self.entrywork, d+.281, u, z+1.211, .135, .087, 2.349, METAL)
            w.box(self.entrywork, d+.319, t+side*.488, z+.186, .056, .882, .237, SILVER)
        w.box(self.entrywork, d+.281, t, z+2.374, .154, span-.288, .119, METAL)
        return gap, t, z

    def light(self, x, y, globe):
        w = Wall((x, y), (x, y+1))
        z = self.ground((x, y))
        w.rod(self.rail, 0., 0., z-.089, 0., 0., z+.423, .129, DARK, 12)
        w.rod(self.rail, 0., 0., z+.407, 0., 0., z+3.213, .059, DARK, 12)
        if globe:
            self.trim.crown((x, y, z+3.383), (.229, .229, .238), 'la_lamp', self.rng, 3)
            w.rod(self.rail, 0., 0., z+3.108, 0., 0., z+3.209, .134, METAL, 16)
        else:
            for u, v, r, mat in [(3.021, 3.166, .282, 'la_lamp'), (3.165, 3.253, .413, DARK)]:
                w.rod(self.rail, 0., 0., z+u, 0., 0., z+v, r, mat, 24)
        self.block('Lamp standard', w, 0., 0., z+1.414, .17, .17, 3.111)

    def porch(self, w, t, z):
        # Glazed Commonsblock approach. Set the transverse beams perpendicular
        # to the path so their diagonal pairs remain inside the two returns.
        w.box(self.trim, .211, t, z+3.283, .438, 3.775, .681, TRIM)
        self.address(w, .439, t, z+3.269, 'TOTEM PARK', .346)
        a, b = self.entry, (-441.681, -964.811)
        walk = Wall(a, b)
        for j in range(8):
            u = (j+.5)*walk.w/8
            walk.box(self.glazing, 0., u, z+4.173, 3.367, walk.w/8-.097, .055, 'la_glass3')
        for j in range(9):
            u = j*walk.w/8
            walk.box(self.trim, 0., u, z+4.143, 3.942, .114, .14, SILVER)
        for side in (-1, 1):
            d = side*1.616
            walk.box(self.trim, d, walk.w*.5, z+4.085, .175, walk.w+.327, .224, SILVER)
            for j in range(3):
                u = (j+.5)*walk.w/3
                p = walk.p(d, u, 0.)
                bottom = self.ground(p.xy)
                walk.box(self.body, d, u, bottom+.243, .478, .469, .771, 'la_Paver')
                for sign in (-1, 1):
                    walk.rod(self.trim, d, u, bottom+.576, d, u+1.469*sign, z+4.03, .068, TRIM, 12)
                walk.box(self.trim, d, u, bottom+.664, .257, .331, .111, METAL)
            # A narrow river-stone strip flanks the centre pavement.
            for j in range(112):
                u = self.rng.uniform(.544, 8.384)
                p = walk.p(side*self.rng.uniform(1.157, 1.671), u, 0.)
                p.z = self.ground(p.xy)+.047
                self.trim.crown(p, (.117, .091, .063), self.rng.choice([SILVER, METAL, DARK]), self.rng, 1)
            p = walk.p(1.217*side, 1.146, 0.)
            p.z = self.ground(p.xy)
            q = p+Vector((0., 0., .927))
            self.entrywork.stem(p, q, .207, .287, METAL, 16)
            self.entrywork.stem(q, q+Vector((0., 0., .058)), .292, .295, DARK, 16)
            self.spray(q+Vector((0., 0., .167)), .416, 394)
            self.block('Entry planter', walk, 1.217*side, 1.146, p.z+.458, .521, .512, .961)
        self.walk('Commonsblock pavement', (-442.11, -970.53), self.entry, 2.241)

    def commons(self):
        high = 89.973
        self.lid(self.ring, high, 2)
        self.lift(-446.021, -934.286, high, 92.432, 8.788, 6.469)
        for i, w in enumerate(self.walls):
            cuts, gates = [], []
            if i == 13:
                gate, t, z = self.lobby(w, self.entry, .305, 3.321, 3.018)
                gates.append(gate)
                self.porch(w, t, z)
            elif i == 7:
                control = (-442.59239, -913.75928)
                gate, t, z = self.lobby(w, control, .868, 3.633, 3.138)
                gates.append(gate)
                w.box(self.roof, .822, t, z+3.443, 3.566, 5.168, .218, DARK)
                self.walk('Commonsblock north', (-442.39, -897.34), control, 2.312)
            elif i == 12:
                # Side entrance to Feast. Retain a clear space in the centre
                # of the outdoor passage in front of the double doors.
                point = w.p(-.379, 2.541, 0.).xy
                gate, t, z = self.lobby(w, tuple(point), .352, 2.824, 2.886)
                gates.append(gate)
                w.box(self.entrywork, .176, t, z+3.16, .186, 2.511, .64, 'tp_Moss')
                self.address(w, .277, t, z+3.164, 'Feast', .511)
            gallery = i in (11, 12, 13, 14, 15, 16, 22, 24)
            if w.w > 2.919:
                q = max(1, round(w.w/(3.933 if gallery else 4.652)))
                for j in range(q):
                    span, t = w.w/q, w.w*(j+.5)/q
                    for level in range(2):
                        if not level and any(a-span/2 < t < b+span/2 for a, b, _ in gates):
                            continue
                        if i in (8, 9) and j in (1, 2, 6):
                            for n in range(8):
                                w.box(self.entrywork, .14, t, 82.276+4.172*level+n*.09,
                                      .124, span*.547, .061, METAL)
                            continue
                        h = (3.574 if not level else 3.819) if gallery else 2.266
                        sill = 80.632+(4.532 if level else 0.)+(.378 if gallery else 1.177)
                        width = span-(.247 if gallery else .964)
                        cuts.append(self.window(w, -.027, t, sill, width, h, 3 if gallery else 4,
                                                .783 if gallery else .378))
                        if gallery:
                            w.box(self.trim, .172, t-span*.5, sill+h*.5, .354, .143, h+.682, SILVER)
                            w.box(self.trim, .206, t, sill-.234, .443, span+.021, .262, METAL)
                        else:
                            w.box(self.trim, .117, t, sill+h+.177, .378, width+.562, .248, 'la_Paver')
            self.wall_field(w, high, cuts, gates, False, 4.16)
        self.light(-444.943, -966.171, False)

    def court(self):
        r = self.ring
        common, north, south = 90.178, 100.967, 101.251
        self.lid(r[116:]+r[:28], north, 6)
        self.lid(r[53:90], south, 6)
        self.lid(r[27:54]+r[89:117], common, 2)
        self.riser(r[27], r[116], common, north, 'la_Hearth')
        self.riser(r[89], r[53], common, south, 'la_Hearth')
        self.lift(-324.511, -815.327, north, 103.413, 5.717, 5.823)
        self.lift(-343.618, -841.353, south, 103.709, 5.381, 5.119)
        for i, w in enumerate(self.walls):
            cuts, gates = [], []
            high = north if i < 27 or i >= 116 else south if 53 <= i < 89 else common
            levels = 6 if high != common else 2
            if i == 89:
                gate, t, z = self.lobby(w, self.entry, .782, 3.472, 2.972)
                gates.append(gate)
                a, b = self.entry, (-318.38, -839.81)
                self.walk('Kwakiutl Shuswap', a, b, 2.558)
                lane = Wall(a, b)
                lane.box(self.roof, 0., lane.w*.5, z+3.224, 3.565, lane.w+.589, .171, DARK)
                for side in (-1, 1):
                    lane.box(self.trim, 1.759*side, lane.w*.5, z+3.151, .153, lane.w+.761, .27, METAL)
                    for j in range(2):
                        u = lane.w*(.456+j*.451)
                        p = lane.p(1.53*side, u, 0.)
                        floor = self.ground(p.xy)
                        lane.rod(self.body, 1.53*side, u, floor-.118, 1.53*side, u, z+3.206,
                                 .082, METAL, 12)
                w.box(self.entrywork, .192, t, z+3.16, .201, 2.631, .324, TRIM)
                self.address(w, .307, t, z+3.152, 'TOTEM PARK   3', .191)
            if w.w > 2.541:
                stair = i in (9, 40, 69, 102)
                n = max(1, round(w.w/(2.784 if levels == 6 else 3.437)))
                span = w.w/n
                pitch = (high-83.119)/levels
                for j in range(n):
                    t = span*(j+.5)
                    for level in range(levels):
                        if level == 0 and any(a-span*.5 < t < b+span*.5 for a, b, h in gates):
                            continue
                        width = min(1.468 if levels == 6 else 2.284, span-.535)
                        sill = 83.119+level*pitch+(.344 if stair else .686)
                        height = pitch-(.696 if stair else 1.052)
                        cuts.append(self.window(w, -.029, t, sill, width, height, 2, .734))
                        if stair:
                            for side in (-1, 1):
                                w.box(self.trim, .221, t+side*(width*.5+.173), sill+height*.5,
                                      .402, .212, pitch, 'la_Paver')
                        else:
                            w.box(self.trim, .186, t, sill+height+.111, .291, width+.468, .158, 'la_Paver')
                if levels == 2:
                    w.box(self.trim, .331, w.w/2, high-.281, .973, w.w+.583, .289, DARK)
                else:
                    w.box(self.trim, .156, w.w*.5, high-.434, .393, w.w+.083, .373, 'la_Paver')
            self.wall_field(w, high, cuts, gates, False)
        self.light(-320.921, -841.723, False)

    def garden_wall(self, a, b, height):
        w = Wall(a, b)
        n = max(1, ceil(w.w/1.974))
        width = w.w/n
        for i in range(n):
            t = width*(i+.5)
            floor = self.ground(w.p(0., t, 0.).xy)
            w.box(self.body, 0., t, floor+height*.5-.081, .314, width, height+.179, 'tp_Straw')
            w.box(self.trim, 0., t, floor+height+.038, .399, width-.009, .093, 'tp_Ash')
            for j in range(round(height/.08)):
                for k in range(9):
                    u = width*(i+(k+.5)/9)
                    panel(self.brick, w, .163, u-width/18+.006, u+width/18-.006,
                          floor+j*.08, floor+j*.08+.072, self.rng.choice(BUFF))
                    self.stats['bricks'] += 1
            for k in range(15):
                u = width*(i+k/15)
                w.box(self.rail, 0., u, floor+height+.579, .026, .026, 1.013, DARK)
            for h in (.174, 1.076):
                w.box(self.rail, 0., t, floor+height+h, .053, width+.021, .044, DARK)
            w.box(self.rail, 0., width*i, floor+height+.608, .073, .072, 1.106, DARK)
        self.block('Boundary rail', w, 0., w.w/2, self.ground(w.p(0., w.w/2, 0.).xy)+height+.351,
                   .227, w.w, 1.031)

    def curtain(self, w, high, levels, bottom, t, span, clear, corner, gate):
        # Set the brick pilasters ahead of the recessed painted spandrel.
        # The curtain at the southeast corner turns on two glass edges.
        pitch = (high-bottom-.273)/levels
        gap = .253 if corner else .916 if clear else 1.344
        width = span-gap
        cuts = []
        for level in range(levels):
            if gate and not level:
                continue
            lo = bottom+pitch*level
            tall = corner or (clear and level == levels-1)
            sill = lo+(.177 if tall else .637)
            h = pitch-(.522 if tall else .979)
            panels = max(2, round(width/(1.186 if corner else 1.392)))
            cuts.append(self.window(w, -.026, t, sill, width, h, panels, .791 if tall else .292))
            if not tall:
                w.box(self.skin, .146, t, lo+.16, .131, width+.331, .642, METAL)
                w.box(self.trim, .157, t, lo-.213, .167, width+.334, .096, 'tp_Steel')
                for j in range(panels+1):
                    u = t+width*(j/panels-.5)
                    w.box(self.trim, .221, u, lo+.117, .097, .054, .722, SILVER)
            else:
                w.box(self.trim, .151, t, lo-.083, .218, span, .276, 'tp_Steel')
            if corner or (clear and level == levels-1):
                # Projecting light shelves with a row of small transverse fins.
                w.box(self.trim, .381, t, sill+h+.106, .739, span+.066, .078, SILVER)
                n = max(4, round(span/(.324 if level == levels-1 else 1.195)))
                for j in range(n+1):
                    w.box(self.trim, .451, t+span*(j/n-.5), sill+h+.128,
                          .861, .036, .172 if level == levels-1 else .104, METAL)
        if clear or corner:
            z = bottom+(pitch if gate else 0.)
            w.box(self.trim, .18, t-span*.5, (high+z)*.5, .272, .108 if corner else .234,
                  high-z, SILVER if corner else 'tp_Buff')
        return cuts

    def infill(self):
        r = self.ring
        south = self.code == 'TPR5'
        main, rear, link = (102.596, 100.348, 90.319) if south else (103.487, 100.703, 90.433)
        if south:
            self.lid(r[25:]+r[:10]+r[12:18], main, 7)
            self.lid(r[17:26], rear, 6)
            self.lid(r[9:13], link, 2)
            self.riser(r[17], r[25], rear, main, 'tp_Marl')
            self.riser(r[9], r[12], link, main, 'tp_Marl')
            self.lift(-288.171, -911.428, main, 104.304, 5.348, 8.212)
            back, low = range(17, 25), range(9, 12)
        else:
            split = Vector((-296.214, -892.313))
            self.lid(r[2:15]+[split], main, 7)
            self.lid(r[14:22]+[split], rear, 6)
            self.lid([r[21], r[0], r[1], r[2], split], link, 2)
            self.riser(r[14], split, rear, main, 'tp_Marl')
            self.riser(r[21], split, link, rear, 'tp_Marl')
            self.riser(split, r[2], link, main, 'tp_Marl')
            back, low = range(14, 21), (0, 1, 21)
        for i, w in enumerate(self.walls):
            high, levels = (rear, 6) if i in back else (link, 2) if i in low else (main, 7)
            gates, cuts = [], []
            entry = i == (3 if south else 2)
            if entry:
                gate, t, z = self.lobby(w, self.entry, .623, 3.462, 3.228)
                gates.append(gate)
                w.box(self.roof, .632, t, z+3.457, 3.028, 4.826, .166, METAL)
                w.box(self.trim, 2.126, t, z+3.486, .123, 4.984, .254, SILVER)
                for side in (-1, 1):
                    u = t+side*1.633
                    w.rod(self.rail, 1.905, u, z+3.557, .082, u, z+4.779, .029, 'la_metal')
                self.walk('West Mall House '+self.code[-1], (-285., -899.27), self.entry, 2.441)
                if not south:
                    self.walk('Infill court', (-304.47, -899.45), (-285., -899.27), 2.218)
                    self.light(-288.762, -895.076, True)
            corner = i in ((33, 34) if south else (5, 6))
            clear = i in ((0, 17, 23, 38, 3) if south else (0, 2, 3, 13, 16, 20))
            if w.w >= 2.853:
                n = max(1, round(w.w/(5.197 if clear else 4.478)))
                span = w.w/n
                for j in range(n):
                    t = span*(j+.5)
                    glazed = corner and (south or i == 6 or j >= n-2)
                    gate = any(a-span*.5 < t < b+span*.5 for a, b, _ in gates)
                    bottom = (82.661 if south else 83.497) if levels == 7 else (
                        82.218 if south else 83.136)
                    # The double-height head at the passage consumes the first
                    # spandrel and the lower edge of the light immediately above.
                    if gate:
                        bottom = self.base+3.612
                        cuts.extend(self.curtain(w, high, levels-1, bottom, t, span, True, False, False))
                    else:
                        cuts.extend(self.curtain(w, high, levels, bottom, t, span,
                                                 clear or corner, glazed, False))
                if not corner:
                    w.box(self.trim, .169, w.w*.5, high-.279, .48, w.w+.198, .206, SILVER)
            self.wall_field(w, high, cuts, gates, True, 4.16)
        if south:
            self.garden_wall((-278.381, -964.159), (-278.489, -912.326), .438)
            self.garden_wall((-340.964, -964.241), (-278.381, -964.159), .487)
            for a, b in [(-959.734, -943.927), (-940.931, -930.991), (-928.131, -913.523)]:
                self.hedge((-279.113, a), (-279.182, b), 1.281, .481)
            self.hedge((-326.182, -963.373), (-299.968, -963.326), 1.221, .465)
            for y in (-960.194, -934.973, -911.374):
                self.light(-277.784, y, True)

    def emit(self):
        # Keep the shared foliage/physics export convention. Name the two
        # flat-roof mesh groups for independent editing in the outliner.
        super().emit()
        for suffix, name in [('Shakes and clapboards', 'Spandrels and mortar'),
                             ('Pitched roofs and gables', 'Roof plates and plant rooms')]:
            ob = self.col.objects.get(self.code+' | '+suffix)
            if ob:
                ob.name = ob.data.name = self.code+' | '+name


def build(scene):
    frame = scene.objects['EPSG 32610 · Garden frame']
    grade = Grade(scene)
    col = group(scene, '155 | Totem Park · Commonsblock, paired houses and West Mall', MODULE)
    col['sources'] = 'VBL10231 VBL10127 VBL10016 VBL10128. Entrances, routes, HRDEM, UBC Housing, DP15032, W20 W21.'
    records = json.loads((ROOT/'Build/Phase1/buildings.json').read_text(encoding='utf8'))
    palette()
    report = dict(cameras=VIEWS, walks=[])
    for code in SITES:
        record, = [r for r in records if r['code'] == code]
        house = CampusHouse(frame, grade, col, record)
        if code == 'TPR1':
            house.commons()
        elif code == 'TPR3':
            house.court()
        else:
            house.infill()
        house.emit()
        report[code] = house.stats
        report['walks'].extend(house.walks)
    for name, eye, target, lens in [
            ('TotemCommons', (-442.121, -970.226), (-441.332, -955.683, 83.641), 21.386),
            ('TotemCourt', (-317.134, -852.208), (-325.166, -832.336, 89.618), 20.127),
            ('WestMallInfill', (-263.327, -883.152), (-286.673, -870.411, 92.731), 20.531),
            ('TotemCorner', (-262.854, -976.334), (-283.194, -957.637, 91.716), 19.126)]:
        camera(col, name, (*eye, house.ground(eye)+1.646), target, lens).parent = frame
    bpy.context.view_layer.update()
    return report
