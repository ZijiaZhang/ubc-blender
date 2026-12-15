"""Garden-space roof and upper facade corrections on the assembled v071 scene.

See Documentation/Research/Corrections/Core.md for the independent height
controls. This module does not load, render, save or export a scene.
"""
import bmesh
import numpy as np
from mathutils import Vector

from Corrections import common as C
from Maquette import Form


HENN = "BLD_HENN_HenningsBuilding_Blockout"
KLIB = "BLD_KLIB_WalterCKoernerLibrary_Blockout"
SHORT = "CLAN | Chemistry · D east return"
SHARED = "D west | Chemistry roofline and copper leaders"
H_DECK = 97.78
H_WELL = 94.26
K_SPRING = 111.64
K_HIGH = 114.38
D_ROOF = 93.025


def _finishes():
    # Intrinsic material names. The assemblies also work without the optional
    # procedural roof library in the earlier weather edition.
    specs = {
        "wall": ("CLAN | Pale cast", (.48, .47, .42), .76, .02),
        "edge": ("CLAN | Pale metal", (.579, .607, .654), .40, .37),
        "zinc": ("CLAN | Brushed aluminium", (.443, .471, .501), .45, .58),
        "dark": ("CLAN | Dark trim", (.048, .059, .071), .29, .62),
        "joint": ("Core | Folded upstand", (.088, .092, .093), .57, .28),
        "pane": ("Core | Court glass", (.068, .118, .142), .187, .41),
        "opal": ("Core | Translucent vault exterior", (.391, .564, .562), .28, .21),
        "lintel": ("Core | Pale granite", (.351, .344, .318), .77, .03),
        "bitumen": ("Academic roofs | Bitumen", (.112, .1, .089), .83, .0),
        "ash": ("Academic roofs | Ash", (.184, .181, .171), .81, .0),
        "mineral": ("Academic roofs | Mineral", (.224, .217, .202), .78, .0),
    }
    return {key: C.material(*spec) for key, spec in specs.items()}


def _publish(scene, finishes, name, form):
    keys = list(dict.fromkeys(form.m))
    indices = {key: i for i, key in enumerate(keys)}
    return C.add(scene, name, form.v, form.f, [finishes[k] for k in keys],
                 [indices[k] for k in form.m])


def _piece(form, material, x0, x1, y0, y1, z0, z1):
    form.box(((x0+x1)/2, (y0+y1)/2, (z0+z1)/2), (x1-x0, y1-y0, z1-z0), material)


def _flash(form, x0, x1, y0, y1, z, h=.154):
    # Continuous membrane return, folded metal top and a narrow outer drip.
    for a, width, b, length, across in (
            (x0, x1-x0, y0, .119, True), (x0, x1-x0, y1-.119, .119, True),
            (x0, .119, y0+.119, y1-y0-.238, False),
            (x1-.119, .119, y0+.119, y1-y0-.238, False)):
        _piece(form, "joint", a, a+width, b, b+length, z-.012, z+h)
        dx, dy = (.0, .018) if across else (.018, -.002)
        _piece(form, "zinc", a-dx, a+width+dx, b-dy, b+length+dy, z+h, z+h+.032)


def _drop_mesh_parts(obj, remove):
    """Remove complete disconnected pieces of a source batch, preserving UVs."""
    bm = bmesh.new()
    try:
        bm.from_mesh(obj.data)
        bm.verts.index_update()
        xyz = C.coords(obj)
        seen = set()
        discard = []
        for root in bm.verts:
            if root in seen:
                continue
            stack = [root]
            seen.add(root)
            group = []
            while stack:
                v = stack.pop()
                group.append(v)
                for edge in v.link_edges:
                    u = edge.other_vert(v)
                    if u not in seen:
                        stack.append(u)
                        seen.add(u)
            points = xyz[[v.index for v in group]]
            if remove(points.min(axis=0), points.max(axis=0)):
                discard.extend(group)
        if discard:
            bmesh.ops.delete(bm, geom=discard, context='VERTS')
            bm.to_mesh(obj.data)
            obj.data.update()
    finally:
        bm.free()


