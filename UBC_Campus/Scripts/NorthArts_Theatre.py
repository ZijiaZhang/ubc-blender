"""Frederic Wood Theatre, 6354 Crescent Rd, exterior study in Garden metres.

Retire both FRWO survey objects during assembly. The original footprint
follows the eaves. See Documentation/Research/NorthArts_Theatre.md for
photographs, roof sampling, entrance residuals and the inferred returns.
"""
from math import pi, cos, sin, tau
from random import Random

import bpy
import numpy as np
from mathutils import Matrix, Vector

from Campus_Access import Grade, group, camera
from Maquette import Form
from Mall_North import _mesh
import Garden_Materials as gm

UID = "VBL10405"
MODULE = "WoodMall"
VIEW = "WoodFront"
PREFIX = "FRWO | "
FRONT, SOUTH, NORTH = -149.55, 171.76, 193.70
PITCH = (NORTH - SOUTH) / 6
WALL = "Architecture/concrete_wall_007_base.jpg"
WOOD = "Architecture/fine_grained_wood_base.jpg"
SCANS = {
    PREFIX + "Cement": (WALL, [1.204, 1.222, 1.23]),
    PREFIX + "Light cast": (WALL, [1.57, 1.59, 1.64]),
    PREFIX + "Washed grey": (WALL, [1.024, 1.047, 1.044]),
    PREFIX + "Wet aggregate": (WALL, [.671, .672, .66]),
    PREFIX + "Court": (WALL, [.992, .939, .895]),
    PREFIX + "Court pale": (WALL, [1.066, 1.038, 1.015]),
    PREFIX + "Silvered timber": (WOOD, [.438, .422, .451]),
    PREFIX + "End grain": (WOOD, [.324, .299, .294]),
    PREFIX + "Varnish": (WOOD, [1.736, 1.007, .497]),
}


