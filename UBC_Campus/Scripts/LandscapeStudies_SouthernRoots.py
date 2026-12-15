"""Ground and bark relief for the Main Mall oaks from Stores to Agronomy.

The tree register uses UBC OBJECTID, not TREEID. Keep existing trees, ground,
collision and grass emitters intact. See Documentation/Research/LandscapeStudies_Oaks.md.
"""
import csv
import json
import math
from pathlib import Path
from random import Random

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from Campus_Access import Grade, camera, group
import Garden_Materials as gm
from Maquette import Form


BASE = Path(__file__).resolve().parents[1]
TAG = "SouthernRoots"
PROXY = "UBC_Garden_jacaranda_tree_LOD1"
SCANS = {"Garden | Earth": ("Ground/yellow_flower_mulch_Diffuse.jpg", [.49, .55, .55])}
UP = Vector((0, 0, 1))
FLECK = "Southern | Flaked bark and windfall"


def survey(scene, inverse, grade):
    """Cross-check identities and full runtime transforms before any modelling."""
    with (BASE / "Documentation/Tree_Inventory.csv").open(encoding="utf-8-sig") as handle:
        catalog = {r["source_id"]: r for r in csv.DictReader(handle)}
    raw = json.loads((BASE / "References/GIS/ubcv_campus_trees.geojson").read_text(encoding="utf8"))
    trees = {str(f["properties"]["OBJECTID"]): f["properties"] for f in raw["features"]}
    street = json.loads((BASE / "Exports/Central/v014/Ground/index.json").read_text(encoding="utf8"))
    packed = np.asarray(street["trees"][PROXY]).reshape(-1, 3, 4)
    axes = np.array([[1.,0,0,0],[0,0,1.,0],[0,-1.,0,0],[0,0,0,1.]])
    rows = {}
    for ob in scene.objects:
        if "tree_id" not in ob or ob.get("taxa") not in ("Quercus rubra", "Quercus palustris"):
            continue
        anchor = ob.matrix_world.translation.copy()
        u, v, _ = inverse @ anchor
        if not (-96 < u < -61 and -811 < v < -550):
            continue
        uid = str(ob["tree_id"])
        row = catalog[uid]
        plant = trees[uid]
        assert uid not in rows and plant["TAXA"] == row["taxa"] == ob["taxa"]
        assert ob.data.name == PROXY, uid
        z, surface, normal = grade.hit(anchor.x, anchor.y)
        assert surface == 5 and normal > .90, uid
        delta = math.dist((float(row["x"]), float(row["y"])), anchor.xy)
        pose = (axes @ np.asarray(ob.matrix_world) @ axes.T)[:3]
        errors = np.max(np.abs(packed - pose), axis=(1, 2))
        assert sum(errors < .0002) == 1, uid
        assert max(delta, abs(anchor.z - z)) < .0002, uid
        rows[uid] = (ob, float(plant["DBH"]), v, delta, abs(anchor.z - z), float(min(errors)))
    assert len(rows) == 32 and "954" in rows
    return rows


def trunks(mesh):
    """Local BVHs for the low trunk in the original and reduced street asset."""
    mesh.calc_loop_triangles()
    xyz = np.empty((len(mesh.vertices), 3), "f")
    mesh.vertices.foreach_get("co", xyz.ravel())
    slots = np.empty(len(mesh.loop_triangles), "i")
    mesh.loop_triangles.foreach_get("material_index", slots)
    tri = np.empty((len(slots), 3), "i")
    mesh.loop_triangles.foreach_get("vertices", tri.ravel())
    tri = tri[slots == mesh.materials.find("jacaranda_tree_trunk")]
    tri = tri[(xyz[tri, 2].min(axis=1) < 1.8)]
    ids, remap = np.unique(tri, return_inverse=True)
    full = BVHTree.FromPolygons(xyz[ids].tolist(), remap.reshape(-1,3).tolist(), all_triangles=True)
    folder = BASE / "Exports/Central/v005/Trees"
    models = json.loads((folder / "plants.json").read_text(encoding="utf8"))
    model, = (r for r in models if r["name"] == PROXY)
    body, = (r for r in model["surfaces"] if r["material"]["texture"] == "jacaranda_tree_trunk_diff.png")
    with (folder / "plants.bin").open("rb") as handle:
        def read(key, kind):
            pos, length = body[key]
            handle.seek(pos)
            return np.frombuffer(handle.read(length), dtype=kind).reshape(-1,3)
        pts = read("vertices", "<f4")[:, [0,2,1]] * [1.,-1.,1.]
        faces = read("indices", "<i4")[:, [0,2,1]]
    reduced = BVHTree.FromPolygons(pts.tolist(), faces.tolist(), all_triangles=True)
    return full, reduced


def pigment():
    material, bs = gm.basic(FLECK, (1.,1.,1.), .87, title=FLECK)
    attr = material.node_tree.nodes.new("ShaderNodeVertexColor")
    attr.layer_name = "Patina"
    attr.location = (-340,320)
    material.node_tree.links.new(attr.outputs["Color"], bs.inputs["Base Color"])
    bs.inputs["Specular IOR Level"].default_value = .19
    gm.materials["Garden | Earth"] = bpy.data.materials["Garden | Earth"]
    gm.meters["Garden | Earth"] = 1.43