def _well(obj, wall):
    """Replace only the 30 cap triangles, keeping the original GIS perimeter.

    The long court is the ceiling of a lower room, with returns to the higher
    roofs on all four sides. Keep the shared edge vertices of the outer shell.
    """
    xyz = C.coords(obj)
    top = set(np.flatnonzero(xyz[:, 2] > 104.1).tolist())
    if len(top) != 32:
        raise ValueError("Unexpected Hennings outline in this edition")
    xyz[list(top), 2] = H_DECK
    C.set_coords(obj, xyz)
    mesh = obj.data
    xf = C.matrix(obj)
    inv = xf.inverted()
    bm = bmesh.new()
    try:
        bm.from_mesh(mesh)
        bm.verts.index_update()
        cap = [f for f in bm.faces if all(v.index in top for v in f.verts)]
        if len(cap) != 30:
            raise ValueError("The Hennings roof was already revised")
        roof_slot = cap[0].material_index
        slot = mesh.materials.find(wall.name)
        if slot == -1:
            slot = len(mesh.materials)
            mesh.materials.append(wall)
        # Use the actual directed perimeter, not a convex hull or a new outline.
        edges = set()
        for face in cap:
            for loop in face.loops:
                a, b = loop.vert, loop.link_loop_next.vert
                if (b, a) in edges:
                    edges.remove((b, a))
                else:
                    edges.add((a, b))
        walk = dict(edges)
        if len(walk) != 32:
            raise ValueError("Open Hennings cap boundary")
        bmesh.ops.delete(bm, geom=cap, context='FACES_ONLY')
        for edge in list(bm.edges):
            if not edge.link_faces:
                bm.edges.remove(edge)
        uv = bm.loops.layers.uv.active

        def face(points, index, axis=-1):
            f = bm.faces.new(points)
            f.material_index = index
            if uv is not None:
                for loop in f.loops:
                    p = xf @ loop.vert.co
                    loop[uv].uv = (p.x, p.y) if axis < 0 else (p[axis]/3.56, p.z/3.56)
            return f

        outline = [(87.686,-116.265), (4.544,-116.378),
                   (4.563,-161.031), (87.434,-161.147)]
        inside = [(67.84,-135.67), (23.08,-135.67),
                  (23.08,-145.27), (67.84,-145.27)]
        corners = [min(walk, key=lambda v: ((xf @ v.co).xy-Vector(pt)).length_squared)
                   for pt in outline]
        upper, lower = [[bm.verts.new(inv @ Vector((*p, z))) for p in inside]
                        for z in (H_DECK, H_WELL)]
        roofs = []
        for j in range(4):
            k = (j+1) % 4
            segment = [corners[j]]
            for _ in range(32):
                segment.append(walk[segment[-1]])
                if segment[-1] == corners[k]:
                    break
            if any(v in corners for v in segment[1:-1]):
                raise ValueError("Hennings perimeter winding changed")
            roofs.append(face(segment + [upper[k], upper[j]], roof_slot))
            face([upper[j], upper[k], lower[k], lower[j]], slot, j % 2)
        face(lower, roof_slot)
        bmesh.ops.triangulate(bm, faces=roofs, ngon_method='EAR_CLIP')
        bm.normal_update()
        bm.to_mesh(mesh)
        mesh.update()
    finally:
        bm.free()


