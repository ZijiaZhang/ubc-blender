"""Eastern campus. Fit the existing v071 meshes in the CLCK Garden frame."""
import bmesh
import numpy as np
from mathutils import Vector
from Corrections import common as C


def _mesh(scene, name):
    matches = C.objects(scene, name)
    return next(o for o in matches if o.name == name or o.name.startswith(name + "."))


def _fold(o, select, planes, offset, cutout=None):
    """Split just the selected roof sheets. BMesh interpolates their UVs."""
    o = C.edit(o)
    m = C.matrix(o)
    bm = bmesh.new()
    try:
        bm.from_mesh(o.data)
        bm.transform(m)
        for f in bm.faces:
            f.tag = bool(select(f))
        # Retain tags explicitly after each cut. Source and new faces are
        # always coplanar at this stage, even on the thin metal joint boxes.
        for px, py, nx, ny in planes:
            faces = [f for f in bm.faces if f.tag]
            edges = {e for f in faces for e in f.edges}
            verts = {v for e in edges for v in e.verts}
            bmesh.ops.bisect_plane(
                bm, geom=faces + list(edges) + list(verts),
                plane_co=(px, py, 0), plane_no=Vector((nx, ny, 0)).normalized(),
                dist=0.00008, clear_inner=False, clear_outer=False)
            for f in bm.faces:
                f.tag = bool(select(f))
        if cutout:
            discard = [f for f in bm.faces if f.tag and cutout(f.calc_center_median())]
            if discard:
                bmesh.ops.delete(bm, geom=discard, context='FACES')
        selected = {v for f in bm.faces if select(f) for v in f.verts}
        if not selected:
            raise RuntimeError('Roof selection empty: ' + o.name)
        for v in selected:
            v.co.z += offset(*v.co)
        count = len(selected)
        bm.transform(m.inverted())
        bm.normal_update()
        bm.to_mesh(o.data)
        o.data.update()
        return count
    finally:
        bm.free()


_RCN_TRAY = ((259.31, -64.66), (265.86, -64.66), (279.46, -58.61),
             (279.46, -56.72), (259.31, -56.72))


def _rcn(scene):
    # A4.00 looking south. The existing upper edge follows the high point
    # near grid F, but the weather sheet lies flat below it. Keep the
    # screened SE mechanical terrace at its original service level.
    ridge = 218.091
    planes = [(ridge, 0., 1., 0.)]
    for (x, y), (u, v) in zip(_RCN_TRAY, _RCN_TRAY[1:] + _RCN_TRAY[:1]):
        planes.append((x, y, y - v, u - x))

    def inside(p):
        return all(nx * (p.x - x) + ny * (p.y - y) > 0
                   for x, y, nx, ny in planes[1:])

    def rise(x, y, z):
        fraction = min((x - 191.72) / (ridge - 191.72),
                       (295.98 - x) / (295.98 - ridge))
        return (104.190 - 100.399) * max(0., fraction)

    skin = _mesh(scene, 'RCN | Inlaid panels and weather shells')
    # Material slot 2 on the existing weather shell. Classify via normals
    # and height to avoid depending on a material name after retexturing.
    def top(f):
        return all(abs(v.co.z - 100.399) < .001 for v in f.verts)

    n = _fold(skin, top, planes, rise, inside)
    details = _mesh(scene, 'RCN | Folded roof and ventilation screens')

    def part(f):
        # Exclude raised rim flashings and the SE equipment + louvres.
        # Joint strips stand 11 mm high, with a bottom 2.5 mm below skin.
        # The screen footings are at 100.399. They share neither of
        # these seam elevations and must remain on the low terrace.
        if all(abs(abs(v.co.z - 100.402) - .0055) < .0005 for v in f.verts):
            return True
        p = f.calc_center_median()
        return (203.4 < p.x < 206.4 and -54.55 < p.y < -51.73 or
                229.55 < p.x < 253.5 and -49.23 < p.y < -46.60) and all(
                    100.375 < v.co.z < 101.06 for v in f.verts)

    return n + _fold(details, part, planes, rise, inside)


def _kpav(scene):
    # The high penthouse sits inboard of the ward parapet. Restrict to
    # that upper ring and leave the services and radial vents on both
    # outlying wards, the courtyard and the drive/entrance intact.
    o = _mesh(scene, 'KPAV | Blue plant enclosure and grouped vents')
    pos = C.coords(o)
    x, y, z = pos.T
    mask = ((x > 331.9) & (x < 350.) & (y > -613.6) & (y < -542.4)
            & (z > 114.72))
    # Preserve the thickness of the louvres, the corner caps and coping.
    x[mask] -= 7.42 * np.clip((x[mask] - 331.9) / (348.35 - 331.9), 0., 1.)
    C.set_coords(C.edit(o), pos)
    return int(mask.sum())


