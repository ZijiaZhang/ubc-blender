"""Bookstore London planes, dogwood beds and worn lawn margins.

Use over v019. Preserve the inherited scatter, pedestrian collision and
tree register. See Documentation/Research/LandscapeStudies_Boulevard.md.
"""
import json
from math import cos, sin, tau
from random import Random

import bpy
import numpy as np
from mathutils import Vector
from Campus_Access import Grade, camera, group
import Garden_Materials as gm
from LandscapeStudies_Engineering import Understory
import LandscapeStudies_SouthernRoots as roots
from Mall_North import _mesh
from Maquette import Form

MODULE = "BoulevardBeds"
VIEWS = ("PlaneWalk","DogwoodEdge")
SCANS = roots.SCANS
UP = Vector((0,0,1))
PLANES = (1114,1115)
DOGWOODS = (1105,1106,1107,1108,1109,12855,12856)
# Inset UBCV soft landscape bounding boxes. Surface classification on the
# evaluated ground clips the dogwood beds against their irregular returns.
AREAS = {
    2545: (57.35,-297.92,67.88,-292.96),
    2562: (74.43,-297.92,87.39,-292.69),
    2478: (95.6,-349.68,101.53,-337.34),
    2508: (51.90,-308.39,64.93,-303.66),
}


def anchors(scene, report):
    """Verify the same tree, position and species across the central tile seam."""
    trees = {int(o["tree_id"]):o for o in scene.objects
             if str(o.get("tree_id","")).isdigit() and int(o["tree_id"]) in PLANES+DOGWOODS}
    assert set(trees)==set(PLANES+DOGWOODS)
    source = roots.BASE/"Exports/Central"
    geo = json.loads((roots.BASE/"References/GIS/ubcv_campus_trees.geojson").read_text(encoding="utf8"))
    records = {f["properties"]["OBJECTID"]:f["properties"] for f in geo["features"]}
    data = json.loads((source/"v014/Ground/index.json").read_text(encoding="utf8"))["trees"]
    axes = np.array([[1.,0,0,0],[0,0,1.,0],[0,-1.,0,0],[0,0,0,1.]])
    packed = {k:np.asarray(v).reshape(-1,3,4) for k,v in data.items()}
    core = source/"v005/Trees"
    with (core/"plants.bin").open("rb") as handle:
        for item in json.loads((core/"plants.json").read_text(encoding="utf8")):
            if item["kind"] != "tree":
                continue
            offset,length = item["transform"]
            handle.seek(offset)
            poses = np.frombuffer(handle.read(length),"<f4").reshape(-1,3,4)
            key = item["name"]
            packed[key] = np.concatenate((packed[key],poses)) if key in packed else poses
    for uid,obj in trees.items():
        taxon = "Platanus x hispanica" if uid in PLANES else "Cornus mas"
        assert obj["taxa"]==records[uid]["TAXA"]==taxon
        pose = (axes@np.asarray(obj.matrix_world)@axes.T)[:3]
        error = np.max(np.abs(packed[obj.data.name]-pose),axis=(1,2))
        assert sum(error<.0002)==1,uid
        report["pose_drift_max"] = max(report["pose_drift_max"],float(error.min()))
    return trees,records


def flakes(tree, bvh, flecks, rng, report):
    """Pale scales from shedding London plane bark. Check both trunk LODs."""
    m = tree.matrix_world
    basis = m.to_3x3()
    tint = [(.155,.135,.083),(.238,.211,.148),(.096,.089,.061),(.194,.194,.102)]
    for _ in range(43):
        a = rng.uniform(0,tau)
        h = rng.uniform(.06,1.45)
        pigment = rng.choice(tint)
        for j in range(rng.randint(3,6)):
            angle = a+rng.gauss(0,.092)
            d = Vector((cos(angle),sin(angle),0))
            p = d*2.1+UP*(h+.071*j)
            a1,n1,_,_ = bvh[0].ray_cast(p,-d,2.49)
            a2,n2,_,_ = bvh[1].ray_cast(p,-d,2.49)
            if a1 is None or a2 is None or n1.dot(n2)<.93 or n1.dot(d)<.6:
                continue
            drift = (basis@(a1-a2)).length
            if drift>.0026:
                continue
            normal = (basis.inverted().transposed()@(n1+n2)).normalized()
            u = UP.cross(normal).normalized()
            v = normal.cross(u)
            flecks.lump(m@a1.lerp(a2,.5),u*rng.uniform(.015,.043),v*rng.uniform(.018,.066),
                        normal,rng.uniform(.0028,.006),pigment,rng)
            report["bark_flecks"] += 1
            report["max_bark_offset_m"] = max(report["max_bark_offset_m"],drift)