def _hennings(scene, finishes):
    obj = C.edit(scene.objects[HENN])
    _well(obj, finishes["wall"])
    # The old remote five-storey window grid sat behind the later return
    # elevations. Removing it also avoids a row of glass in the new courtyard.
    study = scene.objects["HENN | Distant bay study"]
    C.hide(study)
    # Linked both in the distant backdrop and on the walk. A library made
    # local in two passes can leave a second instance in the walk collection.
    duplicate = scene.objects.get("HENN | Distant bay study.001")
    if duplicate and duplicate.data == study.data and duplicate.matrix_world == study.matrix_world:
        duplicate.hide_render = duplicate.hide_viewport = True
    for obj in C.objects(scene, ("CLAN | Hennings · ", "CLAN | Plaster and upper sash")):
        obj = C.edit(obj)
        xyz = C.coords(obj)
        # Preserve sash heads, stone projections, basement slits and doors.
        trim = xyz[:, 2] > 96.98
        xyz[trim, 2] = np.interp(xyz[trim, 2],
            [96.98, 97.46, 98.74, 101.55, 103.64, 104.2192],
            [96.98, 97.19, 97.27, 97.39, 97.47, H_DECK])
        C.set_coords(obj, xyz)

    form = Form()
    # Separate northern and southern bars, raised side rooms and the short
    # landing at the existing Hebb skywalk. Do not move either end of the link.
    for x0, x1, y0, y1, z, cover in [
            (22.42, 67.90, -135.65, -124.65, 99.05, "bitumen"),
            (22.61, 68.01, -158.91, -145.29, 98.60, "bitumen"),
            (4.81, 21.57, -149.84, -125.12, 101.19, "ash"),
            (69.26, 79.67, -155.43, -135.19, 101.55, "ash"),
            (50.29, 53.55, -163.032, -158.88, 98.71, "mineral")]:
        _piece(form, "wall", x0, x1, y0, y1, H_DECK-.04, z-.077)
        _piece(form, cover, x0-.016, x1+.016, y0-.016, y1+.016, z-.078, z)
        _flash(form, x0, x1, y0, y1, z)
    # Two thin cross walls split the recessed strip above the lecture hall.
    for x in (37.16, 53.55):
        _piece(form, "wall", x-.229, x+.229, -145.28, -135.66, H_WELL-.01, 97.13)
        _piece(form, "zinc", x-.261, x+.261, -145.28, -135.66, 97.13, 97.23)
    # Glazed lights on the two internal walls seen from above, kept clear
    # of each divider. No hole is cut through the hall beneath.
    for y, side in ((-135.67, -1), (-145.27, 1)):
        for a, b, n in ((23.42,36.82,5), (37.52,53.19,6), (53.91,67.50,5)):
            pitch = (b-a)/n
            for j in range(n):
                x = a+pitch*(j+.5)
                form.box((x,y+.036*side,96.063),(pitch-.243,.093,2.287),"dark")
                for d in (-.25,.25):
                    form.box((x+d*(pitch-.29),y+.089*side,96.073),
                             ((pitch-.446)*.5,.036,2.119),"pane")
                form.box((x,y+.119*side,96.564),(pitch-.25,.053,.056),"zinc")
                form.box((x,y+.098*side,94.873),(pitch-.136,.261,.119),"lintel")
    _publish(scene, finishes, "Core | Hennings court and roof returns", form)


