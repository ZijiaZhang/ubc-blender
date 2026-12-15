"""H.R. MacMillan, VBL10060. Additional exterior elevations in Garden metres.

The Blender source of truth is the original 54-corner UBC GIS mesh. Keep the
v016 WestGateMall street and entry module. Retire only MCML | Campus envelope.
Sources, sightlines and limitations in Documentation/Research/WestStudies_MacMillan.md.
"""
from math import cos, pi, sin, tau
import random

import bpy
from mathutils import Matrix, Vector
import numpy as np

from Campus_Access import Grade, camera, group
import Garden_Materials as gm
from Mall_North import _mesh
from Mall_Southwest import SCANS as WEST_SCANS
from Maquette import Form


SCANS = {key: val for key, val in WEST_SCANS.items()
         if key.split(' | ')[-1] in ('Kiln', 'Ironspot', 'Umber', 'Mortar', 'Salt',
                                      'Joint', 'Soot', 'Broom finish')}
VIEWS = ('MacMillanNorth', 'MacMillanWest')
# Wall index, then 1-based UBC ubcv_building_entraces row and Garden XY.
# The two court openings 1354/55 sit within the existing v016 vertical fins.
# 152 and 619 already belong to WestGateMall. Row 1347 is off the building.
DOORS = {
    1: [(1344, -165.46124, -677.49836), (1345, -159.27776, -677.48859),
        (1346, -154.01972, -677.48032), (1352, -121.56188, -677.42928)],
    10: [(542, -175.82664, -704.58564), (1342, -175.78741, -729.52700),
         (1343, -175.80515, -718.27896)],
    11: [(1340, -183.21505, -733.14707), (1341, -181.33703, -733.14410)],
    13: [(1339, -182.90658, -745.25438)],
    18: [(167, -167.93362, -750.39667)],
    19: [(375, -161.72495, -758.38196)],
    34: [(1354, -159.04070, -721.60944)],
    36: [(1355, -160.53922, -709.52886)],
    46: [(1353, -122.45568, -713.95476)],
}


def ring_from_shell(ob, frame):
    """Follow the directed top of each vertical GIS side, independent of mesh vertex order."""
    to_local = frame.matrix_world.inverted() @ ob.matrix_world
    points = [to_local @ v.co for v in ob.data.vertices]
    roof = max(v.z for v in points)
    assert ob['uid'] == 'VBL10060' and abs(roof - 113.3397) < .002
    next_id = {}
    for face in ob.data.polygons:
        i, j, k = face.vertices
        for a, b, c in ((i, j, k), (j, k, i), (k, i, j)):
            if points[a].z == points[b].z == roof and points[c].z < roof - .2:
                next_id[b] = a
    assert len(next_id) == 54
    anchor = Vector((-102.661, -726.436))
    start = min(next_id, key=lambda i: (points[i].xy - anchor).length)
    ids = [start]
    for _ in range(len(next_id)):
        ids.append(next_id[ids[-1]])
    assert ids[-1] == start and len(set(ids)) == 54
    xy = [points[i].xy for i in ids]
    assert (xy[0] - anchor).length < .002 and (xy[19] - Vector((-167.679, -758.48))).length < .002
    return xy, roof


class Wall:
    """Positive local X projects out of the shell, Y follows the surveyed edge."""
    def __init__(self, ring, i):
        self.start = ring[i]
        v = ring[i + 1] - self.start
        self.span = v.length
        self.axis = v.normalized()
        a, b = self.axis
        self.rot = Matrix(((b, a, 0), (-a, b, 0), (0, 0, 1)))

    def p(self, x, y, z):
        return self.start.to_3d() + self.rot @ Vector((x, y, z))

    def box(self, form, x, y, z, depth, width, height, mat):
        assert min(depth, width, height) > .001
        form.box(self.p(x, y, z), (depth, width, height), mat, self.rot)

    def sheet(self, form, x, a, b, z, h, mat):
        form.add([self.p(x, y, t) for y, t in ((a, z), (b, z), (b, h), (a, h))],
                 [(0, 1, 2, 3)], mat)


