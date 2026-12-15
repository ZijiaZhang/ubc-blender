"""North campus roof survey. All coordinates in Garden metres unless noted.

Apply once to the clean v071 scene. See Documentation/Research/Corrections/Arts.md
for the height controls and the distinction between roof and parapet levels.
"""
from math import cos, radians, sin

import bmesh
import numpy as np

from Corrections import common as C
from Maquette import Form


def _publish(scene, name, form, collision=False):
    keys = list(dict.fromkeys(form.m))
    return C.add(scene, name, form.v, form.f, keys,
                 [keys.index(key) for key in form.m], collision=collision)


def _box(form, x0, x1, y0, y1, z0, z1, material):
    form.box(((x0+x1)*.5, (y0+y1)*.5, (z0+z1)*.5),
             (x1-x0, y1-y0, z1-z0), material)


def _solid(form, xy, bottom, heights, top, wall):
    """Convex footprint with a level or pitched soffit, CCW."""
    n = len(xy)
    base = np.broadcast_to(bottom,(n,))
    verts = [(x,y,z) for (x,y),z in zip(xy,base)] + [(x,y,z) for (x,y),z in zip(xy,heights)]
    faces = [tuple(range(n,2*n)), tuple(reversed(range(n)))]
    faces.extend((i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n))
    form.add(verts, faces, wall)
    form.m[-len(faces)] = top


def _studio_roof(scene):
    # Two separate returns in the 1 m surface model, not a raised full floor.
    f = Form()
    for x0,x1,y0,y1 in ((-154.10,-150.94,97.80,102.44),
                         (-123.77,-120.16,97.74,106.71)):
        _box(f,x0,x1,y0,y1,101.763,103.245,"Garden | Slate")
        _box(f,x0-.081,x1+.081,y0-.083,y1+.083,103.24,103.39,"Garden | Aluminium")
        for x in (x0,x1):
            for z in np.arange(101.99,103.22,.158):
                _box(f,x-.038,x+.038,y0+.083,y1-.083,z,z+.042,"Garden | Pewter")
    _publish(scene,"LASR | Studio roof enclosures",f)


def _gallery_roof(scene):
    # The loading canopy shares the original mesh with a short crosswise arc.
    # Remove just that arc and its ribs. Its replacement follows the full west run.
    old, = C.objects(scene,"BKLW | Roof")
    old = C.edit(old)
    high = np.flatnonzero(C.coords(old)[:,2] > 97)
    bm = bmesh.new()
    try:
        bm.from_mesh(old.data)
        bm.verts.ensure_lookup_table()
        assert 0 < len(high) < len(bm.verts)
        bmesh.ops.delete(bm,geom=[bm.verts[int(i)] for i in high],context="VERTS")
        bm.to_mesh(old.data)
        old.data.update()
    finally:
        bm.free()

    f, trim = Form(), Form()
    zinc, sill, lining = "Garden | Aluminium", "Garden | Pewter", "Garden | Slate"
    # Transverse DSM medians at one-metre intervals. The west shoulder is
    # broader than the east. The south end follows the actual chamfer.
    ctrl = [-131.12,-130,-129,-128,-127,-126,-125,-124,-123,-122,-121.46]
    zs = [93.71,94.46,94.91,95.26,95.61,95.94,96.05,95.69,94.62,93.67,93.38]
    spans = 32
    sections = []
    for x in np.linspace(ctrl[0],ctrl[-1],spans+1):
        south = 145.48 + (x+130.859)*.291
        north = 194.383
        z = float(np.interp(x,ctrl,zs))
        sections.extend([(x,south,93.19),(x,north,93.19),(x,south,z),(x,north,z)])
    # One closed shell with shared longitudinal edges, not 32 touching boxes.
    faces = [(0,2,3,1), (4*spans+1,4*spans+3,4*spans+2,4*spans)]
    for i in range(0,4*spans,4):
        faces.extend([(i+2,i+6,i+7,i+3),(i+1,i+5,i+4,i),
                      (i,i+4,i+6,i+2),(i+3,i+7,i+5,i+1)])
        for t in np.linspace(.006,.994,19):
            p,q = sections[i+2],sections[i+6]
            trim.stem((p[0],p[1]+(194.383-p[1])*t,p[2]+.011),
                      (q[0],q[1]+(194.383-q[1])*t,q[2]+.011),.029,.029,sill,6)
    f.add(sections, faces, zinc)

    def slope(x):
        return 93.34 + (x+121.5)*.085

    # A narrow overlap is concealed under the rising barrel. The high edge
    # projects past the inclined lights along Main Mall.
    a,b,c,d = -121.65,-103.35,148.015,174.974
    cut = -104.754
    for x0,x1 in ((a,cut),(cut,b)):
        heights = [slope(x0),slope(x1),slope(x1),slope(x0)]
        bottom = 93.17 if x0==a else np.array(heights)-.173
        _solid(f,[(x0,c),(x1,c),(x1,d),(x0,d)],bottom,heights,
               "Academic roofs | Mineral",lining)
    for y in (c,d):
        trim.stem((a,y,slope(a)),(b,y,slope(b)),.057,.057,zinc,8)
    _box(trim,b-.08,b+.026,c,d,slope(b)-.208,slope(b)+.039,zinc)
    # The high north return is separate from both the west run and the foyer.
    tower = [(-121.396,184.492),(-117.694,184.488),
             (-114.589,195.209),(-121.396,195.201)]
    _solid(f,tower,93.14,[98.964]*4,"Academic roofs | Mineral","Arts | Silicate wash")
    _publish(scene,"BART | Long vault, east pitch and north tower",f,collision=True)
    _publish(scene,"BART | Standing seams and verge metal",trim)


