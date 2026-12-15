"""Orchard north lawn, lower cedar seats and cross-landing, Garden metres.

GradeWest records two seat groups separated by a walk. The older stair is
the upper group. Its toe is 86.451 m and its head is at 87.851 m. There is
no room for a second tall flight between that head and the east-west path.
The lower group fits the 86.00–86.17 m ground beside the lawn. Dimensions
are design estimates registered to the existing model and terrain.
"""
from pathlib import Path
import sys

import bpy

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))
import Garden_Materials as gm
from Maquette import Form

PREFIX = "Orchard landscape | "
HOST = PREFIX + "Social stair"
NAME = PREFIX + "Lower cedar terrace"
SLAB, EDGE = "CHAN | Paving", "CHAN | Granite"
CEDAR, METAL = "Garden | Cedar", "Garden | Aluminium"
# Linear colours for the untextured real-time overlay. Blender reuses
# the upper stair's fully textured materials and UV scale.
MATERIALS = {
    SLAB: ((.308, .226, .149), .74, 0.),
    EDGE: ((.221, .167, .109), .68, 0.),
    CEDAR: ((.048, .025, .012), .61, 0.),
    METAL: ((.460, .490, .500), .26, .88),
}
TARGET = HERE.parent / "Godot/World/Street/OrchardTerraces.json"
LANDING = 86.451
TOE, BREAK, HEAD = -726.578, -725.684, -723.532
PIVOT = (-233.69, -725., 86.3)


def block(f, x0, x1, y0, y1, lo, hi, material):
    f.box(((x0+x1)*.5, (y0+y1)*.5, (lo+hi)*.5),
          (x1-x0, y1-y0, hi-lo), material)


def cap(f, left, right, y, z):
    """Round over the exposed long edges, retain the narrow shadow joints."""
    section = [(-.043, 0.), (.043, 0.), (.043, .039), (.038, .044),
               (-.038, .044), (-.043, .039)]
    ends = [(x, y+dy, z+dz) for x in (left, right) for dy, dz in section]
    sides = [(j, (j+1)%6, (j+1)%6+6, j+6) for j in range(6)]
    f.add(ends, sides+[tuple(reversed(range(6))), tuple(range(6, 12))], CEDAR)
    for x in (left+.069, right-.069):
        f.stem((x, y, z+.043), (x, y, z+.046), .006, .006, METAL, 8)


def bank(f, a, b, top):
    # Separate replaceable planks in three bays above a recessed granite base.
    for i in range(3):
        left, right = a+i*(b-a)/3+.006, a+(i+1)*(b-a)/3-.006
        block(f, left+.009, right-.009, TOE+.031, BREAK-.017, 85.82, top, EDGE)
        for j in range(9):
            cap(f, left, right, TOE+.064+.094*j, top)


def steps(f, a, b, foot):
    # Two intermediate treads. The third riser lands on the shared crosswalk.
    for j in range(2):
        top = foot + (LANDING-foot)*(j+1)/3
        y = TOE+j*(BREAK-TOE)*.5
        block(f, a, b, y, y+.442, 85.82, top, SLAB)
        block(f, a+.02, b-.02, y+.023, y+.062, top, top+.005, EDGE)


def geometry():
    f = Form()
    # The full-width landing finishes 8 mm short of the old first riser.
    for j in range(2):
        for i in range(13):
            x = -241.661+i*15.942/13
            y = BREAK+j*(HEAD-BREAK)*.5
            block(f, x+.003, x+15.942/13-.003, y, y+(HEAD-BREAK)*.5-.005,
                  85.82, LANDING, SLAB)
    # Existing narrow stair axes and upper handrails remain uninterrupted.
    steps(f, -241.660, -239.806, 86.133)
    bank(f, -239.795, -234.916, 86.519)
    steps(f, -234.910, -232.778, 86.116)
    bank(f, -232.766, -227.715, 86.471)
    steps(f, -227.701, -225.720, 86.024)
    return f


def apply(scene):
    """Install once, using the source module's parent and collection."""
    host = scene.objects[HOST]
    old = scene.objects.get(NAME)
    if old:
        if not old.get("orchard_lower_v1") or old.parent != host.parent:
            raise RuntimeError("Inspect existing lower terrace before replacing it")
        return {"terrace": "already installed"}
    if not host.parent or not host.parent.name.startswith("EPSG 32610 · Garden frame"):
        raise RuntimeError("Expected the upper Orchard stair in the Garden frame")
    for key in MATERIALS:
        gm.materials[key] = host.data.materials[key]
        gm.meters[key] = 1.84 if key == CEDAR else 2.37
    ob = gm.asset(host.users_collection[0], NAME, geometry(), origin=PIVOT)
    ob.parent = host.parent
    ob["orchard_lower_v1"] = True
    ob["collider"] = "mesh"
    ob["source"] = "Orchard lawn 1501, upper social step axes, terrain SEC_005_010"
    return {"cedar_bays": 6, "cedar_boards": 54, "flights": 3, "crosswalk_m": round(HEAD-BREAK, 3)}


def export(scene, path=TARGET):
    from Passage_Export import export as write
    return write([scene.objects[NAME]], MATERIALS, path)


def stage():
    """Recreate the engine mesh from the Blender host without saving the scene."""
    scene = bpy.context.scene
    if not scene.objects.get(HOST):
        source = HERE.parent / "Blender/UBC_Phase2_v071_Weather.blend"
        with bpy.data.libraries.load(str(source), link=False) as (_, data):
            data.objects = [HOST]
        host = data.objects[0]
        scene.collection.objects.link(host.parent)
        scene.collection.objects.link(host)
    print(apply(scene), export(scene), flush=True)


if __name__ == "__main__" and "--export-orchard" in sys.argv:
    stage()
