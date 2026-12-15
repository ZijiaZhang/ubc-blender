"""Material-only pass for flat roofs around Library Garden, Blender 4.5.

Call apply(scene) during assembly. To update an existing edition launch its
.blend with --python Scripts/Academic_Roofs.py -- --stage-roofs. A sibling
copy is written so the existing project can be reviewed before replacing it.
"""
import hashlib
import json
from pathlib import Path
import sys

import bpy

if str(Path(__file__).resolve().parent) not in sys.path:
    sys.path.insert(0, str(Path(__file__).resolve().parent))

import Science_Rooftops

FRAME = "EPSG 32610 · Garden frame"
MANIFEST = Path(__file__).resolve().parents[1] / "Godot/World/Street/AcademicRoofs.json"
# Linear diffuse colour, dry roughness and approximate roll width/length in metres.
# Reference is qualitative. The courses and mottling are original procedural work.
FINISHES = {
    "Pearl": ((.256, .254, .245), .76, 1.60, 12.0),
    "Bitumen": ((.112, .100, .089), .83, 1.04, 8.0),
    "Ash": ((.184, .181, .171), .81, 1.25, 9.5),
    "Mineral": ((.224, .217, .202), .78, 1.42, 11.0),
    "Gravel": ((.163, .157, .142), .85, 1.52, 10.0),
}
# Object, source surface, finish and expected number of horizontal faces.
CONTEXT = "Context | Roof"
CHEMISTRY = "CLAN | Weathered roofing"
WINGS = "IBLC | Learning Centre • envelope"
ROOFS = (
    (WINGS, "IBLC | Slate", "Pearl", 3),
    ("BLD_HENN_HenningsBuilding_Blockout", CONTEXT, "Bitumen", 30),
    ("BLD_KLIB_WalterCKoernerLibrary_Blockout", CONTEXT, "Ash", 58),
    ("BUCHD | Masonry", CONTEXT, "Mineral", 28),
    ("BLD_AUDI_OldAuditorium_Blockout", CONTEXT, "Ash", 26),
    ("BLD_BART_MorrisandHelenBelkinArtGaller_Blockout", CONTEXT, "Mineral", 11),
    ("BLD_DLAM_DavidLamManagementResearchCen_Blockout", CONTEXT, "Ash", 65),
    ("BLD_LASR_FredericLasserreBuilding_Blockout", CONTEXT, "Gravel", 2),
    ("BLD_MATH_MathematicsBuilding_Blockout", CONTEXT, "Mineral", 28),
    ("BLD_MATX_MathematicsAnnex_Blockout", CONTEXT, "Ash", 22),
    ("BLD_OAB_OldAdministrationBuilding_Blockout", CONTEXT, "Gravel", 10),
    ("CLAN | Chemistry · North E", CHEMISTRY, "Mineral", 1),
    ("CLAN | Chemistry · East C", CHEMISTRY, "Ash", 1),
    ("CLAN | Chemistry · South B", CHEMISTRY, "Mineral", 1),
    ("CLAN | Chemistry · D east return", CHEMISTRY, "Ash", 1),
    ("CLAN | Chemistry · Storage", CHEMISTRY, "Gravel", 1),
    ("D west | Chemistry · Historic D", CHEMISTRY, "Mineral", 1),
) + tuple((label, CONTEXT, finish, count)
          for label, finish, count, _ in Science_Rooftops.CAPS.values())


