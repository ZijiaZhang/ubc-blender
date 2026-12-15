"""Orchard Commons lawn bleachers, in Garden metres.

DP13034 L1.2 and L2.0 give the three main levels. Fit the lower ends to
the existing SEC_005_010 terrain. Photos inform finishes and circulation.
Only replace the four local v071 meshes, never the shared terrain library.
"""
import hashlib
import json
import sys
from pathlib import Path

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))
import Garden_Materials as gm
import Passage_Export
from Maquette import Form
from Orchard_Terraces import MATERIALS, SLAB, EDGE, CEDAR, METAL, PREFIX, block

NAME = PREFIX + "Braeburn landing"
OLD = [PREFIX + label for label in ("Quadrangle route 5", "Social stair",
                                     "Tubular rails", "Lower cedar terrace")]
ROOT = HERE.parent
TARGET = ROOT / "Godot/World/Street/BraeburnLanding.json"
MASK = ROOT / "Godot/World/Street/BraeburnGrade.json"
FRAME = "EPSG 32610 · Garden frame"
STAMP = "orchard_bleachers_l20"
# The upper deck meets the south glass. All stationing follows the Garden Y axis.
TOE, CROSS, UPPER, LIP, WALL = -727.23, -724.04, -719.08, -714.58, -712.81
MID, HIGH = 87.80, 90.50
WEST, EAST = -250.72, -225.10
CENTRE = (-237., -720., 88.)


def old_meshes(scene):
    items = [scene.objects[name] for name in OLD]
    if [len(ob.data.polygons) for ob in items] != [784, 1548, 219, 1776]:
        raise ValueError("Unexpected Orchard stair geometry")
    if any(ob.library or ob.parent != scene.objects[FRAME] or len(ob.users_collection) != 1
           or ob.users_collection[0].library for ob in items):
        raise ValueError("Expected locally editable Orchard collections")
    return items


def capture(scene):
    """Identify the original UE packed triangles. Lower cedar is a separate actor."""
    objects = old_meshes(scene)
    points = [[round(k, 5) for k in ob.matrix_world @ v.co]
              for ob in objects[:3] for v in ob.data.vertices]
    return dict(space="blender_world_m", route=points)


def write_mask(scene):
    data = capture(scene)
    MASK.write_text(json.dumps(data, separators=(",", ":"))+"\n", encoding="utf8")
    print("Original walkway vertices", len(data["route"]), flush=True)


def course(f, left, right, front, back, bottom, top, key=SLAB, bevel=.012):
    """Three planar arrises, with a small chamfer on the exposed nose."""
    e = bevel
    section = [(front, bottom), (back, bottom), (back, top),
               (front+e, top), (front, top-e)]
    vertices = [(x, y, z) for x in (left, right) for y, z in section]
    faces = [(i, (i+1) % 5, (i+1) % 5 + 5, i+5) for i in range(5)]
    f.add(vertices, faces + [(4, 3, 2, 1, 0), (5, 6, 7, 8, 9)], key)


def pavement(f, a, b, y, end, z, rows):
    """Shallow stone joints over a sealed support slab."""
    cols = max(1, round((b-a)/1.22))
    dx, dy = (b-a)/cols, (end-y)/rows
    block(f, a, b, y, end, 85.32, z-.054, EDGE)
    for i in range(cols):
        for j in range(rows):
            x, v = a+i*dx, y+j*dy
            course(f, x+.002, x+dx-.002, v+.002, v+dy-.002, z-.054, z, bevel=.003)


def seats(f, a, b, y, end, level, count):
    # Continuous precast riser, a recessed shadow line and individual cedar
    # boards. Keep the final bearing surface flush with the next landing.
    bays = round((b-a)/2.4)
    w, d = (b-a)/bays, (end-y)/count
    for j in range(count):
        v, z = y+d*j, level-.45*(count-j-1)
        course(f, a, b, v+.019, v+d, 85.37, z-.062, SLAB)
        block(f, a+.01, b-.01, v+.033, v+d-.008, z-.062, z-.045, EDGE)
        for k in range(bays):
            left, right = a+w*k+.004, a+w*(k+1)-.004
            for n in range(5):
                p = v+n*.095
                course(f, left, right, p, p+.089, z-.045, z, CEDAR, .005)
            course(f, left, right, v+.477, v+d-.003, z-.045, z, SLAB, .004)


def pipe(f, a, b, r=.024):
    f.stem(a, b, r, r, METAL, 12)


def rail(f, start, end, n, guard=False):
    """Sloped handrail with returned ends and drilled base plates."""
    a, b = Vector(start), Vector(end)
    up = Vector((0, 0, 1))
    h = 1.06 if guard else .934
    p, q = a+up*h, b+up*h
    axis = (b-a).xy.normalized().to_3d()
    extension = .016 if guard else .205
    pipe(f, p-axis*extension, p, .026)
    pipe(f, p, q, .026)
    pipe(f, q, q+axis*extension, .026)
    if guard:
        for z in (.31, .56, .81):
            pipe(f, a+up*z, b+up*z, .011)
    else:
        for pt in (p-axis*extension, q+axis*extension):
            pipe(f, pt, pt-up*.128, .026)
    for i in range(n+1):
        point = a.lerp(b, i/n)
        pipe(f, point-up*.012, point+up*h, .021)
        pipe(f, point, point+up*.016, .059)


