"""Glaze the two Orchard objects with single-sheet blue placeholder materials.

Keep the bedroom system, insulated spandrels, signage, door hardware, and
collision shells untouched. The three editions consume the same light list.
"""
from collections import Counter
import hashlib
import json
from math import atan2, cos, sin
from pathlib import Path
import re
import sys

import bpy
import bmesh
from mathutils import Matrix, Vector

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))
ROOT = HERE.parent
EXPORT = ROOT / "Godot/World/Street/OrchardGlass.json"
OBJECTS = ("Orchard | Curtain wall", "Orchard | Thresholds")
ORIGINAL = ("Audain | Glass 5", "Audain | Glass 1", "Orchard | Teal atrium", "Orchard | Lift shaft")
KEY = "orchard_curtain_lights"
# The lift and the insulated strip over the kitchen are not occupied rooms.
# Use both edges of the original lights. The same blue material occurs on
# the transparent lobby, the lift core, and near the roof.
COURSES = ((85.171, 89.811), (85.467, 89.621), (90.261, 94.218),
           (90.137, 94.184), (94.802, 98.163), (98.840, 102.267),
           (85.621, 90.481), (90.481, 94.254), (88.193, 94.164), (89.190, 94.025))


def floor(door, points):
    lo, hi = min(p.z for p in points), max(p.z for p in points)
    if door:
        center = sum(points, Vector()) * .25
        if -713.15 < center.y < -712.88:
            return 85.621, 90.481, 0
        if -220.65 < center.x < -220.40 and -789 < center.y < -724:
            return 85.467, 89.621, 0
        # Relate the transom and door leaves to the same threshold.
        sill = round(lo - (2.311 if hi-lo < .6 else .179), 3)
        return sill, sill + 3.68, 0
    for a, b in COURSES:
        if abs(lo-a) < .002 and abs(hi-b) < .002:
            return a, b, 0
    return round(lo, 3), round(hi, 3), 1


def records(scene):
    rows = []
    for name in OBJECTS:
        ob = scene.objects[name]
        if ob.library or ob.get(KEY):
            raise RuntimeError("Expected the original editable " + name)
        me = ob.data
        slots = {}
        for i, mat in enumerate(me.materials):
            label = re.sub(r"\.\d{3}$", "", mat.name)
            if label in ORIGINAL:
                slots[i] = ORIGINAL.index(label)
        for face in me.polygons:
            if face.material_index not in slots:
                continue
            points = [ob.matrix_basis @ me.vertices[i].co for i in face.vertices]
            if len(points) != 4 or abs(face.normal.z) > .002:
                raise ValueError("Expected vertical single-sheet lights")
            a, b, kind = floor(name == OBJECTS[1], points)
            rows.append((ob, face.index, slots[face.material_index], a, round(b-a, 3), kind))
    count = Counter((ob.name, kind) for ob, _, _, _, _, kind in rows)
    print("Orchard lights", count, flush=True)
    if count != Counter({(OBJECTS[0], 0): 533, (OBJECTS[0], 1): 581, (OBJECTS[1], 0): 48}):
        raise RuntimeError("Review the changed Orchard openings")
    return rows


def projection(rows):
    def xyz(v):
        return [round(float(t), 5) for t in v]
    data = []
    for ob, index, tone, sill, height, kind in rows:
        mesh, matrix = ob.data, ob.matrix_world
        f = mesh.polygons[index]
        normal = (matrix.to_3x3().inverted().transposed() @ f.normal).normalized()
        corners = [xyz(matrix @ mesh.vertices[i].co) for i in f.vertices]
        data.append([tone, *corners, xyz(normal), sill, height, kind])
    return {"space": "blender_world_m", "quads": data}


def export(scene):
    data = projection(records(scene))
    EXPORT.write_text(json.dumps(data, separators=(",", ":"))+"\n", encoding="utf8")
    print("Exported", len(data["quads"]), flush=True)