def material(frame, finish):
    name = "Academic roofs | " + finish
    previous = bpy.data.materials.get(name)
    if previous:
        if previous.get("academic_finish") != finish or previous.library:
            raise ValueError("Unexpected material " + name)
        return previous
    rgb, roughness, pitch, length = FINISHES[finish]
    mat = bpy.data.materials.new(name)
    mat["academic_finish"] = finish
    mat.diffuse_color = (*rgb, 1.)
    mat.roughness = roughness
    mat.use_nodes = True
    tree = mat.node_tree
    tree.nodes.clear()
    link = tree.links.new

    def node(kind, label, x, y):
        n = tree.nodes.new("ShaderNode" + kind)
        n.location = x, y
        n.label = label
        return n

    coords = node("TexCoord", "Garden metres", -1120, 180)
    coords.object = frame
    xyz = coords.outputs["Object"]

    def noise(label, scale, detail, y):
        n = node("TexNoise", label, -860, y)
        link(xyz, n.inputs["Vector"])
        n.inputs["Scale"].default_value = scale
        n.inputs["Detail"].default_value = detail
        n.inputs["Roughness"].default_value = .61
        return n.outputs["Fac"]

    def shade(factor):
        return tuple(c * factor for c in rgb) + (1.,)

    sheet = node("TexBrick", "Staggered membrane rolls", -850, 650)
    link(xyz, sheet.inputs["Vector"])
    sheet.offset = .34
    sheet.offset_frequency = 2
    for key, value in (("Color1", shade(.92)), ("Color2", shade(1.08)),
                       ("Mortar", shade(.60)), ("Scale", 1.),
                       ("Mortar Size", .032), ("Mortar Smooth", .018),
                       ("Brick Width", length), ("Row Height", pitch)):
        sheet.inputs[key].default_value = value
    age = noise("Runoff and wear", .138, 5., 160)
    patina = node("ValToRGB", "Local fading", -600, 110)
    for e, x, v in zip(patina.color_ramp.elements, (.29, .71), (.65, 1.28)):
        e.position = x
        e.color = (v, v, v, 1.)
    link(age, patina.inputs["Fac"])
    tint = node("MixRGB", "Surface colour", -260, 540)
    tint.blend_type = 'MULTIPLY'
    tint.inputs[0].default_value = 1.
    link(sheet.outputs["Color"], tint.inputs[1])
    link(patina.outputs["Color"], tint.inputs[2])
    rough = node("MapRange", "Vary the sheen", -290, 170)
    rough.inputs["To Min"].default_value = roughness - .14
    rough.inputs["To Max"].default_value = roughness + .14
    link(age, rough.inputs["Value"])
    grit = noise("Granular coating", 22., 2.5, -260)
    grain = node("Bump", "Fine grit", -585, -270)
    grain.inputs["Strength"].default_value = .31
    grain.inputs["Distance"].default_value = .004
    link(grit, grain.inputs["Height"])
    lap = node("Bump", "Shallow overlaps", -260, -260)
    lap.inputs["Strength"].default_value = .45
    lap.inputs["Distance"].default_value = .006
    link(sheet.outputs["Fac"], lap.inputs["Height"])
    link(grain.outputs["Normal"], lap.inputs["Normal"])
    bsdf = node("BsdfPrincipled", finish, 55, 505)
    bsdf.inputs["Base Color"].default_value = mat.diffuse_color
    bsdf.inputs["Roughness"].default_value = roughness
    link(tint.outputs[0], bsdf.inputs["Base Color"])
    link(rough.outputs["Result"], bsdf.inputs["Roughness"])
    link(lap.outputs["Normal"], bsdf.inputs["Normal"])
    out = node("OutputMaterial", "Roof", 410, 500)
    link(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


LIGHTS = "IBLC | North rooflights and coping"
ZINC = "IBLC roof | Folded zinc"
CURB = "IBLC roof | Dark flashing"
GLASS = "IBLC roof | Sealed blue-grey light"
TRIM = {
    ZINC: ((.39, .404, .416), .38, .58),
    CURB: ((.079, .078, .074), .69, .08),
    GLASS: ((.035, .068, .086), .16, .38),
}


def rooflights(scene):
    """Low external detail on the existing wing slab, in Garden metres."""
    import Garden_Materials as gm
    obj = scene.objects.get(LIGHTS)
    if obj:
        if not obj.get("library_rooflights"):
            raise ValueError("Review existing Library rooflights")
        return obj
    wing = scene.objects[WINGS]
    relative = scene.objects[FRAME].matrix_world.inverted() @ wing.matrix_world
    cap = wing.data.polygons[16]
    corners = [relative @ wing.data.vertices[i].co for i in cap.vertices]
    if (abs(cap.area - 5475.14) > .1 or any(abs(p.z - 103.73) > .002 for p in corners)
            or abs(min(p.x for p in corners) - 52.48) > .002):
        raise ValueError("Review the IKB slab before adding rooflights")
    for key, specs in TRIM.items():
        if bpy.data.materials.get(key):
            raise ValueError("Unexpected existing material " + key)
        gm.basic(key, *specs, title=key)
    forms = gm.Form()
    deck = corners[0].z

    def rail(x, y, width, depth):
        forms.box((x, y, deck+.079), (width, depth, .16), CURB)
        forms.box((x, y, deck+.181), (width+.032, depth+.032, .044), ZINC)

    # Step the cap around the northern return. Leave the old stone roof clear.
    for y, start, stop in ((-72.3, 52.76, 96.16), (51.92, 52.76, 63.14),
                           (51.92, 90.88, 96.16), (60.39, 63.14, 90.88)):
        rail((start+stop)/2, y, stop-start-.032, .215)
    for x, start, stop in ((52.64, -72.4, 52.03), (96.28, -72.4, 52.03),
                           (63.01, 52.07, 60.5), (91.01, 52.07, 60.5)):
        rail(x, (start+stop)/2, .213, stop-start)
    # Illustrative six banks of four lights, with a sill and three glazing bars.
    for x in (64.8, 74.4):
        for y in (9., 20., 31.):
            forms.box((x, y, deck+.022), (2.42, 5.39, .046), CURB)
            forms.box((x, y, deck+.197), (1.94, 4.97, .31), ZINC)
            forms.box((x, y, deck+.375), (2.04, 5.06, .055), ZINC)
            forms.box((x, y, deck+.411), (1.78, 4.80, .021), GLASS)
            for offset in (-1.20, 0., 1.20):
                forms.box((x, y+offset, deck+.433), (1.81, .061, .036), ZINC)
    obj = gm.asset(wing.users_collection[0], LIGHTS, forms, .005, (74., 0., deck))
    obj.parent = scene.objects[FRAME]
    obj["library_rooflights"] = True
    return obj


def apply(scene):
    """Keep linked libraries intact and isolate the flat caps from all side faces."""
    frame = scene.objects[FRAME]
    result = []
    for label, source, finish, expected in ROOFS:
        ob = scene.objects[label]
        slots = ob.data.materials
        old = slots.find(source)
        new = slots.find("Academic roofs | " + finish)
        if old < 0:
            raise ValueError("Missing roof source on " + label)
        normal = ob.matrix_world.to_3x3().inverted().transposed()
        faces = [p.index for p in ob.data.polygons
                 if p.material_index in (old, new) and (normal @ p.normal).normalized().z > .999]
        if len(faces) != expected:
            raise ValueError(f"{label} expected {expected} caps, found {len(faces)}")
        before = [p.material_index for p in ob.data.polygons]
        if new < 0:
            if ob.library:
                ob = ob.make_local()
                if ob.library or ob != scene.objects.get(label):
                    raise RuntimeError("Cannot localize " + label)
            if ob.data.library or ob.data.users > 1:
                ob.data = ob.data.copy()
            new = len(ob.data.materials)
            ob.data.materials.append(material(frame, finish))
            for index in faces:
                ob.data.polygons[index].material_index = new
            ob.data.update()
        if ob.material_slots[new].material.get("academic_finish") != finish:
            raise ValueError("Unknown existing finish on " + label)
        for i in faces:
            before[i] = new
        if before != [p.material_index for p in ob.data.polygons] or before.count(new) != expected:
            raise ValueError("Unexpected roof assignment on " + label)
        area = sum(ob.data.polygons[i].area for i in faces)
        result.append(dict(label=label, source=source, slot=old, finish=finish,
                           faces=len(faces), area=round(area, 1)))
    rooflights(scene)
    Science_Rooftops.install(scene, frame)
    print("Verified academic roofs", len(result), sum(r["faces"] for r in result), flush=True)
    return dict(finishes={k: dict(rgb=c, roughness=r, pitch=p, length=l)
                          for k, (c, r, p, l) in FINISHES.items()}, roofs=result)


def stage():
    source = Path(bpy.data.filepath).resolve()
    if source.parent != MANIFEST.parents[3] / "Blender" or source.stem not in {
            "UBC_Phase2_v071" + suffix for suffix in ("", "_Ultra", "_Weather")}:
        raise ValueError("Select a v071 master")
    dest = source.with_name(source.stem + "_StagedRoofs.blend")
    if dest.exists():
        raise FileExistsError(dest)
    with source.open("rb") as stream:
        print("Source SHA256", hashlib.file_digest(stream, "sha256").hexdigest(), flush=True)
    data = apply(bpy.context.scene)
    bpy.context.view_layer.update()
    if "FINISHED" not in bpy.ops.wm.save_as_mainfile(
            filepath=str(dest), copy=True, compress=True, relative_remap=False):
        raise RuntimeError("Unable to save " + str(dest))
    if "--roof-manifest" in sys.argv:
        import Passage_Export
        export = Passage_Export.export([bpy.context.scene.objects[LIGHTS]], TRIM,
                                       MANIFEST.with_name("LibraryRooflights.json"))
        print("Library rooflights", export, flush=True)
        Science_Rooftops.export(bpy.context.scene, MANIFEST.parent)
        MANIFEST.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf8")
    print("Staged roofs", dest, flush=True)


if __name__ == "__main__" and "--stage-roofs" in sys.argv:
    stage()
