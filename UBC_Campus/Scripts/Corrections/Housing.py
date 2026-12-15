"""Fit the v071 family housing roof assemblies to their actual wall returns.

HousingPlans.json stores normalized hips and valleys. Heights, ridge vents,
material slots and object transforms come from the loaded scene. The five
existing roof meshes retain their collision flags and placement.
"""
import json
import re
from pathlib import Path

import bmesh
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

from Corrections import common as C
from Maquette import Form

ROOF = " | Pitched roofs and gables"
TRIM = " | Roof edge and siding trim"
TAG = "housing_hip_returns"


def _indices(ob):
    m = ob.data
    indices = np.empty(len(m.polygons), dtype=np.int32)
    m.polygons.foreach_get("material_index", indices)
    return indices


def _slot(ob, label):
    return next(i for i, s in enumerate(ob.material_slots) if re.sub(r"\.\d{3}$", "", s.name) == label)


def _bands(ob, count):
    # In each original hip the two trapezoids have six faces apiece and
    # the two triangular end planes have five. A separate six-face soffit
    # follows. Gable projections and door covers do not have that pattern.
    mat = _indices(ob)
    skin, board = _slot(ob, "Larkin | Roof"), _slot(ob, "Logan | Grain")
    xyz = C.coords(ob)
    removed, values = [], []
    for i in np.flatnonzero(mat == board).tolist():
        if i < 22 or not np.all(mat[i-22:i] == skin) or not np.all(mat[i:i+6] == board):
            continue
        edge = xyz[list(ob.data.polygons[i-22].vertices)]
        z, high = edge[:, 2].min(), edge[:, 2].max()
        if len(edge) != 4 or not 1.8 < high-z < 4.5:
            raise ValueError("Review original roof cross section " + ob.name)
        values.append((float(z), float(high)))
        removed.extend(range(i-22, i+6))
    if len(values) != count:
        raise ValueError(f"Review {ob.name} hip count {len(values)} vs {count}")
    return values, removed


def _trim_groups(ob, count, clem):
    # Recover only the uninterrupted sequences produced in hip() and
    # roof_spine(). Small gable returns and facade trim are independent.
    mat = _indices(ob)
    if clem:
        assert np.all(mat[:48] == _slot(ob, "Logan | Ink"))
        return list(range(48)), []
    green, tile = _slot(ob, "Logan | Forest"), _slot(ob, "Larkin | Roof")
    pattern = np.repeat([green, tile, green, tile, green, tile], [6, 20, 6, 20, 12, 6])
    polys = ob.data.polygons
    removed, stacks = [], []
    groups = 0
    for i in np.flatnonzero((mat[:-6] == green) & (mat[6:] == tile)).tolist():
        if not np.array_equal(mat[i:i+70], pattern):
            continue
        groups += 1
        removed.extend(range(i, i+70))
        j = i + 70
        # The original paired outlet and rain cap are ten-sided cylinders.
        while j+24 <= len(mat) and all(len(polys[k].vertices) == 10
                                       for k in (j, j+1, j+12, j+13)):
            stacks.append(j)
            j += 24
    if groups != count:
        raise ValueError(f"Review original fascia sequence {ob.name} ({groups}/{count})")
    return removed, stacks


def _party_joints(code, xyz):
    """Tuck the four secondary returns into their own side of shared walls.

    Limit the affected range both horizontally and vertically. Preserve the
    projecting hips away from the two joints. The affine taper keeps short
    end panels distinct, including the slats on the Fairview entrance.
    """
    x, y, z = xyz.T
    if code == "APR1":
        west = ((x > 880.50) & (x < 886.89) & (y > -982.0) & (y < -977.2) & (z > 107.05))
        x[west] = np.maximum(x[west], 881.13 + .29*(x[west]-880.50))
        y[west] = np.maximum(y[west], -980.88 + .20*(y[west]+982.0))
        # Low porch at the western end of the Yalta party wall.
        entry = ((x > 883.7) & (x < 886.65) & (y > -827.8) & (y < -824.64)
                 & (z > 104.21) & (z < 105.78))
        line = 883.989 + .17104*(y[entry]+834.477)
        x[entry] = np.maximum(x[entry], line + .045 + .14*(x[entry]-883.70))
    if code == "APR3":
        arch = ((x > 879.84) & (x < 882.78) & (y > -979.17) & (y < -973.66) & (z > 108.30))
        x[arch] = np.minimum(x[arch], 880.78 + .19*(x[arch]-882.78))
        side = ((x > 879.05) & (x < 885.08) & (y > -984.79) & (y < -980.11)
                & (z > 106.38))
        y[side] = np.minimum(y[side], -981.08 + .24*(y[side]+980.11))
        x[side] = np.minimum(x[side], 884.31 + .24*(x[side]-885.08))