def glass(i):
    from Audain_Glass import _glass
    # The material factory creates a new data block, including the transparent
    # shadow-ray branch. Never edit the source palette shared by other sites.
    tints = ((.78,.88,.94), (.802,.904,.943), (.825,.925,.922), (.788,.904,.925))
    m = _glass(i)
    m.name = "Orchard | Low-e " + str(i)
    m.diffuse_color = (*tints[i], .25)
    m.roughness = (.069, .064, .073, .078)[i]
    tree = m.node_tree
    bs = next(n for n in tree.nodes if n.type == 'BSDF_PRINCIPLED')
    bs.label = "Orchard | insulated vision glass"
    bs.inputs["Roughness"].default_value = m.roughness
    bs.inputs["Transmission Weight"].default_value = 1.
    bs.inputs["Base Color"].default_value = (*tints[i], 1.)
    bs.inputs["IOR"].default_value = 1.51
    # Slight tempering distortion. Use metre coordinates on both interfaces.
    pos = tree.nodes.new("ShaderNodeNewGeometry")
    pos.location = (-990, -30)
    noise = tree.nodes.new("ShaderNodeTexNoise")
    noise.location = (-780, -80)
    noise.inputs["Scale"].default_value = .88
    noise.inputs["Detail"].default_value = 1.1
    bump = tree.nodes.new("ShaderNodeBump")
    bump.location = (-505, -120)
    bump.label = "Long wave | 0.65 mm"
    bump.inputs["Distance"].default_value = .00065
    bump.inputs["Strength"].default_value = .52
    tree.links.new(pos.outputs["Position"], noise.inputs["Vector"])
    tree.links.new(noise.outputs["Fac"], bump.inputs["Height"])
    tree.links.new(bump.outputs[0], bs.inputs["Normal"])
    return m


def liner(scene):
    """Continuation of a single hall behind all the coplanar lights.

    Project a refracted sightline to a wall, ceiling or floor in metres.
    Furniture and the warm lighting simulation share that physical frame.
    """
    from Exterior_Light import bind
    mat = bpy.data.materials.new("Orchard | Common rooms")
    mat.use_nodes = True
    tree = mat.node_tree
    tree.nodes.clear()
    layout = Counter()
    columns = {}

    def node(kind, *values, label=""):
        n = tree.nodes.new("ShaderNode" + kind)
        col = 1 + max((columns[v.node] for v in values if isinstance(v, bpy.types.NodeSocket)), default=-1)
        columns[n] = col
        n.location = ((col-15)*227, -layout[col])
        n.label = label
        layout[col] += 460 if kind in ("Attribute","NewGeometry","TexImage") else 282
        return n

    def wire(n, *values):
        for i, v in enumerate(values):
            if isinstance(v, bpy.types.NodeSocket):
                tree.links.new(v, n.inputs[i])
            else:
                n.inputs[i].default_value = v
        return n.outputs[0] if n.outputs else None

    def op(operation, *values, label=""):
        n = node("Math", *values, label=label)
        n.operation = operation
        return wire(n, *values)

    def dot(a, b):
        n = node("VectorMath", a, b)
        n.operation = 'DOT_PRODUCT'
        wire(n, a, b)
        return n.outputs[1]

    def color(factor, a, b, label=""):
        return wire(node("MixRGB", factor, a, b, label=label), factor, a, b)

    def attr(name):
        n = node("Attribute")
        n.attribute_name = name
        return n.outputs["Vector"]

    def mul(a, b): return op("MULTIPLY", a, b)
    def add(a, b): return op("ADD", a, b)
    def sub(a, b): return op("SUBTRACT", a, b)
    def frac(a): return op("FRACT", a)
    def small(a, b): return op("LESS_THAN", a, b)
    def minimum(a, b): return op("MINIMUM", a, b)
    def maximum(a, b): return op("MAXIMUM", a, b)
    def div(a, b): return op("DIVIDE", a, b)
    def mad(a, b, c): return op("MULTIPLY_ADD", a, b, c)
    def distance(x): return op("ABSOLUTE", x)

    levels = attr("RoomLevels")
    parts = node("SeparateXYZ", levels, label="Along wall / above floor / height")
    wire(parts, levels)
    u, v, height = parts.outputs
    geo = node("NewGeometry")
    eye = geo.outputs["Incoming"]
    facing = maximum(.095, dot(eye, geo.outputs["True Normal"]))
    dx = div(dot(eye, attr("RoomRight")), mul(-1., facing))
    dy = div(dot(eye, (0.,0.,1.)), mul(-1., facing))
    # The virtual floor and ceiling stop the projection at grazing angles.
    reach = 4.18
    floor_t = div(v, maximum(.0001, mul(-1., dy)))
    ceiling_t = div(sub(height, v), maximum(.0001, dy))
    wall_t = minimum(floor_t, ceiling_t)
    t = minimum(reach, wall_t)
    x = mad(t, dx, u)
    z = mad(t, dy, v)
    panel = mad(x, 1./4.35, mul(height, 2.13))
    q = frac(panel)
    index = op("FLOOR", mul(8., frac(mad(op("FLOOR", panel), .618034, height))),
               label="Eight study bays, shared across mullions")
    tx = mul(.25, add(op("MODULO", index, 4.), mad(.906, q, .047)))
    row = op("FLOOR", mul(.25,index))
    level = minimum(3.37, height)
    ty = mul(.25, add(row, mad(.854, minimum(1.,div(z,level)), .045)))
    uv = wire(node("CombineXYZ", tx, ty), tx, ty)
    photo = node("TexImage", uv, label="Far wall | 4.18 m")
    photo.image = bpy.data.images["Window detail | 16 backdrops"]
    photo.extension = 'EXTEND'
    end = wire(photo, uv)
    edge = minimum(q, sub(1.,q))
    jamb = maximum(small(edge,.019),small(z,.105))
    end = color(jamb, end, (.048,.036,.026,1.), "Recesses and skirting")
    end = color(small(level,z), end, (.14,.139,.125,1.), "Head beam")
    # A second sightline depth makes the columns move in front of the back wall.
    post = small(distance(sub(frac(mad(mad(1.38,dx,u),1./6.48,.11)),.5)),.022)
    grid = small(minimum(frac(mul(t,1./.61)),frac(mul(x,1./1.22))),.015)
    ceiling = color(grid,(.165,.154,.138,1.),(.079,.072,.064,1.))
    away = small(ceiling_t, floor_t)
    surfaces = color(away,(.068,.059,.049,1.),ceiling)
    paint = color(small(wall_t,reach),end,surfaces,"Shared ceiling and floor")
    post = mul(post,small(1.38,t))
    paint = color(post,paint,(.064,.058,.051,1.),"Interior posts | 1.38 m")
    lamp = mul(small(distance(sub(frac(mul(x,1./3.66)),.5)),.163),
               small(distance(sub(frac(mul(t,1./2.44)),.5)),.061))
    lamp = mul(lamp,mul(sub(1.,post),small(ceiling_t,reach)))
    paint = color(lamp,paint,(1.36,1.21,1.03,1.),"Recessed linear lighting")
    night = node("Value",label="Exterior night").outputs[0]
    bind(night, scene)
    # Fade daylight independently of the lit evening interior. A recess just
    # behind the sill remains dark along the entire row.
    opening = minimum(1.,mul(4.7,minimum(v,sub(height,v))))
    strength = mul(mad(opening,.84,.16),mad(night,.62,.36))
    surface = wire(node("Emission",paint,strength),paint,strength)
    wire(node("OutputMaterial",surface),surface)
    return mat


