"""South campus. Garden metres, on the assembled v071 with Braeburn installed."""
from math import atan2
from random import Random

import numpy as np
from mathutils import Matrix, Vector

from Braeburn_Landing import CENTRE, HIGH, WALL, pavement
from Corrections import common as C
from Maquette import Form
from Orchard_Terraces import CEDAR, EDGE, METAL, block


OLD = 'Orchard landscape | Braeburn landing'
OPEN = 'Orchard landscape | Braeburn open landing'
DECK = 'Orchard landscape | Braeburn east terrace'
TPR = 'TPR4 | Infill court shelter'
BALM = 'BALM | Drive canopy'


def _emit(scene, name, form, collision=False):
    keys = list(dict.fromkeys(form.m))
    return C.add(scene, name, form.v, form.f, keys,
                 [keys.index(k) for k in form.m], collision=collision)


def _open_landing(scene):
    # The last rail(..., n=2, guard=True) in Braeburn_Landing.geometry()
    # comprises 12 separate 12-sided pipes. Reject a different stair mesh.
    old = next(o for o in C.objects(scene, OLD) if o.name == OLD)
    mesh = old.data
    xyz = C.coords(old)
    cut = len(xyz) - 12 * 24
    tail = xyz[cut:]
    bounds = np.array([tail.min(axis=0), tail.max(axis=0)])
    if not np.allclose(bounds, [[-218.693, -714.639, 90.488],
                                [-218.575, -712.905, 91.586]], atol=.006, rtol=0.):
        raise ValueError('Unexpected upper guard bounds ' + str(bounds))
    polys = list(mesh.polygons)
    split = len(polys) - 12 * 14
    if (any(max(p.vertices) >= cut for p in polys[:split])
            or any(min(p.vertices) < cut for p in polys[split:])):
        raise ValueError('Unexpected Braeburn landing topology')
    obj = C.add(scene, OPEN, xyz[:cut].tolist(), [tuple(p.vertices) for p in polys[:split]],
                list(mesh.materials), [p.material_index for p in polys[:split]], collision=True)
    # Keep the original metric projection across the stair and cedar benches.
    for layer in mesh.uv_layers:
        uv = np.empty((len(mesh.loops), 2), dtype=np.float32)
        layer.data.foreach_get('uv', uv.ravel())
        target = obj.data.uv_layers.get(layer.name) or obj.data.uv_layers.active
        if target is None:
            target = obj.data.uv_layers.new(name=layer.name)
        target.name = layer.name
        target.data.foreach_set('uv', uv[:len(obj.data.loops)].ravel())
    obj.data.update()
    C.hide(old)


def _terrace(scene):
    _open_landing(scene)
    deck, trim = Form(), Form()
    start, hinge, end, front = -218.56, -195.32, -188.82, -721.57
    pavement(deck, start, hinge, front, WALL, HIGH, 10)
    block(trim, start, -197.69, WALL-.152, WALL+.035, HIGH, HIGH+.058, EDGE)
    # Match the SEC_005_010 crossfall at the east edge. Triangulate each
    # sloping top to avoid a twisted quad. The last lip dies into grade.
    def level(x, y):
        return HIGH - (x-hinge)/(end-hinge) * (.395 - .145*(y-front)/(WALL-front))

    for i in range(5):
        x0 = hinge + i*(end-hinge)/5
        x1 = hinge + (i+1)*(end-hinge)/5
        xy = [(x0, front), (x1, front), (x1, WALL), (x0, WALL)]
        deck.add([(x, y, 89.85) for x, y in xy] + [(x, y, level(x, y)) for x, y in xy],
                 [(0,3,2,1), (4,5,6), (4,6,7), (0,1,5,4), (1,2,6,5),
                  (2,3,7,6), (3,0,4,7)], 'CHAN | Paving')
    # Two low beds and the timber inset from L1.2 sit clear of both routes.
    rng = Random(13034)
    for left, right in [(-210.71, -206.62), (-203.37, -200.86)]:
        a, b = -718.58, -715.88
        block(deck, left, right, a, b, HIGH, 90.81, 'Totem | Steel')
        block(trim, left+.07, right-.07, a+.07, b-.07, 90.81, 90.836, CEDAR)
        for x in np.arange(left+.29, right-.14, .53):
            for y in np.arange(a+.33, b-.12, .53):
                trim.crown((x, y, 90.89), (.42, .39, rng.uniform(.16, .37)),
                           'Totem | Moss', rng, 1)
    for i in range(20):
        y = -718.58 + i*.135
        block(trim, -206.62, -203.37, y, y+.127, HIGH, HIGH+.024, CEDAR)
    for x, y in [(-216.20, -717.02), (-206.76, -714.57), (-206.30, -719.94)]:
        block(trim, x-.14, x+.14, y-.14, y+.14, HIGH, HIGH+.004, 'Street | Black gasket')
        for i in range(9):
            u = x-.127 + .03*i
            block(trim, u, u+.014, y-.139, y+.139, HIGH+.004, HIGH+.008, METAL)
    apron = _emit(scene, DECK, deck, True)
    # Continue the old tile projection across the junction. The original
    # pivot and 2.37 m repeat are defined in Braeburn_Landing.create/apply.
    mesh = apron.data
    uv = mesh.uv_layers.active
    coords = np.asarray(deck.v, dtype=float) - CENTRE
    values = np.empty((len(mesh.loops), 2), np.float32)
    for poly in mesh.polygons:
        i, j = ((1, 2), (0, 2), (0, 1))[np.argmax(np.abs(poly.normal))]
        for k in poly.loop_indices:
            p = coords[mesh.loops[k].vertex_index]
            values[k] = p[i]/2.37, p[j]/2.37
    uv.name = 'Metric'
    uv.data.foreach_set('uv', values.ravel())
    mesh.update()
    _emit(scene, 'Orchard landscape | Braeburn planter tops and grates', trim)


