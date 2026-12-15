"""Irving K. Barber Learning Centre, exterior roof corrections in Garden metres.

Run once on a clean assembled scene. See Documentation/Research/Corrections/Barber.md
for the measured sections and the parts which are illustrative.
"""

import numpy as np

from Corrections import common as C
from Maquette import Form


WINGS = "IBLC | Learning Centre • envelope"
LIGHTS = "IBLC | North rooflights and coping"
TRIM = "IBLC | Concourse roof and wing returns"
DECK = 103.73
# Pairs of old/new Garden centres. Keep each curb, glass and three bars together.
BANKS = (
    ((64.8, 31.), (68., 38.)), ((74.4, 31.), (75., 38.)),
    ((64.8, 20.), (68., 29.)), ((74.4, 20.), (78., 32.)),
    ((64.8, 9.), (71., 22.)), ((74.4, 9.), (78., 23.)),
)


def _materials():
    return {
        "metal": C.material("IBLC roof | Folded zinc", (.39, .404, .416), .38, .58),
        "trim": C.material("IBLC roof | Dark flashing", (.079, .078, .074), .69, .08),
        "light": C.material("IBLC roof | Sealed blue-grey light", (.035, .068, .086), .16, .38),
        "screen": C.material("IBLC roof | Pewter screens", (.187, .198, .203), .49, .32),
        "cover": C.material("IBLC roof | Standing seam", (.067, .084, .097), .48, .46),
        "pane": C.material("IBLC roof | Clerestory", (.054, .104, .137), .21, .39),
        "pale": C.material("Academic roofs | Pearl", (.256, .254, .245), .76),
    }


def _centre(dz=0.):
    # Median section for y = -21 ... -10. The high edge is on East Mall.
    return lambda x, y: 104.12 + .325 * (x - 78.) + dz


def _north(dz=0.):
    return lambda x, y: 103.82 + .174 * (y - 46.) + dz


def _block(form, key, x0, x1, y0, y1, base, top):
    """Closed extrusion between two constant heights or planar functions."""
    xy = ((x0, y0), (x1, y0), (x1, y1), (x0, y1))
    points = [(x, y, z(x, y) if callable(z) else z)
              for z in (base, top) for x, y in xy]
    if x0 >= x1 or y0 >= y1 or any(b[2] <= a[2] for a, b in zip(points, points[4:])):
        raise ValueError("Invalid IKB roof section")
    form.add(points, ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4),
                      (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)), key)


def _reform_centre(scene, finishes):
    # Only the two original closed islands from Real_Barber move. Do not
    # rescale the heritage gable, lower slab, curtain wall or East Mall front.
    ob = C.edit(scene.objects[WINGS])
    xyz = C.coords(ob)
    parts = (
        ((73.54, 87.92), (-30.915, -3.245), (103.68, 110.26),
         (78.48, 99.08), (-24.02, -9.04), 103.68, _centre(-.206), "screen"),
        ((73.48, 88.06), (-30.985, -3.175), (110.24, 110.55),
         (78.28, 99.48), (-24.27, -8.79), _centre(-.218), _centre(), "cover"),
    )
    for old_x, old_y, old_z, new_x, new_y, base, top, key in parts:
        bounds = np.array([old_x, old_y, old_z])
        hit = (np.abs(xyz[:, :, None] - bounds).min(axis=2) < .025).all(axis=1)
        faces = [p for p in ob.data.polygons if all(hit[i] for i in p.vertices)]
        if hit.sum() != 8 or len(faces) != 6:
            raise ValueError("Check the IKB " + key + " source box")
        high = xyz[hit] > bounds.mean(axis=1)
        x, y = np.where(high[:, 0], *new_x[::-1]), np.where(high[:, 1], *new_y[::-1])
        bottom = base(x, y) if callable(base) else base
        xyz[hit] = np.column_stack((x, y, np.where(high[:, 2], top(x, y), bottom)))
        ob.data.materials.append(finishes[key])
        for p in faces:
            p.material_index = len(ob.data.materials) - 1
    C.set_coords(ob, xyz)


def _rooflights(scene, form):
    ob = scene.objects.get(LIGHTS)
    if ob is None:
        # Earlier assemblies predate Academic_Roofs.rooflights.
        for _, (x, y) in BANKS:
            for z, w, d, h, mat in ((.022, 2.42, 5.39, .046, "trim"),
                                     (.197, 1.94, 4.97, .31, "metal"),
                                     (.375, 2.04, 5.06, .055, "metal"),
                                     (.411, 1.78, 4.80, .021, "light")):
                form.box((x, y, DECK+z), (w, d, h), mat)
            for d in (-1.2, 0., 1.2):
                form.box((x, y+d, DECK+.433), (1.81, .061, .036), "metal")
        return
    ob = C.edit(ob)
    xyz = C.coords(ob)
    original = xyz[:, :2].copy()
    for src, dst in BANKS:
        # Take all seven boxes, never the eight sections of perimeter coping.
        pick = (np.abs(original - src) < (1.25, 2.74)).all(axis=1)
        if pick.sum() != 7*8:
            raise ValueError("Check IKB rooflight bank at " + str(src))
        xyz[pick, :2] += np.subtract(dst, src)
    C.set_coords(ob, xyz)