def _shell(shell, rails, plan, eave, ridge, clem):
    # Hip profiles use a straight skeleton. All facets belonging to this
    # wing share the same pitch, even where the wall turns into a court.
    n = plan["rim"]
    pts = [Vector((x, y, eave+(ridge-eave)*h)) for x, y, h in plan["verts"]]
    under = [Vector((p.x, p.y, eave-(.256 if clem else .235))) for p in pts[:n]]
    base = len(shell.v)
    shell.v.extend(pts+under)
    bottom = base+len(pts)
    for face in plan["top"]:
        shell.f.append(tuple(base+i for i in face))
        shell.m.append("skin")
    for face in plan["under"]:
        shell.f.append(tuple(bottom+i for i in face))
        shell.m.append("board")
    for i in range(n):
        j = (i+1) % n
        shell.f.append((base+j, base+i, bottom+i, bottom+j))
        shell.m.append("edge")
    # Cap convex arrises only. Concave valleys stay open for drainage.
    sides = {}
    for i, j, k in plan["top"]:
        for a, b, c in ((i,j,k), (j,k,i), (k,i,j)):
            if (b, a) in sides:
                v = pts[b]-pts[a]
                normal = v.cross(pts[c]-pts[a]).normalized()
                d = normal.dot(pts[sides[b,a]]-pts[a])
                if d < -.04 and v.length > .65:
                    inset = v.normalized()*.086
                    rails.stem(pts[a]+inset, pts[b]-inset, .044, .044, "cap", 8)
            sides[a,b] = c


def _outlets(trim, xyz, stacks, shell, discard):
    if not stacks:
        return 0
    tree = BVHTree.FromPolygons(shell.v, [f for f,k in zip(shell.f, shell.m) if k == "skin"])
    polys = trim.data.polygons
    placed = 0
    for i in stacks:
        ids = list({v for j in range(i,i+24) for v in polys[j].vertices})
        x, y, _ = xyz[ids].mean(axis=0)
        # Drop an outlet if its cap or base would overhang an inner return.
        contact = [tree.ray_cast((x+dx,y+dy,150.), (0,0,-1))[0]
                   for dx,dy in ((0.,0.),(.18,0.),(-.18,0.),(0.,.18),(0.,-.18))]
        if any(p is None for p in contact):
            discard.extend(range(i,i+24))
            continue
        xyz[ids,2] += contact[0].z-.22-xyz[ids,2].min()
        placed += 1
    return placed


def _replace(ob, xyz, discard, form, materials):
    ob = C.edit(ob)
    mesh = ob.data
    C.set_coords(ob, xyz)
    slots = {}
    for key, material in materials.items():
        if material not in list(mesh.materials):
            mesh.materials.append(material)
        slots[key] = list(mesh.materials).index(material)
    inv = C.matrix(ob).inverted()
    bm = bmesh.new()
    try:
        bm.from_mesh(mesh)
        bm.faces.ensure_lookup_table()
        bmesh.ops.delete(bm, geom=[bm.faces[i] for i in discard], context='FACES')
        uv = bm.loops.layers.uv.active or bm.loops.layers.uv.new("Metric")
        verts = [bm.verts.new(inv @ p) for p in form.v]
        for face, key in zip(form.f, form.m):
            f = bm.faces.new([verts[i] for i in face])
            f.material_index = slots[key]
            f.normal_update()
            axis = max(range(3), key=lambda i:abs(f.normal[i]))
            for loop in f.loops:
                p = loop.vert.co
                loop[uv].uv = (p[1 if axis == 0 else 0]/2.172, p[1 if axis == 2 else 2]/2.172)
        bm.normal_update()
        bm.to_mesh(mesh)
    finally:
        bm.free()
    mesh.update()
    ob[TAG] = True


def apply(scene):
    plans = json.loads(Path(__file__).with_name("HousingPlans.json").read_text(encoding="utf-8-sig"))
    jobs = []
    for code, wings in plans.items():
        roof, trim = scene.objects[code+ROOF], scene.objects[code+TRIM]
        if roof.get(TAG) and trim.get(TAG):
            continue
        clem = code == "CLEM"
        count = 2 if clem else len(wings)
        levels, obsolete = _bands(roof, count)
        old_trim, stacks = _trim_groups(trim, count, clem)
        if clem:
            # One continuous elbow replaces two intersecting soffit slabs.
            levels = [(max(z for z, _ in levels), max(h for _, h in levels))]
        edge = trim.material_slots[_slot(trim, "Logan | Ink" if clem else "Logan | Forest")].material
        skin = roof.material_slots[_slot(roof, "Larkin | Roof")].material
        board = roof.material_slots[_slot(roof, "Logan | Grain")].material
        shell, rails = Form(), Form()
        for p, (eave, high) in zip(wings, levels):
            _shell(shell, rails, p, eave, high, clem)
        top, fascia = C.coords(roof), C.coords(trim)
        _party_joints(code, top)
        _party_joints(code, fascia)
        retained = _outlets(trim, fascia, stacks, shell, old_trim)
        jobs.append((roof,top,obsolete,shell,dict(skin=skin,board=board,edge=edge)))
        jobs.append((trim,fascia,old_trim,rails,dict(cap=edge if clem else skin)))
        print("Housing",code,len(wings),"wings,",retained,"of",len(stacks),"outlets",flush=True)
    for job in jobs:
        _replace(*job)
    return dict(edited=[j[0].name for j in jobs],
                colliders=[j[0].name for j in jobs if j[0].name.endswith(ROOF)])
