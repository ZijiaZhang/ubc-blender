"""Source glazing for the low Audain Art Centre block, VBL10311 / VSBL10072.

The Studio glass and Entrances meshes also contain the Spruce vestibule.
Select the original fronts in the Garden frame before adding glass thickness.
"""
import json
from pathlib import Path
import shutil
import sys

import bmesh
import bpy
from mathutils import Vector


ROOT = Path(__file__).resolve().parents[1]
FOLDER = ROOT / "Blender"
QUADS = ROOT / "Godot/World/Street/Audain.json"
SOURCE_NAMES = ("Audain | Studio glass", "Audain | Entrances")
STOREYS = (85.071, 90.262, 94.359, 98.522, 102.371, 104.064)
SPLIT = -331.94
ORIGINAL = tuple("Audain | Glass " + str(i) for i in range(6))
GLAZING = tuple("AAC | Studio glazing " + str(i) for i in range(6))
TINTS = ((.730, .860, .945), (.765, .895, .945), (.821, .920, .957),
         (.753, .877, .954), (.830, .911, .929), (.740, .855, .906))
ROUGHNESS = (.082, .071, .066, .078, .074, .092)
DEPTH_NAME = "AAC | Recessed studio screens"
VERSION = "aac_glazing_v1"


def fronts(objects):
    """Yield only the flat exterior polygons. Spruce's first pane follows AUD[2]."""
    for ob in objects:
        if not ob.parent or not ob.parent.name.startswith("EPSG 32610 · Garden frame"):
            raise ValueError("Audain requires the source Garden frame")
        local = ob.matrix_parent_inverse @ ob.matrix_basis
        world = ob.parent.matrix_basis @ local
        for f in ob.data.polygons:
            mat = ob.data.materials[f.material_index].name
            labels = GLAZING if ob.get(VERSION) else ORIGINAL
            if f.index >= ob.get("aac_original_faces", len(ob.data.polygons)):
                continue
            if mat not in labels or (local @ f.center).y < SPLIT:
                continue
            if len(f.vertices) != 4:
                raise ValueError("A pane is no longer an authored quadrilateral")
            corners = [world @ ob.data.vertices[i].co for i in f.vertices]
            normal = (world.to_3x3().inverted().transposed() @ f.normal).normalized()
            # The original sheet() winding is +X in each wall's local frame.
            if (corners[1]-corners[0]).cross(corners[3]-corners[0]).dot(normal) < 0:
                corners.reverse()
            yield ob, f.index, labels.index(mat), corners, normal


def export_quads(objects, path=QUADS):
    """Export exact outer surfaces for registration across the three renderers."""
    def rounded(v, places):
        return [round(float(x), places) for x in v]
    rows = [[tone, *(rounded(v, 5) for v in corners), rounded(n, 6)]
            for _, _, tone, corners, n in fronts(objects)]
    if len(rows) != 382:
        raise ValueError(f"Unexpected AAC glazing count {len(rows)}")
    data = dict(space="blender_world_m", storeys=STOREYS, quads=rows)
    path.write_text(json.dumps(data, separators=(",", ":")) + "\n", encoding="utf8")
    print("Audain glazing", len(rows), "fronts,", path, flush=True)


def export_source():
    """Read only the two source objects from the original Blender library."""
    with bpy.data.libraries.load(str(FOLDER / "UBC_Phase2_v071_Weather.blend"), link=False) as (_, result):
        result.objects = list(SOURCE_NAMES)
    export_quads(result.objects)


