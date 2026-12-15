"""Nine on the Park, VBL10158. Exterior in a frame fitted to the UBC east wall.

Read-only input is the surveyed 53-corner shell. The caller retires both the
blockout and the unverified NINE | Campus envelope after building this layer.
See Documentation/Research/RecreationStudies_Nine.md for source distinctions.
"""
from math import atan2, ceil, cos, pi, sin, tau
import random

import bpy
from mathutils import Matrix, Vector
from Campus_Access import Grade, camera, group
import Garden_Materials as gm
from Maquette import Form
from Street_Trees import _Tree


MODULE = 'NineMall'
VIEWS = ('NinePark', 'NineEagles')
UID = 'VBL10158'
ORIGIN = (508.33100187, -854.97888176, 0.)
ROTATION = .4876291063623
SILL = 94.52
EAVE = 103.53
SCANS = {
    'Nine | Lime render': ('Architecture/concrete_wall_007_base.jpg', [1.98, 1.82, 1.52]),
    'Nine | Cornice': ('Architecture/concrete_wall_007_base.jpg', [2.19, 2.05, 1.81]),
    'Nine | Basalt': ('Architecture/concrete_wall_007_base.jpg', [.94, .98, .98]),
    'Nine | Runoff': ('Architecture/concrete_wall_008_base.jpg', [.80, .75, .67]),
    'Nine | Hebe': ('Architecture/concrete_wall_007_base.jpg', [.080, .178, .040]),
    'Nine | Slate': ('Architecture/concrete_wall_007_base.jpg', [.142, .145, .151]),
}