def _concourse(form):
    # The original East Mall fascia tops out at 106.78 m. Seat a recessed
    # clerestory above its ten bays, keeping the original entrance intact.
    _block(form, "trim", 99.06, 99.37, -24.09, -8.97, 106.535, 106.86)
    _block(form, "pane", 99.065, 99.17, -24.02, -9.04, 106.85, 110.75)
    for y in np.linspace(-24.02, -9.04, 11):
        form.box((99.198, y, 108.79), (.103, .072, 3.92), "metal")
    for z in (106.91, 108.57, 110.66):
        form.box((99.185, -16.53, z), (.089, 15.02, .09), "metal")
    # Raked side glazing and standing seams following the actual roof pitch.
    for y, sign in ((-24.02, -1.), (-9.04, 1.)):
        a, b = sorted((y-sign*.012, y+sign*.073))
        _block(form, "pane", 80.58, 99.07, a, b, _centre(-1.03), _centre(-.244))
        for x in np.linspace(80.58, 99.07, 14):
            form.box((x, y+sign*.09, _centre(-.638)(x, y)), (.065, .087, .84), "metal")
        _block(form, "metal", 80.52, 99.12, a-.044, b+.044, _centre(-1.07), _centre(-.991))
    for y in np.linspace(-24.21, -8.85, 25):
        _block(form, "cover", 78.32, 99.44, y-.019, y+.019, _centre(-.006), _centre(.052))
    for x in (78.31, 99.43):
        _block(form, "metal", x-.045, x+.045, -24.27, -8.79, _centre(-.116), _centre(.016))
    # Two shallow lights step up between the old stone roof and the low eave.
    for x, z in ((73.76, 103.96), (76.02, 104.11)):
        _block(form, "trim", x, x+2.25, -24.02, -9.04, DECK-.012, z)
        _block(form, "light", x+.053, x+2.197, -23.96, -9.10, z-.009, z+.041)
        for y in np.linspace(-23.95, -9.11, 12):
            form.box((x+1.125, y, z+.046), (2.225, .059, .048), "metal")


def _wings(form):
    # Independent east-side screens. Their west shoulders are lower and
    # differ in length. Preserve the clear gaps either side of the atrium.
    for x0, x1, y0, y1, top in (
            (78.88, 89.38, -.53, 13.69, 106.31),
            (74.53, 78.86, 3.62, 12.1, 105.19),
            (79.42, 90.66, -46.48, -27.84, 106.29),
            (75.67, 79.4, -43.39, -39.21, 105.71)):
        _block(form, "trim", x0+.046, x1-.046, y0+.046, y1-.046, DECK-.015, DECK+.185)
        _block(form, "screen", x0, x1, y0, y1, DECK+.17, top-.082)
        _block(form, "pale", x0-.05, x1+.05, y0-.05, y1+.05, top-.089, top)
        for y in (y0, y1):
            form.box(((x0+x1)*.5, y, top+.021), (x1-x0+.13, .133, .086), "metal")
        for x in (x0, x1):
            form.box((x, (y0+y1)*.5, top+.021), (.133, y1-y0-.134, .086), "metal")
            for y in np.arange(y0+1.23, y1-.5, 1.23):
                _block(form, "trim", x-.019, x+.019, y-.014, y+.014, DECK+.19, top-.091)

    # North-end fold above the three already-modelled East Mall returns.
    _block(form, "screen", 63.36, 80.44, 46.96, 61.53, DECK-.018, _north(-.156))
    _block(form, "cover", 63.14, 80.66, 46.73, 61.94, _north(-.166), _north())
    _block(form, "pane", 63.38, 80.42, 61.514, 61.616, 103.897, 106.286)
    for x in np.linspace(63.38, 80.42, 13):
        form.box((x, 61.63, 105.094), (.077, .1, 2.433), "metal")
    for x in np.linspace(63.2, 80.6, 29):
        _block(form, "cover", x-.022, x+.022, 46.76, 61.91, _north(-.009), _north(.043))
    # Real_Barber already projects four reading bays west of the north
    # wing. Fold thin metal edges over their existing zinc caps at 104.30.
    for x, y0, y1 in ((47.54, 6.25, 13.17), (47.55, 15.47, 22.20),
                      (47.20, 24.57, 31.53), (46.90, 33.78, 40.78)):
        _block(form, "trim", x-.347, x-.231, y0-.124, y1+.124, 104.17, 104.363)
        for y in (y0-.084, y1+.084):
            _block(form, "metal", x-.221, 54.07, y-.051, y+.051, 104.273, 104.36)


def apply(scene):
    if scene.objects.get(TRIM):
        return
    finishes = _materials()
    form = Form()
    _reform_centre(scene, finishes)
    _rooflights(scene, form)
    _concourse(form)
    _wings(form)
    keys = list(dict.fromkeys(form.m))
    C.add(scene, TRIM, form.v, form.f, [finishes[k] for k in keys],
          [keys.index(k) for k in form.m])