def flight(f, a, b, y, last, z, top, count):
    stride, rise = (last-y)/(count-1), (top-z)/count
    for i in range(count-1):
        u, t = y+stride*i, z+rise*(i+1)
        course(f, a, b, u, u+stride, 85.36, t)
        block(f, a+.047, b-.047, u+.038, u+.069, t, t+.003, EDGE)
    for x in (a+.112, b-.112):
        # Choose stations at the same position in every fourth tread.
        n = (count-1)//(2 if count==11 else 3)
        rail(f, (x, y+stride*.25, z+rise), (x, last+stride*.25, top), n)


def cheek(f, a, b, y, end, z, top):
    # Retaining wall on the outside of the bleachers, rising with the run.
    points = [(a,y,85.20), (b,y,85.20), (b,end,85.20), (a,end,85.20),
              (a,y,z), (b,y,z), (b,end,top), (a,end,top)]
    f.add(points, [(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)], SLAB)


def geometry():
    f = Form()
    # Front seats, the two flanking flights and the broad central stage.
    seats(f, WEST+2.16, EAST-2.16, TOE, CROSS, MID, 4)
    flight(f, WEST, WEST+2.16, TOE, CROSS, 86.078, MID, 11)
    flight(f, EAST-2.16, EAST, TOE, CROSS, 86.054, MID, 11)
    pavement(f, WEST, EAST, CROSS, UPPER, MID, 6)
    # Second set up to the first occupied floor above the lawn.
    seats(f, WEST+2.16, EAST-2.16, UPPER, LIP, HIGH, 6)
    for left in (WEST, EAST-2.16):
        flight(f, left, left+2.16, UPPER, LIP, MID, HIGH, 16)
    for a, b in ((WEST-.19,WEST),(EAST,EAST+.19)):
        cheek(f, a,b, TOE,CROSS, 86.37,MID+.15)
        stop = UPPER if a < WEST else -721.04
        block(f, a,b, CROSS,stop, 85.20,MID+.15, SLAB)
        cheek(f, a,b, UPPER,LIP, MID+.33,HIGH+.15)
        rail(f, ((a+b)/2,CROSS+.03,MID+.15), ((a+b)/2,stop-.03,MID+.15), 4, True)
    block(f, EAST,EAST+.19, -721.04,UPPER, 85.20,MID, SLAB)
    # Window sill, thin drainage strip and continuous paving beside the glass.
    pavement(f, WEST-.19, EAST+.19, LIP,WALL,HIGH, 2)
    block(f, WEST-.19,EAST+.19, WALL-.152,WALL+.035,HIGH,HIGH+.058, EDGE)
    for i in range(3):
        y = WALL-.17-.02*i
        block(f, WEST,EAST, y-.009,y, HIGH,HIGH+.003, METAL)
    rail(f, (WEST-.095,LIP,HIGH), (WEST-.095,WALL-.154,HIGH), 2, True)
    # Turn the east end towards the existing lift. A low concrete parapet
    # separates its landing from the kitchen service level below.
    inside, corner, east = EAST+.19, -221.82, -218.56
    y0, y1 = -720.86, -716.08
    low = 89.60
    pavement(f, inside,east, LIP,WALL,HIGH, 2)
    block(f, inside,east, WALL-.152,WALL+.035,HIGH,HIGH+.058, EDGE)
    pavement(f, corner,east, y0,y1,low, 5)
    flight(f, inside,east, y1,LIP,low,HIGH, 6)
    pavement(f, inside,corner, UPPER,y1,low, 4)
    # One return at the end of the stage. Keep the lower flight open at
    # its foot and connect it directly to the middle platform.
    for i in range(10):
        dx = (corner-inside)/10
        x = inside+dx*i
        course(f, x,x+dx, y0,UPPER, 85.32,MID+(low-MID)*(i+1)/11)
    for y in (y0+.108, UPPER-.108):
        rail(f, (inside+.074,y,MID+(low-MID)/11), (corner+.074,y,low), 5)
    block(f, inside,corner, y0-.18,y0, 85.2,low+.06, SLAB)
    rail(f, (inside+.02,y0-.09,low+.06), (corner-.02,y0-.09,low+.06), 3, True)
    rail(f, (east-.074,y0,low), (east-.074,y1,low), 4, True)
    rail(f, (east-.074,LIP,HIGH), (east-.074,WALL-.154,HIGH), 2, True)
    return f