def build(scene):
    frame = scene.objects["EPSG 32610 · Garden frame"]
    world = frame.matrix_world.copy()
    old, = [o for o in scene.objects if o.name.startswith("BLD_FRWO_")]
    assert old["uid"] == UID
    xf = world.inverted() @ old.matrix_world
    roof = [(xf @ v.co) for v in old.data.vertices if (xf @ v.co).z > 100]
    assert len(roof) == 24 and abs(max(p.z for p in roof) - 102.788) < .005
    assert abs(max(p.x for p in roof) - (-147.0003)) < .005
    assert abs(min(p.y for p in roof) - 156.2504) < .005
    col = group(scene, "86 | Crescent Road · Frederic Wood Theatre", MODULE)
    col["source_uid"] = UID
    col["sources"] = "UBC locations FRWO, R09, UBC Theatre, WCML Gairns, NRCan HRDEM 1m"
    rng = Random(10405)
    tin = Grade(scene)

    def ground(x, y):
        return tin(*(world @ Vector((x, y, 0))).xy)

    def reuse(label, tile=1.):
        key = "frwo_" + label
        gm.materials[key] = bpy.data.materials[label]
        gm.meters[key] = tile
        return key

    def tint(short, tile=2.5):
        tag = PREFIX + short
        tex, rgb = SCANS[tag]
        mat = bpy.data.materials["Garden | Cedar" if tex == WOOD else "Garden | Coping"].copy()
        mat.name = tag
        mat["metres_per_tile"] = tile
        mul = next(n for n in mat.node_tree.nodes if n.type == "MIX_RGB"
                   and n.blend_type == "MULTIPLY" and not n.inputs[2].is_linked)
        mul.inputs[2].default_value = (*rgb, 1.)
        return reuse(tag, tile)

    def finish(name, rgb, rough, metal):
        key = "frwo_" + name
        gm.basic(key, rgb, rough, metal, PREFIX + name)
        return key

    cement, pale, washed, wet = (tint(n) for n in ("Cement", "Light cast", "Washed grey", "Wet aggregate"))
    slab, light = tint("Court", 2.8), tint("Court pale", 2.8)
    grey, end, oak = (tint(n, 1.7) for n in ("Silvered timber", "End grain", "Varnish"))
    frost = finish("Oxidized white", (.616, .629, .621), .432, .255)
    enamel = finish("Lantern enamel", (.039, .052, .053), .39, .53)
    felt = finish("Roof membrane", (.108, .115, .124), .83, 0.)
    zinc, steel, gasket, opal, soil = [reuse(k) for k in ("Garden | Aluminium", "Garden | Pewter",
        "Street | Black gasket", "Barber | Opal", "Garden | Earth")]
    glass = [reuse("Street | Reflected daylight " + str(i)) for i in range(5)]
    walls, caps, details, frames, panes, screen, hardware, posts, paving, wells, site = [Form() for _ in range(11)]
    count = dict(screen_nodes=0, glazing_bays=0, door_pairs=0, service_openings=0, paving_panels=0)

    def solid(name, xyz, size, angle=0.):
        ob = bpy.data.objects.new(PREFIX + name, None)
        col.objects.link(ob)
        ob.location = xyz
        ob.parent = frame
        ob.rotation_euler.z = angle
        ob.empty_display_size = .035
        ob["collider"] = "box"
        ob["size_m"] = list(size)

    def block(form, x0, x1, y0, y1, z0, z1, mat, collider=None):
        p = ((x0+x1)*.5, (y0+y1)*.5, (z0+z1)*.5)
        size = (x1-x0, y1-y0, z1-z0)
        assert min(size) > 0
        form.box(p, size, mat)
        if collider:
            solid(collider, p, size)

    # Recesses under the survey roof are open to the pedestrian. The remainder
    # follows all 24 turns of the survey, straightened to the Garden axes.
    def volume(label, a, b, c, d, h):
        block(walls, a, b, c, d, 79.72, h-.065, cement, label)
        block(caps, a-.025, b+.025, c-.025, d+.025, h-.075, h, felt)
        for y in (c, d):
            caps.box(((a+b)/2, y, h+.036), (b-a+.127, .118, .117), washed)
        for x in (a, b):
            caps.box((x, (c+d)/2, h+.037), (.118, d-c-.116, .119), washed)

    volume("West shop", -206.548, -191.158, 178.157, 196.401, 91.79)
    volume("Loading return", -191.158, -187.909, 176.177, 196.424, 91.794)
    volume("High return", -187.909, -186.520, 176.173, 197.245, 91.803)
    volume("Tower north", -186.520, -185.193, 194.03, 197.246, 91.81)
    volume("Backstage", -185.193, -172.900, 194.03, 197.831, 91.804)
    volume("Fly tower", -186.520, -172.900, 173.435, 194.03, 99.91)
    volume("South shop", -184.576, -172.870, 157.741, 172.460, 91.67)
    volume("Shop link", -183.906, -172.878, 172.460, 173.435, 91.679)
    volume("South projection", -180.973, -178.783, 156.254, 157.741, 91.674)
    block(walls, -172.9, -156.863, 169.145, 196.309, 79.72, 92.001, cement, "Auditorium")
    block(walls, -156.863, FRONT-.095, SOUTH+.095, NORTH-.095, 83.25, 92.002, gasket)
    block(caps, -172.915, -147.007, 169.14, 196.309, 91.981, 92.620, pale, "Canopy")
    block(caps, -172.840, -147.091, 169.226, 196.22, 92.619, 92.638, felt)
    block(walls, -172.905, -156.92, 173.87, 193.49, 92.61, 93.462, washed)
    block(caps, -172.938, -156.88, 173.835, 193.53, 93.44, 93.535, felt)
    solid("Glass frontage", ((FRONT-156.863)*.5, (SOUTH+NORTH)*.5, 87.61),
          (FRONT+156.863+.11, NORTH-SOUTH+.225, 8.82))

    def face(x, y, angle):
        """q is proud of the facade, u follows its horizontal tangent."""
        base = Vector((x, y, 0.))
        rot = Matrix.Rotation(angle, 3, "Z")

        def box(f, q, u, z, depth, w, h, mat):
            f.box(base + rot @ Vector((q, u, z)), (depth, w, h), mat, rot)
        return box

    # The dark timber screen is a set of lattice rails behind close-set
    # uprights. Each crossing has a lighter, projecting saddle and two studs.
    def light_bay(x, y, angle, doors=False):
        b = face(x, y, angle)
        low = ground(x, y)
        head = 88.115
        b(frames, .025, 0, head-.006, .156, PITCH-.185, .176, oak)
        for side in (-1, 1):
            b(frames, -.015, side*(PITCH*.5-.143), 88.69, .165, .053, 6.75, frost)
        b(panes, -.030, 0, (91.98+head)*.5, .065, PITCH-.286, 91.98-head, rng.choice(glass[:4]))
        b(frames, .02, 0, low+.039, .131, PITCH-.218, .122, zinc)
        # Narrow side lights, the kick rails, stile seals and held-out bars.
        w = .884 if doors else .946
        h = head-.104-low
        z = low+h*.5
        for sign in (-1, 1):
            m = (PITCH/2-.162+w)*.5*sign
            span = PITCH/2-.162-w
            b(panes, -.019, m, z, .05, span, h, glass[1])
            b(frames, .025, sign*w, z, .084, .046, h, frost)
            b(frames, .017, m, low+1.03, .018, span, .038, frost)
            if doors:
                b(frames, .004, sign*w*.5, z, .093, w-.013, h-.032, oak)
                b(frames, .053, sign*w*.5, z+.009, .014, w-.146, h-.207, frost)
                b(panes, .063, sign*w*.5, z+.009, .018, w-.173, h-.241, glass[0])
                b(hardware, .093, sign*w*.5, low+1.02, .052, w-.12, .034, steel)
                b(hardware, .126, sign*.114, low+1.02, .025, .028, .31, zinc)
                for offset in (.891, 1.149):
                    b(hardware, .085, sign*.114, low+offset, .098, .026, .026, zinc)
        if doors:
            count["door_pairs"] += 1
            b(frames, .013, 0, z, .085, .016, h, gasket)
        else:
            b(panes, -.013, 0, z, .062, w*2, h, rng.choice(glass[1:4]))
            b(frames, .025, 0, low+1.03, .018, w*2, .038, frost)
        for row in range(7):
            b(screen, .084, 0, 88.33+row*.562, .071, PITCH-.321, .065, end)
        for lane in range(9):
            u = (lane-4)*.366
            b(screen, .147, u, 90.006, .133, .092, 3.786, grey)
            for row in range(7):
                v = 88.33+row*.562
                b(screen, .173, u, v, .205, .185, .245, rng.choice((grey, end, grey)))
                b(screen, .247, u, v, .113, .089, .281, grey)
                for dz in (-.072, .072):
                    b(hardware, .306, u, v+dz, .012, .021, .021, steel)
                count["screen_nodes"] += 1
        count["glazing_bays"] += 1

    for i in range(6):
        light_bay(FRONT, SOUTH+(i+.5)*PITCH, 0., i in (0, 5))
    for i in range(2):
        x = FRONT-(i+.5)*PITCH
        light_bay(x, SOUTH, -pi/2, True)
        light_bay(x, NORTH, pi/2, True)

    def column(x, y, lantern=False):
        z = ground(x, y)-.119
        for dx in (-.105, .105):
            posts.box((x+dx, y, (z+91.992)*.5), (.082, .338, 91.992-z), pale)
        posts.box((x, y, (z+91.991)*.5), (.231, .147, 91.991-z), frost)
        if lantern:
            for sign in (-1, 1):
                p = (x+.283, y+sign*.193)
                for level in (88.146, 88.424):
                    hardware.box((x+.128, p[1], level), (.302, .052, .056), frost)
                for z0, z1, r, mat in [(87.88, 88.66, .123, frost), (88.26, 88.283, .13, zinc),
                                       (87.876, 87.89, .108, opal), (88.655, 88.673, .134, zinc)]:
                    hardware.stem((*p, z0), (*p, z1), r, r, mat, 14)

    for i in range(7):
        y = SOUTH+i*PITCH
        column(FRONT, y, True)
        details.box((-148.287, y, 91.902), (2.611, .172, .18), frost)
    for y, sign in ((SOUTH, -1), (NORTH, 1)):
        column(FRONT-PITCH, y)
        for i in range(3):
            x = FRONT-i*PITCH
            details.box((x, y+sign*1.268, 91.901), (.174, 2.565, .174), frost)
        for x in (-147.91, -155.22):
            cy = y+sign*1.72
            column(x, cy)
            solid("Open portico pier", (x, cy, 88.79), (.301, .349, 6.423))

    # Slip-formed walls, drip edges and streaking. The stage wings have
    # little fenestration, so avoid the office bands of the generic skin.
    def panel(x, y, a, length, top, bottom=81.3, eaves=False):
        b = face(x, y, a)
        if eaves:
            b(caps, .014, 0, top-.119, .047, length+.041, .317, washed)
            b(caps, .027, 0, bottom+.066, .065, length+.05, .081, frost)
        else:
            sections = round(length/1.38)
            width = length / sections
            for j in range(sections):
                u = width*(j+.5)-length/2
                b(walls, .004, u, (top+bottom)/2, .021, width-.014, top-bottom,
                  rng.choice((cement, cement, washed, cement)))
                for z in np.arange(bottom+.384, top, 2.43):
                    for side in (-1, 1):
                        b(details, .017, u+side*(width*.5-.177), z, .008, .024, .024, wet)
            b(caps, .007, 0, top-.159, .117, length+.083, .14, washed)
        for _ in range(round(length*1.95)):
            u = rng.uniform(-length*.497, length*.497)
            h = rng.uniform(.044, .239 if eaves else .583)
            start = top-(.277 if eaves else .211)
            b(details, .035 if eaves else .019, u, start-h*.5, .011, rng.uniform(.012, .067), h,
              rng.choice((wet, washed, washed)))

    panel(-147.007, 182.725, 0, 27.169, 92.62, 91.98, True)
    for y, a in ((169.14, -pi/2), (196.309, pi/2)):
        panel(-159.96, y, a, 25.905, 92.62, 91.98, True)
        panel(-164.874, y, a, 16.012, 91.976)
    panel(-172.90, 183.73, 0, 20.592, 99.91, 93.53)
    panel(-186.52, 183.73, pi, 20.592, 99.91, 91.91)
    panel(-179.71, 194.03, pi/2, 13.62, 99.91, 91.93)
    panel(-179.71, 173.435, -pi/2, 13.62, 99.91, 91.79)
    panel(-206.548, 187.279, pi, 18.244, 91.79, 80.7)
    panel(-198.853, 178.157, -pi/2, 15.39, 91.79)
    panel(-197.228, 196.401, pi/2, 18.64, 91.79)
    panel(-184.576, 165.1, pi, 14.719, 91.67)
    panel(-172.870, 163.442, 0, 11.402, 91.67)
    panel(-179.046, 197.831, pi/2, 12.293, 91.804)

    # GIS current exits and service openings, projected onto the correct
    # wall. Four points farther than 1 m from their facing wall are omitted.
    service = [
        (1266, -206.548, 189.627, pi), (1273, -206.548, 183.312, pi),
        (1275, -205.113, 178.157, -pi/2), (1276, -191.974, 178.157, -pi/2),
        (1278, -184.576, 171.029, pi), (1279, -180.362, 156.254, -pi/2),
        (1320, -172.870, 165.589, 0.), (1321, -171.267, 169.145, -pi/2),
        (240, -187.354, 176.177, -pi/2)]
    for door, x, y, a in service:
        z = ground(x+.243*cos(a), y+.243*sin(a))
        b = face(x, y, a)
        b(frames, .065, 0, z+1.077, .115, 1.104, 2.23, gasket)
        b(frames, .125, 0, z+1.041, .041, .971, 2.127, steel)
        b(hardware, .158, .344, z+1.001, .058, .174, .046, zinc)
        b(frames, .14, 0, z+2.206, .208, 1.172, .067, zinc)
        count["service_openings"] += 1

    _forecourt(ground, solid, site, paving, wells, rng, count, pale, wet, washed, soil,
               slab, light, steel, zinc, enamel, opal, grey)
    for label, form, edge in (
            ("Formed walls", walls, 0), ("Roof steps and drips", caps, .008),
            ("Weather and soffit", details, 0), ("Painted piers", posts, .006),
            ("Doors and seals", frames, .002), ("Glazed returns", panes, 0),
            ("Interlocking timber", screen, 0), ("Studs and sconces", hardware, 0),
            ("Exposed aggregate", paving, 0), ("Floating rims", wells, .005),
            ("Court furniture", site, 0)):
        obj = gm.asset(col, PREFIX + label, form, edge, np.mean(form.v, axis=0))
        obj.parent = frame
        if edge:
            obj.modifiers[0].segments = 2
    _planting(col, frame, ground, rng)
    x, y = -136.65, 182.77
    camera(col, VIEW, (x, y, ground(x, y)+1.64), (FRONT, 184.51, 88.72), 20.2).parent = frame
    return dict(uid=UID, camera=VIEW, meshes=sum(o.type == "MESH" for o in col.objects),
                boxes=sum(o.get("collider") == "box" for o in col.objects), **count)


