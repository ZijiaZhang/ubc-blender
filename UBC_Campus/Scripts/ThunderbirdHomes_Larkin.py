"""Gardenia and Azalea on Larkin Drive and Hawthorn Lane.

Controls and photo attribution in Documentation/Research/ThunderbirdHomes_Larkin.md.
All distances are Garden frame metres. Each building has an independent roof,
survey reference, envelope, entrance route and street treatment.
"""
from math import sin, cos, pi
from pathlib import Path
import json
import random
import bpy
import numpy as np
from mathutils import Vector, Matrix
import Garden_Materials as gm
from Campus_Access import Grade, group, camera
from Mall_Residence import Wall
from Mall_North import _mesh
from Maquette import Form


ROOT = Path(__file__).resolve().parents[1]
MODULE = 'LarkinMall'
VIEWS = ['GardeniaEntry', 'GardeniaLawn', 'AzaleaCorner', 'AzaleaLane']
SITES = {'GARD': ('VBL10224', (-135.60263, -990.49561), 68),
         'AZAL': ('VBL10133', (-254.65312, -1064.98031), 8)}
SCANS = {'Larkin | '+k: ('Architecture/concrete_wall_007_base.jpg', tint) for k, tint in [
    ('Sage', [.778, .812, .645]), ('Pine', [.374, .422, .396]),
    ('Ivory', [1.876, 1.755, 1.484]), ('Slate', [.166, .208, .257]),
    ('Roof', [.179, .177, .197]), ('Paver', [.956, .921, .862]),
    ('Soot', [.517, .382, .302]), ('Mortar', [.854, .702, .624]),
    ('Flashed', [.399, .161, .124]), ('Hearth', [.546, .236, .179]),
    ('Kiln', [.586, .218, .136]), ('Clay', [.968, .444, .37]),
    ('Russet', [.792, .338, .294]), ('Rose', [.911, .39, .335])]}
INK, TRIM, SLATE, ROOF = 'la_seal', 'la_Ivory', 'la_Slate', 'la_Roof'


def materials():
    for label, (_, tint) in SCANS.items():
        mat = bpy.data.materials['Garden | Coping'].copy()
        mat.name = label
        node = next(n for n in mat.node_tree.nodes if n.type == 'MIX_RGB'
                    and n.blend_type == 'MULTIPLY' and not n.inputs[2].is_linked)
        node.inputs[2].default_value = (*tint, 1.)
        key = 'la_'+label.split(' | ')[1]
        gm.materials[key] = mat
        gm.meters[key] = 2.26
    for k, label in [('seal', 'Street | Black gasket'), ('lamp', 'Barber | Opal'),
                     ('metal', 'Garden | Aluminium'), ('shade', 'IBLC | Blind'),
                     ('oak', 'Garden | Cedar'), ('paint', 'Campus skin | White')]:
        gm.materials['la_'+k] = bpy.data.materials[label]
        gm.meters['la_'+k] = 1.41
    for i in range(5):
        k = 'la_glass'+str(i)
        gm.materials[k] = bpy.data.materials['Street | Reflected daylight '+str(i)]
        gm.meters[k] = 1.


def patch(form, pts, key):
    form.add(pts, [tuple(range(len(pts)))], key)


def panel(form, w, d, a, b, lo, hi, key):
    if b-a > .001 and hi-lo > .001:
        patch(form, [w.p(d, u, z) for u, z in [(a, lo), (b, lo), (b, hi), (a, hi)]], key)


def slope(form, pts, depth=.109, tile=ROOF):
    top = [Vector(p) for p in pts]
    if (top[1]-top[0]).cross(top[2]-top[0]).z < 0:
        top.reverse()
    n = len(top)
    fs = [tuple(range(n)), tuple(reversed(range(n, n*2)))]
    for i in range(n):
        j = (i+1) % n
        fs.append((j, i, i+n, j+n))
    form.add(top+[p-Vector((0, 0, depth)) for p in top], fs, tile)


def opening(w, entry):
    p = w.rot.transposed() @ (Vector((*entry, 0.))-w.o)
    return p.x, p.y