def backing(scene, rows):
    # The occupied building has a solid collision shell. For its curtain wall
    # use the cavity in front of the shell. The door itself has only 7 mm.
    name = "Orchard | Recessed interiors"
    mesh = bpy.data.meshes.new(name)
    origin = scene.objects[OBJECTS[0]].matrix_world.translation
    verts, faces, levels, axes = [], [], [], []
    for ob, index, _, sill, height, kind in rows:
        f = ob.data.polygons[index]
        m = ob.matrix_world
        n = (m.to_3x3().inverted().transposed() @ f.normal).normalized()
        # Lock adjacent panes to the same direction despite float precision.
        a = round(atan2(n.x,-n.y), 3)
        right = Vector((cos(a),sin(a),0.))
        depth = .005 if ob.name == OBJECTS[1] else .036
        start = len(verts)
        for j in f.vertices:
            p = m @ ob.data.vertices[j].co
            verts.append(p-origin-depth*n)
            levels.append(((p-origin).dot(right),p.z-sill,height))
            axes.append(right)
        faces.append((start,start+1,start+2,start+3))
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    for key, values in (("RoomLevels",levels), ("RoomRight",axes)):
        layer = mesh.attributes.new(key,'FLOAT_VECTOR','POINT')
        layer.data.foreach_set('vector',[v for xyz in values for v in xyz])
    mesh.materials.append(liner(scene))
    smoke = bpy.data.materials.new("Orchard | Shadow box")
    smoke.use_nodes = True
    shader = smoke.node_tree.nodes.get("Principled BSDF")
    shader.inputs["Base Color"].default_value = (.027,.042,.048,1.)
    shader.inputs["Roughness"].default_value = .55
    shader.inputs["Specular IOR Level"].default_value = .09
    mesh.materials.append(smoke)
    mesh.polygons.foreach_set("material_index",[r[-1] for r in rows])
    mesh.update()
    panel = bpy.data.objects.new(name, mesh)
    source = scene.objects[OBJECTS[0]]
    source.users_collection[0].objects.link(panel)
    panel.parent = source.parent
    # Keep the room mesh in world axes even if the Garden frame is rotated.
    panel.matrix_world = Matrix.Translation(origin)
    panel["scope"] = "Visual interior only. No new collision."
    panel.visible_shadow = False
    panel.visible_diffuse = False
    panel.visible_glossy = True
    if hasattr(panel, "visible_volume_scatter"):
        panel.visible_volume_scatter = False


