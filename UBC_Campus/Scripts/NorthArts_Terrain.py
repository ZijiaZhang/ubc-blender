"""Read the v018 survey and extend Street across three northern tiles.

blender -b Blender/UBC_Phase2_v018.blend -P Scripts/NorthArts_Terrain.py -- --export
Use --verify to check existing payloads against the open Blender survey.
Without either flag, run every in-memory check without publishing files.
"""
from collections import Counter, defaultdict
import hashlib
import io
import json
from pathlib import Path
import struct
import sys
from tempfile import TemporaryDirectory
from typing import NamedTuple

import bpy
from mathutils.bvhtree import BVHTree
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import Export_South_Ground as south
import Export_Central_Grass as grass

src, key = south.src, south.key
TILES = ((3, 12), (3, 13), (6, 13))
ROOT = south.BASE
CENTRAL = ROOT / "Exports/Central"
STREET = ROOT / "Godot/World/Street"
GROUND = CENTRAL / "v019/Ground"
TURF = STREET / "NorthTurf.bin"
PRIOR = ("v006", "v014", "v016")
GRASSES = (CENTRAL/"v006/Grass/Turf.bin", STREET/"SouthTurf.bin", STREET/"ThunderbirdTurf.bin")
# Identical UBC coordinates and physical TAGIDs. Prefer the measured 8005
# over the older unmeasured dogwood. Both Douglas fir rows lack dimensions.
COINCIDENT = {"6447":"6446","8017":"8005"}


class Batch(NamedTuple):
    """The original northern survey remains the default for v019 callers."""
    name: str = "North"
    source: str = "v018"
    release: str = "v019"
    tiles: tuple = TILES
    prior: tuple = PRIOR
    grasses: tuple = GRASSES
    coincident: dict = COINCIDENT
    production: bool = False
    bare: tuple = ("VBL10230","VBL10462")


