"""The northern and southern pairs at Totem Park and the 2017 infill.

All coordinates in metres relative to the Garden frame, elevations absolute.
See Documentation/Research/ThunderbirdHomes_SouthCourt.md for controls.
"""
import json
import random
from math import ceil
import bpy
from mathutils import Vector
from Campus_Access import Grade, group, camera
from Mall_Residence import Wall
from Maquette import Form
from ThunderbirdHomes_Larkin import panel, patch, opening, slope, TRIM, INK
from ThunderbirdHomes_Totem import CampusHouse, SCANS, ROOT, METAL, DARK
import Garden_Materials as gm


MODULE = 'SouthCourtMall'
VIEWS = ['DeneNootka', 'HaidaSteps', 'SalishEntry', 'SouthPavilion', 'SouthHouse']
SITES = {'TPR2': ('VBL10126', (-422.33209, -852.85423)),
         'TPR6': ('VBL10002', (-446.59372, -992.42317)),
         'TPR7': ('VBL10105', (-403.20573, -1101.24336))}


def palette():
    # Reuse the v024 family. Bind only the materials needed in this module.
    labels = {'la_seal': 'Street | Black gasket', 'la_lamp': 'Barber | Opal',
              'la_metal': 'Garden | Aluminium', 'la_shade': 'IBLC | Blind',
              'la_oak': 'Garden | Cedar', 'la_paint': 'Campus skin | White'}
    labels.update({'la_glass'+str(j): 'Street | Reflected daylight '+str(j) for j in range(5)})
    for label in SCANS:
        family, k = label.split(' | ')
        if family in ('Larkin', 'Totem') and label in bpy.data.materials:
            labels[('la_' if family == 'Larkin' else 'tp_')+k] = label
    for key, label in labels.items():
        gm.materials[key], gm.meters[key] = bpy.data.materials[label], 2.237