class Flecks(Form):
    """One point colour stream shared between Cycles and StreetFinish."""
    def __init__(self):
        super().__init__()
        self.rgb = []

    def paint(self, points, triangles, color, weights):
        assert len(points) == len(weights)
        self.add(points, triangles, FLECK)
        r,g,b = color
        self.rgb.extend((r*shade, g*shade, b*shade, 1.) for shade in weights)

    def lump(self, centre, u, v, normal, raise_m, tint, rng):
        # Sink the rim into the supporting surface. The offset apex gives an
        # irregular cross section on both the bark and the mineral fragments.
        rim = []
        for i in range(6):
            a = i*math.tau/6 + rng.uniform(-.17, .17)
            rim.append(centre+(u*math.cos(a)+v*math.sin(a))*rng.uniform(.66, 1.18)
                       - normal*(.003+raise_m*.42))
        tip = centre+normal*raise_m+u*rng.uniform(-.24,.24)
        self.paint(rim+[tip], [(i,(i+1)%6,6) for i in range(6)], tint,
                   [rng.uniform(.45,.78) for _ in rim]+[rng.uniform(.94,1.30)])

    def dry_leaf(self, p, rng):
        # A scalloped blade, pinched midrib and lifted tip in early autumn.
        a = rng.uniform(0, math.tau)
        d = Vector((math.cos(a), math.sin(a),0))*rng.uniform(.050,.095)
        r = Vector((-d.y,d.x,0))*rng.uniform(.34,.52)
        pts = [p-d*.94]
        f = []
        shades = [.50]
        for j, width in enumerate((.53,.39,.94,.54,1.,.47,.77,.32), 1):
            k = (j-4.7)/4.7
            m = p+d*k+UP*(.005+.014*k*k)
            i = len(pts)
            pts.extend([m-r*width-UP*rng.uniform(-.003,.006),
                        m+UP*.003, m+r*width-UP*rng.uniform(-.003,.006)])
            shades.extend((rng.uniform(.49,.85),1.22,rng.uniform(.64,1.)))
            if j == 1:
                f.extend([(0,i,i+1),(0,i+1,i+2)])
            else:
                for q in (i,i+1):
                    f.extend([(q-3,q,q+1),(q-3,q+1,q-2)])
        pts.append(p+d+UP*rng.uniform(.016,.034))
        f.extend([(i,i+3,i+1),(i+1,i+3,i+2)])
        self.paint(pts, f, rng.choice([(.135,.056,.012),(.203,.122,.023),
                   (.266,.169,.042),(.164,.142,.025)]), shades+[.93])

    def finish(self, col, name, pivot):
        obj = gm.asset(col, name, self, origin=pivot)
        me = obj.data
        me.uv_layers.remove(me.uv_layers.active)
        attr = me.color_attributes.new(name="Patina", type="FLOAT_COLOR", domain="POINT")
        attr.data.foreach_set("color", np.asarray(self.rgb,"f").ravel())
        me.update()
        return obj


def crust(f, tree, bvh, rng, stats):
    """Place clustered relief only where both trunk meshes coincide."""
    pose = tree.matrix_world
    for _ in range(19):
        heading = rng.uniform(0,math.tau)
        height = rng.uniform(.16, min(1.40,1.1/tree.scale.z))
        for _ in range(rng.randint(4,10)):
            a = heading+rng.gauss(0,.066)
            d = Vector((math.cos(a),math.sin(a),0))
            eye = d*2.48+UP*max(.11,height+rng.gauss(0,.054))
            pt, n, _, _ = bvh[0].ray_cast(eye, -d, 2.74)
            if pt is None or n.dot(d) < .42:
                continue
            rp, rn, _, _ = bvh[1].ray_cast(eye,-d,2.74)
            if rp is None or n.dot(rn) < .91:
                continue
            drift = (pose.to_3x3() @ (pt-rp)).length
            if drift > .003:
                continue
            normal = (pose.to_3x3().inverted().transposed() @ (n+rn)).normalized()
            side = UP.cross(normal).normalized()
            along = normal.cross(side)
            size = rng.uniform(.008,.027)
            if height < .51 and rng.random() < .82:
                tint = rng.choice([(.046,.073,.015),(.088,.104,.024),(.065,.077,.021)])
                stretch = rng.uniform(.63,1.56)
            else:
                tint = rng.choice([(.149,.153,.093),(.099,.096,.061),(.093,.068,.039)])
                stretch = rng.uniform(1.15,2.48)
            f.lump(pose @ pt.lerp(rp,.5), side*size, along*size*stretch, normal,
                   rng.uniform(.0039,.0088), tint, rng)
            stats["bark_flecks"] += 1
            stats["max_bark_offset_m"] = max(stats["max_bark_offset_m"], drift)