class _EaglesTree(_Tree):
    """Narrow street-tree habit, sharing the Main Mall bark and folded leaves."""
    def __init__(self, seed, height):
        super().__init__(0)
        self.seed = seed
        self.rng = random.Random(seed)
        self.height = height

    def structure(self):
        r = self.rng
        h = self.height
        stem = [Vector((.019*z + .045*sin(z), .052*sin(z*1.4), z))
                for z in (-.23, .05, .24, .58, 1.14, 1.75, 2.39, 3.04, 3.66, 4.4, h*.67, h*.81, h-.4)]
        self.tube(stem, [.244,.201,.146,.139,.126,.121,.101,.092,.076,.055,.036,.022,.011], 15)
        for i in range(6):
            a = i*tau/6+r.uniform(-.22,.22)
            self.limb(stem[2], Vector((.47*cos(a),.47*sin(a),-.076)), .068,.018,4,7,a,-.028)
        for i in range(13):
            a = i*2.399+r.uniform(-.27,.27)
            base = stem[min(11,6+i//2)]
            reach = (1.-i*.041)*r.uniform(1.14,1.54)
            tip = base+Vector((reach*cos(a),reach*sin(a),min(h-.5-base.z,r.uniform(1.81,2.93))))
            arm = self.limb(base,tip,.051-i*.002,.012,6,7,a,-.15)
            for j in (3,5,6):
                theta = a+r.uniform(.37,1.33)*(-1 if j==5 else 1)
                end = arm[j]+Vector((.394*cos(theta),.394*sin(theta),r.uniform(.36,.82)))
                fork = self.limb(arm[j],end,.016,.005,3,5,theta,-.066)
                self.tips.append((tuple(fork[1]),tuple(fork[3])))


def _materials():
    def existing(label, tile=1.):
        key = 'Nine/' + label
        gm.materials[key] = bpy.data.materials[label]
        gm.meters[key] = tile
        return key

    # Copies retain the packed normals, roughness and macro ageing nodes.
    for label, (file, tint) in SCANS.items():
        source = 'Garden | Cast' if '008' in file else 'Garden | Coping'
        mat = bpy.data.materials[source].copy()
        mat.name = label
        mix = next(n for n in mat.node_tree.nodes if n.type == 'MIX_RGB'
                   and n.blend_type == 'MULTIPLY' and not n.inputs[2].is_linked)
        mix.inputs[2].default_value = (*tint, 1.)
        mat.diffuse_color = (*[v * .21 for v in tint], 1.)
        key = label[7:]
        gm.materials['Nine/' + key] = mat
        gm.meters['Nine/' + key] = .67 if key == 'Hebe' else 2.65
    for key, color, rough, metal in [
            ('Bronze', (.019, .020, .021), .34, .63),
            ('Patina', (.067, .061, .047), .56, .38),
            ('Leaf', (.037, .078, .013), .62, .0),
            ('Bud', (.091, .141, .022), .68, .0),
            ('Shade', (.011, .027, .006), .78, .0),
            ('Joint', (.122, .121, .108), .80, .0),
            ('Drip', (.088, .082, .064), .84, .0)]:
        gm.basic('Nine/' + key, color, rough, metal, 'Nine | ' + key)
    return ([existing('Street | Reflected daylight ' + str(i)) for i in range(5)],
            existing('IBLC | Blind'), existing('Garden | Aluminium'))


def build(scene):
    assert scene.unit_settings.scale_length == 1.
    assert (scene['Easting'], scene['Northing']) == (481536, 5457152)
    src, = [o for o in scene.objects if o.name.startswith('BLD_NINE_')]
    assert src['uid'] == UID and 'NINE | Campus envelope' in scene.objects
    col = group(scene, '88 | Eagles Drive · Nine on the Park', MODULE)
    col['sources'] = 'UBCV VBL10158, D13 Aug 2024, The University Homes 9604/9606/9607/9608, Living in UBC'
    frame = bpy.data.objects.new('NINE | UTM east wall datum', None)
    col.objects.link(frame)
    frame.empty_display_size = .08
    frame.location = ORIGIN
    frame.rotation_euler.z = ROTATION
    frame['skip_godot'] = True
    M = Matrix.Translation(ORIGIN) @ Matrix.Rotation(ROTATION, 4, 'Z')
    W = M.inverted() @ src.matrix_world
    points = [W @ v.co for v in src.data.vertices]
    peak = max(v.z for v in points)
    assert abs(peak - 108.0741) < .002 and len(points) == 106
    assert min(v.xy.length for v in points) < .002
    tin = Grade(scene)
    rng = random.Random(10158)
    glass, blind, aluminium = _materials()
    render, white, stone, cast, green, slate = ['Nine/' + x for x in (
        'Lime render', 'Cornice', 'Basalt', 'Runoff', 'Hebe', 'Slate')]
    black, patina, leaf, bud, shade, joint, drip = ['Nine/' + x for x in (
        'Bronze', 'Patina', 'Leaf', 'Bud', 'Shade', 'Joint', 'Drip')]
    stats = dict(uid=UID, peak_m=round(peak, 4), windows=0, gables=0, doors=[],
                 courses=0, stair_treads=0, terrain_m=[], door_fit_m=None)
    wall, trim, slatework, glazing, iron = (Form() for _ in range(5))
    masonry, treads, planting, leaves = (Form() for _ in range(4))

    def ground(x, y):
        return tin(*(M @ Vector((x, y, 0.))).xy)

    def box(f, x, y, z, a, b, h, k):
        assert min(a, b, h) > 0., (x, y, z, a, b, h)
        f.box((x, y, z), (a, b, h), k)

    def solid(label, p, size, rotation=None):
        assert min(size) > 0.
        o = bpy.data.objects.new('NINE | ' + label, None)
        col.objects.link(o)
        o.parent = frame
        o.location = p
        if rotation is not None:
            o.rotation_euler = rotation.to_euler()
        o.empty_display_size = .04
        o['collider'] = 'box'
        o['size_m'] = list(size)

    def pipe(f, a, b, radius, k=black):
        f.stem(a, b, radius, radius, k, 8)

    def put(f, title, bevel=0.):
        obj = gm.asset(col, 'NINE | ' + title, f, bevel, (-9., 24., SILL))
        obj.parent = frame
        if bevel:
            obj.modifiers[0].segments = 1

    # Keep the entire scanned plan and the original skirt. The top plane
    # moves down to close the eaves below a new hipped roof.
    wall.add([(v.x, v.y, EAVE if v.z > 100 else v.z) for v in points],
             [tuple(p.vertices) for p in src.data.polygons], render)
    # Read the nine projecting bays and the nine recessed door planes from
    # triangles crossing the eaves. This avoids fitting a generic unit pitch.
    faces = []
    for poly in src.data.polygons:
        top = [points[j] for j in poly.vertices if points[j].z > 100.]
        if len(top) != 2:
            continue
        a, b = sorted(top, key=lambda p: p.y)
        if max(a.x, b.x) < -17.1 and b.y - a.y > 1.:
            faces.append((a.y, b.y, .5 * (a.x + b.x)))
    faces.sort()
    assert len(faces) == 18
    assert all(1.47 < b - a < 2.58 for a, b, x in faces[::2])
    assert all(3.2 < b - a < 3.9 for a, b, x in faces[1::2])
    solid('Main volume', (-8., 24., 98.1), (16., 48., 11.2))
    for lo, hi, x in faces:
        solid('West wall', ((x-15.8)/2, (lo+hi)/2, 98.1),
              (-15.8-x+.075, hi-lo, 11.24))
    for side, runs in [(-1, [(-17.16, -12.65, .9), (-12.65, -7.96, .23), (-7.96, -2.60, 1.60)]),
                       (1, [(-16.83, -12.4, .80), (-12.4, -8.04, .25), (-8.04, -3.76, .76)])]:
        for l, r, depth in runs:
            solid('End return', ((l+r)*.5, (48 if side > 0 else 0)+side*depth*.5, 98.1),
                  (r-l, depth, 11.24))

    # Hipped, asphalt-clad roof. The cap, joints and alternating slightly
    # lapped courses lie below the original highest point.
    ridge = peak - .056
    corners = [(-18.49, -2.), (.61, -2.), (.61, 49.26), (-18.49, 49.26)]
    hips = [(-8.94, 7.55), (-8.94, 7.55), (-8.94, 39.71), (-8.94, 39.71)]
    for i in range(4):
        j = (i + 1) % 4
        a, b = [Vector((*corners[k], EAVE)) for k in (i, j)]
        c, d = [Vector((*hips[k], ridge)) for k in (i, j)]
        tip = (d-c).length < .01
        slatework.add([a, b, d] if tip else [a, b, d, c],
                      [(0, 1, 2)] if tip else [(0, 1, 2, 3)], slate)
        # Shadow line immediately below each exposed shingle course.
        for row in range(1, 49):
            t = row / 49.
            p, q = a.lerp(c, t), b.lerp(d, t)
            pipe(slatework, p, q, .014, patina if row % 8 == 0 else slate)
            stats['courses'] += 1
        pipe(slatework, a, c, .05, slate)
        pipe(iron, a, b, .075)
        h = b-a
        trim.box((a+b)*.5-Vector((0., 0., .122)), (h.length, .12, .19),
                 white, Matrix.Rotation(atan2(h.y, h.x), 3, 'Z'))
        for k in range(round(h.length/.54)):
            at = a.lerp(b, (k+.5)/round(h.length/.54))
            R = Matrix.Rotation(atan2(h.y, h.x), 3, 'Z')
            trim.box(at + R @ Vector((0, .40, -.209)), (.056, .78, .094), white, R)
    pipe(slatework, (-8.94, 7.55, ridge), (-8.94, 39.71, ridge), .056, slate)
    # The east pitch carries paired roof lights in the tilted satellite view.
    # Count and curb dimensions are a visual fit. Keep the flashings beneath
    # the surveyed peak and above the lapped field.
    rot = Matrix.Rotation(atan2(ridge-EAVE, 9.55), 3, 'Y')
    stats['roof_lights'] = 0
    for a, b, _ in faces[1::2]:
        y = .5*(a+b)
        if not 8. < y < 39.:
            continue
        for offset in (-.411, .411):
            x = -6.265
            p = Vector((x, y+offset, EAVE+(.61-x)*(ridge-EAVE)/9.55))
            for f, distance, size, mat in (
                    (iron, .038, (1.35, .797, .09), patina),
                    (iron, .107, (1.265, .714, .131), black),
                    (glazing, .162, (1.116, .619, .054), glass[1])):
                f.box(p+rot@Vector((0,0,distance)), size, mat, rot)
            stats['roof_lights'] += 1
    # Close the overhang from below, with the same hip plan as the top.
    slatework.add([(*p, EAVE-.07) for p in corners], [(3, 2, 1, 0)], white)

    class Front:
        """Local d points out of a wall, u along it, z is CGVD2013."""
        def __init__(self, x, y, angle):
            self.o = Vector((x, y, 0.))
            self.r = Matrix.Rotation(angle, 3, 'Z')

        def p(self, d, u, z):
            return self.o + self.r @ Vector((d, u, z))

        def box(self, f, d, u, z, depth, width, height, mat):
            assert min(depth, width, height) > 0.
            f.box(self.p(d, u, z), (depth, width, height), mat, self.r)

        def window(self, z, width, height, n, upper=False, d=0., rail=False):
            # A deep perimeter, back-painted insulated glazing, uneven shades
            # and separate pressure caps. The blind sits behind the caps.
            stats['windows'] += 1
            b = self.box
            zc = z + .5*height
            b(glazing, d+.032, 0, zc, .053, width+.08, height+.08, black)
            b(glazing, d+.067, 0, zc, .022, width, height, rng.choice(glass))
            for side in (-1., 1.):
                b(trim, d+.09, side*(width*.5+.087), zc, .205, .109, height+.288, white)
            for k in range(n+1):
                u = (k/n-.5)*width
                b(iron, d+.105, u, zc, .080, .056 if k in (0,n) else .042, height+.038, black)
                if k < n and rng.random() < .40:
                    h = height*rng.uniform(.27, .96)
                    b(glazing, d+.085, u+width/(2*n), z+height-h*.5, .009, width/n-.04, h, blind)
            for zz in (z, z + height*(.74 if not upper else .69), z+height):
                b(iron, d+.117, 0, zz, .067, width+.047, .046, black)
            if not upper and n >= 3:
                b(iron, d+.115, 0, z+.39*height, .047, width, .016, black)
            for zz, depth in [(z-.093, .289), (z+height+.093, .22)]:
                b(trim, d+.087, 0, zz, depth, width+.364, .13, white)
            b(trim, d+.149, 0, z-.174, .11, width+.284, .037, stone)
            if rail:
                b(iron, d+.295, 0, z-.094, .52, width+.40, .085, black)
                for zz in (z+.043, z+.961):
                    b(iron, d+.547, 0, zz, .041, width+.36, .038, black)
                for t in range(19):
                    b(iron, d+.547, (width+.34)*(t/18-.5), z+.5, .018, .018, .922, black)
                for s in (-1,1):
                    b(iron, d+.326, s*(width+.34)*.5, z+.961, .454, .031, .038, black)

        def attic(self, width, depth, pointed=True):
            # Alternating pointed and flat-fronted dormers read from the park.
            b = self.box
            z = EAVE+.48
            h = width*.433 if pointed else 0.
            b(wall, (depth-.32)/2, 0, (z+100.7)/2, depth+.32, width, z-100.7, render)
            b(trim, (depth+.018)/2, 0, 100.68, depth+.21, width+.09, .201, white)
            b(trim, depth/2, 0, 100.565, depth+.102, width-.055, .064, stone)
            if not pointed:
                b(slatework, depth-.885, 0, z+.034, 1.98, width+.138, .094, slate)
                b(trim, depth+.016, 0, z-.132, .156, width+.124, .094, white)
                return
            stats['gables'] += 1
            half = width*.417
            for side in (-1, 1):
                b(iron, depth-.355, side*width*.46, z+.008, 1.015, width*.117, .098, black)
            for span, mat in ((.0, white), (.078, black)):
                for side in (-1., 1.):
                    a = self.p(depth+.052, side*half, z+span)
                    c = self.p(depth+.052, 0., z+h+span)
                    pipe(trim, a, c, .064 if span == 0 else .043, mat)
            # Close each rake down to the roof. Its slope crosses the hip,
            # so a short inner cheek also seals the triangular return below.
            verts = [self.p(d, u, zz) for d in (depth, depth-4.62)
                     for u, zz in ((-half,z), (half,z), (0.,z+h))]
            wall.add(verts, [(0,1,2),(5,4,3)], render)
            slatework.add(verts, [(1,4,5,2),(2,5,3,0)], slate)
            for side in (-1, 1):
                end = self.p(depth-4.62, side*half, EAVE-.02)
                cheek = [self.p(u,side*half,v) for u,v in (
                    (depth-.04,EAVE-.02), (depth-.04,z), (depth-4.62,z))]
                wall.add(cheek+[end], [(0,3,2,1) if side < 0 else (0,1,2,3)], render)
            b(trim, depth+.014, 0., z+.249, .092, .272, .314, white)
            for n in range(4):
                b(iron, depth+.066, 0., z+.169+.052*n, .024, .164, .019, patina)

        def running_bond(self, length, low, top, cutouts=()):
            # Expose the stippled scan in the narrow joints, and avoid any
            # hidden paint quads behind the windows.
            for row in range(int((top-low)/.081)):
                u = -length*.5 - .111*(row%2)
                z = low+.081*row
                while u < length*.5:
                    l, r = max(u, -length*.5)+.003, min(u+.222, length*.5)-.003
                    if r-l > .024 and not any(a < (l+r)/2 < b and bottom < z < head
                                               for a,b,bottom,head in cutouts):
                        depth = rng.uniform(.007, .011)
                        masonry.add([self.p(depth, uu, zz) for uu, zz in (
                            (l,z), (r,z), (r,z+.075), (l,z+.075))], [(0,1,2,3)],
                            white if rng.random() < .78 else render)
                    u += .222

        def pipework(self, t):
            for lo, hi, d in [(93.2, 100.046, .157), (100.31, 103.38, .295)]:
                pipe(iron, self.p(d, t, lo), self.p(d, t, hi), .054)
                for z in (lo+.42, hi-.19):
                    b = self.box
                    b(iron, d*.5, t, z, d+.141, .139, .044, patina)
            pipe(iron, self.p(.157, t, 100.046), self.p(.295, t, 100.31), .055)
            pipe(iron, self.p(.295, t, 103.38), self.p(.793, t, EAVE), .055)

    def hedge(x, lo, hi, bottom, top, depth):
        """A clipped body, irregular rim and small branching shoots."""
        length = hi-lo
        assert length > .3 and top > bottom
        box(planting, x, (lo+hi)/2, (bottom+top)/2, depth, length, top-bottom, green)
        for j in range(ceil(length*35)):
            y = rng.uniform(lo, hi)
            dx = rng.uniform(-.5, .5)*depth
            sign = rng.choice((-1, 1))
            if j % 3:
                dx = sign*depth*.499
                z = rng.uniform(bottom+.04, top)
            else:
                z = top
            p = Vector((x+dx, y, z))
            for q in range(3):
                yaw = rng.random()*tau
                v = Vector((.054*cos(yaw), .054*sin(yaw), rng.uniform(-.02, .05)))
                w = Vector((.024*sin(yaw), -.024*cos(yaw), .024))
                tip = p+v*1.8
                leaves.add([p, p+v+w, tip, p+v-w, p+v+Vector((0,0,.015))],
                           [(0,1,4), (1,2,4), (2,3,4), (3,0,4)],
                           rng.choice((leaf, leaf, shade, bud)))
        solid('Clipped hedge', (x,(lo+hi)/2,(bottom+top)/2), (depth,length,top-bottom))

    def porch(x, y):
        f = Front(x, y, pi)
        b = f.box
        z = SILL
        door = M @ f.p(.115, 0, z)
        stats['doors'].append([round(v,4) for v in door])
        b(iron, .05, 0., z+1.346, .122, 1.111, 2.693, black)
        b(glazing, .119, 0., z+1.495, .028, .912, 2.29, rng.choice(glass))
        for t in (-.482, -.237, 0, .237, .482):
            b(iron, .164, t, z+1.31, .062, .028, 1.986, black)
        for h in (.271, 1.066, 1.828, 2.296, 2.639):
            b(iron, .16, 0, z+h, .082, .976, .059, black)
        pipe(iron, f.p(.217,-.413,z+.961), f.p(.217,-.413,z+1.314), .021, aluminium)
        b(iron, .095, -.672, z+1.30, .168, .269, .167, black)
        b(iron, .19, -.672, z+1.338, .021, .225, .018, aluminium)
        b(trim, .081, -.672, z+1.62, .169, .258, .105, stone)
        b(iron, .16, -.672, z+1.916, .19, .129, .26, black)
        b(iron, .228, -.672, z+1.916, .074, .11, .204, white)
        b(iron, .55, 0., z+2.82, 1.28, 1.547, .164, black)
        for side in (-1, 1):
            pipe(iron, f.p(.10,.653*side,z+3.283), f.p(1.131,.653*side,z+2.885), .017)
        # The landing is connected to the sampled foothold by a smooth
        # capsule collider beneath individual stone risers and cut nosings.
        toe, landing, width = -21.80, -19.32, 1.289
        low = ground(toe, y)+.011
        stats['terrain_m'].append(round(low-.011, 4))
        count = ceil((z-low)/.18)
        run, rise = (landing-toe)/count, (z-low)/count
        assert .099 < rise < .181 and run > .288
        stats['stair_treads'] += count
        for i in range(count):
            xx = toe+(i+.5)*run
            zz = low+(i+1)*rise
            box(treads, xx, y, (low+zz)/2-.1, run, width, zz-low+.2, stone)
            box(treads, xx-run*.5+.024, y, zz-.019, .081, width+.025, .046, white)
            box(treads, xx-run*.5+.088, y, zz+.003, .024, width-.112, .009, joint)
        deck = (x+landing)/2
        box(treads, deck, y, z-.546, x-landing, width, 1.092, stone)
        solid('Landing', (deck, y, z-.424), (x-landing, width, .848))
        a, c = Vector((toe, y, low)), Vector((landing, y, z))
        R = Matrix.Rotation(-atan2(z-low, landing-toe), 3, 'Y')
        solid('Entry incline', (a+c)*.5+R@Vector((0,0,-.114)), ((c-a).length,width,.228), R)
        for side in (-1, 1):
            t = y+side*.84
            q = ground(-22.53, t)
            box(masonry, -22.53, t, q+.313, .418, .414, .944, joint)
            for i in range(4):
                box(masonry, -22.53, t, q+.098+.192*i, .431, .43, .184, stone)
            box(masonry, -22.53, t, q+.807, .488, .491, .077, white)
            solid('Gate pier', (-22.53,t,q+.368), (.458,.458,.946))
        # Small sloped apron follows the original grade. No extra road physics.
        for i in range(3):
            l, r = -23.+i*.4+.003, -22.6+i*.4-.003
            treads.add([(u,v,ground(u,v)+.016) for u,v in (
                (l,y-.615), (r,y-.615), (r,y+.615), (l,y+.615))], [(0,1,2),(0,2,3)], stone)

    for i, ((lo, hi, x), (a, b, front)) in enumerate(zip(faces[::2],faces[1::2])):
        y = .599 if i == 0 else .5*(lo+hi)
        u = .5*(a+b)
        entry = Front(x, y, pi)
        porch(x, y)
        entry.window(98.24, .654, 2.032, 1)
        entry.box(trim, .062, 0, 100.686, .16, hi-lo+.01, .119, white)
        entry.pipework(-.67)
        bay = Front(front, u, pi)
        bay.running_bond(b-a, 93.41, 97.516, [(-1.21,1.21,94.89,97.09)])
        bay.window(94.936, 2.44, 2.139, 3)
        bay.window(98.001, 2.44, 2.173, 3)
        bay.box(trim, .057, 0, 97.54, .199, b-a+.016, .079, white)
        depth = -front
        extension = 18.732-depth
        bay.attic(b-a-.062, extension, pointed=i%2 == 0)
        bay.window(100.882, 2.167, 2.431, 3, upper=True, d=extension, rail=True)
        # Small positive garden setbacks preserve the continuous public walk.
        h0 = ground(-22.536, u)
        gate_end = y+1.083
        gate_next = (sum(faces[(i+1)*2][:2])*.5-1.083) if i < 8 else 47.882
        span = gate_next-gate_end
        box(masonry, -22.54,(gate_next+gate_end)/2,h0+.18,.294,span,.567,joint)
        for row in range(2):
            n = round(span/.55)+row
            for k in range(n):
                box(masonry, -22.54, gate_end+(k+.5)*span/n,h0+.115+row*.224,.323,
                    span/n-.009,.214,stone)
        box(masonry,-22.54,(gate_next+gate_end)/2,h0+.491,.368,span,.081,white)
        solid('Retaining course',(-22.54,(gate_next+gate_end)/2,h0+.191),(.347,span,.676))
        hedge(-21.854,gate_end,gate_next,h0+.28,h0+1.67+rng.uniform(-.05,.05),1.04)
        # Separate garden-side openings and alternating projections. The full
        # vehicle ramp cut and garage remain deferred, preserving the TIN.
        rear = Front(0., u-.43, 0.)
        rear.window(95.03, 2.32, 2.041, 3)
        rear.window(98.10, 2.474, 2.004, 3)
        rear.box(trim, .063, 0, 100.658, .178, 5.32, .127, white)
        rear.pipework(1.97)
        if i%2 == 0:
            rear.attic(3.09, .821)
            rear.window(101.104, 1.721, 2.005, 3, True, .821)
        else:
            rear.window(101.104, 2.012, 1.96, 3, True)
        r = ground(1.614, u)
        box(masonry, 1.621, u, r+.252, .29, b-a, .966, cast)
        solid('Rear garden wall', (1.621,u,r+.252),(.29,b-a,.966))
        hedge(1.48, a, b, r+.50, r+1.799,.677)
        for j in range(7):
            t = rng.uniform(a+.078,b-.078)
            length = rng.uniform(.088,.55)
            box(masonry,1.767,t,r+.711-length*.5,.006,rng.uniform(.01,.045),length,drip)

    # The end facing Eagles Drive has two unequal returns, one side-facing
    # gable and a narrow stair-light. The larger windows face Thunderbird.
    for sign, panels in [(-1, [(-14.897,-.904,4.51),(-10.305,-.233,4.68),(-5.28,-1.60,5.362)]),
                         (1, [(-14.61,48.843,4.4),(-10.22,48.323,4.35),(-5.899,48.833,4.27)])]:
        for j,(x,y,w) in enumerate(panels):
            f = Front(x, y, sign*pi/2)
            f.box(trim, .069, 0, 97.52, .181, w, .107, white)
            f.box(trim, .087, 0, 100.676, .224, w, .113, white)
            if sign < 0:
                f.running_bond(w, 93.89, 97.5, [(-.44,.44,95.067,96.93)] if j == 1 else [])
            if sign > 0 or j == 1:
                f.window(95.084, .80 if sign < 0 else 1.92, 1.835, 1 if sign < 0 else 3)
                f.window(98.218, .80 if sign < 0 else 1.92, 1.821, 1 if sign < 0 else 3)
            if j == 1:
                depth = 2.2+y if sign < 0 else 49.51-y
                f.attic(3.278, depth)
                f.window(101.389, 1.482, 1.759, 3, True, depth)
            else:
                f.window(101.389, 1.474, 1.759, 3, True)
            if j == 2:
                f.pipework(-w*.403)
    box(wall,-15.93,47.414,104.86,.726,.712,4.35,render)
    box(trim,-15.93,47.414,107.114,.862,.843,.161,white)
    for sx in (-.311,.311):
        for sy in (-.31,.31):
            box(iron,-15.93+sx,47.414+sy,107.414,.029,.032,.494,black)
    box(iron,-15.93,47.414,107.682,.811,.814,.073,black)

    # No survey-tree IDs in this frontage strip. Set the photo-indicated
    # deciduous row only into the three curb extensions, clear of parking,
    # the continuous walking line and the mapped first doorway.
    stats['estimated_trees'] = []
    for i, (x, y, h) in enumerate(((-25.256,.60,8.14), (-25.26,21.86,7.84),
                                   (-25.22,25.45,8.35), (-25.22,48.88,8.51))):
        root = M @ Vector((x, y, 0))
        z, surface, normal = tin.hit(root.x, root.y)
        assert surface == 5 and normal > .93, (i, z, surface)
        wood = bpy.data.materials['Mall | Fissured oak bark']
        pigment = bpy.data.materials['Mall | Summer oak']
        mesh = _EaglesTree(101580+i, h).mesh(wood, pigment)
        mesh.name = 'NINE | Narrow crown %02d' % (i+1)
        o = bpy.data.objects.new(mesh.name, mesh)
        col.objects.link(o)
        o.parent = frame
        o.location = (x,y,z)
        o.rotation_euler.z = i*1.633
        o['position_basis'] = 'Visual estimate at GIS curb extension. No UBC tree ID.'
        solid('Tree bole', (x,y,z+1.055), (.304,.304,2.29))
        box(planting, x,y,z+.015,1.301,1.521,.03,drip)
        for s in (-1,1):
            box(planting,x+s*.65,y,z+.035,.066,1.59,.086,stone)
            box(planting,x,y+s*.762,z+.035,1.29,.066,.086,stone)
        stats['estimated_trees'].append([round(root.x,3),round(root.y,3),round(z,3)])

    # GIS records one main point. Never imply that the eight other doors
    # have survey pins, or that a photo-derived deck is a surveyed elevation.
    actual = Vector(stats['doors'][0][:2])
    stats['door_fit_m'] = round((actual-Vector((492.4903,-862.7019))).length,4)
    assert stats['door_fit_m'] < .35
    put(wall, 'Survey plan and lime render')
    put(slatework, 'Hip, lapped courses and dormer returns')
    put(trim, 'Pale eaves, reveals and cast sills', .005)
    put(glazing, 'Glazing and partial shades')
    put(iron, 'Bronze bars, Juliet rails and fall pipes')
    put(masonry, 'Painted brick, gate piers and retaining courses')
    put(treads, 'Eagles Drive stoops')
    put(planting, 'Hedge bodies')
    put(leaves, 'Clipped hebe tips')
    for name, x, y, target, lens in (
            ('NinePark', -37.2,33.,(-17.9,23.6,99.316), 20.6),
            ('NineEagles', -31.75,-14.,(-14.39,2.6,99.655), 23.1)):
        camera(col, name, (x,y,ground(x,y)+1.64),target,lens).parent = frame
    bpy.context.view_layer.update()
    stats['colliders'] = sum(o.get('collider') == 'box' for o in col.objects)
    return stats