# UBC landscape_soft polygon bounds. Tree trunks 1741 and 322 already
# belong to the Street vegetation survey and must remain at those points.
BEDS = [(-145.554, -142.054, 177.923, 181.595), (-145.585, -141.939, 184.031, 187.527)]


def _forecourt(g, solid, site, paving, wells, rng, count, pale, wet, washed, soil,
               slab, light, steel, zinc, enamel, opal, grey):
    # Fit each corner independently to the evaluated ground. Use open
    # undersides and retain the continuous TIN as the walking surface.
    def panels(a, b, c, d, nx, ny):
        dx, dy = (b-a)/nx, (d-c)/ny
        for i in range(nx):
            for j in range(ny):
                x, y = a+i*dx+.0055, c+j*dy+.0055
                xx, yy = x+dx-.011, y+dy-.011
                if any(x < right and xx > left and y < high and yy > low
                       for left, right, low, high in BEDS):
                    continue
                dz = rng.uniform(.014, .018)
                pts = [(u, v, g(u, v)+dz) for u, v in ((x, y), (xx, y), (xx, yy), (x, yy))]
                k = rng.choice((slab, slab, slab, light, light, washed))
                paving.add(pts+[(u,v,z-.069) for u,v,z in pts],
                           [(0,1,2), (0,2,3), (0,4,5,1), (1,5,6,2), (2,6,7,3), (3,7,4,0)], k)
                count["paving_panels"] += 1

    panels(-149.58, -145.61, 167.60, 197.92, 3, 22)
    panels(-156.86, -149.58, 167.60, SOUTH, 6, 4)
    panels(-154.92, -149.58, NORTH, 197.92, 5, 4)
    panels(-145.61, -143.86, 167.60, 176.5, 1, 7)
    panels(-145.61, -144.14, 188.80, 197.92, 1, 7)
    for y, yy in ((176.5, 177.916), (181.6, 184.024), (187.535, 188.80)):
        panels(-145.61, -140.83, y, yy, 4, round((yy-y)/1.15))

    for idx, (x0, x1, y0, y1) in enumerate(BEDS):
        x, y = (x0+x1)*.5, (y0+y1)*.5
        z = g(x, y)
        w, d = x1-x0, y1-y0
        wells.box((x, y, z+.062), (w-.16, d-.16, .322), wet)
        wells.box((x, y, z+.228), (w-.257, d-.257, .138), soil)
        for sign in (-1, 1):
            for i in range(4):
                u = x0+(i+.5)*w/4
                v = y0+.19+(i+.5)*(d-.38)/4
                wells.box((u, y+sign*(d/2-.08), z+.31), (w/4-.012, .227, .239), pale)
                wells.box((x+sign*(w/2-.08), v, z+.31), (.227, (d-.38)/4-.012, .239), pale)
                for _ in range(4):
                    h = rng.uniform(.011, .084)
                    wells.box((u+rng.uniform(-.33, .33), y+sign*(d/2+.034), z+.425-h/2),
                              (rng.uniform(.019, .057), .009, h), washed)
        solid("Maple bed " + str((2888, 2893)[idx]), (x, y, z+.184), (w+.067, d+.067, .494))
    # A globe on a flared base. Tapered rings read as glass, with dark
    # equatorial metal and a vertical stem visible from below.
    for x, y in ((-143.78, 182.80), (-144.72, 170.153), (-144.73, 195.32)):
        z = g(x, y)
        for a, b, r, rr in ((-.12, .108, .133, .133), (.105, .292, .122, .069),
                            (.29, 2.88, .066, .049), (2.88, 2.955, .083, .098)):
            site.stem((x,y,z+a), (x,y,z+b), r, rr, enamel, 14)
        for i in range(8):
            a, b = -1.49+i*.3725, -1.49+(i+1)*.3725
            site.stem((x,y,z+3.079+.172*sin(a)), (x,y,z+3.079+.172*sin(b)),
                      .172*cos(a), .172*cos(b), opal, 16)
        site.stem((x,y,z+3.065), (x,y,z+3.086), .19, .19, enamel, 16)
        for angle in (0, pi/2, pi, 3*pi/2):
            site.stem((x,y,z+2.88), (x+.173*cos(angle), y+.173*sin(angle),z+3.079),
                      .009, .009, enamel, 6)
        solid("Lamp standard", (x, y, z+1.46), (.153, .153, 3.086))

    # Timber seat behind the north planting bed, and shallow U-racks at
    # the Crescent Road end of the forecourt, placed clear of the maples.
    x, y = -145.071, 193.14
    z = g(x,y)
    for sign in (-1,1):
        site.box((x, y+sign*.683, z+.226), (.44,.067,.424), enamel)
        site.box((x+.217, y+sign*.683, z+.618), (.052,.055,.391), enamel)
    for i in range(6):
        site.box((x-.211+i*.083,y,z+.448), (.075,1.771,.046), grey)
    for i in range(3):
        site.box((x+.184,y,z+.607+i*.081), (.052,1.768,.074), grey)
    solid("Slatted seat", (x,y,z+.392), (.534,1.768,.803))
    for i in range(3):
        x, y = -144.94+i*1.02, 199.11
        z = g(x,y)
        pts = [(x,y-.304,z-.053)]
        pts.extend((x,y-.304*cos(i*pi/10),z+.495+.304*sin(i*pi/10)) for i in range(11))
        pts.append((x,y+.304,z-.053))
        for a,b in zip(pts, pts[1:]):
            site.stem(a, b, .028, .028, zinc, 9)
        for delta in (-.304,.304):
            site.stem((x,y+delta,z-.053), (x,y+delta,z+.037), .071, .071, steel, 9)
        solid("Bicycle loop", (x,y,z+.384), (.073,.681,.876))