class Exterior:
    def __init__(self, scene, col, frame, grade, record):
        self.col, self.frame = col, frame
        self.grade = grade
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
        i = next(iter(edges))
        self.ring = []
        while i in edges:
            self.ring.append(pts[i].xy.copy())
            i = edges.pop(i)
        assert not edges and len(self.ring) == count
        self.base = self.ground(self.entry)+.032
        self.toe = min(self.ground(p) for p in self.ring)-.545
        self.stats = dict(uid=uid, max_xyz_m=round(delta, 6), entrance=[*self.entry, round(self.base, 4)],
                          reference_top_m=round(max(p.z for p in pts), 4),
                          windows=0, doors=0, bricks=0, balconies=0, gables=0)
        self.rng = random.Random(int(uid[3:]))
        self.walls = [Wall(a, b) for a, b in zip(self.ring, self.ring[1:]+self.ring[:1])]
        self.body, self.skin, self.brick, self.roof = Form(), Form(), Form(), Form()
        self.glazing, self.trim, self.rail, self.entrywork = Form(), Form(), Form(), Form()
        self.paths, self.walks = Form(), []
        self.leaves, self.faces, self.colors = [], [], []

    def spray(self, centre, radius, count, autumn=False):
        rng = self.rng
        for k in range(count):
            t = 2.39996*k+rng.uniform(-.217, .217)
            spread = radius*rng.random()**.471
            h = radius*(1.-(spread/radius)**2)**.5*rng.uniform(-.671, .884)
            start = centre+Vector((spread*cos(t), spread*sin(t), h))
            t += rng.uniform(-1.112, 1.112)
            direction = Vector((cos(t), sin(t), rng.uniform(-.629, .719)))*rng.uniform(.147, .317)
            width = Vector((-sin(t), cos(t), rng.uniform(-.477, .539)))*rng.uniform(.057, .11)
            i = len(self.leaves)
            self.leaves.extend([start, start+direction*.5+width, start+direction, start+direction*.468-width])
            self.faces.extend([(i, i+2, i+1), (i, i+3, i+2)])
            if autumn:
                c = np.array(rng.choice([(.193, .048, .029), (.241, .071, .042), (.162, .042, .028)]))
            else:
                c = np.array(rng.choice([(.025, .067, .021), (.118, .194, .029),
                                         (.064, .105, .017), (.057, .126, .028)]))
            self.colors.extend([c*.538, c*.849, c*1.211, c*.961])

    def tree(self, x, y, height, radius, autumn=False):
        root = Vector((x, y, self.ground((x, y))-.088))
        self.stats['trees'] = self.stats.get('trees', 0)+1
        self.block('Tree stem', Wall((x, y), (x, y+1)), 0., 0., root.z+.97, 2*radius, 2*radius, 2.108)
        rng = self.rng
        fork = root+Vector((rng.uniform(-.096, .073), rng.uniform(-.087, .083), height*.429))
        self.trim.stem(root, fork, radius, radius*.571, 'la_oak', 10)
        # Bark seams, root flare and several non-coplanar branching levels.
        for j in range(7):
            angle = j*2.399
            p = Vector((cos(angle), sin(angle), 0.))
            self.trim.stem(root+p*radius*1.515, root+p*radius*.488+Vector((0, 0, .568)),
                           radius*.536, radius*.178, 'la_oak', 6)
            self.trim.stem(root+p*radius, fork+p*.43*radius, .016, .009, 'la_Soot', 4)
            r = height*rng.uniform(.068, .229)
            elbow = fork+r*p+Vector((0, 0, height*rng.uniform(.087, .376)))
            self.trim.stem(fork, elbow, radius*.414, radius*.231, 'la_oak', 7)
            for k in range(5):
                t = angle+rng.uniform(-1.314, 1.382)
                tip = elbow+Vector((cos(t), sin(t), rng.uniform(.218, 1.295)))*height*rng.uniform(.071, .211)
                self.trim.stem(elbow, tip, radius*.195, .009, 'la_oak', 5)
                self.spray(tip, height*rng.uniform(.076, .139), 74, autumn)

    def bed(self, x1, y1, x2, y2):
        # Restrict the swath to the actual planting material. The path and
        # the inset paved sitting area are separate TIN surface classes.
        for x in np.arange(x1, x2, .636):
            for y in np.arange(y1, y2, .586):
                p = Vector((x+self.rng.uniform(-.17, .17), y+self.rng.uniform(-.16, .16), 0.))
                z, surface, _ = self.grade.hit(*(self.frame.matrix_world @ p).xy)
                if surface != 6:
                    continue
                p.z = z+self.rng.uniform(.213, .393)
                self.spray(p, self.rng.uniform(.319, .571), 34)

    def emit(self):
        for name, f, solid in [('Exterior walls and passages', self.body, True),
                               ('Shakes and clapboards', self.skin, False),
                               ('Brick courses', self.brick, False),
                               ('Pitched roofs and gables', self.roof, True),
                               ('Windows and shades', self.glazing, False),
                               ('Roof edge and siding trim', self.trim, False),
                               ('Railings and drainage', self.rail, False),
                               ('Doors and hardware', self.entrywork, False),
                               ('Walk supports', self.paths, True)]:
            obj = gm.asset(self.col, self.code+' | '+name, f, 0., (*self.entry, self.base))
            obj.parent = self.frame
            if solid:
                obj['collider'] = 'mesh'
            if f is self.body:
                obj['replaces_uid'] = self.stats['uid']
        if self.leaves:
            ob = _mesh(self.col, self.frame, self.code+' | Hedges', np.array(self.leaves),
                       np.array(self.faces, 'i'), 'Wells | Summer foliage', {'Patina': np.array(self.colors)})
            ob.name = ob.data.name = self.code+' | Entrance planting'

    def block(self, name, w, d, u, z, depth, width, height):
        ob = bpy.data.objects.new(self.code+' | '+name, None)
        self.col.objects.link(ob)
        ob.parent, ob.location = self.frame, w.p(d, u, z)
        ob.rotation_euler.z = w.angle
        ob.empty_display_size = .026
        ob['collider'], ob['size_m'] = 'box', [depth, width, height]

    def walk(self, title, a, b, width=0.):
        self.walks.append([title, *a, *b, 0., round(self.ground(a), 4), round(self.ground(b), 4)])
        if not width:
            return
        w = Wall(a, b)
        n = max(1, round(w.w/.623))
        for j in range(n):
            for k in (-1, 0):
                for material, rise, gap, form in [('la_Soot', .024, 0., self.paths),
                                                   ('la_Paver', .031, .004, self.entrywork)]:
                    corners = []
                    for side, t in ((0, 0), (1, 0), (1, 1), (0, 1)):
                        p = w.p(width*(k+side)*.5+gap*(1-2*side), w.w*(j+t)/n+gap*(1-2*t), 0.)
                        p.z = self.ground(p.xy)+rise
                        corners.append(p)
                    patch(form, corners, material)

    def hedge(self, a, b, height=.82, radius=.385):
        w = Wall(a, b)
        rng = self.rng
        n = max(2, round(w.w/.198))
        for j in range(n):
            p = w.p(0, (j+.5)*w.w/n, 0.)
            p.z = self.ground(p.xy)
            # A dark interior of stems and shaded foliage under the outer leaf sprays.
            w.box(self.skin, 0, (j+.5)*w.w/n, p.z+height*.367, radius*1.34, w.w/n+.018,
                  height*.76, 'la_Pine')
            for m in range(8):
                theta = m*2.478+j
                sine, cosine = sin(theta), cos(theta)
                q = p+Vector((radius*cosine, radius*sine, height*rng.uniform(.79, 1.)))
                self.trim.stem(p, q, .014, .005, 'la_oak', 5)
                for k in range(20):
                    t = theta+2.39*k
                    u = p.lerp(q, rng.uniform(.21, 1.)**.62)
                    spread = Vector((cos(t), sin(t), rng.uniform(-.173, .733)))*rng.uniform(.122, .269)
                    side = Vector((-sin(t), cos(t), rng.uniform(-.421, .531)))*rng.uniform(.035, .082)
                    i = len(self.leaves)
                    self.leaves.extend([u, u+spread*.44+side, u+spread, u+spread*.47-side])
                    self.faces.extend([(i, i+2, i+1), (i, i+3, i+2)])
                    color = np.array(rng.choice([(.026, .057, .012), (.073, .118, .018),
                                                 (.056, .089, .022), (.046, .099, .019)]))
                    self.colors.extend([color*.53, color*.82, color*1.16, color*.914])

    def address(self, w, d, t, z, caption, size):
        cv = bpy.data.curves.new(caption, 'FONT')
        cv.body, cv.size, cv.align_x, cv.align_y = caption, size, 'CENTER', 'CENTER'
        cv.resolution_u = 3
        tmp = bpy.data.objects.new(caption, cv)
        self.col.objects.link(tmp)
        me = bpy.data.meshes.new_from_object(tmp.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        bpy.data.objects.remove(tmp, do_unlink=True)
        bpy.data.curves.remove(cv)
        me.transform((w.rot @ Matrix(((0, 0, 1), (1, 0, 0), (0, 1, 0)))).to_4x4())
        me.materials.append(gm.materials[INK])
        obj = bpy.data.objects.new(self.code+' | '+caption, me)
        self.col.objects.link(obj)
        obj.parent, obj.location = self.frame, w.p(d, t, z)

    def window(self, w, d, t, z, width, height, n, top=.714):
        f = self.glazing
        w.box(f, d+.042, t, z+height*.5, .106, width+.136, height+.113, INK)
        a = t-width*.5
        for j in range(n):
            u, v = a+j*width/n, a+(j+1)*width/n
            panel(f, w, d+.101, u, v, z, z+height, 'la_glass'+str(self.rng.randrange(5)))
            if self.rng.random() < .46:
                drop = self.rng.uniform(.13, .94)*height
                panel(f, w, d+.11, u+.025, v-.025, z+height-drop, z+height, 'la_shade')
                w.box(f, d+.121, (u+v)*.5, z+height-drop, .021, v-u-.049, .027, 'la_metal')
            if top:
                w.box(f, d+.139, (u+v)*.5, z+height*top, .054, v-u, .042, 'la_paint')
        for j in range(n+1):
            w.box(f, d+.161, a+j*width/n, z+height*.5, .111, .087 if j in (0, n) else .045,
                  height+.114, TRIM)
        for h in (z, z+height):
            w.box(f, d+.165, t, h, .123, width+.187, .092, TRIM)
        w.box(f, d+.16, t, z-.085, .242, width+.237, .095, 'la_Paver')
        self.stats['windows'] += 1
        return a-.068, a+width+.068, z-.109, z+height+.061

    def surface(self, w, a, b, z, high, mat, cuts, courses=False):
        if b <= a or high <= z:
            return
        # The underlying wall is a physical stop. Thin trim and brickwork omit
        # the lights, revealing inset panes between the relief courses.
        order = sorted(cuts)
        def intervals(lo, hi):
            left = a
            for u, v, bottom, top in order:
                if bottom >= hi or top <= lo or v <= a or u >= b:
                    continue
                if u > left+.008:
                    yield left, min(u, b)
                left = max(left, v)
            if left < b-.008:
                yield left, b
        heights = sorted({z, high, *[c for cut in cuts for c in cut[2:] if z < c < high]})
        for low, upper in zip(heights, heights[1:]):
            for p, q in intervals(low, upper):
                panel(self.skin, w, .091, p, q, low, upper, mat)
        if courses:
            colors = ('la_Russet', 'la_Clay', 'la_Rose') if self.code == 'GARD' else (
                       'la_Kiln', 'la_Hearth', 'la_Flashed', 'la_Flashed')
            for i in range(int((high-z)/.079)):
                low = z+i*.079
                for p, q in intervals(low, low+.071):
                    x = a+i%2*.107+((p-a)//.214-1)*.214
                    while x < q:
                        u, v = max(p, x)+.004, min(q, x+.214)-.004
                        if v-u > .012:
                            panel(self.brick, w, self.rng.uniform(.104, .11), u, v, low, low+.071,
                                  self.rng.choice(colors))
                            self.stats['bricks'] += 1
                        x += .214
        else:
            for i in range(1, int((high-z)/.184)):
                h = z+i*.184
                for u, v in intervals(h, h+.022):
                    w.box(self.skin, .098, (u+v)*.5, h, .013, v-u, .019, 'la_Pine' if mat == 'la_Sage' else ROOF)

    def wall(self, w, high, band, cuts=(), gaps=(), mat='la_Sage'):
        start = min(self.ground(w.o.xy), self.ground(w.p(0, w.w, 0).xy))+.079
        left = 0.
        for a, b, z in sorted(gaps)+[(w.w, w.w, self.toe)]:
            panel(self.body, w, 0., left, a, self.toe, high, INK)
            panel(self.body, w, 0., a, b, z, high, INK)
            left = b
        cuts = list(cuts)+[(a, b, self.toe, z) for a, b, z in gaps]
        if not gaps:
            panel(self.skin, w, .089, 0., w.w, self.toe, start, 'la_Soot')
        self.surface(w, 0., w.w, start, min(band, high),
                     'la_Mortar' if self.code == 'GARD' else 'la_Soot', cuts, True)
        if high > band:
            self.surface(w, 0., w.w, band, high, mat, cuts)
            w.box(self.trim, .098, w.w*.5, band, .199, w.w+.044, .111, TRIM)
        w.box(self.trim, .095, w.w*.5, high-.041, .343, w.w+.041, .186, TRIM)
        w.box(self.skin, .031, .009, (self.toe+high)*.5, .147, .121, high-self.toe, 'la_Hearth')
        if w.w > 4.:
            z = self.ground(w.p(.233, .164, 0).xy)
            w.rod(self.rail, .209, .164, z+.163, .209, .164, high, .046, 'la_metal')
            w.rod(self.rail, .209, .164, z+.164, .421, .164, z+.059, .046, 'la_metal')

    def gable(self, w, d, t, span, eave, crown, length, mat=TRIM):
        self.stats['gables'] += 1
        wing = span*.5
        patch(self.roof, [w.p(d, t-wing, eave-.113), w.p(d, t+wing, eave-.113),
                          w.p(d, t, crown-.092)], mat)
        for side in (-1, 1):
            edge = t+side*(wing+.244)
            slope(self.roof, [w.p(a, u, z) for a, u, z in
                  [(d+.574, edge, eave-.181), (d-length, edge, eave-.181),
                   (d-length, t, crown), (d+.574, t, crown)]])
            w.rod(self.trim, d+.564, edge, eave-.22, d+.564, t, crown-.058, .098, TRIM, 6)
            w.box(self.trim, d-length*.5, edge, eave-.286, length+.987, .107, .16, 'la_metal')
            n = max(2, round(wing/.234))
            for j in range(n):
                u = (j+.11)*wing/n
                h = (crown-eave)*(1.-u/wing)
                w.box(self.trim, d+.018, t+side*u, eave+(h-.118)*.5, .023, .024, h,
                      'la_Paver' if mat == TRIM else ROOF)

    def portal(self, w, d, u, z, width, clear, arch, wood=False):
        f = self.entrywork
        self.stats['doors'] += 1
        a, b = u-width*.5, u+width*.5
        mat = 'la_Hearth' if wood else 'la_Russet'
        for x in (a, b):
            w.box(self.body, d*.5, x, (z+clear+self.toe)*.5, -d+.145, .124, z+clear-self.toe, mat)
        w.box(self.body, d, u, (z+clear+self.toe)*.5, .097, width+.135, z+clear-self.toe, INK)
        w.box(self.body, d*.5, u, z+clear, -d+.391, width+.244, .136, mat)
        for j in range(18):
            points = []
            for r in (j/18, (j+1)/18):
                x = a+r*width
                h = z+clear-arch*(2*r-1)**2
                points.extend([w.p(.148, x, h-.083), w.p(.148, x, z+clear+.167)])
            patch(f, [points[i] for i in (0, 2, 3, 1)], mat if wood else 'la_Paver')
        if wood:
            w.box(f, d+.093, u, z+1.072, .073, .966, 2.146, 'la_oak')
            self.window(w, d+.106, u, z+1.326, .628, .581, 3, 0.)
            for x in (-.511, .511):
                w.box(f, d+.132, u+x, z+1.137, .115, .095, 2.349, TRIM)
            w.box(f, d+.123, u, z+2.192, .121, 1.115, .121, TRIM)
            w.rod(f, d+.225, u+.349, z+.817, d+.225, u+.349, z+1.153, .021, 'la_metal')
        else:
            self.window(w, d+.129, u, z+.123, width-.461, clear-.357, 6, .56)
            for side in (-1, 1):
                w.rod(f, d+.417, u+side*.107, z+.658, d+.417, u+side*.107, z+1.451, .024, 'la_metal')
                w.box(f, d*.57, u+side*(width*.5-.102), z+2.461, .174, .195, .445, 'la_lamp')
        return a, b, z+clear

    def balcony(self, w, t, z, width, depth=1.185):
        self.stats['balconies'] += 1
        rail = self.rail
        w.box(rail, depth*.5, t, z-.093, depth, width+.116, .188, 'la_Sage')
        for h in (.085, .947, 1.047):
            w.box(rail, depth, t, z+h, .061, width+.047, .059, 'la_Hearth')
        n = round(width/.123)
        for j in range(n+1):
            w.box(rail, depth, t+width*(j/n-.5), z+.531, .023, .027, .939, 'la_Hearth')
        for sign in (-1, 1):
            u = t+width*.5*sign
            w.box(rail, depth, u, z+.498, .069, .064, 1.059, 'la_Hearth')
            for h in (.085, 1.047):
                w.box(rail, depth*.5, u, z+h, depth, .045, .066, 'la_Hearth')
            for j in range(1, 10):
                w.box(rail, depth*j/10, u, z+.531, .019, .023, .938, 'la_Hearth')

    def gardenia(self):
        # The two 2 m DSM profiles peak on a right-angle ridge. Small cross
        # gables face Thunderbird Boulevard, Larkin Drive and the inner garden.
        eave, ridge = 101.478, 106.327
        self.stats.update(eave_m=eave, ridge_m=ridge)
        mx, my = -141.654, -995.831
        def hip(points):
            # Clip the two hips at the surveyed diagonal. Otherwise a
            # triangular roof corner projects into the entrance gable.
            clipped = []
            for p, q in zip(points, points[1:]+points[:1]):
                a, b = p[0]+p[1]+1121.461, q[0]+q[1]+1121.461
                if a <= 0.:
                    clipped.append(p)
                if (a > 0.) != (b > 0.):
                    clipped.append(Vector(p).lerp(Vector(q), a/(a-b)))
            slope(self.roof, clipped)
        for low, high, x_axis in [(-184.956, -129.936, True), (-1038.778, -984.113, False)]:
            def pt(t, u, h):
                return (t, my+u, h) if x_axis else (mx+u, t, h)
            a = low+10.981
            b = mx if x_axis else my
            for side in (-1, 1):
                r = side*11.773
                hip([pt(low, r, eave), pt(high, r, eave), pt(b, 0, ridge), pt(a, 0, ridge)])
                end = min(high, -1121.461-r-(my if x_axis else mx))
                self.trim.box(pt((low+end)*.5, r, eave-.091),
                              (end-low, .109, .184) if x_axis else (.109, end-low, .184), TRIM)
                for j in range(6):
                    p = pt(a+(b-a)*(j+.39)/6, side*2.76, ridge-1.069)
                    self.roof.box(p, (.328, .329, .241), 'la_Pine')
                    self.trim.box((p[0], p[1], p[2]+.151), (.44, .439, .063), ROOF)
            for t, u in ((low, a), (high, b)):
                hip([pt(t, -11.773, eave), pt(t, 11.773, eave), pt(u, 0, ridge)])
        # Record any systematic change in the cleaned footprint before using
        # the indexed roof and door edges below.
        assert (self.ring[4]-Vector((-130.55, -991.43))).length < .02
        for j, w in enumerate(self.walls):
            cuts, gaps = [], []
            band = self.base+3.172
            mid = w.w*.5
            if j == 4:
                d, u = opening(w, self.entry)
                self.stats['recess_m'] = round(-d, 5)
                assert -2.92 < d < -2.90
                gaps.append(self.portal(w, d, u, self.base, 5.421, 4.296, .427))
                band = self.base+5.934
                self.gable(w, .438, mid, w.w+.438, eave, 105.941, 8.62)
                w.box(self.trim, .224, mid, self.base+8.686, .572, 5.724, 5.706, TRIM)
                for level in (2, 3):
                    z = self.base+level*2.846+.391
                    for sign in (-1, 1):
                        self.window(w, .547, mid+sign*1.369, z, 2.185, 1.819, 2, .834)
                for z in (self.base+5.739, self.base+8.661, eave-.009):
                    w.box(self.trim, .497, mid, z, .476, 5.986, .175, 'la_Paver')
                for sign in (-1, 1):
                    t = mid+sign*3.067
                    z = self.ground(w.p(.544, t, 0).xy)
                    w.box(self.entrywork, .487, t, z+.603, 1.171, 1.129, 1.458, 'la_Russet')
                    w.box(self.entrywork, .482, t, z+1.243, 1.316, 1.298, .192, 'la_Paver')
                    self.block('Brick pier', w, .484, t, z+.578, 1.181, 1.167, 1.393)
                w.box(self.entrywork, 1.092, mid-3.067, self.base+.771, .058, .954, .359, TRIM)
                self.address(w, 1.126, mid-3.067, self.base+.767, '6309', .251)
                self.walk('Gardenia lobby', (-127.37, -980.47), (-135.09, -989.871), 2.624)
            elif w.w > 6.:
                # The paired balconies on the six main street gables sit
                # behind the front plane of the adjacent projected windows.
                street = j in (0, 8, 12, 16, 60, 64)
                yard = j in (45, 48, 54, 30)
                end = j in (20, 55, 56)
                if street or yard or end:
                    n = 2 if j == 55 else 1
                    for k in range(n):
                        t = (k+.5)*w.w/n
                        self.gable(w, .531, t, w.w/n-.039, eave,
                                   eave+(3.486 if n == 2 else 3.761), 8.863)
                if j == 20:
                    # Driveway polygon 211 terminates at this end of the north wing.
                    _, t = opening(w, (-180.97, -984.61))
                    z = self.ground(w.p(.331, t, 0).xy)
                    gaps.append((t-2.692, t+2.692, z+2.718))
                    w.box(self.body, -.749, t, z+1.243, .122, 5.531, 2.988, INK)
                    w.box(self.trim, -.297, t, z+2.711, 1.162, 5.823, .157, 'la_Paver')
                    for i in range(17):
                        w.box(self.trim, -.677, t, z+.081+i*.15, .051, 5.314, .124, SLATE)
                    for u in (t-2.694, t+2.694):
                        w.box(self.body, -.337, u, z+1.235, 1.012, .095, 3.078, 'la_Hearth')
                # Three storeys of paired upper windows, a ground-level lintel
                # course and narrow projecting bay hoods visible from the street.
                n = max(2, round(w.w/3.939))
                width = min(2.872, w.w/n-.614)
                side = -1 if j in (0, 60, 64, 48) else 1
                for k in range(n):
                    t = (k+.5)*w.w/n
                    deck = (street or yard or end) and k == (n-1 if side > 0 else 0)
                    for level in range(4):
                        z = self.base+level*2.846
                        if deck and level:
                            cuts.append(self.window(w, -.026, t, z+.111, width-.324, 2.207, 3, 0.))
                            self.balcony(w, t, z+.035, width+.107)
                        elif street and level:
                            w.box(self.trim, .693, t, z+1.412, 1.343, width+.454, 2.848, TRIM)
                            self.window(w, 1.377, t, z+.461, width, 1.783, 3)
                            if level == 3:
                                slope(self.trim, [w.p(d, t+u, z+2.939-d*.213) for d, u in
                                      ((.011, -1.849), (1.794, -1.849), (1.794, 1.849), (.011, 1.849))],
                                      .071, SLATE)
                        else:
                            cuts.append(self.window(w, -.026, t, z+.539, width, 1.702, 3))
                            if level == 0:
                                w.box(self.trim, .132, t, z+2.411, .216, width+.396, .221, 'la_Paver')
            elif w.w > 2.75:
                for level in range(4):
                    z = self.base+2.846*level
                    cuts.append(self.window(w, -.026, mid, z+.689, min(w.w-.602, 1.871), 1.475, 2))
            self.wall(w, eave, band, cuts, gaps)
        self.walk('Larkin frontage', (-127.39, -1042.136), (-127.37, -980.47))
        self.walk('Gardenia north', (-176.739, -980.13), (-127.37, -980.47))
        for x, y in [(-136.33, -982.723), (-129.011, -990.745)]:
            self.tree(x, y, 4.881, .087, True)
        for x, y, h in [(-175.856, -1018.446, 7.91), (-161.746, -1032.754, 7.04),
                        (-156.584, -1013.976, 5.279), (-168.381, -1010.996, 4.816),
                        (-181.275, -1012.539, 8.13), (-178.14, -1026.216, 6.63)]:
            self.tree(x, y, h, .145)
        self.bed(-184.936, -1039.225, -153.604, -1008.025)
        self.hedge((-137.895, -982.574), (-175.41, -982.453), .853)
        self.hedge((-129.714, -994.073), (-129.651, -1036.314), .969)
        for a, b in [((-170.714, -1008.537), (-160.481, -1008.119)),
                     ((-154.362, -1014.161), (-154.853, -1027.346))]:
            self.hedge(a, b, 1.074, .487)
        # A curved path and planted inset on hardscape 439 enclose the
        # garden. Keep the sloping walk and its approaches unobstructed.
        for x, y in ((-172.92, -1016.692), (-164.212, -1026.736)):
            z = self.ground((x, y))
            w = Wall((x, y), (x+1, y+.933))
            for u in (-.819, .819):
                w.box(self.entrywork, 0, u, z+.183, .472, .152, .584, 'la_Paver')
            for j in range(5):
                w.box(self.entrywork, (j-2)*.117, 0, z+.472, .105, 2.213, .072, 'la_oak')
            self.block('Garden bench', w, 0, 0, z+.215, .578, 2.2, .612)

    def bay(self, w, t, floor, width=2.476):
        # Two angled cheeks and projecting mullioned windows, with a
        # shingle band separating the upper and lower rows.
        edge = width*.5
        pts = [w.p(d, t+u, 0).xy for d, u in ((.061, -edge-.37), (.557, -edge),
                                               (.557, edge), (.061, edge+.37))]
        for i, (p, q) in enumerate(zip(pts, pts[1:])):
            face = Wall(p, q)
            panel(self.skin, face, 0., 0., face.w, floor-.395, floor+5.69, SLATE)
            for j in range(2):
                width = face.w-(.296 if i == 1 else .153)
                z = floor+.624+j*2.879
                self.window(face, 0., face.w*.5, z, width, 1.79, 3 if i == 1 else 1)
                face.box(self.trim, .061, face.w*.5, z+1.935, .187, face.w+.079, .151, TRIM)
                for k in range(4):
                    face.box(self.trim, .052, face.w*.5, z-.267-k*.124, .047, face.w, .016, ROOF)
            face.box(self.trim, .078, face.w*.5, floor+5.641, .23, face.w+.061, .142, TRIM)
        slope(self.trim, [w.p(d, t+u, floor+5.853-d*.215) for d, u in
              ((-.046, -edge-.514), (.887, -edge-.514), (.887, edge+.514), (-.046, edge+.514))])

    def azalea(self):
        assert (self.ring[7]-Vector((-255.45, -1062.57))).length < .02
        # The front walk gives seven separate door axes between paired
        # corner homes at either end. These are the GIS walkway centres.
        front = self.walls[6]
        axes = [-246.07, -241.26, -236.36, -227.925, -223.06, -218.18, -213.54]
        bays = [-249.097, -243.779, -238.789, -233.908, -230.292,
                -225.593, -220.572, -215.879, -209.014]
        toe = self.toe
        # Three changes in ridge height follow the westward fall. Each
        # cross section is closed at the step in the party wall.
        bands = [(-255.862, -241.261, 82.181), (-241.261, -227.925, 82.757),
                 (-227.925, -213.537, 83.483), (-213.537, -202.239, 84.277)]
        self.stats['ridge_steps_m'] = [h+9.125 for _, _, h in bands]
        def level(x):
            return next((h for a, b, h in bands if a-.005 <= x <= b+.005), 84.277)
        for a, b, h in bands:
            for y in (-1061.975, -1077.826):
                slope(self.roof, [(a, y, h+5.749), (b, y, h+5.749),
                                  (b, -1069.714, h+9.125), (a, -1069.714, h+9.125)])
                self.trim.box(((a+b)*.5, y, h+5.621), (b-a+.017, .117, .194), TRIM)
            for t, j in ((a, 1), (b, -1)):
                patch(self.roof, [(t, -1069.714+j*7.494, h+5.312), (t, -1069.714, h+9.012),
                                  (t, -1069.714-j*7.494, h+5.312)], SLATE)
            for x in (a+.936, b-1.027):
                for y in (-1068.322, -1072.144):
                    self.trim.box((x, y, h+8.493 if y > -1070 else h+8.228),
                                  (.408, .341, .281), ROOF)
            crown = min(h+10.674, self.stats['reference_top_m'])
            x = (a+b)*.5-.073
            self.roof.box((x, -1068.281, (crown+h+7.429)*.5), (.753, .839, crown-h-7.429), SLATE)
            self.trim.box((x, -1068.281, crown-.338), (.927, .998, .135), TRIM)
            self.trim.box((x, -1068.281, crown-.172), (.471, .588, .292), INK)
            self.trim.box((x, -1068.281, crown-.029), (.987, .963, .058), ROOF)
        gaps = []
        for i, x in enumerate(axes):
            _, t = opening(front, (x, -1062.57))
            z = self.ground(front.p(.106, t, 0.).xy)+.081
            gaps.append(self.portal(front, -.663, t, z, 1.193, 2.723, .357, True))
            if i in (0, 1, 4, 6):
                slope(self.trim, [front.p(d, t+u, z+3.097-d*.447) for d, u in
                      ((-.081, -.958), (.851, -.958), (.851, .958), (-.081, .958))])
                for u in (-.867, .867):
                    front.box(self.trim, .682, t+u, z+1.335, .138, .158, 2.829, TRIM)
            self.walk('Azalea entrance '+str(i+1), (x, -1060.222), (x, -1062.671), .842)
        for a, b, h in bands:
            ta, tb = max(0., front.o.x-b), min(front.w, front.o.x-a)
            z = h+5.72
            prev = ta
            for l, r, top in sorted(gaps)+[(tb, tb, toe)]:
                if r < ta or l > tb:
                    continue
                panel(self.body, front, 0., prev, min(l, tb), toe, z, INK)
                panel(self.body, front, 0., max(l, ta), min(r, tb), top, z, INK)
                prev = max(prev, r)
            self.surface(front, ta, tb, h-.524, z, 'la_Soot',
                         [(l, r, toe, high) for l, r, high in gaps], True)
        for x in bays:
            h = level(x)
            _, t = opening(front, (x, -1062.57))
            self.bay(front, t, h, 2.119 if -245 < x < -213 else 2.484)
        for x in (-250.881, -230.146, -207.494):
            _, t = opening(front, (x, -1062.57))
            h = level(x)
            self.gable(front, .747, t, 8.678 if x != -230.146 else 5.464,
                       h+5.778, h+9.091, 7.921, SLATE)
        for x in (-253.892, -236.967, -217.55, -204.347):
            u = front.o.x-x
            z = self.ground(front.p(.197, u, 0).xy)
            front.rod(self.rail, .172, u, z+.062, .172, u, level(x)+5.689, .042, SLATE)
        for j in (5, 7):
            w = self.walls[j]
            gaps = []
            west = j == 7
            h = 82.181 if west else 84.277
            for k, y in enumerate((-1064.98, -1075.311) if west else (-1064.25, -1075.42)):
                d, t = opening(w, self.entry if west and k == 0 else (w.o.x, y))
                if west and k == 0:
                    self.stats['recess_m'] = round(-d, 5)
                    z = self.base
                else:
                    d = -.774
                    z = self.ground(w.p(0., t, 0).xy)+.063
                gaps.append(self.portal(w, d, t, z, 1.441, 2.718, .116, True))
                for side in (-1, 1):
                    w.box(self.trim, .579, t+side*.796, z+1.463, .172, .173, 2.938, TRIM)
                slope(self.trim, [w.p(r, t+u, z+3.279-r*.495) for r, u in
                      ((-.076, -1.121), (1.206, -1.121), (1.206, 1.121), (-.076, 1.121))])
            self.wall(w, h+5.72, h+5.72, gaps=gaps)
            for t in (w.w*.363, w.w*.641):
                self.bay(w, t, h, 2.363)
            self.gable(w, .271, w.w*.5, w.w-.279, h+5.736, h+9.228, 5.231, SLATE)
        # South-facing roof lights and deep eaves over the patio doors.
        for j in range(5):
            w = self.walls[j]
            for low, high, h in bands:
                a, b = max(0., low-w.o.x), min(w.w, high-w.o.x)
                if w.w < 1.:
                    a, b = 0., w.w if low <= w.o.x <= high else 0.
                if b <= a:
                    continue
                z = h+5.685
                panel(self.body, w, 0., a, b, toe, z, INK)
                self.surface(w, a, b, h-.651, z, 'la_Soot', [], True)
            if w.w < 1.:
                continue
            n = round(w.w/4.595)
            for k in range(n):
                t = w.w*(k+.5)/n
                h = level(w.o.x+t)
                self.window(w, .121, t, h+.137, 2.508, 2.146, 3, .744)
                w.box(self.trim, .574, t, h+4.186, 1.107, 2.635, 3.312, SLATE)
                self.window(w, 1.138, t, h+3.335, 2.149, 2.015, 2, .761)
                for z, width, depth in ((h+3.319, 3.531, 1.878), (h+6.579, 3.147, 1.647)):
                    slope(self.trim, [w.p(r, t+u, z-r*.468) for r, u in
                          ((-.824, -width/2), (depth, -width/2), (depth, width/2), (-.824, width/2))])
                    w.box(self.trim, depth, t, z-depth*.468-.067, .086, width, .126, TRIM)
        self.walk('Azalea corner', (-259.51, -1060.30), (-255.242, -1064.411), 1.244)
        self.walk('Hawthorn Lane', (-259.51, -1060.30), (-199.93, -1059.85))
        self.walk('West Mall return', (-259.51, -1060.30), (-259.49, -1079.215))
        self.walk('Bruce Todd Lane', (-199.93, -1059.85), (-199.621, -1082.191))
        # The address cap is set back from the pedestrian corner.
        w = Wall((-255.35, -1061.893), (-256.35, -1061.893))
        z = self.ground(w.o.xy)
        w.box(self.entrywork, 0., 0., z+.137, .814, 1.521, .594, 'la_Hearth')
        w.box(self.entrywork, 0., 0., z+.461, .887, 1.614, .219, 'la_Paver')
        self.address(w, .451, 0., z+.463, '6388', .185)
        self.block('Address cap', w, 0., 0., z+.231, .894, 1.602, .692)
        spans = [-253.616]+axes+[-202.914]
        for i, (a, b) in enumerate(zip(spans, spans[1:])):
            self.hedge((a+.971, -1061.571), (b-.946, -1061.595), .862+.061*(i%3), .342)
        for x in (-257.011, -201.377):
            self.hedge((x, -1066.516), (x, -1073.821), .971, .48)
        for x in (-252.387, -242.583, -232.357, -220.73, -211.439, -204.881):
            self.tree(x, -1058.686, self.rng.uniform(5.416, 7.338), .138)
        for x, y in [(-261.108, -1066.284), (-261.163, -1075.118), (-197.662, -1070.38)]:
            self.tree(x, y, 7.411, .154)
        for x in (-246.831, -235.581, -221.03, -215.988):
            for j in range(14):
                y = -1078.158-j*.203
                z = self.ground((x, y))
                self.trim.box((x, y, z+.504), (.071, .181, 1.221), 'la_oak')
            for h in (.246, .945):
                self.trim.box((x, -1079.473, self.ground((x, -1079.473))+h), (.131, 2.871, .106), 'la_oak')
            self.block('Patio fence', Wall((x, -1079.473), (x, -1078.473)), 0., 0.,
                       self.ground((x, -1079.473))+.513, .127, 2.878, 1.182)


def build(scene):
    assert scene.unit_settings.scale_length == 1.
    frame = scene.objects['EPSG 32610 · Garden frame']
    tin = Grade(scene)
    col = group(scene, '121 | Larkin Drive · Gardenia and Azalea', MODULE)
    col['sources'] = 'VBL10224 VBL10133, entrances, hardscape 57 211 439 450 798, routes, HRDEM, UBCPT, Village Gate Homes, D11'
    records = json.loads((ROOT/'Build/Phase1/buildings.json').read_text(encoding='utf8'))
    materials()
    report = dict(cameras=VIEWS, walks=[])
    for code in SITES:
        record, = [r for r in records if r['code'] == code]
        house = Exterior(scene, col, frame, tin, record)
        if code == 'GARD':
            house.gardenia()
        else:
            house.azalea()
        house.emit()
        report[code] = house.stats
        report['walks'].extend(house.walks)
    for label, eye, target, lens in [
            ('GardeniaEntry', (-117.204, -970.82), (-134.17, -988.448, 95.719), 20.421),
            ('GardeniaLawn', (-183.303, -1036.417), (-156.786, -1010.259, 97.124), 23.612),
            ('AzaleaCorner', (-267.028, -1054.532), (-254.917, -1066.081, 85.561), 22.138),
            ('AzaleaLane', (-248.218, -1048.176), (-232.487, -1062.571, 86.052), 21.151)]:
        camera(col, label, (*eye, house.ground(eye)+1.646), target, lens).parent = frame
    bpy.context.view_layer.update()
    return report