def _totem(scene):
    structure, detail = Form(), Form()
    x0, x1, y0, y1 = -287.69, -282.42, -904.59, -893.57
    steel, silver, dark = 'Totem | Steel', 'Totem | Satin', 'Totem | Matt'
    # The two old entrance hoods project into the ends of the shelter.
    # Leave the through walk and the crown of each hood clear.
    block(structure, x0, x1, y0, y1, 87.54, 87.81, dark)
    for x in (x0+.24, x1-.24):
        for y in (-902.33, -895.68):
            structure.stem((x, y, 83.04), (x, y, 87.54), .099, .099, steel, 12)
            detail.stem((x, y, 83.1), (x, y, 83.64), .143, .143, silver, 12)
            detail.box((x, y, 87.446), (.32, .38, .143), silver)
        block(detail, x-.094, x+.094, y0, y1, 87.36, 87.54, steel)
    for j in range(32):
        x = x0+.36+j*(x1-x0-.72)/32
        block(detail, x, x+.127, y0+.05, y1-.05, 87.493, 87.54, CEDAR)
    # Thin edge flashing and a gravel maintenance margin around the sedum.
    for x in (x0, x1):
        block(detail, x-.055, x+.055, y0-.04, y1+.04, 87.52, 88.02, silver)
    for y in (y0, y1):
        block(detail, x0+.055, x1-.055, y-.04, y+.04, 87.52, 88.02, silver)
    block(detail, x0+.05, x1-.05, y0+.04, y1-.04, 87.81, 87.869, 'CHAN | Granite')
    block(detail, x0+.31, x1-.31, y0+.35, y1-.35, 87.869, 87.96, 'Totem | Moss')
    _emit(scene, TPR, structure, True)
    _emit(scene, 'TPR4 | Infill sedum and soffit', detail)


def _balmoral(scene):
    frame, detail = Form(), Form()
    brick, stone = 'BALM | Brown brick', 'BALM | Stone'
    concrete, cap = 'BALM | White concrete', 'BALM | Silver flashing'
    # Work along the roof, perpendicular to the driveway. The southeast
    # end steps down to a glazed link under the tower balconies.
    rotation = Matrix.Rotation(atan2(-.627, .779), 3, 'Z')
    origin = Vector((855., -1569.65, 0.))
    left, join, right, y0, y1 = -4.78, 5.78, 10.94, -2.31, 2.06
    block(frame, left, join, y0, y1, 97.27, 97.83, concrete)
    block(detail, left+.12, join-.12, y0+.12, y1-.12, 97.83, 97.94, 'CHAN | Granite')
    for x in (left, join):
        block(detail, x-.024, x+.115, y0-.034, y1+.034, 97.824, 98.027, cap)
    for y in (y0, y1):
        block(detail, left+.115, join-.024, y-.07, y+.07, 97.824, 98.027, cap)
    for x in (left+.55, join-.52):
        for y in (y0+.53, y1-.53):
            frame.box((x, y, 94.79), (.62, .62, 4.96), brick)
            detail.box((x, y, 92.88), (.77, .77, .59), stone)
            detail.box((x, y, 97.10), (.79, .79, .23), stone)
        for i in range(3):
            y = -.125+(i-1)*1.43
            u = x + (1.33 if x < 0 else -1.33)
            detail.stem((u,y,97.213), (u,y,97.27), .145, .145, cap, 12)
            detail.stem((u,y,97.207), (u,y,97.213), .104, .104, 'Barber | Opal', 12)
    # A sloped glass grid between two edge beams. Keep all supports
    # outside the driving lane, and retain the separate entrance portico.
    grid = Form()
    block(grid, join, right, y0, y1, 97.605, 97.637, 'Arrival | Laminated glass')
    for i in range(7):
        y = y0+(y1-y0)*i/6
        block(grid, join, right, y-.037, y+.037, 97.45, 97.663, cap)
    for j in range(1, 6):
        x = join+(right-join)*j/5
        block(grid, x-.033, x+.033, y0, y1, 97.54, 97.672, cap)
    for x, y, z in grid.v:
        detail.v.append((x, y, z-.105*(x-join)))
    offset = len(detail.v)-len(grid.v)
    detail.f.extend(tuple(i+offset for i in face) for face in grid.f)
    detail.m.extend(grid.m)
    for form in (frame, detail):
        form.v = [origin + rotation @ Vector(p) for p in form.v]
    _emit(scene, BALM, frame, True)
    _emit(scene, 'BALM | Sloping glazing and parapet', detail)


def apply(scene):
    C.material('Totem | Moss', (.128, .209, .054), .86)
    C.material('Barber | Opal', (.78, .76, .68), .34)
    _terrace(scene)
    _totem(scene)
    _balmoral(scene)