def _glass(tone):
    """Clear low-iron lites. Shadow pass stays transmissive without caustics."""
    m = bpy.data.materials.new(GLAZING[tone])
    m.use_nodes = True
    m.diffuse_color = (*TINTS[tone], .29)
    m.roughness = ROUGHNESS[tone]
    m.metallic = 0.
    if hasattr(m, "use_raytrace_refraction"):
        m.use_raytrace_refraction = True
    tree = m.node_tree
    bs = tree.nodes.get("Principled BSDF")
    bs.label = "Low iron studio glass"
    for name, value in (("Base Color", (*TINTS[tone], 1.)),
                        ("Roughness", ROUGHNESS[tone]), ("Metallic", 0.),
                        ("Transmission Weight", .96), ("IOR", 1.50)):
        bs.inputs[name].default_value = value
    light = tree.nodes.new("ShaderNodeLightPath")
    light.location = (-120, 360)
    shadow = tree.nodes.new("ShaderNodeBsdfTransparent")
    shadow.location = (-120, -460)
    shadow.inputs[0].default_value = (.90, .94, .96, 1.)
    split = tree.nodes.new("ShaderNodeMixShader")
    split.location = (270, 210)
    out = tree.nodes.get("Material Output")
    out.location = (510, 210)
    tree.links.new(light.outputs["Is Shadow Ray"], split.inputs[0])
    tree.links.new(bs.outputs[0], split.inputs[1])
    tree.links.new(shadow.outputs[0], split.inputs[2])
    tree.links.new(split.outputs[0], out.inputs["Surface"])
    return m


def _screen(tone):
    # Reuse the production blind, scrim and room projections with the
    # existing sky and evening drivers. Only the front lite should reflect.
    m = bpy.data.materials["Parallax | Window " + str(tone)].copy()
    m.name = "AAC | Studio shade " + str(tone)
    bs = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    for name, value in (("Roughness", .67), ("Metallic", 0.),
                        ("Specular IOR Level", .10), ("Coat Weight", 0.)):
        socket = bs.inputs[name]
        for link in list(socket.links):
            m.node_tree.links.remove(link)
        socket.default_value = value
    return m


def _panel_depth(door, normal, center, points):
    """Return glass thickness and screen offset in metres, both inward."""
    if door:
        return .010, .052
    if abs(normal.z) > .025:
        # Operable lights have the full studio wall directly behind them.
        return .010, None
    if max(x.z for x in points) - min(x.z for x in points) < .60:
        # Short cover strips sit 14 mm ahead of the primary glazing.
        return .006, None
    # The courtyard infill rides 10 mm ahead of the precast panels on
    # the upper two floors, 30 mm ahead of the slab backing below.
    if (normal.x > .98 and center.x < -230) or normal.y < -.98:
        return (.006, .008) if center.z > 94.30 else (.010, .023)
    return .010, .044


def _sheets(ob, entries, glazing, recesses):
    me = ob.data
    first = len(me.materials)
    tones = sorted(set(tone for _, tone in entries))
    slots = {tone: first + k for k, tone in enumerate(tones)}
    for tone in tones:
        me.materials.append(glazing[tone])
    door = ob.name == SOURCE_NAMES[1]
    ob["aac_original_faces"] = len(me.polygons)
    bm = bmesh.new()
    try:
        bm.from_mesh(me)
        bm.faces.ensure_lookup_table()
        # Keep face references before extending the mesh. Source panes have
        # separate corners, including next to mullions or the Spruce lobby.
        work = [(bm.faces[i], tone, i) for i, tone in entries]
        for face, tone, index in work:
            face.material_index = slots[tone]
            outer = list(face.verts)
            n = face.normal.copy()
            points = [ob.matrix_basis @ v.co for v in outer]
            normal = (ob.matrix_basis.to_3x3() @ n).normalized()
            center = sum(points, Vector()) * .25
            thickness, offset = _panel_depth(door, normal, center, points)
            inner = [bm.verts.new(v.co - thickness * n) for v in outer]
            back = bm.faces.new(inner[::-1])
            back.material_index = slots[tone]
            for k in range(4):
                j = (k+1) % 4
                edge = bm.faces.new((outer[j], outer[k], inner[k], inner[j]))
                edge.material_index = slots[tone]
            if offset is not None:
                recesses.append(([v - offset * normal for v in points],
                                 tone % 5, 0 if door else (index * 5 + tone) % 8))
        bm.normal_update()
        bm.to_mesh(me)
        me.update()
        ob[VERSION] = True
    finally:
        bm.free()