def glaze(ob, rows, materials):
    # Several full-campus variants retain linked v054 mesh data. Copy just
    # that mesh, leaving its library and every other material user intact.
    if ob.data.library or ob.data.users > 1:
        ob.data = ob.data.copy()
    mesh = ob.data
    first = len(mesh.materials)
    for mat in materials:
        mesh.materials.append(mat)
    bm = bmesh.new()
    try:
        bm.from_mesh(mesh)
        bm.faces.ensure_lookup_table()
        fronts = [(bm.faces[i],tone) for owner,i,tone,*_ in rows if owner == ob]
        # Closed dielectric shells give a second refraction at the rear face.
        # Only the glass polygons change. Reveal and handle indices stay put.
        depth = .003 if ob.name == OBJECTS[1] else .008
        for face,tone in fronts:
            face.material_index = first + tone
            outer = list(face.verts)
            inside = [bm.verts.new(v.co-depth*face.normal) for v in outer]
            bm.faces.new(inside[::-1]).material_index = face.material_index
            for k in range(4):
                j = (k+1)%4
                side = bm.faces.new((outer[j],outer[k],inside[k],inside[j]))
                side.material_index = face.material_index
        bm.normal_update()
        bm.to_mesh(mesh)
        mesh.update()
    finally:
        bm.free()
    ob[KEY] = len(fronts)


def apply(scene):
    import numpy as np
    status = [scene.objects[name].get(KEY) for name in OBJECTS]
    if status == [1114,48] and scene.objects.get("Orchard | Recessed interiors"):
        return "Already installed"
    bpy.context.view_layer.update()
    rows = records(scene)
    expected = json.loads(EXPORT.read_bytes())
    current = projection(rows)
    def flatten(data):
        return [[r[0], *(v for xyz in r[1:6] for v in xyz), *r[6:]] for r in data['quads']]
    if (current["space"] != expected["space"] or
            not np.allclose(flatten(current),flatten(expected),rtol=0.,atol=.0002)):
        raise RuntimeError("Orchard lights differ from the Blender window manifest")
    if "Exterior night" not in scene or "Window detail | 16 backdrops" not in bpy.data.images:
        raise ValueError("Expected v071 dusk controls and the packed room atlas")
    backing(scene, rows)
    mats = [glass(i) for i in range(4)]
    for name in OBJECTS:
        glaze(scene.objects[name], rows, mats)
    bpy.context.view_layer.update()
    return "Installed 581 room lights and 581 smoked lights"


def stage():
    path = Path(bpy.data.filepath).resolve()
    if path.parent != ROOT / 'Blender' or not re.fullmatch(r'UBC_Phase2_v071(_Ultra|_Weather)?\.blend',path.name):
        raise ValueError("Open one of the v071 master scenes")
    dest = path.with_name(path.stem+"_StagedGlass.blend")
    if dest.exists():
        raise FileExistsError(dest)
    with path.open("rb") as handle:
        print("Source SHA256",hashlib.file_digest(handle,"sha256").hexdigest(),flush=True)
    print(apply(bpy.context.scene),flush=True)
    result = bpy.ops.wm.save_as_mainfile(filepath=str(dest),copy=True,compress=True,relative_remap=False)
    if 'FINISHED' not in result:
        raise RuntimeError(dest)
    print("Staged glass",dest,flush=True)


if __name__ == '__main__':
    if '--stage-glass' in sys.argv:
        stage()
    elif '--export-glass' in sys.argv:
        export(bpy.context.scene)
    elif '--preview-glass' in sys.argv:
        print(apply(bpy.context.scene),flush=True)