def _facades(scene):
    prefixes = ("BLD_BART_","BLD_LASR_","LASR | Distant bay study",
                "BART | Distant bay study","Arts | Lasserre ","Arts | Belkin ",
                "BKLW | ")
    found = set()
    for ob in C.objects(scene,prefixes):
        name = ob.name
        if name.startswith(("BKLW | Roof","BKLW | Rails","BKLW | Entrance sets","BKLW | Landings")):
            continue
        xyz = C.coords(ob)
        x,y,z = xyz.T
        # Shared west returns also include vine leaves and drain brackets.
        # The doors and studio ground floor stay fixed.
        studio = (y < 130.) & (z > 91.18)
        gallery = (y > 140.) & (z > 88.55)
        if not np.any(studio | gallery):
            continue
        original = z.copy()
        if name.startswith(("BLD_BART_","BLD_LASR_")):
            found.add(name.split("_")[1])
        z[studio] = 91.18 + (z[studio]-91.18)*(101.80-91.18)/(104.713-91.18)
        if np.any(gallery):
            if name.startswith("Arts | Belkin Wing"):
                continue  # already correct at the high north return
            if name.startswith("Arts | Belkin ·"):
                # Preserve the revolving entrance, sign and threshold.
                gallery &= z>90.08
                z[gallery] = np.interp(z[gallery],[90.08,93.964,98.98],[90.08,91.91,93.27])
            elif name.startswith(("Arts | Belkin Front","Arts | Belkin North","Arts | Belkin South")):
                # Keep the sign below the clerestory and pitch the entire bay,
                # including reveals, mullions, fascia and metal cap.
                u = np.clip((z[gallery]-96.37)/2.594,0.,1.)
                v = np.clip((x[gallery]+121.5)/16.68,0.,1.)
                # The continuous mortar backing has no intermediate vertex
                # at the sill. Leave it upright, behind the brick courses.
                backing = abs(z[gallery]-98.965)<.0003
                x[gallery] += np.where(backing,0.,u*v*1.03)
                cap = 93.31 + (x[gallery]+121.5)*.085
                z[gallery] = (88.55+np.minimum(z[gallery]-88.55,7.82)*(3.14/7.82)
                              + np.maximum(z[gallery]-96.37,0.)*(cap-91.69)/2.594)
            else:
                if name.startswith("BKLW | "):
                    # North-facing tower wall, independent of the low returns.
                    gallery &= y < 194.74
                    gallery &= x > -131.2
                z[gallery] = 88.55+(z[gallery]-88.55)*(93.27-88.55)/(98.964-88.55)
        if np.any(abs(z-original)>.0001):
            ob = C.edit(ob)
            C.set_coords(ob,xyz)
    assert found == {"BART","LASR"},found