def _screens(studio, recesses):
    # Optical planes stop before the structural shell. The campus collision
    # volume and approach remain unchanged. Use the same guard band and UV
    # packing as Window_Parallax.apply, with non-residential tiles only.
    points, quads, coords = [], [], []
    for corners, _, tile in recesses:
        start = len(points)
        quads.append(tuple(range(start, start + 4)))
        points.extend(p - studio.location for p in corners)
        width = (corners[1] - corners[0]).length
        height = (corners[3] - corners[0]).length
        u = 4 * min(96, max(3, round(width*8))) + tile % 4
        v = 4 * min(96, max(3, round(height*8))) + tile // 4
        for du, dv in ((12, 12), (244, 12), (244, 244), (12, 244)):
            coords.extend((u + du/256, v + dv/256))
    me = bpy.data.meshes.new(DEPTH_NAME)
    me.from_pydata(points, [], quads)
    me.update()
    for i in range(5):
        me.materials.append(_screen(i))
    for poly, (_, tone, _) in zip(me.polygons, recesses):
        poly.material_index = tone
    uv = me.uv_layers.new(name="Metric")
    uv.data.foreach_set("uv", coords)
    me.update()
    ob = bpy.data.objects.new(DEPTH_NAME, me)
    studio.users_collection[0].objects.link(ob)
    ob.parent = studio.parent
    ob.location = studio.location
    ob["uid_source"] = "VBL10311"
    ob["scope"] = "Projected studio depth, blinds and lighting. No occupied interior."


def apply(scene):
    """Upgrade only the two named Audain meshes. Safe to call again."""
    objects = [scene.objects[name] for name in SOURCE_NAMES]
    if all(o.get(VERSION) for o in objects) and scene.objects.get(DEPTH_NAME):
        return {"glazing": "already installed"}
    if any(o.library or o.data.library or o.data.users != 1 or o.get(VERSION) for o in objects):
        raise RuntimeError("Expected two local, unshared Audain source meshes")
    if any(bpy.data.materials.get(name) for name in GLAZING) or bpy.data.objects.get(DEPTH_NAME):
        raise RuntimeError("Existing AAC material or depth mesh requires inspection")
    if any(not bpy.data.materials.get("Parallax | Window " + str(i)) for i in range(5)):
        raise RuntimeError("Load the campus street window materials first")
    records = list(fronts(objects))
    groups = [[(i, tone) for ob, i, tone, _, _ in records if ob == owner] for owner in objects]
    if [len(g) for g in groups] != [379, 3]:
        raise ValueError("Unexpected studio or entrance layout")
    glazing = [_glass(i) for i in range(6)]
    recesses = []
    for ob, group in zip(objects, groups):
        _sheets(ob, group, glazing, recesses)
    _screens(objects[0], recesses)
    return {"studio_lites": 379, "door_lites": 3, "recesses": len(recesses)}


def stage_current():
    """Save a sibling copy and a byte-for-byte backup, leaving the input intact."""
    source = Path(bpy.data.filepath).resolve()
    if source.parent != FOLDER or source.name not in (
            "UBC_Phase2_v071_Weather.blend", "UBC_Phase2_v071_Ultra.blend"):
        raise RuntimeError("Open the original v071 Weather or Ultra scene")
    output = source.with_name(source.stem + "_Audain.blend")
    backup = ROOT / "Build/Unreal/PreAudain" / source.name
    if output.exists() or backup.exists():
        raise FileExistsError("AAC copy or backup already exists for " + source.name)
    print("Audain glazing", apply(bpy.context.scene), flush=True)
    backup.parent.mkdir(exist_ok=True, parents=True)
    shutil.copy2(source, backup)
    result = bpy.ops.wm.save_as_mainfile(filepath=str(output), copy=True, compress=True, relative_remap=False)
    if "FINISHED" not in result:
        raise RuntimeError("Could not save " + str(output))


if __name__ == "__main__":
    if "--export-audain" in sys.argv:
        export_source()
    elif "--stage-audain" in sys.argv:
        stage_current()