def margin(col,frame,ground,trees,oid,report):
    """Short, dry edge grass and ground-level sedge beneath established shrubs."""
    grass = oid in (2545,2562)
    cover = Understory(201904+oid)
    rng = cover.rng
    chips = roots.Flecks()
    x0,y0,x1,y1 = AREAS[oid]
    matrix = frame.matrix_world.copy()
    occupied = []
    for _ in range(2040 if grass else 1470):
        x,y = rng.uniform(x0,x1),rng.uniform(y0,y1)
        gap = min(x-x0,x1-x,y-y0,y1-y)
        # Keep the two mown rectangles open. Put tall growth at the fringes.
        if grass and gap > rng.uniform(.15,.79):
            continue
        if not grass and gap > .93 and rng.random()<.82:
            continue
        if any((x-u)**2+(y-v)**2<(.095 if grass else .183)**2 for u,v in occupied):
            continue
        pt = matrix@Vector((x,y,0))
        if any((t.matrix_world.translation.xy-pt.xy).length<(.86 if grass else .21)
               for t in trees.values()):
            continue
        z,kind,slope = ground.hit(pt.x,pt.y)
        if kind != (5 if grass else 6) or slope<.88:
            continue
        if not grass and any(ground.hit(pt.x+u,pt.y+v)[1]!=6
                             for u,v in ((0,.15),(.15,0),(0,-.15),(-.15,0))):
            continue
        occupied.append((x,y))
        pt.z = z
        h = rng.uniform(.039,.089) if grass else rng.uniform(.078,.218)
        dry = .186+.134*sin(1.86*x+.67*y)+.081*cos(2.36*y)
        cover.sedge(pt-UP*.009,h,dry)
        for j in range(1 if grass else 5):
            a = rng.uniform(0,tau)
            d = Vector((cos(a),sin(a),0))
            base = pt+d*rng.uniform(.014,.106)
            z2,k2,n = ground.hit(base.x,base.y)
            if k2!=kind or n<.91:
                continue
            base.z = z2
            tint = rng.choice([(.049,.021,.007),(.128,.072,.027),(.215,.151,.067),(.075,.048,.029)])
            chips.lump(base,d*rng.uniform(.017,.047),UP.cross(d)*rng.uniform(.003,.016),
                       UP,rng.uniform(.004,.012),tint,rng)
            report["chips"] += 1
    assert occupied
    obj = _mesh(col,None,"Bookstore fringe",np.asarray(cover.points),np.asarray(cover.faces,"i"),
                "Wells | Summer foliage",{"Patina":np.asarray(cover.color)})
    obj.name = obj.data.name = f"Boulevard | Margin {oid}"
    obj["ground_source"] = f"UBCV landscape_soft {oid}, TIN class {5 if grass else 6}"
    chips.finish(col,f"Boulevard | Windblown mulch {oid}",obj.location)
    report["fringes"][str(oid)] = dict(clumps=len(occupied),blades=cover.blades)


def build(scene):
    frame = scene.objects["EPSG 32610 · Garden frame"]
    report = dict(cameras=list(VIEWS),tree_ids=[*PLANES,*DOGWOODS],pose_drift_max=0.,
                  leaves=0,chips=0,bark_flecks=0,max_bark_offset_m=0.,fringes={})
    trees,records = anchors(scene,report)
    grade = Grade(scene)
    col = group(scene,"115 | University Boulevard · Dogwoods and London planes",MODULE)
    col["source"] = "UBCV landscape_soft 2545,2562,2478,2508 and campus_trees"
    gm.materials[roots.FLECK] = bpy.data.materials[roots.FLECK]
    gm.meters[roots.FLECK] = 1.
    gm.materials["Garden | Earth"] = bpy.data.materials["Garden | Earth"]
    gm.meters["Garden | Earth"] = 1.43
    bvh = roots.trunks(bpy.data.meshes[roots.PROXY])
    for uid in PLANES:
        tree = trees[uid]
        assert tree.data.name==roots.PROXY
        p = tree.matrix_world.translation.copy()
        z,m,_ = grade.hit(p.x,p.y)
        # Both models retain the original survey altitude. The evaluated lawn
        # is 10 mm above one anchor and 37 mm below the other. The centre of
        # the soil collar rises to the higher surface, all other rings drape.
        report.setdefault("tree_minus_tin_m",{})[str(uid)] = p.z-z
        assert m==5 and abs(p.z-z)<.045,(uid,m,p.z,z)
        p.z = max(z,p.z)
        rng = Random(202012+uid)
        earth,detail = Form(),roots.Flecks()
        roots.soil(earth,detail,p,float(records[uid]["DBH"]),grade,rng,report)
        flakes(tree,bvh,detail,rng,report)
        soil = gm.asset(col,f"Boulevard | Scuffed soil {uid}",earth,origin=p)
        for poly in soil.data.polygons:
            poly.use_smooth = True
        detail.finish(col,f"Boulevard | Windblown bark flakes {uid}",p)
    for oid in AREAS:
        margin(col,frame,grade,trees,oid,report)
    for name,x,y,aim,lens in (
            (VIEWS[0],69.3,-295.1,(62.51,-297.47,88.64),23.85),
            (VIEWS[1],102.78,-343.1,(98.17,-339.18,88.64),22.84)):
        z,m,_ = grade.hit(*(frame.matrix_world@Vector((x,y,0))).xy)
        assert m==17 and name not in scene.objects
        camera(col,name,(x,y,z+1.64),aim,lens).parent = frame
    bpy.context.view_layer.update()
    meshes = [o.data for o in col.objects if o.type=="MESH"]
    assert all(not m.validate() for m in meshes)
    report["meshes"] = len(meshes)
    report["triangles"] = sum(len(m.loop_triangles) for m in meshes)
    return report
