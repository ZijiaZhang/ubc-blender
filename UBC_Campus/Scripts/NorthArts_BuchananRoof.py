"""Buchanan D, roof and court lights. Production v067, pending user testing.

Read intact v066 source objects before Build_Commons archives the BUCH mass,
BUCH | Distant bay study and BUCHC | Returns, Casements and Glass. The older
mesh data and its linked library remain unchanged. See NorthArts_Remaining.md
for the HRDEM grid, UBC door anchors and two 2026 elevation photographs.
"""
import bmesh
import bpy

import Garden_Materials as gm
from NorthArts_Architecture import assembly, surfaces


MODULE = "BuchananRoof"
VIEWS = ("BuchananDSouth", "BuchananDNorth")
UIDS = ("VBL10323",)
TITLE = "584 | Buchanan · Block D roof and casements"
TAG = "BUCHD | "
FINISHES = surfaces(TAG, .993)
SCANS = {**FINISHES, **surfaces("BUCHC | ", .993)}
ROOF = 95.640
# Six corners in the UBC VSBL10028 survey, in CCW order from the SW.
D = ((18.2604, 198.4085), (85.3579, 198.4628), (91.3798, 198.3200),
     (97.7154, 198.3309), (97.6802, 219.2648), (18.2782, 219.1289))


def stepped_shell(scene, inv, m):
    """Rebuild the two original triangulated solids as one collision object.

    The only shared roof edge is between the reentrant corners on D's south
    wall. Keep the existing E link at its previous height and duplicate that
    pair of vertices for its high end. Close the new north-facing step and
    the two triangular ends without a second wall or collider below it.
    """
    src = next(o for o in scene.objects if o.name.startswith("BLD_BUCH_")
               and o.get("uid") == UIDS[0])
    xf = inv @ src.matrix_world
    points = [xf @ v.co for v in src.data.vertices]
    high = [i for i,p in enumerate(points) if p.z > 100.]

    def corner(x, y):
        return min(high, key=lambda i: (points[i].x-x)**2+(points[i].y-y)**2)

    ids = [corner(*xy) for xy in D]
    west, east = ids[1:3]
    sw = corner(85.3704, 190.9970)
    se = corner(91.3923, 190.9119)
    above = {west:len(points), east:len(points)+1}
    points.extend((points[west].copy(), points[east].copy()))
    for i in ids:
        points[i].z = ROOF

    keys = []
    for n, material in enumerate(src.data.materials):
        key = "buchananroof_survey_" + str(n)
        gm.materials[key] = material
        gm.meters[key] = 1.
        keys.append(key)

    m.core.v.extend(points)
    for face in src.data.polygons:
        tri = tuple(face.vertices)
        key = keys[face.material_index]
        if all(i in ids for i in tri):
            key = m.membrane
        elif all(i in high for i in tri):
            # Only the link triangles have both high and stepped vertices.
            tri = tuple(above.get(i, i) for i in tri)
        m.core.f.append(tri)
        m.core.m.append(key)
    w, e = above[west], above[east]
    m.core.f.extend(((west, sw, w), (east, e, se),
                     (east, west, w), (east, w, e)))
    m.core.m.extend([m.pale]*4)
    return [tuple(points[i].xy) for i in ids]


def retained(col, src, name, inv, backdrop=False):
    """Copy unaffected mesh islands with their materials, UVs and modifiers."""
    obj = src.copy()
    obj.data = src.data.copy()
    obj.name = obj.data.name = TAG + name
    col.objects.link(obj)
    obj["retained_from"] = src.name
    xf = inv @ src.matrix_world
    mesh = obj.data
    if backdrop:
        # Street_Backdrop.pan emits independent eight-vertex boxes. Select
        # complete boxes by centre so the long E-link trims remain intact.
        remove = set()
        for j in range(0, len(mesh.vertices), 8):
            y = sum((xf @ mesh.vertices[i].co).y for i in range(j, j+8)) / 8.
            if y > 198.1:
                remove.update(range(j, j+8))
        if "window_bays" in obj:
            del obj["window_bays"]
    else:
        # The v051 build emits the four D ribbons first, immediately followed
        # by E and C, then the glazed link, portal sets, letters and stairwork.
        # The first E or C point falls south of the 7 m gap. Discarding only
        # that prefix preserves low D detail even where it touches a ribbon.
        end = next(v.index for v in mesh.vertices if (xf @ v.co).y < 197.72)
        remove = range(end)
    bm = bmesh.new()
    try:
        bm.from_mesh(mesh)
        bm.verts.index_update()
        drop = [v for v in bm.verts if v.index in remove]
        bmesh.ops.delete(bm, geom=drop, context='VERTS')
        bm.to_mesh(mesh)
        mesh.update()
    finally:
        bm.free()