def _museum(scene):
    # NorthArts_Museum's rectangular low ranges. Work by *box*, not shared
    # boundary coordinates. The other ranges, hall rooflights and portal stay put.
    angle = radians(40.)
    rotate = np.array([[cos(angle),-sin(angle)],[sin(angle),cos(angle)]])
    offset = np.array([-268.7804,366.1884])
    fields = [(-30.623,-5.442,25.013,31.277,78.831),
              (-26.962,-5.442,16.851,25.013,78.215)]
    for label in ("MOA | Museum ranges","MOA | Roof fields"):
        ob, = C.objects(scene,label)
        xyz = np.ascontiguousarray(C.coords(ob))
        # Maquette.Form.box emits eight private vertices in bottom/top order.
        # The two source boxes are at the start of the range and membrane meshes.
        mass = label.endswith("ranges")
        boxes = xyz[:(3 if mass else 55)*8].reshape(-1,8,3)
        centres = (boxes[:,:,:2].mean(axis=1)-offset)@rotate
        hi = boxes[:,:,2].max(axis=1)
        for x0,x1,y0,y1,h in fields:
            mask = ((centres[:,0]>=x0-.01)&(centres[:,0]<=x1+.01)&
                    (centres[:,1]>=y0-.01)&(centres[:,1]<=y1+.01)&
                    (hi>=h-.01)&(hi<h+.24))
            if mass:
                assert mask.sum()==1
                boxes[mask,4:,2] = 76.252
            else:
                assert mask.sum() == (5 if y0>20 else 22), (label,h,mask.sum())
                boxes[mask,:,2] += 76.252-h
        ob = C.edit(ob)
        C.set_coords(ob,xyz)

    # Plan A2.4, using the 18 ft column grid. Both raised rectangles are
    # narrower than the low field and terminate before the ramp roof.
    f,trim = Form(),Form()
    wall, membrane, edge = "MOA | Board mark","MOA | Roof","MOA | Exposed edge"
    for a,b,c,d,z,parapet in ((-30.623,-10.38,25.013,31.277,82.55,82.91),
                               (-26.962,-14.28,18.82,25.013,83.79,85.47)):
        _box(f,a,b,c,d,76.21,z-.127,wall)
        _box(f,a,b,c,d,z-.127,z,membrane)
        for x in (a+.068,b-.068):
            _box(trim,x-.068,x+.068,c,d,z,parapet,edge)
        for y in (c+.068,d-.068):
            _box(trim,a+.136,b-.136,y-.068,y+.068,z,parapet,edge)
    _box(trim,-26.812,-23.684,18.976,21.934,83.79,85.32,membrane)
    for i in range(5):
        _box(trim,-26.816,-23.67,21.93,21.985,84.12+i*.229,84.212+i*.229,edge)
    # The strip between grid lines J and K closes the low return to the
    # entry range. The gap between the two skylight runs is intentional.
    _box(f,-26.962,-5.442,16.851,18.82,76.232,78.275,wall)
    for a,b,n in ((-25.956,-16.594,5),(-14.084,-5.442,5)):
        _box(trim,a,b,16.938,18.717,78.272,78.438,"MOA | Barrel")
        for x in np.linspace(a,b,n+1):
            _box(trim,x-.049,x+.049,16.902,18.767,78.298,78.49,"Garden | Aluminium")
    for form, label, solid in ((f,"Ramp gallery roof steps",True),(trim,"Step parapets and rooflights",False)):
        pts = np.array(form.v,dtype=float)
        pts[:,:2] = pts[:,:2]@rotate.T + offset
        form.v = pts.tolist()
        _publish(scene,"MOA | "+label,form,collision=solid)


def _allard(scene):
    # The two UPSTANDS were centred on the end walls. Bring only the outside
    # corners back to the facade plus the return needed to cover the mullions.
    for label,cap in (("ALRD | Masonry",False),("ALRD | Services",True)):
        ob, = C.objects(scene,label)
        xyz = C.coords(ob)
        x,y,z = xyz.T
        zone = ((x>132.) & (x<147.) & (z>100.09) & (z<100.49))
        for before,after in (((219.546,221.265),(286.831,285.126)) if cap else
                             ((219.583,221.302),(286.789,285.084))):
            idx = zone & (abs(y-before)<.003)
            assert idx.sum()==4, (label,before,idx.sum())
            y[idx] = after
        C.set_coords(C.edit(ob),xyz)


def apply(scene):
    _facades(scene)
    _gallery_roof(scene)
    _studio_roof(scene)
    _museum(scene)
    _allard(scene)
    return dict(studio=101.80, vault=96.05, gallery_slope=.085,
                museum_membranes=[82.55,83.79], allard_end_caps=2)