def create(collection, frame):
    obj = gm.asset(collection, NAME, geometry(), origin=CENTRE)
    obj.parent = frame
    obj[STAMP] = True
    obj["collider"] = "mesh"
    obj["source"] = "UBC DP13034 L1.2, L2.0. Garden fit to lawn, glazing and lift. Estimated treads."
    return obj


def apply(scene, export=False):
    """Install on a loaded v071 scene. Retain the archived export as a fallback."""
    existing = scene.objects.get(NAME)
    if existing:
        if not existing.get(STAMP) or any(scene.objects.get(key) for key in OLD):
            raise ValueError("Inspect existing stair installation")
        return "already installed"
    old = old_meshes(scene)
    if export:
        write_mask(scene)
    host = old[1]
    for key in MATERIALS:
        gm.materials[key] = host.data.materials[key]
        gm.meters[key] = 1.84 if key == CEDAR else 2.37
    obj = create(host.users_collection[0], host.parent)
    # Only unlink from the scene. Route 5 references an earlier mesh library.
    for ob in old:
        ob.users_collection[0].objects.unlink(ob)
    bpy.context.view_layer.update()
    if export:
        return Passage_Export.export([obj], MATERIALS, TARGET)
    return "installed"


def export(scene, path=TARGET):
    return Passage_Export.export([scene.objects[NAME]], MATERIALS, path)


def check(scene):
    """Check both runs, the central stage, sill and clear width of the lift link."""
    inv = scene.objects[FRAME].matrix_world.inverted()
    def surface(name):
        ob = scene.objects[name]
        mx = inv @ ob.matrix_world
        ignore = ob.data.materials.find(METAL) if name == NAME else -1
        return BVHTree.FromPolygons([mx @ v.co for v in ob.data.vertices],
                                    [tuple(p.vertices) for p in ob.data.polygons
                                     if p.material_index != ignore])
    deck = surface(NAME)
    ground = surface("ENV_SEC_005_010_Ground")

    def cast(tree, x, y):
        hit = tree.ray_cast((x,y,94.), (0.,0.,-1.), 12.)[0]
        if hit is None:
            raise ValueError(("Missing surface", x, y))
        return hit.z

    worst = (100.,)
    samples = 0
    for i in range(256):
        x = WEST+.051+i*.1
        for j in range(144):
            y = TOE+.051+j*.1
            actual = cast(deck,x,y)
            clearance = actual-cast(ground,x,y)
            worst = min(worst,(clearance,x,y))
            samples += 1
            if clearance < .025:
                raise ValueError(("Insufficient cover", worst))
            if y > LIP+.20 and y < WALL-.25 and not HIGH-.055 < actual < HIGH+.001:
                raise ValueError(("Upper landing",x,y,actual))
            if CROSS+.35 < y < UPPER-.25 and not MID-.055 < actual < MID+.001:
                raise ValueError(("Stage",x,y,actual))
    for x in (WEST+1., EAST-1.):
        z = [cast(deck, x, TOE-.05+j*.025) if j>=3 else cast(ground, x, TOE-.05)
             for j in range(551)]
        if max(abs(a-b) for a,b in zip(z,z[1:])) > .20:
            raise ValueError(("Excessive side step", x))
    print("Verified platform points",samples,"minimum cover",worst,flush=True)


def stage():
    import tempfile
    import numpy as np
    src = Path(bpy.data.filepath).resolve()
    if src.parent != ROOT/"Blender" or src.name not in {
            "UBC_Phase2_v071"+suffix+".blend" for suffix in ("", "_Ultra", "_Weather")}:
        raise ValueError("Expected v071 Base, Weather or Ultra")
    dest = src.with_name(src.stem+"_StagedLanding.blend")
    if dest.exists():
        raise FileExistsError(dest)
    with src.open("rb") as stream:
        print("Source SHA256", hashlib.file_digest(stream,"sha256").hexdigest(), flush=True)
    scene = bpy.context.scene
    prior = json.loads(MASK.read_bytes())
    if not np.allclose(prior["route"], capture(scene)["route"], atol=.0002, rtol=0):
        raise ValueError("Original Orchard geometry has changed")
    apply(scene)
    check(scene)
    with tempfile.TemporaryDirectory() as folder:
        output = Path(folder)/TARGET.name
        Passage_Export.export([scene.objects[NAME]], MATERIALS, output)
        a,b = (json.loads(p.read_bytes()) for p in (output,TARGET))
        if (a["triangles"] != b["triangles"] or a["materials"] != b["materials"]
                or not np.allclose(a["vertices"], b["vertices"], atol=.0002, rtol=0)):
            raise ValueError("Landing does not match Blender export")
    result = bpy.ops.wm.save_as_mainfile(filepath=str(dest),copy=True,relative_remap=False,compress=True)
    if "FINISHED" not in result:
        raise RuntimeError("Failed to stage landing")
    print("Staged landing", dest, flush=True)


if __name__ == "__main__":
    if "--stage-landing" in sys.argv:
        stage()
    elif "--export-landing" in sys.argv:
        print(apply(bpy.context.scene, export=True))
        check(bpy.context.scene)
