"""Single-user edits, in metres, in either Blender world or the survey frame."""
import bpy
import numpy as np
from mathutils import Vector

FRAME = "EPSG 32610 · Garden frame"
records = {}
results = {}
current = None
visible = set()


def start(scene, module):
    global current
    current = module
    if not visible:
        def visit(layer):
            if layer.exclude or layer.collection.hide_render:
                return
            visible.update(o.name for o in layer.collection.objects if not o.hide_render)
            for child in layer.children:
                visit(child)
        visit(scene.view_layers[0].layer_collection)


def objects(scene, prefixes):
    return [o for o in scene.objects if o.type == "MESH" and not o.hide_render
            and o.name.startswith(prefixes) and o.name in visible]


def _local_collection(child):
    if not child.library:
        return
    scene = bpy.context.scene
    parents = [c for c in scene.collection.children_recursive
               if c.children.get(child.name) == child]
    if scene.collection.children.get(child.name) == child:
        parents.append(scene.collection)
    if not parents:
        return
    for parent in parents:
        _local_collection(parent)
    child.make_local()


def _remember(obj, action):
    name = obj.name
    if name in records:
        r = records[name]
        if r["module"] != current:
            raise ValueError("Two modules editing " + name)
        return r["obj"]
    if obj.library:
        for child in obj.users_collection:
            _local_collection(child)
        obj = obj.make_local()
        if obj.library or bpy.context.scene.objects.get(name) != obj:
            raise RuntimeError("Cannot localize " + name)
    records[name] = dict(obj=obj, action=action, module=current, data=obj.data,
                         matrix=obj.matrix_basis.copy(), viewport=obj.hide_viewport,
                         render=obj.hide_render, props=
                         {k: v.to_list() if hasattr(v, "to_list") else v for k, v in obj.items()})
    return obj


def edit(obj):
    if obj.name in records:
        return _remember(obj, "edit")
    obj = _remember(obj, "edit")
    if obj.type == "MESH":
        obj.data = obj.data.copy()
    return obj


def hide(obj):
    obj = _remember(obj, "hide")
    records[obj.name]["action"] = "hide"
    obj.hide_render = obj.hide_viewport = True


def matrix(obj, space="garden"):
    if space == "world":
        return obj.matrix_world.copy()
    if space != "garden":
        raise ValueError(space)
    return bpy.context.scene.objects[FRAME].matrix_world.inverted() @ obj.matrix_world


def transform(pos, m):
    a = np.asarray(m, dtype=np.float64)
    return pos @ a[:3, :3].T + a[:3, 3]


def coords(obj, space="garden"):
    pos = np.empty((len(obj.data.vertices), 3), np.float32)
    obj.data.vertices.foreach_get("co", pos.ravel())
    return transform(pos, matrix(obj, space))


def set_coords(obj, xyz, space="garden"):
    if obj.name not in records or len(xyz) != len(obj.data.vertices) or not np.isfinite(xyz).all():
        raise ValueError("Invalid vertex change " + obj.name)
    local = transform(np.asarray(xyz), matrix(obj, space).inverted())
    obj.data.vertices.foreach_set("co", np.ascontiguousarray(local, np.float32).ravel())
    obj.data.update()


def material(name, rgb, rough=.65, metal=0.):
    mat = bpy.data.materials.get(name)
    if mat:
        return mat
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    base = tuple(rgb[:3]) + (1.,)
    mat.diffuse_color, mat.roughness, mat.metallic = base, rough, metal
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    for key, value in (("Base Color", base), ("Roughness", rough), ("Metallic", metal)):
        bsdf.inputs[key].default_value = value
    return mat


def register(obj, collision=False):
    _remember(obj, "add")
    visible.add(obj.name)
    if collision:
        obj["collider"] = "mesh"
    obj["exterior_revision"] = current
    return obj


def add(scene, name, verts, faces, materials, indices=None, space="garden", collision=False):
    if scene.objects.get(name) or len(name.encode()) > 63:
        raise ValueError("Duplicate or long name " + name)
    xyz = np.asarray(verts, dtype=float)
    if not len(xyz) or not len(faces) or not np.isfinite(xyz).all():
        raise ValueError("Invalid geometry " + name)
    pivot = (xyz.min(axis=0) + xyz.max(axis=0)) / 2.
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata((xyz - pivot).tolist(), [], faces)
    for m in materials:
        mesh.materials.append(bpy.data.materials[m] if isinstance(m, str) else m)
    if indices is not None:
        ids = np.asarray(indices, np.int32)
        if len(ids) != len(faces) or ids.min() < 0 or ids.max() >= len(materials):
            raise ValueError("Bad face slots " + name)
        mesh.polygons.foreach_set("material_index", ids)
    mesh.update()
    # Dominant-axis mapping in metres. Both sides of a seam share a common origin.
    uv = mesh.uv_layers.new(name="UVMap")
    pairs = ((1, 2), (0, 2), (0, 1))
    points = xyz - pivot
    values = np.empty((len(mesh.loops), 2), np.float32)
    for poly in mesh.polygons:
        u, v = pairs[np.argmax(np.abs(poly.normal))]
        for i in poly.loop_indices:
            p = points[mesh.loops[i].vertex_index]
            values[i] = p[u], p[v]
    uv.data.foreach_set("uv", values.ravel())
    key = "Campus exterior | " + current
    collection = scene.collection.children.get(key)
    if not collection:
        collection = bpy.data.collections.new(key)
        scene.collection.children.link(collection)
    obj = bpy.data.objects.new(name, mesh)
    collection.objects.link(obj)
    if space == "garden":
        obj.parent = scene.objects[FRAME]
    elif space != "world":
        raise ValueError(space)
    obj.location = Vector(pivot)
    return register(obj, collision)


def rollback():
    for name, r in reversed(list(records.items())):
        if r["module"] != current:
            continue
        obj = r["obj"]
        if r["action"] == "add":
            bpy.data.objects.remove(obj, do_unlink=True)
            visible.discard(name)
        else:
            if obj.type == "MESH":
                obj.data = r["data"]
            obj.matrix_basis = r["matrix"]
            obj.hide_viewport, obj.hide_render = r["viewport"], r["render"]
            for k in list(obj.keys()):
                if k not in r["props"]:
                    del obj[k]
            for k, v in r["props"].items():
                obj[k] = v
        del records[name]
    bpy.context.view_layer.update()