class House(CampusHouse):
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

    def covered_walk(self, a, b):
        w = Wall(a, b)
        n = ceil(w.w/3.416)
        self.walk('Haida Salish covered walk', a, b, 2.433)
        for j in range(n+1):
            t = w.w*j/n
            z = self.ground(w.p(0., t, 0.).xy)
            w.box(self.trim, 0., t, z+3.048, 3.526, .164, .272, 'tp_Steel')
            for sign in (-1, 1):
                d = sign*1.408
                # Paired timber supports on small precast shoes.
                for u in (-.094, .094):
                    w.box(self.body, d, t+u, z+1.504, .213, .144, 2.987, 'tp_Straw')
                    w.box(self.trim, d, t+u, z+.036, .234, .165, .216, 'la_Paver')
            if j < n:
                t2 = w.w*(j+1)/n
                z2 = self.ground(w.p(0., t2, 0.).xy)
                slope(self.roof, [w.p(d, u, v+3.244) for d, u, v in
                                  [(-1.68, t, z), (1.68, t, z), (1.68, t2, z2), (-1.68, t2, z2)]],
                      .173, DARK)
                for side in (-1, 1):
                    w.rod(self.trim, 1.598*side, t, z+3.218, 1.598*side, t2, z2+3.218, .064, METAL, 8)
                w.box(self.entrywork, 0., (t+t2)*.5, (z+z2)*.5+3.034, .313, .826, .139, 'la_lamp')

    def haida_steps(self, w):
        # Hardscape 384 gives a 5.54 m by 4.0 m apron in front of Haida.
        # Carry a continuous ramp collider just above the visible nosings.
        _, t = opening(w, (-457.7, -1012.73))
        b = self.ground(w.p(3.559, t, 0.).xy)
        top = b+.619
        gate = self.portal(w, -.692, t, top, 3.782, 2.616, .007)
        w.box(self.body, .326, t, top-.376, 2.137, 4.938, .752, 'la_Paver')
        w.box(self.roof, .914, t, top+2.817, 3.413, 5.173, .209, 'tp_Silt')
        for j in range(4):
            d, rise = 1.421+.431*j, .619*(4-j)/4
            w.box(self.trim, d+.211, t, b+rise*.5-.062, .467, 4.811, rise+.128, 'la_Paver')
            w.box(self.trim, d+.444, t, b+rise-.025, .036, 4.822, .046, 'tp_Silt')
        slope(self.paths, [w.p(d, t+u, z) for d, u, z in [(1.342, -2.411, top-.006),
              (3.254, -2.411, b+.023), (3.254, 2.411, b+.023), (1.342, 2.411, top-.006)]],
              .108, 'la_Paver')
        for side in (-1, 1):
            u = side*2.314
            for d, z in [(.318, top), (1.381, top), (3.137, b+.148)]:
                w.rod(self.rail, d, u, z-.096, d, u, z+.954, .032, METAL)
            for h in (.462, .949):
                w.rod(self.rail, .266, u, top+h, 1.381, u, top+h, .032, METAL)
                w.rod(self.rail, 1.381, u, top+h, 3.218, u, b+.119+h, .032, METAL)
        return gate

    def pair_window(self, w, t, bottom, pitch, width, stair):
        # Dark green-grey aggregate panels connect the bands of paired lights.
        sill = bottom+(.299 if stair else .751)
        height = pitch-(.557 if stair else 1.039)
        cut = self.window(w, -.033, t, sill, width, height, 2, .723 if not stair else .521)
        w.box(self.skin, .134, t, bottom+.146, .069, width+.158, .837 if not stair else .178,
              'tp_Steel' if stair else METAL)
        if not stair:
            w.box(self.trim, .154, t, bottom+.577, .109, width+.171, .059, DARK)
            for side in (-1, 1):
                w.box(self.trim, .143, t+side*(width*.5+.095), bottom+pitch*.5, .129, .066, pitch, DARK)
        return cut

    def pair(self):
        r = self.ring
        north = self.code == 'TPR2'
        if north:
            a, b, c, d = 22, 55, 80, 117
            left, right, link = 99.734, 99.991, 88.787
            floor = 82.063
            self.stats['sections'] = ['VSBL10195', 'VSBL10102']
            self.lift(-438.921, -851.214, left, 101.924, 8.761, 4.426)
            self.lift(-412.493, -870.103, right, 102.148, 8.399, 4.746)
        else:
            a, b, c, d = 22, 49, 74, 101
            left, right, link = 97.178, 97.164, 84.621
            floor = 79.832
            self.stats['sections'] = ['VSBL10103', 'VSBL10194']
            self.lift(-465.297, -993.539, left, 99.243, 8.643, 4.417)
            self.lift(-439.157, -1013.016, right, 99.413, 8.037, 4.651)
        self.lid(r[a:b+1], left, 6)
        self.lid(r[c:d+1], right, 6)
        self.lid(r[d:]+r[:a+1]+r[b:c+1], link, 2 if north else 1)
        self.riser(r[b], r[a], link, left, 'tp_Straw')
        self.riser(r[d], r[c], link, right, 'tp_Straw')
        for i, w in enumerate(self.walls):
            cuts, gates = [], []
            high = left if a <= i < b else right if c <= i < d else link
            q = 6 if high != link else (2 if north else 1)
            pitch = (high-floor-.163)/q
            if i == d:
                gate, t, z = self.lobby(w, self.entry, .271, 2.948, 2.762)
                gates.append(gate)
                w.box(self.roof, .81, t, z+2.983, 3.671, 3.937, .184, DARK)
                w.box(self.trim, 2.641, t, z+3.054, .097, 4.252, .195, TRIM)
                outer = (-415.85, -852.82) if north else (-442.33, -992.43)
                self.walk('Dene entrance' if north else 'Salish entrance', outer, self.entry, 2.456)
                if north:
                    self.walk('Dene court', (-415.82, -847.83), outer, 2.319)
                else:
                    self.covered_walk((-442.198, -972.861), (-442.328, -990.563))
                    self.covered_walk((-442.329, -994.119), (-442.11, -1001.33))
                    w.box(self.roof, 3.864, t, z+3.141, 3.894, 3.929, .194, DARK)
            if i == b:
                if north:
                    point = (-431.52, -871.60)
                    gate, t, z = self.lobby(w, point, .798, 3.084, 2.781)
                    w.box(self.roof, .928, t, z+2.948, 3.464, 4.154, .162, METAL)
                    self.walk('Nootka approach', (-437.32, -871.48), point, 2.331)
                else:
                    gate = self.haida_steps(w)
                gates.append(gate)
            if w.w >= 2.534:
                stair = i in (35, 97 if north else 87)
                n = max(1, round(w.w/(3.112 if high != link else 3.852)))
                span = w.w/n
                for j in range(n):
                    t = (j+.5)*span
                    width = min(1.384 if not stair else 1.873, span-.646)
                    for level in range(q):
                        if not level and any(u-span*.5 < t < v+span*.5 for u, v, _ in gates):
                            continue
                        cuts.append(self.pair_window(w, t, floor+level*pitch, pitch, width, stair))
                if high == link:
                    w.box(self.trim, .104, w.w*.5, high-.278, .553, w.w+.195, .458, TRIM)
            self.wall_field(w, high, cuts, gates, True)
        if north:
            self.light(-417.939, -849.341, False)
            self.tree(-411.702, -855.029, 6.579, .164)
        else:
            self.light(-462.954, -1017.016, False)
            self.tree(-469.958, -1014.352, 7.579, .169)

    def window_wall(self, w, t, bottom, width, full, mirrored):
        # DP15032 A3.02 detail 9. One column has a fixed upper light above
        # an operable narrow pane. The paired column is uninterrupted.
        f = self.glazing
        left, right = t-width/2, t+width/2
        sill = bottom+(.098 if full else .901)
        head = bottom+(2.924 if full else 2.801)
        if full:
            n = max(2, round(width/1.208))
            divisions = [left+width*i/n for i in range(n+1)]
        else:
            divisions = [left, right-.4 if mirrored else left+.4, right]
            if width > 1.7:
                divisions = [left, left+.4, t, right-.4, right]
        w.box(f, .024, t, bottom+1.493, .093, width+.103, 3., INK)
        for j, (a, b) in enumerate(zip(divisions, divisions[1:])):
            panel(f, w, .084, a, b, sill, head, 'la_glass'+str(self.rng.randrange(5)))
            if b-a < .48:
                w.box(f, .112, (a+b)/2, head-.5, .082, b-a, .049, 'tp_Steel')
                if self.rng.random() < .291:
                    # Tilt the narrow light above a dark wedge at the sill.
                    patch(f, [w.p(.239, a+.031, sill+.037), w.p(.239, b-.031, sill+.037),
                              w.p(.147, b-.031, head-.536), w.p(.147, a+.031, head-.536)], 'la_glass3')
                    w.box(f, .219, (a+b)/2, sill+.041, .072, b-a-.028, .056, DARK)
            elif self.rng.random() < .256 and not full:
                drop = self.rng.uniform(.214, 1.631)
                panel(f, w, .089, a+.02, b-.02, head-drop, head, 'la_shade')
                w.box(f, .102, (a+b)/2, head-drop, .041, b-a, .029, DARK)
        for u in divisions:
            w.box(f, .117, u, bottom+1.493, .142, .052, 3., 'tp_Steel')
        for z in (sill, head):
            w.box(f, .121, t, z, .153, width+.048, .074, 'tp_Steel')
        if not full:
            for lo, hi in ((bottom, sill-.03), (head+.031, bottom+2.996)):
                panel(f, w, .125, left, right, lo, hi, METAL)
                n = max(2, round(width/.234))
                for j in range(n+1):
                    w.box(f, .151, left+width*j/n, (hi+lo)/2, .066, .016, hi-lo, 'tp_Steel')
        self.stats['windows'] += 1
        return left-.036, right+.036, bottom-.015, bottom+3.004

    def residence(self):
        # The projecting amenity roof is excluded from this six-storey loop.
        # The long plant screen follows the central, oblique wing.
        r = self.ring
        floor, roof = 78.721, 97.321
        self.lid(r[:3]+r[11:], roof, 6)
        self.riser(r[3], r[10], 82.877, roof, 'la_Hearth')
        axis = self.walls[15]
        axis.box(self.roof, -5.079, 24.147, roof+1.144, 6.893, 37.85, 2.39, 'tp_Steel')
        axis.box(self.trim, -5.079, 24.147, roof+2.358, 7.168, 38.111, .091, DARK)
        for side in (-1, 1):
            for k in range(107):
                axis.box(self.trim, -5.079+side*3.49, 5.433+.351*k, roof+1.173, .106, .029, 2.376, METAL)
        # The elevation key on A3.02 runs clockwise from the shorter east
        # return. The lists below order the lights in each GIS wall direction.
        bays = {0: 'N', 1: 'NNDNNDND', 2: 'DN', 10: 'NNDND', 12: 'DNNDDNNNDNN',
                13: 'NG', 14: 'NNNDNNDDN', 15: 'DNNNDNGNDDNNDN',
                17: 'NNDDNNDNDNND'}
        for i in (0, 1, 2, 10, 11, 12, 13, 14, 15, 16, 17):
            w = self.walls[i]
            cuts, gates = [], []
            if i in (1, 12):
                point = (-390.778, -1124.375) if i == 1 else (-468.643, -1062.423)
                gate, t, z = self.lobby(w, point, .236, 1.279, 2.323)
                gates.append(gate)
                if i == 12:
                    self.walk('Northwest side door', (-465.617, -1057.149), point, .962)
                else:
                    self.walk('East return', (-390.128, -1116.943), point, 1.076)
                w.box(self.trim, .378, t, z+2.531, .848, 1.831, .127, 'tp_Steel')
            pattern = bays.get(i, '')
            for j, symbol in enumerate(pattern):
                t = w.w*(j+.5)/len(pattern)
                width = {'D': 2.389, 'N': 1.2, 'G': 3.098}[symbol]
                if i == 13 and symbol == 'G':
                    t = w.w-width/2-.173
                if i == 0:
                    t = w.w*.511
                for level in range(6):
                    if not level and any(a-width*.5 < t < b+width*.5 for a, b, _ in gates):
                        continue
                    cuts.append(self.window_wall(w, t, floor+3.*level, width, symbol == 'G',
                                                 bool((j+i)%2)))
            self.wall_field(w, roof, cuts, gates, False, 3.76)
            w.box(self.trim, .084, w.w*.5, roof-.376, .167, w.w+.093, .559, 'tp_Steel')
        # The tall glazed lounge is set over the roof of the diagonal link.
        w = Wall(r[3], r[10])
        for level in range(2, 6):
            self.window_wall(w, w.w*.5, floor+level*3., 4.978, True, False)

    def canopy(self):
        r = self.ring
        z = 82.432
        # Hardscape 788 continues between the brick screen and the window
        # wall at the east end. The long north point stays open below the roof.
        lip = Vector((-394.808, -1084.329))
        front = Wall(lip, r[8])
        t = 1.778
        p = front.p(-.34, t, 0.).xy
        gate, _, floor = self.lobby(front, tuple(p), .361, 2.754, 2.734)
        self.stats['pavilion_threshold'] = [round(v, 4) for v in (*p, floor)]
        self.stats['gis_entry_offset_m'] = round((p-Vector(self.entry)).length, 3)
        self.walk('Pavilion east walk', (-392.593, -1081.532), (-396.416, -1082.108), 2.224)
        self.walk('Pavilion threshold', (-396.416, -1082.108), tuple(p), 2.228)
        self.wall_field(front, z, [], [gate], False, 1.121)
        # The rise along the back of the approach comes from the earlier
        # terrain survey. Follow the ground at the exposed panes and leave
        # a masonry return on the higher side of the public entrance.
        for i in (3, 4, 5, 6, 8, 9):
            w = Wall(r[6], lip) if i == 6 else self.walls[i]
            cuts, gates = [], []
            if i == 8:
                point = (-419.42, -1096.686)
                door, t, _ = self.lobby(w, point, .25, 1.427, 2.447)
                gates.append(door)
                self.walk('Pavilion garden return', (-424.477, -1090.509), point, .919)
            if i in (6, 8, 9) or i == 5:
                q = max(1, round(w.w/1.47))
                span = w.w/q
                for j in range(q):
                    t = span*(j+.5)
                    if any(a-span*.5 < t < b+span*.5 for a, b, _ in gates):
                        continue
                    if i == 5 and j < 8:
                        w.box(self.trim, .163, t, 80.437, .169, span-.055, 3.868, 'tp_Steel')
                        continue
                    sill = max(78.827, self.ground(w.p(.227, t, 0.).xy)+.169)
                    h = max(.559, z-sill-.188)
                    panel(self.glazing, w, .119, t-span*.5, t+span*.5, sill, sill+h,
                          'la_glass'+str(self.rng.choice([1, 2, 3])))
                    cuts.append((t-span*.5, t+span*.5, sill, sill+h))
                    self.stats['windows'] += 1
                    w.box(self.trim, .192, t-span*.5, sill+h*.5, .196, .064, h+.189, 'tp_Steel')
                    for head in (sill, sill+h):
                        w.box(self.trim, .139, t, head, .19, span+.059, .124, DARK)
            self.wall_field(w, z, cuts, gates, False, 1.363)
        self.lid(r[3:7]+[lip]+r[8:11], z, 1)
        # Folded standing seam roof. A crease runs down the canopy into the
        # diagonal lobby. Ribs follow the fall and wrap around the narrow tip.
        a, b = Vector((-398.331, -1071.757)), Vector((-400.214, -1094.253))
        c = Vector((-426.823, -1108.363))
        def pt(p, h):
            return (*p, h)
        def facet(p, q, s, t):
            slope(self.roof, [pt(p, z+.11), pt(q, z+.11), pt(t, z+1.723), pt(s, z+1.723)], .143, 'tp_Steel')
            n = max(1, ceil((q-p).length/.511))
            for j in range(n):
                u = j/n
                self.trim.stem(pt(p.lerp(q, u), z+.137), pt(s.lerp(t, u), z+1.748),
                               .023, .021, METAL, 5)
        facet(r[6], r[7], b, a)
        facet(r[7], r[8], a, b)
        facet(r[8], r[9], b, c)
        facet(r[5], r[6], c, b)
        for k in (3, 4, 9):
            slope(self.roof, [pt(r[k], z+.11), pt(r[k+1], z+.11), pt(c, z+1.723)], .145, DARK)
        patch(self.roof, [pt(r[3], z+.11), pt(r[10], z+.11), pt(c, z+1.721)], 'tp_Steel')
        for k in (6, 7, 8):
            w = self.walls[k]
            w.box(self.trim, .035, w.w*.5, z+.028, .312, w.w+.143, .233, 'tp_Steel')
        # Screen and exposed pale soffit at the far tip of the shelter.
        tip = Wall(r[7], r[8])
        for u in (.798, 5.391):
            p = tip.p(0., u, 0.)
            bottom = self.ground(p.xy)
            tip.box(self.body, 0., u, (bottom+z)*.5-.116, .627, 1.347, z-bottom+.235, 'la_Russet')
        for j in range(16):
            tip.box(self.rail, .013, 1.518+.208*j, 80.573, .118, .058, 3.729, DARK)
        slope(self.trim, [pt(r[7], z-.122), pt(r[8], z-.122), pt(lip, z-.122)], .063, TRIM)

    def benches(self):
        for p, q in [((-400.193, -1072.663), (-400.873, -1074.261)),
                     ((-402.971, -1078.913), (-403.682, -1080.553)),
                     ((-392.487, -1065.211), (-392.492, -1066.982))]:
            w = Wall(p, q)
            z = self.ground(w.p(0., w.w*.5, 0.).xy)
            for t in (.164, w.w-.164):
                for d in (-.213, .213):
                    w.box(self.rail, d, t, z+.213, .051, .104, .589, METAL)
                w.box(self.trim, 0., t, z+.433, .513, .131, .074, METAL)
            for j in range(12):
                w.box(self.trim, 0., (j+.5)*w.w/12, z+.491, .552, w.w/12-.018, .061, 'la_oak')
            self.block('Pavilion bench', w, 0., w.w*.5, z+.222, .534, w.w, .594)
        self.light(-391.526, -1070.342, False)
        self.light(-391.593, -1079.841, False)
        self.light(-461.278, -1058.412, False)
        self.tree(-416.782, -1072.712, 6.128, .123)
        self.tree(-431.416, -1078.281, 6.583, .138)