def soil(earth, litter, root, dbh, grade, rng, stats):
    """Drape a feathered patch onto class 5 lawn, independent of crown size."""
    radius = min(1.94,.89+dbh*.011)*rng.uniform(.94,1.10)
    start = rng.uniform(0,math.tau)
    rings = (.13,.33,.53,.73,.85,.94,1.)
    n = 48
    vertices = [root+UP*.028]
    faces = []
    for i in range(n):
        a = start + i*math.tau/n
        d = Vector((math.cos(a),math.sin(a),0))
        r = radius*(1.+.11*math.cos(3*a+start)+.082*math.sin(5*a-start)
                    +.048*math.sin(9*a+start)+rng.uniform(-.07,.07))
        # Check the whole radius, including the turf clearance at the edge.
        while r > .33:
            pts = [root+d*r*t for t in (*rings,1.+.16/r)]
            hits = [grade.hit(p.x,p.y) for p in pts]
            if all(m == 5 and slope > .91 for _,m,slope in hits):
                break
            r -= .075
        assert r > .33, tuple(root)
        for t,p,(z,_,_) in zip(rings,pts,hits):
            lip = .030*(1.-t**4) + rng.uniform(-.004,.004)
            p.z = z+(lip if t < 1 else -.0035)
            vertices.append(p)
        u = 1+i*len(rings)
        v = 1+((i+1)%n)*len(rings)
        faces.append((0,u,v))
        for j in range(len(rings)-1):
            faces.extend([(u+j,u+j+1,v+j+1),(u+j,v+j+1,v+j)])
    earth.add(vertices,faces,"Garden | Earth")
    bvh = BVHTree.FromPolygons(vertices,faces,all_triangles=True)
    for i in range(102):
        a = rng.uniform(0,math.tau)
        d = Vector((math.cos(a),math.sin(a),0))
        p = root+d*radius*rng.uniform(.46,1.23)
        z,m,slope = grade.hit(p.x,p.y)
        if m != 5 or slope < .91 or grade.hit(*(p+.21*d).xy)[1] != 5:
            continue
        cap = bvh.ray_cast(p+UP,-UP,2.)[0]
        p.z = max(z,cap.z) if cap else z
        if i < 16:
            litter.dry_leaf(p,rng)
            stats["leaves"] += 1
        else:
            span = rng.uniform(.007,.035)
            litter.lump(p,d*span,UP.cross(d)*rng.uniform(.004,.013),UP,
                        rng.uniform(.004,.016),rng.choice([(.104,.078,.048),(.161,.128,.083),
                        (.084,.047,.021),(.21,.165,.104)]),rng)
            stats["chips"] += 1


def build(scene):
    frame = scene.objects["EPSG 32610 · Garden frame"].matrix_world.copy()
    grade = Grade(scene)
    trees = survey(scene,frame.inverted(),grade)
    bvh = trunks(bpy.data.meshes[PROXY])
    col = group(scene,"90 | Main Mall · Southern oak roots",TAG)
    col["source"] = "UBCV campus_trees OBJECTID, survey F02/F09, UFOR 401 Main Mall Tree Inventory"
    col["treelist"] = ",".join(sorted(trees,key=int))
    pigment()
    stats = dict(trees=len(trees), leaves=0, chips=0, bark_flecks=0, max_bark_offset_m=0.,
                 max_inventory_xy_m=max(r[3] for r in trees.values()),
                 max_root_z_m=max(r[4] for r in trees.values()),
                 max_godot_transform_error=max(r[5] for r in trees.values()),
                 camera="RootGarden", tree_ids=col["treelist"])
    batches = {}
    for uid,(tree,dbh,v,*_) in sorted(trees.items(),key=lambda item:int(item[0])):
        rng = Random(20261213+int(uid))
        name = int((-v-550)//36)
        if name not in batches:
            batches[name] = Form(), Flecks()
        earth, details = batches[name]
        soil(earth,details,tree.matrix_world.translation.copy(),dbh,grade,rng,stats)
        crust(details,tree,bvh,rng,stats)
    for key,(earth, details) in sorted(batches.items()):
        pivot = np.mean(np.asarray(earth.v),axis=0)
        ob = gm.asset(col,f"SouthernRoots | Scuffed soil {key:02}",earth,origin=pivot)
        for poly in ob.data.polygons:
            poly.use_smooth = True
        # Existing Windblown export convention limits millimetre features to 30 m.
        details.finish(col,f"SouthernRoots | Windblown leaves and lichens {key:02}",pivot)
    eye = frame @ Vector((-65.98,-683.47,0.))
    z,m,_ = grade.hit(eye.x,eye.y)
    assert m == 17 and "RootGarden" not in scene.objects
    eye.z = z+1.646
    target = trees["954"][0].matrix_world.translation+UP*.396
    cam = camera(col,"RootGarden",eye,target,23.5)
    cam["source"] = "Inspection view near F09, UBC tree OBJECTID 954"
    bpy.context.view_layer.update()
    meshes = [ob.data for ob in col.objects if ob.type == "MESH"]
    assert all(not me.validate() for me in meshes)
    stats["triangles"] = sum(len(me.loop_triangles) for me in meshes)
    stats["meshes"] = len(meshes)
    return stats