def _koerner(scene, finishes):
    # The previously extruded high rectangular roof becomes the bed of the
    # shallow vault. Leave the two zinc wings and their 111.225 m profile alone.
    for obj in C.objects(scene, ("BLD_KLIB_", "KLIB | Distant bay study",
                                 "KLIBR | Returns", "KLIBR | Casements", "KLIBR | Glass")):
        name = obj.name
        xyz = C.coords(obj)
        if xyz[:, 2].max() < 113.0:
            continue
        obj = C.edit(obj)
        if name.startswith("KLIB | Distant"):
            # Remove only the remote glazing sitting above the eaves.
            _drop_mesh_parts(obj, lambda lo, hi: lo[2] > 111.24)
            xyz = C.coords(obj)
        z = xyz[:, 2]
        if name.startswith("KLIBR"):
            # The west clerestory contains three stacked glazed bands. Lower
            # all three together with their casings along the protruding bay.
            mask = ((xyz[:, 0] < -142.78) & (z > 105.66) &
                    (xyz[:, 1] > -26.1) & (xyz[:, 1] < -7.15))
            z[mask] = 105.66+(z[mask]-105.66)*((111.515-105.66)/(117.2725-105.66))
        else:
            mask = z > 111.23
            z[mask] = 111.23+(z[mask]-111.23)*((111.49-111.23)/(117.2037-111.23))
        C.set_coords(obj, xyz)

    # These three batches form one continuous bow, original fanlight and
    # projecting glass. Map all to the same spring line and new crown, without
    # shifting any of the lower curtain-wall glass or the entry threshold.
    front = ("KLIB | Glazed atrium and radial skylight",
             "KLIB | Projected arch and forks",
             "KLIB | Hood and projecting glass blades")
    for obj in C.objects(scene, front):
        obj = C.edit(obj)
        xyz = C.coords(obj)
        z = xyz[:, 2]
        mask = z > 111.2248
        z[mask] = np.interp(z[mask], [111.2248, 114.5737, 118.2437, 119.2437],
                            [111.2248, K_SPRING, K_HIGH, K_HIGH+1.0])
        C.set_coords(obj, xyz)

    # Carry the curved outline across the former flat block, stopping at the
    # existing front shell. The old forward-most hood remains a separate part.
    form = Form()
    x0, x1, mid, half = -144.719, -123.596, -17.0, 8.45
    edge = 111.475
    stations = [(mid+u, K_HIGH-(K_HIGH-K_SPRING)*(u/half)**2)
                for u in np.linspace(-half, half, 33)]
    for i, ((a, az), (b, bz)) in enumerate(zip(stations, stations[1:])):
        form.add([(x0,a,az),(x1,a,az),(x1,b,bz),(x0,b,bz)], [(0,1,2,3)], "opal")
        for x, face in ((x0, (0,1,2,3)), (x1, (3,2,1,0))):
            form.add([(x,a,edge),(x,a,az),(x,b,bz),(x,b,edge)], [face], "pane")
        for j in range(11):
            x = x0+(x1-x0)*j/10
            form.stem((x,a,az+.011), (x,b,bz+.011), .053, .053, "edge", 8)
        if i % 4 == 0:
            form.box(((x0+x1)/2,a,az+.012),(x1-x0,.056,.058),"zinc")
    for y in (mid-half, mid+half):
        _piece(form, "zinc", x0, x1, y-.093, y+.093, edge-.041, K_SPRING+.045)
    # Close the soffit over the narrow, irregular west return.
    _piece(form, "joint", x0, x1, mid-half, mid+half, edge-.038, edge)
    _publish(scene, finishes, "Core | Koerner shallow reading-room vault", form)


def _short_wing(scene, finishes):
    # Chemistry D east projection. The existing ground row and both threshold
    # modules are on the correct datum. Remove the two superfluous whole tiers.
    obj = C.edit(scene.objects[SHORT])
    xyz = C.coords(obj)
    if abs(xyz[:,2].max()-102.418) > .01:
        raise ValueError("Review Chemistry D short wing datum")
    xyz[xyz[:,2] > 102.4, 2] = D_ROOF
    C.set_coords(obj, xyz)
    for i in (47, 48, 49):
        obj = C.edit(scene.objects["CLAN | D · short return "+str(i)])

        def remove(lo, hi):
            if 92.93 < lo[2] < 102.245:
                return True
            # The threshold modules stand in front of lower window bays. Keep
            # the entire adjacent bay and expose masonry behind the two doors.
            centre = (lo[0]+hi[0])/2
            if 89.08 < lo[2] and hi[2] < 92.56:
                if i == 47 and -17.78 < centre < -13.6:
                    return True
                if i == 49 and -22.15 < centre < -17.88:
                    return True
            return i == 49 and abs(centre+17.88)<.16 and hi[2]-lo[2]>13.

        _drop_mesh_parts(obj, remove)
        xyz = C.coords(obj)
        xyz[xyz[:, 2] > 102.23, 2] -= 102.418-D_ROOF
        C.set_coords(obj, xyz)
    form = Form()
    _flash(form, -21.997, -9.479, -151.962, -133.388, D_ROOF, .112)
    for x, y, sign in ((-15.71, -152.11, -1), (-19.995, -133.196, 1)):
        form.box((x,y+sign*.242,91.902),(3.141,.237,.756),"dark")
        for j in (-1,0,1):
            form.box((x+j*1.017,y+sign*.379,91.902),(.958,.075,.614),"pane")
        form.box((x,y+sign*.229,92.36),(3.454,.561,.159),"wall")
        form.box((x,y+sign*.227,91.451),(3.454,.593,.148),"lintel")
    _publish(scene, finishes, "Core | Chemistry D entrance transoms and cap", form)


