"""Write shared exterior geometry for Godot and Unreal from the Ultra assembly."""
import json
from pathlib import Path

import bpy
import numpy as np


def finish(mat):
    if not mat:
        return dict(name="", color=[.3, .3, .3, 1], metallic=0., roughness=.7)
    color, rough, metal = tuple(mat.diffuse_color), mat.roughness, mat.metallic
    if mat.use_nodes and mat.node_tree:
        bsdf = next((node for node in mat.node_tree.nodes if node.type == "BSDF_PRINCIPLED"), None)
        if bsdf:
            if not bsdf.inputs["Base Color"].is_linked:
                color = tuple(bsdf.inputs["Base Color"].default_value)
            rough = bsdf.inputs["Roughness"].default_value
            metal = bsdf.inputs["Metallic"].default_value
    return dict(name=mat.name, color=color, metallic=metal, roughness=rough)


def read(data, key, width, dtype=np.int32):
    a = np.empty((len(data), width), dtype=dtype)
    data.foreach_get(key, a.ravel())
    return a


def block(stream, a):
    if not np.isfinite(a).all():
        raise ValueError("Non-finite surface")
    start = stream.tell()
    stream.write(np.ascontiguousarray(a, dtype="<f4").tobytes())
    return start


def surfaces(obj, stream):
    mesh = obj.data
    mesh.calc_loop_triangles()
    tri = mesh.loop_triangles
    ids = read(tri, "material_index", 1).ravel()
    loops = read(tri, "loops", 3)
    indices = read(tri, "vertices", 3)
    p = read(mesh.vertices, "co", 3, np.float32)
    mat = np.array(obj.matrix_world, np.float64)
    rot = mat[:3, :3]
    p = p @ rot.T + mat[:3, 3]
    normal = read(mesh.corner_normals, "vector", 3, np.float32) @ np.linalg.inv(rot)
    normal /= np.maximum(1.e-10, np.linalg.norm(normal, axis=1, keepdims=True))
    if np.linalg.det(rot) < 0:
        loops, indices = loops[:, ::-1], indices[:, ::-1]
    faces = p[indices]
    cross = np.cross(faces[:, 1] - faces[:, 0], faces[:, 2] - faces[:, 0])
    keep = np.linalg.norm(cross, axis=1) > 1.e-9
    if mesh.uv_layers.active:
        uvs = read(mesh.uv_layers.active.data, "uv", 2, np.float32)
    else:
        # Triplanar fallback for procedural surfaces that had no authored UVs.
        uvs = np.zeros((len(mesh.loops), 2), np.float32)
        for axis, pair in enumerate(((1, 2), (0, 2), (0, 1))):
            mask = np.argmax(abs(cross), axis=1) == axis
            uvs[loops[mask]] = faces[mask][:, :, pair]
    out = []
    for slot in np.unique(ids[keep]):
        mask = keep & (ids == slot)
        corners = loops[mask].ravel()
        material = obj.material_slots[slot].material if obj.material_slots else None
        out.append(dict(slot=int(slot), material=finish(material), count=len(corners),
                        v=block(stream, p[indices[mask].ravel()]),
                        n=block(stream, normal[corners]), uv=block(stream, uvs[corners])))
    if not out and len(mesh.vertices):
        raise ValueError("No usable faces on " + obj.name)
    return out


def write(records, folder):
    folder = Path(folder)
    folder.mkdir(exist_ok=True, parents=True)
    data = {"space": "blender_world_m", "objects": []}
    binary = folder / "SurveyExteriors.bin"
    temp = binary.with_suffix(".part")
    bpy.context.view_layer.update()
    with temp.open("wb") as stream:
        for name, row in sorted(records.items()):
            ob = row["obj"]
            action = row["action"]
            chunks = surfaces(ob, stream) if ob.type == "MESH" and action != "hide" else []
            data["objects"].append(dict(label=name, module=row["module"], action=action,
                type=ob.type, collider=ob.get("collider", ""), size=list(ob.get("size_m", [])),
                matrix=np.array(ob.matrix_world).ravel().tolist(), surfaces=chunks))
    payload = json.dumps(data, ensure_ascii=False, allow_nan=False, separators=(",", ":"))
    temp.replace(binary)
    binary.with_suffix(".json").write_text(payload, encoding="utf-8")
    print("Exported exterior updates", len(records), binary.stat().st_size, flush=True)