def _src(scene):
    # Median of 1 m DSM over the gym, outside the west service drum.
    # Join to the existing end flashings where LiDAR falls off the edge.
    knots = [-86.482, -84., -81., -79., -76., -73., -70., -67., -64.,
             -61., -58., -55., -52., -50., -48.76, -46.837]
    levels = [99.978, 100.58, 101.13, 101.46, 102.43, 103.27, 103.94,
              104.49, 104.93, 105.24, 105.42, 105.49, 105.44, 105.37,
              105.26, 104.878]
    n = 0
    for o in C.objects(scene, 'SRC | '):
        xyz = C.coords(o)
        x, y, z = xyz.T
        mask = (z > 98.01) & (x > 324.74) & (x < 380.86)
        if not mask.any():
            continue
        t = np.clip((-46.837 - y[mask]) / 39.645, 0., 1.)
        old = 106.956 - (t - .3)**2 * np.where(t < .30, 2.078 / .09, 6.978 / .49)
        new = np.interp(y[mask], knots, levels)
        # Keep sheet thickness and clips. Blend the change through the
        # upper wall and the recess, not through doors or the service roof.
        z[mask] += (new - old) * np.clip((z[mask] - 98.01) / (old - 98.4), 0., 1.)
        C.set_coords(C.edit(o), xyz)
        n += int(mask.sum())
    return n


# MGYM. The long roof ridge ends before the eaves. The eastern and
# western slopes fall toward the short sides (NRCan HRDEM, 1 m).
_Y0 = -262.96
_PEAK = 106.43
_EAVE = 104.55
_PITCH = .0677
_END_PITCH = .136
_LEFT = 325.80
_RIGHT = 389.63


def _roof(x, y, z):
    top = min(_PEAK - _PITCH * abs(y - _Y0),
              _EAVE + _END_PITCH * (x - _LEFT),
              _EAVE + _END_PITCH * (_RIGHT - x))
    return top - 110.460


def _gym_heights(xyz):
    x, y, z = xyz.T
    # Lower entrance wing and adjoining stair tower. Identify the
    # separate upper hall even where it joins the tall end wall.
    hall = (x < 327.42) & (y > -278.6) & (y < -244.9) & (z < 104.28)
    # Preserve all door headers and canopies at the east exits.
    exit_detail = (x > 386.88) & (y > -287.1) & (y < -239.) & (z < 94.18)
    # Two horizontal bands. Keep the proportions of the high-light
    # grid and the three-per-bay windows below it on both long walls.
    tall = np.interp(z, [91.45, 99.95, 110.20, 110.60],
                     [91.45, 97.38, 104.605, 104.83])
    tall = np.where((z <= 91.45) | exit_detail, z, tall)
    # Preserve the apron flashing height and thickness once above the
    # lower wing roofline. The doorheads are at 93.58.
    lower = z - 3.927 * np.clip((z - 93.675) / (103.417 - 93.675), 0., 1.)
    return np.where(hall, lower, tall)


def _gym(scene):
    # Split the large top AND the soffit on their common ridge and hip
    # planes. Carry the 26 vent covers, hatch, ribs and edge returns.
    planes = [(0., _Y0, 0., 1.)]
    span = (_PEAK - _EAVE) / _END_PITCH
    for x, sign in ((_LEFT + span, 1), (_RIGHT - span, -1)):
        for side in (-1, 1):
            planes.append((x, _Y0, sign * _END_PITCH, side * _PITCH))

    n = 0
    for o in C.objects(scene, ('MGYM | ', 'Memorial return | ')):
        xyz = C.coords(o)
        z = xyz[:, 2]
        sheets = o.name.startswith(('MGYM | Cantilevered roofs',
                                    'Memorial return | Flashing mullions and reveals'))
        raised = (z > 109.6) if sheets else np.zeros(len(xyz), dtype=bool)
        new_z = _gym_heights(xyz)
        mask = ~raised & (np.abs(new_z - z) > .00001)
        if mask.any():
            z[mask] = new_z[mask]
            o = C.edit(o)
            C.set_coords(o, xyz)
            n += int(mask.sum())
        if raised.any():
            n += _fold(o, lambda f: all(v.co.z > 109.6 for v in f.verts),
                       planes, _roof)
    # Contact boxes are authored under the Garden frame with local Z
    # vertical. Move only their upper bounds, never their footprint.
    affected = []
    for o in list(scene.objects):
        if (o.type != 'EMPTY' or o.get('collider') != 'box' or
                not o.name.startswith(('MGYM | Wall contact', 'MGYM | Perimeter pier'))):
            continue
        size = list(o['size_m'])
        p = C.matrix(o).translation
        top = p.z + size[2] * .5
        dz = float(_gym_heights(np.array([[p.x, p.y, top]]))[0] - top)
        if abs(dz) < .00001:
            continue
        target = C.edit(o)
        size[2] += dz
        target['size_m'] = size
        target.location.z += dz * .5
        affected.append(target.name)
    return n, affected


def apply(scene):
    """Run once on the clean assembled scene. No file or mode changes."""
    rcn = _rcn(scene)
    kpav = _kpav(scene)
    src = _src(scene)
    mgym, boxes = _gym(scene)
    counts = dict(RCN=rcn, KPAV=kpav, SRC=src, MGYM=mgym)
    print('East roof vertices', counts, 'box colliders', boxes, flush=True)
    return dict(vertices=counts, colliders=boxes)