def build(scene):
    m = assembly(scene, TAG, MODULE, TITLE,
                 "UBC VSBL10028, HRDEM 1 m DSM, Centre for Accessibility May 2026.",
                 UIDS, FINISHES)
    col = scene.collection.children[TITLE]
    col["d_roof_m"] = ROOF
    col["reference"] = "Documentation/Research/NorthArts_Remaining.md"
    inv = scene.objects["EPSG 32610 · Garden frame"].matrix_world.inverted()
    corners = stepped_shell(scene, inv, m)

    retained(col, scene.objects["BUCH | Distant bay study"], "Other wings", inv, True)
    for label in ("Returns", "Casements", "Glass"):
        retained(col, scene.objects["BUCHC | "+label], "Court "+label, inv)

    blue = m.paint("Folded blue-grey", (.097,.144,.204), .473,.152)
    trim, panels, glass = m.trim, m.cladding, m.panes

    def pair(b, u, width, sill, height, vent):
        """A pale bay, paired dark steel lights and low opening transoms."""
        b(trim,u,.042,sill+height*.5,width+.048,.123,height+.094,m.black)
        for side in (-1,1):
            c = u+side*width*.25
            w = width*.5-.072
            tone = m.rng.choice(m.glass)
            b(glass,c,.122,sill+.309+(height-.309)*.5,w,.049,height-.368,tone)
            if side == -1 and vent:
                # Tilt the lower light about its head. Side frames return to
                # the fixed outer frame so no light leaks behind the sash.
                points = [b.point(c+t*w,d,sill+z) for t,d,z in (
                    (-.5,.321,.079),(.5,.321,.079),(.5,.143,.339),(-.5,.143,.339))]
                glass.add(points,[(0,1,2,3)],tone)
                for i,p in enumerate(points):
                    trim.stem(p,points[(i+1)%4],.021,.021,m.steel,5)
            else:
                b(glass,c,.128,sill+.182,w,.046,.281,tone)
        for t in (-.5,0.,.5):
            b(trim,u+t*width,.159,sill+height*.5,.066,.092,height+.039,m.steel)
        for t in (0.,.338,height):
            b(trim,u,.157,sill+t,width+.014,.094,.059,m.steel)
        b(trim,u,.143,sill-.071,width+.093,.259,.078,m.zinc)
        m.count["bays"] += 1
        m.count["lights"] += 2

    def elevation(i, portal=None, gap=0.):
        p,q = corners[i], corners[(i+1)%6]
        b,total = m.run(*p,*q)
        count = max(1,round((total-.31)/3.10))
        pitch = (total-.31)/count
        # The south connector already occupies the edge between corners
        # 1 and 2. Keep these five outward wall runs separate from that edge.
        b(m.roof,0.,.064,95.319,total+.053,.215,.643,m.pale)
        b(m.roof,0.,.017,95.689,total+.081,.361,.099,m.zinc)
        b(trim,0.,.125,94.978,total+.036,.148,.069,m.steel)
        for j in range(count+1):
            u = (j-count*.5)*pitch
            c = b.point(u,0,0)
            bridge = i == 0 and 25.87 < c.x < 31.12
            door = portal is not None and abs(u-portal) < gap+.159
            low = 92.168 if bridge else (89.009 if door else 85.254)
            b(panels,u,.101,(low+95.)*.5,.226,.191,95.-low,m.pale)
        for j in range(count):
            u = (j-(count-1)*.5)*pitch
            width = pitch-.307
            c = b.point(u,0.,0.)
            bridge = i == 0 and c.x+width*.5 > 26.015 and c.x-width*.5 < 30.993
            door = portal is not None and abs(u-portal) < gap+width*.5
            if not door:
                pair(b,u,width,86.197,1.951,False)
            if not bridge:
                pair(b,u,width,89.490,1.959,m.rng.random()<.214)
            pair(b,u,width,92.926,1.959,m.rng.random()<.189)
            for z0,z1 in ((88.218,89.372),(91.534,92.808)):
                if bridge:
                    if z1 < 92.15:
                        continue
                    z0 = 92.152
                if door and z0 < 89.:
                    z0 = 89.024
                mid = (z0+z1)*.5
                b(panels,u,.104,mid,pitch-.231,.081,z1-z0,blue)
                for k in range(1,6):
                    b(trim,u+(k/6-.5)*(pitch-.231),.152,mid,.019,.023,z1-z0,m.iron)
                b(trim,u,.166,z0,pitch-.223,.102,.046,m.steel)
                b(trim,u,.169,z1,pitch-.223,.107,.052,m.zinc)

    # Door centres in the local axis of each run. Preserve the original
    # secondary entry, paired main entry, both street flights and canopies.
    elevation(0,56.611-(corners[0][0]+corners[1][0])*.5,1.73)
    elevation(2)
    elevation(3,207.273-(corners[3][1]+corners[4][1])*.5,2.98)
    elevation(4,(corners[4][0]+corners[5][0])*.5-56.49,3.58)
    elevation(5,(corners[5][1]+corners[0][1])*.5-209.328,1.73)
    return m.publish(((VIEWS[0],60.97,173.29,(55.948,198.44,90.788),25.441),
                      (VIEWS[1],40.11,239.67,(53.658,219.177,90.592),23.28)))