def build(scene):
    frame = scene.objects['EPSG 32610 · Garden frame']
    grade = Grade(scene)
    col = group(scene, '163 | Totem Park · 1964 houses and 2017 infill', MODULE)
    col['sources'] = 'VBL10126 VBL10002 VBL10105. UBC subbuildings, entrances, hardscape 384 421 788. DP15032 A0.00g A1.01 A1.07 A3.02.'
    records = json.loads((ROOT/'Build/Phase1/buildings.json').read_text(encoding='utf8'))
    palette()
    report = dict(cameras=VIEWS, walks=[])
    for code in SITES:
        record, = [r for r in records if r['code'] == code]
        house = House(frame, grade, col, record)
        if code == 'TPR7':
            house.residence()
            house.canopy()
            house.benches()
        else:
            house.pair()
        house.emit()
        report[code] = house.stats
        report['walks'].extend(house.walks)
    for name, eye, target, lens in [
            ('DeneNootka', (-400.628, -846.712), (-420.531, -854.093, 88.537), 23.136),
            ('HaidaSteps', (-468.758, -1022.443), (-458.164, -1012.389, 82.327), 23.441),
            ('SalishEntry', (-442.141, -974.073), (-442.313, -990.664, 82.391), 21.209),
            ('SouthPavilion', (-395.313, -1056.184), (-401.864, -1084.262, 82.562), 22.978),
            ('SouthHouse', (-453.419, -1047.533), (-463.365, -1068.489, 86.386), 19.412)]:
        camera(col, name, (*eye, house.ground(eye)+1.641), target, lens).parent = frame
    bpy.context.view_layer.update()
    return report