def build(scene):
    frame = scene.objects['EPSG 32610 · Garden frame']
    shell = next(o for o in scene.objects if o.name.startswith('BLD_MCML_'))
    ring, roof = ring_from_shell(shell, frame)
    col = group(scene, 'West | MacMillan Walk and loading court', 'MacMillanMall')
    col['source'] = 'VBL10060 / UBC GIS, DP14038 A000 and A100, DP13034 L1.02, HRDEM, A16.'
    col['retains'] = 'BLD_MCML and v016 WestGateMall'
    world = frame.matrix_world.copy()
    tin = Grade(scene)
    rng = random.Random(10060)
    body, brick, trim, windows, doors = [Form() for _ in range(5)]
    hardscape, metal, plant = Form(), Form(), Form()
    dock_z = 92.012
    records = {}
    counts = dict(brick_faces=0, window_bays=0, paving_panels=0)

    def grade(x, y):
        return tin(*(world @ Vector((x, y, 0))).xy)

    def material(name, tile=1.):
        key = 'mcml_' + name
        gm.materials[key] = bpy.data.materials[name]
        gm.meters[key] = tile
        return key

    def put(form, title):
        ob = gm.asset(col, 'MCML | ' + title, form, origin=np.mean(form.v, axis=0))
        ob.parent = frame
        ob['study_uid'] = 'VBL10060'

    def solid(name, pos, size, rot=None):
        ob = bpy.data.objects.new('MCML | ' + name, None)
        col.objects.link(ob)
        ob.parent = frame
        ob.empty_display_size = .04
        ob.location = pos
        ob['collider'] = 'box'
        ob['size_m'] = list(size)
        if rot is not None:
            ob.rotation_euler = rot.to_euler()

    kiln, rust, umber, mortar, salt, joint, damp = [
        material('WestGate | ' + name, 2.68) for name in
        ('Kiln', 'Ironspot', 'Umber', 'Mortar', 'Salt', 'Joint', 'Soot')]
    dark, bronze, gold, pale = [material('WestGate | ' + name)
                                for name in ('Charcoal', 'Burnished bronze', 'Safety band', 'Pale shade')]
    glass = [material('Street | Reflected daylight ' + str(i)) for i in range(5)]
    cast = material('Garden | Cast', 3.82)
    stone = material('Garden | Coping', 3.4)
    panel = material('Earth | Broom finish', 3.33)
    zinc = material('Learners | zinc')
    black = material('IBLC | Shadow')
    opal = material('Barber | Opal')
    ali = material('Garden | Aluminium')
    gm.basic('mcml_brown', (.083, .044, .031), .36, .44, 'MCML | Bronze enamel')
    gm.basic('mcml_blue', (.019, .108, .287), .56, .026, 'MCML | Blue polyethylene')

    def bond(wall, depth, a, b, low, high):
        # Project an alternating half-bond over the recessed mortar at eye level.
        rows = max(1, round((high-low) / .092))
        n = max(1, round((b-a) / .251))
        pitch = (b-a)/n
        for j in range(rows):
            z = low + j * (high-low)/rows
            for i in range(n + j%2):
                x = (i - .5*(j%2)) * pitch + a
                l, r = max(a, x)+.005, min(b, x+pitch)-.005
                m = rng.choice((rust, kiln, kiln, kiln, umber))
                wet = .18 + .135*cos(.85*x+z) + .09*sin(.32*x-2*z)
                if j < 5 and rng.random() < wet+.31:
                    m = damp
                elif min(l-a, b-r) < .37 and rng.random() < wet:
                    m = salt
                wall.sheet(brick, depth+rng.uniform(.005, .009), l, r, z+.004,
                           z+(high-low)/rows-.004, m)
                counts['brick_faces'] += 1

    def port(wall, i, number, x, y):
        orig = Vector((x, y))
        court = i in (34, 36)
        pair = court or number in (375, 1344)
        width = 2.14 if pair else (1.33 if number == 542 else 1.04)
        t = (orig - wall.start).dot(wall.axis)
        t = min(max(width*.5+.08, t), wall.span-width*.5-.08)
        # Bring entry 375 to the edge of the mapped approach instead of into planting bed 1516.
        if number == 375:
            t += .81
        plane = .776 if court else .163
        pos = wall.p(plane, t, 0).xy
        z = grade(*wall.p(plane+.215, t, 0).xy)+.014
        if number in (1344, 1345):
            z = dock_z + .01
        error = (pos-orig).length
        assert error < 1.01, (number, error)
        records[str(number)] = dict(garden_xyz_m=[round(c, 4) for c in (*pos, z)],
                                    horizontal_error_m=round(error, 4), wall=i)
        box = wall.box
        rear = .09 if court else -.03
        box(doors, (rear+plane)/2-.012, t, z+1.223, plane-rear, width+.179, 2.59, black)
        leaves = 2 if pair else 1
        for j in range(leaves):
            w = width/leaves
            u = t + (j-(leaves-1)/2)*w
            box(doors, plane, u, z+1.10, .046, w-.033, 2.177, 'mcml_brown' if pair else dark)
            glazed = court or number in (375, 542, 1353)
            if glazed:
                box(doors, plane+.026, u, z+1.201, .018, w-.178, 1.722, glass[3])
                box(doors, plane+.067, u, z+.975, .074, w-.016, .081, bronze)
                if number != 375:
                    box(doors, plane+.039, u, z+1.30, .021, w-.203, .047, gold)
            else:
                box(doors, plane+.024, u, z+1.66, .018, w*.39, .576, glass[0])
                box(doors, plane+.045, u, z+1.36, .048, w*.42, .035, zinc)
            box(doors, plane+.033, u, z+.105, .026, w-.075, .166, zinc)
            v = u + (.5*w-.127)*(1 if not j else -1)
            for h in (.818, 1.196):
                metal.stem(wall.p(plane+.018, v, z+h), wall.p(plane+.133, v, z+h), .018, .018, ali)
            metal.stem(wall.p(plane+.132, v, z+.775), wall.p(plane+.132, v, z+1.235), .021, .021, ali)
        for sign in (-1, 1):
            side = t+sign*(width/2+.039)
            box(doors, plane+.023, side, z+1.244, .125, .088, 2.532, bronze)
        head = 2.94 if number == 375 else 2.469
        box(doors, plane+.014, t, z+(2.196+head)*.5, .039, width, head-2.254, glass[2])
        for h in (2.196, head):
            box(doors, plane+.043, t, z+h, .11, width+.13, .076, bronze)
        box(doors, plane+.016, t, z+.007, .274, width+.21, .046, zinc)
        box(doors, plane-.062, t, z+head+.074, .458, width+.24, .069, dark)
        box(doors, plane+.149, t, z+head+.058, .051, width+.25, .046, zinc)
        box(doors, plane+.037, t, z+head+.04, .098, width*.58, .045, opal)
        solid('Door %d' % number, wall.p(plane/2+.026, t, z+1.259),
              (plane+.124, width+.17, 2.62), wall.rot)
        return t-width*.5-.116, t+width*.5+.116, z+head+.15

    def window(wall, centre, width, bottom, height, shade=False, transom=True):
        # Projecting bronze stop, recessed double lights and a thin drainage lip.
        counts['window_bays'] += 1
        box = wall.box
        mid = bottom + height/2
        box(windows, .083, centre, mid, .066, width, height, black)
        for side in (-1, 1):
            u = centre + width*.241*side
            box(windows, .118, u, mid, .029, width*.474, height-.085, rng.choice(glass))
            box(trim, .151, centre+(width-.043)*.5*side, mid, .097, .046, height+.012, bronze)
        box(trim, .157, centre, mid, .113, .057, height, bronze)
        if transom:
            h = bottom + height*.731
            box(trim, .167, centre, h, .109, width-.046, .056, bronze)
            if shade:
                box(windows, .136, centre, h+(height*.269-.038)/2, .006,
                    width-.105, height*.269-.086, pale)
        box(trim, .143, centre, bottom-.041, .303, width+.089, .091, stone)
        box(trim, .239, centre, bottom-.098, .105, width+.077, .024, damp)
        box(trim, .118, centre, bottom+height+.017, .178, width+.047, .059, bronze)

    # Three storeys above a partly exposed lower floor, per DP14038 A000.
    # Bay spacing is fitted to each run. Blank end walls and narrow returns
    # are left intact. The slab levels match the adjacent v016 corner.
    bays = {1: 35, 2: 4, 10: 21, 12: 6, 13: 8, 19: 27, 33: 3, 38: 5, 41: 18, 44: 7}
    # UBC Studios north and west panoramas: narrow slots interleaved with
    # wide paired lights. Pair locations are fitted to the surveyed openings.
    skip_piers = {1: {6, 14, 23, 28, 31}, 2: {2}, 10: {3, 7, 14, 19}, 19: {3, 9, 19, 24}}
    edges = list(range(1, 20)) + [30, 32, 33, 35] + list(range(37, 47))
    for i in edges + [34, 36]:
        w = Wall(ring, i)
        box, span = w.box, w.span
        portals = [port(w, i, *rec) for rec in DOORS.get(i, ())]
        if i in (34, 36):
            continue
        count = bays.get(i, 0)
        g0, g1 = [grade(*w.p(.211, y, 0).xy) for y in (0, span)]
        base = min(g0, g1)-.89
        box(body, .016, span/2, (roof+base)/2, .109, span+.014, roof-base, kiln if count else umber)
        for level in (95.064, 100.147, 105.24, 110.32):
            box(trim, .045, span/2, level, .174, span+.039, .199, stone)
            box(trim, .073, span/2, level-.128, .042, span+.024, .051, joint)
        box(trim, .038, span/2, roof+.039, .372, span+.16, .185, stone)
        box(trim, .057, span/2, roof+.135, .381, span+.162, .029, zinc)
        if span < .12:
            continue
        if not count:
            if span > 1.1:
                low = min(g0, g1)-.13
                high = min(max(g0, g1)+3.2, 100.)
                box(body, .061, span/2, (low+high)*.5, .051, span, high-low, mortar)
                bond(w, .087, 0, span, low, high)
                for j in range(max(1, round(span/.8))):
                    h = rng.uniform(.18, .74)
                    box(trim, .074, rng.uniform(.08, span-.08), roof-.055-h/2,
                        .014, rng.uniform(.025, .081), h, damp)
            continue
        pitch = span/count
        pier = .304 if i in (1, 10, 19) else .245
        positions = [k for k in range(count+1) if k not in skip_piers.get(i, ())]
        for idx, j in enumerate(positions):
            u = j*pitch
            grade_u = grade(*w.p(.35, u, 0).xy)
            low = max([grade_u-.19]+[c+.047 for a,b,c in portals if a-pier*.5 < u < b+pier*.5])
            # Deep brick fins shade the windows. The base is in bond for close views.
            d = .457 if i in (1, 19, 41) else .382
            if i == 2 and j in (0, count):
                d = .794
            tip = roof + (.57 if i in (1, 2, 10, 19) else 0)
            box(body, d/2, u, (tip+low)/2, d, pier, tip-low, rng.choice((kiln, rust, umber)))
            box(trim, d/2, u, tip+.037, d+.121, pier+.087, .224, stone)
            if low < grade_u+.1:
                bond(w, d, u-pier/2, u+pier/2, low, low+3.45)
                solid('Brick fin', w.p(d/2, u, grade_u+1.32), (d, pier, 3.19), w.rot)
            for level in (95.064, 100.147, 105.24, 110.32):
                if level > low+.14:
                    box(trim, d-.025, u, level, .106, pier+.036, .194, stone)
            if j == count:
                continue
            wide = positions[idx+1] > j+1
            v = (j+positions[idx+1])*.5*pitch
            clear = (positions[idx+1]-j)*pitch-pier
            z = grade(*w.p(.225, v, 0).xy)
            top_of_entry = max([z]+[c for a,b,c in portals if a < v+clear/2 and b > v-clear/2])
            if top_of_entry < 93.672 and i != 1:
                window(w, v, clear-.112, max(92.14, top_of_entry+.538),
                       min(2.4, 94.75-max(92.14, top_of_entry+.538)), transom=False)
            elif top_of_entry == z and z < 95.86:
                bond(w, .072, v-clear/2, v+clear/2, z-.14, max(z+.24, 95.87))
            for row, level in enumerate((95.17, 100.25, 105.33)):
                bottom = max(level+.886, top_of_entry+.115)
                west = i in (2, 10)
                lintel = level + (1.98 if west and row==2 else 3.768)
                if wide:
                    for side in (-1, 1):
                        window(w, v+side*clear*.25, clear*.5-.029, bottom, lintel-bottom)
                else:
                    window(w, v, clear-.035, bottom, lintel-bottom, shade=(j//3+row+i)%6 == 2)
                if west:
                    box(trim, .101, v, lintel+.375, .068, clear-.106, .55, black)
                    for slat in range(6):
                        box(trim, .178, v, lintel+.149+.085*slat, .157, clear-.148, .032, dark)
                if i == 19:
                    for sign in (-1, 1):
                        w.sheet(trim, .077, v+sign*.217-.024, v+sign*.217+.024,
                                lintel+.132, lintel+.231, black)
                if (j+2*row)%5 == 1:
                    box(trim, .074, v-.249, bottom-.264, .016, .087, .268, umber)
            box(trim, .075, v, 111.802, .028, clear-.025, 2.721,
                rng.choice((umber, kiln, umber)))
    assert len(records) == 15
    put(body, 'Brick piers and end walls')
    put(brick, 'Masonry bond and rain marks')
    put(trim, 'Concrete bands, bronze frames and coping')
    put(windows, 'Recessed lab glazing')
    put(doors, 'Service doors and court entries')

    # Thin, separately jointed cast panels follow the evaluated collision surface.
    # The existing v016 court and street plates remain untouched.
    def pavement(x0, x1, y0, y1, nx, ny, skew=0.):
        dx, dy = (x1-x0)/nx, (y1-y0)/ny
        for i in range(nx):
            for j in range(ny):
                pts = []
                for sx, sy in ((0, 0), (1, 0), (1, 1), (0, 1)):
                    x = x0 + dx*(i+sx) + (.005 if not sx else -.005)
                    y = y0 + dy*(j+sy) + (.005 if not sy else -.005) + skew*(i+sx)/nx
                    pts.append((x, y, grade(x, y)+.013))
                hardscape.add(pts + [(x,y,z-.071) for x,y,z in pts],
                              [(0,1,2,3), (0,4,5,1), (1,5,6,2), (2,6,7,3), (3,7,4,0)],
                              rng.choice((stone, panel, panel, panel)))
                counts['paving_panels'] += 1

    pavement(-186.15, -175.76, -705.56, -703.34, 14, 3, -.236)
    pavement(-186.15, -175.76, -717.17, -706.42, 8, 8)
    pavement(-174.06, -152.86, -675.52, -672.49, 21, 4)
    pavement(-163.88, -152.86, -672.48, -669.05, 11, 4)
    pavement(-167.69, -113.29, -764.20, -760.55, 42, 3)
    pavement(-162.15, -159.05, -760.54, -758.539, 3, 3)

    # The 2019 loading court has a raised concrete ledge, steps roughly 5 m
    # east of its corner and blue carts. Fit the walk surface to local grade.
    _loading_dock(grade, dock_z, hardscape, metal, solid, cast, stone, dark, zinc, black)

    # Route 5398 gains almost a metre on approach to west door 542.
    # Preserve the existing continuous grade under the walker. Use segmented
    # curbs and rails clear of the measured path centre.
    for sign in (-1, 1):
        prev = None
        for j in range(10):
            x = -185.98 + 1.015*j
            y = -704.38 - .0224*j + sign*1.233
            z = grade(x, y)
            metal.stem((x,y,z-.148), (x,y,z+.925), .029, .026, zinc, 10)
            metal.stem((x,y,z+.063), (x,y,z+.184), .077, .074, dark, 12)
            if prev:
                a, b, c = prev
                for h, r in ((.935,.027), (.652,.018)):
                    metal.stem((a,b,c+h), (x,y,z+h), r, r, zinc, 10)
                centre = ((x+a)/2, (y+b)/2, (z+c)/2-.112)
                tilt = Matrix.Rotation(-np.arctan2(z-c, x-a), 3, 'Y')
                hardscape.box(centre, (np.hypot(z-c, x-a)+.003, .161, .403), cast, tilt)
                solid('West approach rail', (centre[0], centre[1], centre[2]+.52),
                      (x-a+.021, .159, 1.235))
            prev = (x,y,z)
    # Trench grates run across the lower edge of the loading court and the west access.
    for x,y,angle,width in [(-185.54,-704.407,0.,1.919), (-168.52,-673.29,pi/2,4.62)]:
        rot = Matrix.Rotation(angle, 3, 'Z')
        n = round(width/.071)
        for j in range(n):
            q = Vector((x,y,0))+rot@Vector((0,width*((j+.5)/n-.5),0))
            q.z = grade(*q.xy)+.019
            hardscape.box(q, (.182,width/n+.001,.021), dark, rot)
            metal.box(q+Vector((0,0,.014)), (.155,.022,.013), zinc, rot)
    put(hardscape, 'Saw-cut concrete, curb walls and drainage')
    put(metal, 'Door hardware, handrails and grates')
    _planting(col, frame, grade, rng, plant, damp)
    put(plant, 'Shrub stems at mapped beds')

    for name, x, y, target, lens in [
        (VIEWS[0], -177.8035, -658.7134, (-159.435, -677.862, 98.33), 23.46),
        (VIEWS[1], -186.83, -708.87, (-175.66, -704.56, 94.488), 18.8),
    ]:
        camera(col, name, (x, y, grade(x,y)+1.637), target, lens).parent = frame
    return dict(uid='VBL10060', cameras=list(VIEWS), shell_vertices=len(ring)-1,
                roof_m=round(roof, 4), supplementary_doors=records, unresolved=[1347],
                mesh_count=sum(o.type == 'MESH' for o in col.objects),
                colliders=sum(o.get('collider') == 'box' for o in col.objects), **counts)


def _loading_dock(grade, top, slabs, fittings, solid, cast, stone, dark, zinc, black):
    """Estimated north apron from the surveyed loading frontage and 2019 court view."""
    def pad(label, x0, x1, y0, y1, height, thickness):
        p = ((x0+x1)/2, (y0+y1)/2, height-thickness*.5)
        size = (x1-x0, y1-y0, thickness)
        slabs.box(p, size, cast)
        solid(label, p, size)

    pad('Loading ledge', -175.82, -156.15, -677.8, -675.55, top, .86)
    pad('West return', -175.82, -174.18, -686.22, -677.8, top, 1.32)
    pad('Retaining wall', -175.96, -175.72, -686.22, -675.55, top+.26, 1.59)
    for j in range(11):
        x = -175.82+(j+.5)*19.67/11
        slabs.box((x,-676.675,top+.002), (19.67/11-.014, 2.232, .012), stone)
    for j in range(7):
        y = -686.22+(j+.5)*10.67/7
        slabs.box((-175.84,y,top+.284), (.332,10.67/7-.009,.069), stone)

    # Four measured-grade intervals. The compound stair is represented by a
    # continuous sloped box in Godot while the Blender mesh retains each nosing.
    x = -169.08
    start, end, width = -674.03, -675.55, 1.82
    bottom = grade(x, start)
    rise, run = (top-bottom)/4, (start-end)/4
    assert .08 < rise < .21
    for i in range(4):
        y = start-(i+.5)*run
        h = bottom+(i+1)*rise
        slabs.box((x,y,h-.24), (width,run+.004,.48), cast)
        slabs.box((x,y+run/2-.037,h-.014), (width+.025,.095,.042), stone)
        fittings.box((x,y+run/2-.061,h+.009), (width-.039,.011,.011), zinc)
    rot = Matrix.Rotation(-np.arctan2(rise,run), 3, 'X')
    centre = Vector((x,(start+end)/2,(top+bottom)/2)) + rot @ Vector((0,0,-.079))
    solid('Loading steps', centre, (width, 4*np.hypot(rise,run), .158), rot)
    for sign in (-1, 1):
        xx = x+sign*(width/2+.081)
        for y, h in ((start,bottom), (end,top)):
            fittings.stem((xx,y,h-.12), (xx,y,h+.923), .028, .025, zinc, 10)
        fittings.stem((xx,start,bottom+.921), (xx,end,top+.921), .028, .028, zinc, 10)
        slabs.box((xx,(end+start)/2,top-.294), (.154,start-end,.871), stone)
        solid('Stair return', (xx,(end+start)/2,top+.117), (.154,start-end,1.63))

    for i, x in enumerate((-173.21, -172.38, -171.61, -162.98)):
        y = -676.85 + .078*(i%2)
        p = Vector((x,y,top+.009))
        # Tapered body and heavy separate lid with lifting lip and wheel axle.
        verts = [p+Vector((sx*d,sy*d,z)) for z,d in ((.121,.263),(.941,.324))
                 for sx,sy in [(-1,-1),(1,-1),(1,1),(-1,1)]]
        fittings.add(verts, [(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],
                     'mcml_blue')
        fittings.box(p+Vector((0,0,.965)), (.717,.725,.072), dark)
        fittings.box(p+Vector((0,.359,.942)), (.29,.047,.034), 'mcml_blue')
        for sign in (-1, 1):
            xx = sign*.29
            fittings.stem(p+Vector((xx-.036,-.227,.104)), p+Vector((xx+.036,-.227,.104)),
                          .109,.109,black,12)
            fittings.box(p+Vector((sign*.165,.336,.728)), (.024,.026,.318), 'mcml_blue')
        solid('Loading cart', p+Vector((0,0,.5)), (.718,.738,1.026))


def _planting(col, frame, grade, rng, plant, bark):
    """Evergreen leaf sprays in beds 3847, 1573 and 1832. Keep all survey trees."""
    xyz, tri, colors = [], [], []
    def bush(x, y, radius, height):
        z = grade(x,y)
        for stem in range(21):
            a = stem*2.39996
            d = rng.uniform(.17,.83)
            h = height*(1.-d*d*.57)*rng.uniform(.67,1.03)
            p = Vector((x,y,z-.061))
            end = p + Vector((d*radius*cos(a), d*radius*sin(a), h))
            plant.stem(p, end, .012, .004, bark, 5)
            base = np.asarray(rng.choice([(.081,.145,.036),(.049,.096,.018),(.093,.179,.051)]))
            for j in range(14):
                t = .43+j*.043
                ax = a + j*2.4
                start = p.lerp(end, t)
                limb = Vector((.131*cos(ax),.131*sin(ax),rng.uniform(.026,.122)))
                side = Vector((-.039*sin(ax),.039*cos(ax),.006))
                i = len(xyz)
                xyz.extend([start, start+.47*limb-side, start+limb, start+.47*limb+side])
                tri.extend([(i,i+1,i+2), (i,i+2,i+3)])
                colr = base*rng.uniform(.68,1.17)*t
                colors.extend((colr*.61,colr*.91,colr*1.37,colr))
    for j in range(11):
        bush(-185.12+j*.897,-702.081+rng.uniform(-.16,.19),.527,rng.uniform(.59,1.18))
    for j in range(37):
        bush(-157.35+j*1.16,-759.41+rng.uniform(-.21,.21),.712,rng.uniform(.45,.95))
    for j in range(22):
        x = -151.24+j*1.768
        if abs(x+121.562) > 1.15:
            bush(x,-676.31+rng.uniform(-.18,.18),.846,rng.uniform(.87,1.34))
    obj = _mesh(col, frame, 'MacMillan beds', np.asarray(xyz), np.asarray(tri,'i'),
                'Wells | Summer foliage', {'Patina': np.asarray(colors)})
    obj.name = obj.data.name = 'MCML | Evergreen planting'
    obj['ground_source'] = 'SEC_005_010 and SEC_006_010, beds 3847 / 1573 / 1832'
