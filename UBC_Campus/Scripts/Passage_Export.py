"""Export authored Blender walkways to the two real-time campus editions."""
import json
from pathlib import Path

import bpy


def export(objects, materials, path):
    """Export flat CCW triangles in world metres, with linear RGB finishes."""
    bpy.context.view_layer.update()
    finishes = []
    for name, (rgb, roughness, metallic) in materials.items():
        finishes.append(dict(name=name, color=list(rgb), roughness=roughness, metallic=metallic))
    slots = {name: i for i, name in enumerate(materials)}
    vertices, triangles = [], []
    for obj in objects:
        mesh = obj.data
        mesh.calc_loop_triangles()
        start = len(vertices)
        world = obj.matrix_world
        flip = world.to_3x3().determinant() < 0
        for vert in mesh.vertices:
            vertices.append([round(v, 5) for v in world @ vert.co])
        for tri in mesh.loop_triangles:
            a, b, c = [start+i for i in tri.vertices]
            if flip:
                b, c = c, b
            index = slots[obj.material_slots[tri.material_index].material.name]
            triangles.append([a, b, c, index])
    if not triangles:
        raise ValueError("No walkway geometry to export")
    data = dict(space="blender_world_m", vertices=vertices, triangles=triangles, materials=finishes)
    Path(path).write_text(json.dumps(data, allow_nan=False, separators=(",", ":"))+"\n", encoding="utf8")
    return {"vertices": len(vertices), "triangles": len(triangles), "materials": len(finishes)}
