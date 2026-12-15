"""Recess Orchard's graphite backing walls behind the classroom and service lights.

The original boxes are independent meshes within one object. Move their front
corners only. The rear corners, mullions, patterned fins and shades stay put.
The source dimensions live in WestStudies_Orchard. Work on existing editions
without rebuilding the rest of the building or reassigning materials.
"""
import json
from pathlib import Path
import re

NAME = "Orchard | Covered entrances"
EXPORT = Path(__file__).resolve().parents[1] / "Godot/World/Street/OrchardBackings.json"
# First polygon indices, Garden elevation, height, old and corrected thickness.
WALLS = (
    (range(96, 336, 6), 89.334, 7.305, .264, .092),
    ((576, 612, 684, 738, 810, 846), 96.742, 13.491, .178, .087),
)
FACES = ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4),
         (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7))


def _moves(ob):
    mesh = ob.data
    if len(mesh.vertices) != 1192 or len(mesh.polygons) != 894:
        raise ValueError("Unexpected Orchard backing mesh")
    pending = {}
    for starts, z, height, old, new in WALLS:
        for start in starts:
            base = start // 6 * 8
            for j, expected in enumerate(FACES):
                face = mesh.polygons[start + j]
                name = ob.material_slots[face.material_index].material.name
                if (tuple(k - base for k in face.vertices) != expected or
                        not re.fullmatch(r"Audain \| Graphite(?:\.\d{3})?", name)):
                    raise ValueError(f"Unexpected Orchard backing face {start + j}")
            # Front is the fourth face in span.box, winding outwards.
            normal = mesh.polygons[start + 3].normal
            if abs(normal.z) > .001:
                raise ValueError(f"Unexpected backing orientation at {start}")
            for front, rear in ((1, 0), (2, 3), (5, 4), (6, 7)):
                point = mesh.vertices[base + front].co
                back = mesh.vertices[base + rear].co
                level = z + (.5 if front >= 4 else -.5) * height
                if any(abs((ob.matrix_basis @ p).z - level) > .001 for p in (point, back)):
                    raise ValueError(f"Unexpected Orchard wall level at {start}")
                delta = point - back
                if (delta - new * normal).length < .001:
                    continue
                if (delta - old * normal).length > .001:
                    raise ValueError(f"Unexpected Orchard wall thickness at {start}")
                pending[base + front] = point - (old - new) * normal
    if len(pending) not in (0, 184):
        raise ValueError("Partially recessed Orchard backing walls")
    return pending


def apply(scene):
    """Apply once and return [before, after] vertex pairs in Blender world metres."""
    ob = scene.objects[NAME]
    pending = _moves(ob)
    if not pending:
        return []
    if ob.library:
        ob = ob.make_local()
        if ob.library or scene.objects.get(NAME) != ob:
            raise RuntimeError("Unable to localize the Orchard backing object")
    if ob.data.library or ob.data.users > 1:
        ob.data = ob.data.copy()

    def world(co):
        return tuple(round(t, 5) for t in ob.matrix_world @ co)

    shifts = [[world(ob.data.vertices[i].co), world(point)] for i, point in pending.items()]
    if len({a for a, b in shifts}) != len(shifts):
        raise ValueError("Unexpected coincident Orchard backing corners")
    for i, point in pending.items():
        ob.data.vertices[i].co = point
    ob.data.update()
    return shifts


def export(scene):
    """Write the delta once, from the original uncorrected scene."""
    shifts = apply(scene)
    if not shifts:
        raise RuntimeError("Export requires the original Orchard backing mesh")
    payload = {"space": "blender_world_m", "object": NAME, "shifts": shifts}
    EXPORT.write_text(json.dumps(payload, separators=(",", ":")) + "\n", encoding="utf8")
    return len(shifts)