def load(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def positions(path):
    """Read actual GLB vertex positions along the old edges. Comparing only
    two Blender objects would miss stale terrain in a packed older revision."""
    raw = path.read_bytes()
    magic, version, length, size, typ = struct.unpack_from("<4sIII4s", raw)
    assert (magic, version, length, typ) == (b"glTF", 2, len(raw), b"JSON"), path
    doc = json.loads(raw[20:20+size])
    start = 28+size
    assert struct.unpack_from("<I4s", raw, start-8) == (len(raw)-start, b"BIN\0")
    rows = []
    for mesh in doc["meshes"]:
        for primitive in mesh["primitives"]:
            a = doc["accessors"][primitive["attributes"]["POSITION"]]
            v = doc["bufferViews"][a["bufferView"]]
            assert a["type"] == "VEC3" and a["componentType"] == 5126
            assert v.get("byteStride", 12) == 12
            rows.append(np.frombuffer(raw, "<f4", 3*a["count"], start+v["byteOffset"]+
                                      a.get("byteOffset", 0)).reshape(-1, 3))
    return np.concatenate(rows)


def seams(xyz, existing, batch=Batch()):
    """Godot X is east, Y is height and Z is negative north. The fitted
    pavement may contribute an extra top vertex above a shared base."""
    meshes = dict(xyz)
    for i, j in batch.tiles:
        for t in ((i-1,j),(i+1,j),(i,j-1),(i,j+1)):
            if t in existing and t not in meshes:
                meshes[t] = positions(existing[t])
    rows = []
    for t, p in sorted(meshes.items()):
        i, j = t
        for axis, adjacent, edge in ((0,(i+1,j),(i-4)*256),(2,(i,j+1),(12-j)*256)):
            if adjacent not in meshes or (t not in batch.tiles and adjacent not in batch.tiles):
                continue
            def border(a):
                return set(map(tuple, a[np.abs(a[:,axis]-edge)<.0001]))
            a,b = border(p), border(meshes[adjacent])
            shared = a & b
            offsets = [min((abs(y-h) for u,h,v in shared if x==u and z==v), default=999.)
                       for x,y,z in a ^ b]
            step = float(max(offsets, default=0.))
            if not batch.production:
                assert len(shared) > 1 and step <= .0151, (t, adjacent, step)
            rows.append(dict(pair=[key(t),key(adjacent)], matched=len(shared),
                             step_ends=len(offsets), max_step_m=step))
    if not batch.production:
        assert len(rows)==5, rows
    return rows


def turf_index(fp):
    header = fp.read(16)
    fmt, cell, count, size = struct.unpack("<4sIII",header)
    assert fmt == b"UBG5" and cell == grass.CELL == 8 and size == 48 and count > 0
    rows = {}
    offset = 16+20*count
    for _ in range(count):
        x,z,start,n,lo,hi = struct.unpack("<hhIIff",fp.read(20))
        assert (x,z) not in rows and offset == start and n>0 and lo<=hi
        rows[x,z] = (start,n,lo,hi)
        offset += n*48
    assert fp.seek(0,2) == offset
    return rows


def ground_and_grass(scene,batch=Batch()):
    dg = bpy.context.evaluated_depsgraph_get()
    rng = np.random.default_rng(grass.SEED)
    meshes, coords, cells, stats = {}, {}, {}, {}
    for i,j in batch.tiles:
        name = key((i,j))
        ob = scene.objects["ENV_"+name+"_Ground"].evaluated_get(dg)
        glb = src.Glb(name)
        xyz = glb.add(ob,"Terrain_"+name,"Ground")
        meshes[name] = glb
        coords[i,j] = xyz
        bounds = np.array([[(i-5)*256,(12-j)*256],[(i-4)*256,(13-j)*256]])
        if not batch.production:
            assert np.allclose(np.asarray(ob.matrix_world),np.eye(4))
            assert np.allclose([xyz[:,[0,2]].min(0),xyz[:,[0,2]].max(0)],bounds,atol=.001,rtol=0)
            faces = src.read(ob.data.loop_triangles,"vertices",3,"i")
            p,q,r = xyz[faces].transpose(1,0,2)
            collapsed = int((np.cross(q-p,r-p)==0).all(axis=1).sum())
        # scatter(..., south=True) selects classes 5/7 only and preserves
        # the same slope, wear, 247 mm edge taper and seed as the south.
        roots = grass.scatter(grass.CACHE/(name+".npz"),rng,south=True)
        assert np.isfinite(roots).all() and roots.shape[1:]==(3,4)
        grid = np.floor(roots[:,[0,2],3]/grass.CELL).astype("i")
        inside = ((grid>=bounds[0]//8)&(grid<bounds[1]//8)).all(axis=1)
        roots, grid = roots[inside], grid[inside]
        ids = grid[:,0]*1024+grid[:,1]
        order = np.argsort(ids,kind="stable")
        groups = np.split(order,1+np.flatnonzero(np.diff(ids[order]))) if len(order) else []
        if not batch.production:
            cast = BVHTree.FromPolygons(xyz.tolist(),faces.tolist(),all_triangles=True).ray_cast
        errors = []
        for group in groups:
            cell = tuple(map(int,grid[group[0]]))
            assert cell not in cells
            cells[cell] = roots[group]
            if batch.production:
                continue
            x,y,z = roots[group[0],:,3]
            pt,_,_,_ = cast((float(x),float(y)+.12,float(z)),(0.,-1.,0.),.24)
            assert pt is not None, (name, cell)
            errors.append(abs(pt.y-float(y)))
        stats[name] = dict(cells=len(groups),tufts=len(roots))
        if not batch.production:
            assert max(errors)<.0151, (name,max(errors))
            stats[name].update(ground_rays=len(errors), max_contact_error_m=max(errors),
                               collapsed_faces=collapsed)
    raw = io.BytesIO()
    raw.write(struct.pack("<4sIII",b"UBG5",grass.CELL,len(cells),48))
    raw.seek(16+20*len(cells))
    index = []
    for (x,z), rows in sorted(cells.items()):
        rng.shuffle(rows)
        index.append(struct.pack("<hhIIff",x,z,raw.tell(),len(rows),
                                 rows[:,1,3].min(),rows[:,1,3].max()))
        raw.write(rows.astype("<f4",copy=False).tobytes())
    raw.seek(16)
    raw.writelines(index)
    if not batch.production:
        raw.seek(0)
        ours = turf_index(raw)
        assert set(ours)==set(cells)
        for prior in batch.grasses:
            with prior.open("rb") as fp:
                assert set(ours).isdisjoint(turf_index(fp)), prior
    return meshes, coords, stats, raw.getvalue()


def survey_context(scene, previous, batch=Batch()):
    known = {r["uid"] for batch in previous for r in batch["files"].get("Context", {}).values()}
    assert "VBL10441" in known, "Existing RCN shell must stay with Central"
    skin = {r["label"] for r in load(CENTRAL/"v012/CampusSkin/CampusSkin.json")["geometry"]}
    active = {r["label"] for r in load(CENTRAL/"v012/CentralSkin/CentralSkin.json")["geometry"]}
    for data in previous[1:]:
        active.update(data["facades"])
    context, trees, tiles = src.Glb("Context"), defaultdict(list), Counter()
    basis = np.eye(4)
    basis[:3,:3] = src.BASIS
    facades, added, roots, skipped = [], set(), {}, {}
    for ob in sorted(scene.objects,key=lambda o:o.name):
        if "tree_id" in ob:
            x,y,z = ob.matrix_world.translation
            tile = (int(x//256)+5,int(y//256)+13)
            if tile not in batch.tiles:
                continue
            tree_id = str(ob["tree_id"])
            if (x,y,z) in roots:
                assert batch.coincident.get(tree_id)==roots[x,y,z], ob.name
                skipped[tree_id] = roots[x,y,z]
                continue
            roots[x,y,z] = tree_id
            row = (basis @ np.asarray(ob.matrix_world) @ basis.T)[:3]
            assert np.isfinite(row).all() and np.linalg.det(row[:,:3])>0
            trees[ob.data.name].append(row.reshape(-1).round(6).tolist())
            tiles[key(tile)] += 1
        elif ob.type=="MESH" and ob.name.startswith("BLD_") and "uid" in ob:
            if ob["uid"] in known:
                continue
            mw = np.asarray(ob.matrix_world)
            corners = np.asarray(ob.bound_box) @ mw[:3,:3].T+mw[:3,3]
            lo,hi = corners.min(0),corners.max(0)
            if not any(lo[0]<(i-4)*256 and hi[0]>(i-5)*256 and
                       lo[1]<(j-12)*256 and hi[1]>(j-13)*256 for i,j in batch.tiles):
                continue
            assert ob["uid"] not in added
            added.add(ob["uid"])
            context.add(ob,ob.name,"Context")
            label = ob.name.split("_")[1]+" | Campus envelope"
            if label in scene.objects:
                assert label in skin and label not in active and label not in facades, label
                facades.append(label)
            else:
                assert ob["uid"] in batch.bare, ob.name
    if not batch.production:
        assert skipped==batch.coincident
        assert len(added)==26 and len(facades)==24 and len(roots)==822 and len(trees)==7
    return context, facades, dict(trees), tiles


def run(batch=Batch()):
    scene = bpy.context.scene
    ground_dir = CENTRAL/batch.release/"Ground"
    turf_path = STREET/(batch.name+"Turf.bin")
    assert scene["ground_version"]==batch.source
    assert scene.unit_settings.scale_length==1 and (scene["Easting"],scene["Northing"])==(481536,5457152)
    assert Path(bpy.data.filepath).name == "UBC_Phase2_"+batch.source+".blend"
    loaded = [load(CENTRAL/k/"Ground/index.json") for k in batch.prior]
    existing = {tuple(map(int,n[4:].split("_"))):CENTRAL/k/"Ground"/(n+".glb")
                for k,data in zip(batch.prior,loaded) for n in data["files"] if n.startswith("SEC_")}
    assert set(batch.tiles).isdisjoint(existing)
    if not batch.production:
        assert len(existing)==15
    meshes, coords, stats, turf = ground_and_grass(scene,batch)
    context, facades, trees, tree_count = survey_context(scene,loaded,batch)
    # Coastal batches have no new buildings. Leave a zero-mesh glTF out
    # of the file index and retain the empty facade list in the manifest.
    if context.stats:
        meshes["Context"] = context
    for tile in stats:
        stats[tile]["trees"] = tree_count[tile]
    # CentralGround uses 'version' as the shader family selector, so keep
    # the v006 summer finishes and record the incremental release separately.
    index = dict(version="v006", release=batch.release, source=Path(bpy.data.filepath).name,
                 finishes=loaded[0]["finishes"], files={k:g.stats for k,g in meshes.items()},
                 seams=seams(coords,existing,batch), facades=facades, trees=trees, tiles=stats,
                 coincident_tree_objectids=batch.coincident,
                 grass=dict(file=turf_path.name, bytes=len(turf), sha256=hashlib.sha256(turf).hexdigest(),
                            cells=sum(s["cells"] for s in stats.values()), metres=grass.CELL,
                            seed=grass.SEED, tufts=sum(s["tufts"] for s in stats.values())))
    if batch.production:
        index["status"] = "Pending user testing"
    else:
        for label in ("seams","tiles","grass"):
            print(label,index[label],flush=True)
    print(batch.name+" terrain", sum(len(g.stats) for g in meshes.values()), "bodies,",
          len(facades),"facades,",sum(tree_count.values()),"trees",flush=True)
    if "--export" not in sys.argv and "--verify" not in sys.argv:
        return
    exporting = "--export" in sys.argv
    if exporting:
        assert "--verify" not in sys.argv and not ground_dir.exists() and not turf_path.exists()
        ground_dir.parent.mkdir(parents=True,exist_ok=True)
    # Stage exports privately. Publish the manifest alongside the payload.
    with TemporaryDirectory(dir=ground_dir.parent,prefix="."+batch.name.lower()+"-terrain-") as folder:
        work = Path(folder)
        assert work.resolve().parent == ground_dir.parent.resolve()
        out = work/"Ground"
        out.mkdir()
        old = src.OUT
        try:
            src.OUT = out
            for mesh in meshes.values():
                mesh.save()
        finally:
            src.OUT = old
        if not batch.production:
            assert seams({t:positions(out/(key(t)+".glb")) for t in batch.tiles},existing,batch)==index["seams"]
        index["sha256"] = {f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in sorted(out.glob("*.glb"))}
        (out/"index.json").write_text(json.dumps(index,separators=(",",":"))+"\n",encoding="utf8")
        if exporting:
            (work/turf_path.name).write_bytes(turf)
            (work/turf_path.name).rename(turf_path)
            out.rename(ground_dir)
        else:
            assert turf_path.read_bytes() == turf
            assert load(ground_dir/"index.json") == index
            for filename, checksum in index["sha256"].items():
                assert hashlib.sha256((ground_dir/filename).read_bytes()).hexdigest()==checksum
    print("Published" if exporting else "Verified", ground_dir, turf_path, flush=True)


if __name__ == "__main__":
    run()