def _planting(col, frame, g, rng):
    v, f, c = [], [], []

    def leaf(p, angle, length, width, rise, color):
        d = Vector((length*cos(angle), length*sin(angle), rise))
        side = Vector((-width*sin(angle), width*cos(angle), .003))
        start = len(v)
        v.extend((p, p+d*.41-side, p+d, p+d*.44+side))
        f.extend(((start,start+1,start+2), (start,start+2,start+3)))
        c.extend((color*.43, color*.91, color*1.22, color))

    for x0,x1,y0,y1 in BEDS:
        z = g((x0+x1)*.5, (y0+y1)*.5)+.295
        for i in range(1190):
            x, y = rng.uniform(x0+.193,x1-.193), rng.uniform(y0+.193,y1-.193)
            seed = Vector((x,y,z))
            color = np.array((.078,.121,.025)) * (.87+.29*cos(x*5.14+y*4.71))*rng.uniform(.721,1.379)
            a = rng.uniform(0,tau)
            for j in range(3):
                leaf(seed, a+j*2.09, rng.uniform(.028,.071), .011, rng.uniform(.022,.089), color)
            if i % 32 == 0:
                for j in range(5):
                    leaf(seed+Vector((0,0,.045)), a+j*tau/5, .026, .012, .019, np.array((.76,.742,.694)))
    obj = _mesh(col, frame, "Maple understory", np.asarray(v), np.asarray(f, "i"),
                "Wells | Summer foliage", {"Patina": np.asarray(c)})
    obj.name = obj.data.name = PREFIX + "Woodland grass and blossom"