def _housing(form, x0, x1, y0, y1, deck, top, grille="south"):
    # Narrow ribs over an inset face distinguish the screens from occupied
    # storeys. Leave a solid parapet and a recess for the mineral surfacing.
    _piece(form, "joint", x0-.053, x1+.053, y0-.053, y1+.053, deck-.038, deck+.168)
    _piece(form, "wall", x0, x1, y0, y1, deck+.144, top-.063)
    _piece(form, "mineral", x0-.016, x1+.016, y0-.016, y1+.016, top-.071, top)
    _flash(form, x0, x1, y0, y1, top, .081)
    height = top-deck
    z = (top+deck)/2
    for sign in (-1, 1):
        y = (y0 if sign < 0 else y1)
        w = x1-x0
        n = max(2, round(w/2.35))
        pitch = (w-.342)/n
        for j in range(n):
            x = x0+.171+pitch*(j+.5)
            if grille == "both" or (grille == "south" and sign < 0):
                form.box((x,y+sign*.035,z+.033),(pitch-.131,.084,height*.638),"joint")
                for k in range(max(1,round(height*.631/.173))):
                    form.box((x,y+sign*.088,z-height*.265+k*.17),
                             (pitch-.158,.117,.057),"zinc")
            form.box((x-pitch/2,y+sign*.038,z+.013),(.061,.102,height-.32),"edge")
    for x in (x0, x1):
        for j in range(1,5):
            form.box((x,y0+(y1-y0)*j/5,z+.036),(.045,.029,height-.253),"zinc")


def _plant_rooms(scene, finishes):
    # The three earlier repeated blocks, their fins and stacks all share a
    # mesh with the historic copper leaders. Keep those leaders in situ.
    obj = C.edit(scene.objects[SHARED])
    _drop_mesh_parts(obj, lambda lo, hi:
                     lo[1] < -226. or hi[1] > -121. or lo[0] > -1.501)
    xyz = C.coords(obj)
    # The earlier D height adjustment stopped at y=-179. Its easterly
    # leaders must also terminate at the D fascia rather than above the roof.
    mask = (xyz[:,1] > -179.) & (xyz[:,2] > 95.46)
    xyz[mask,2] = 95.46+(xyz[mask,2]-95.46)*((107.65-95.46)/(113.7678-95.46))
    C.set_coords(obj, xyz)
    form = Form()
    # B's intervening exposed lower roof is important in the south view.
    _housing(form, -37.98,-20.30,-238.86,-231.44,104.169,107.49,"south")
    _housing(form, -8.79,-.52,-240.89,-229.22,104.169,107.48,"north_plain")
    _housing(form, 7.08,18.42,-205.38,-191.59,104.591,107.43,"south")
    # E has a long slatted screen and a short, higher east end group, not
    # the same central five-stack array as the earlier B and C studies.
    _housing(form, -35.72,-11.97,-115.11,-110.40,103.719,104.84,"both")
    _housing(form, -11.39,-7.23,-115.92,-109.68,103.719,106.21,"south")
    for x, y, w, d, deck in ((-34.82,-230.29,4.22,1.99,104.169),
                             (-33.74,-235.02,2.11,2.21,107.49),
                             (12.01,-195.48,4.87,1.48,107.43)):
        form.box((x,y,deck+.133),(w,d,.291),"ash")
        form.box((x,y,deck+.295),(w+.124,d+.123,.084),"edge")
        for j in range(4):
            form.box((x-w*.375+j*w/4,y,deck+.346),(.044,d+.076,.047),"zinc")
    for x in (-10.49,-9.29):
        form.box((x,-112.33,107.456),(.917,1.39,2.558),"zinc")
        form.box((x,-112.33,108.697),(1.028,1.506,.171),"edge")
        form.box((x,-112.33,108.792),(.787,1.241,.046),"dark")
    _publish(scene, finishes, "Core | Chemistry B C and E rooftop screens", form)


def apply(scene):
    """Apply once on a fresh assembled scene, in its registered Garden frame."""
    finishes = _finishes()
    _hennings(scene, finishes)
    _koerner(scene, finishes)
    _short_wing(scene, finishes)
    _plant_rooms(scene, finishes)
    return dict(henn_well=H_WELL, henn_eaves=H_DECK, klib_vault=K_HIGH,
                chem_return=D_ROOF, principal_shells=[HENN, KLIB, SHORT])
