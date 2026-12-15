"""Read-only GIS, grade, and Godot vegetation audit. Run with project Python."""
from collections import defaultdict
import csv
import json
import math
from pathlib import Path
import struct

import numpy as np
from pyproj import Transformer
import shapely
from scipy.spatial import cKDTree


ROOT = Path(__file__).resolve().parents[1]
PROJ = Transformer.from_crs(4326,32610,always_xy=True)
TILES = (("v014","South",2222), ("v016","Thunderbird",1072))


def turf(region):
    """Yield every cell as a read-only view in Godot's Y-up space."""
    path = ROOT / "Godot/World/Street" / (region+"Turf.bin")
    data = path.read_bytes()
    magic,size,count,step = struct.unpack_from("<4sIII",data)
    assert (magic,size,step) == (b"UBG5",8,48)
    end = 16+20*count
    for i in range(count):
        u,v,offset,n,lo,hi = struct.unpack_from("<hhIIff",data,16+20*i)
        assert offset == end and n > 0
        end += step*n
        transforms = np.frombuffer(data, "<f4", 12*n, offset).reshape(n,3,4)
        assert np.isfinite(transforms).all()
        xyz = transforms[:,:,3]
        assert np.all(np.floor(xyz[:,(0,2)]/size) == [u,v])
        assert xyz[:,1].min() == lo and xyz[:,1].max() == hi
        yield (u,v),xyz
    assert end == len(data)


def ground(path):
    """Decode Export_Central.Glb’s non-interleaved, world-space ground."""
    blob = path.read_bytes()
    magic,version,n,size,kind = struct.unpack_from("<4sIII4s",blob)
    assert (magic,version,n,kind) == (b"glTF",2,len(blob),b"JSON")
    doc = json.loads(blob[20:20+size])

    def records(index):
        field = doc["accessors"][index]
        part = doc["bufferViews"][field["bufferView"]]
        assert "byteStride" not in part and field.get("byteOffset",0) == 0
        dtype = {5126:"<f4",5125:"<u4"}[field["componentType"]]
        return np.frombuffer(blob,dtype,part["byteLength"]//4,28+size+part["byteOffset"])

    shapes,keys = [],[]
    for p in doc["meshes"][0]["primitives"]:
        xyz = records(p["attributes"]["POSITION"]).reshape(-1,3)
        tri = records(p["indices"]).reshape(-1,3)
        shapes.append(xyz[tri])
        keys.extend([doc["materials"][p["material"]]["name"]]*len(tri))
    return np.concatenate(shapes).astype(float),np.array(keys)


def contacts(path,points,grass):
    faces,keys = ground(path)
    if grass:
        faces = faces[np.isin(keys,["Surface_05","Surface_07"])]
    index = shapely.STRtree(shapely.polygons(faces[:,:,(0,2)]))
    a,b,c = faces.transpose(1,0,2)
    normal = np.cross(b-a,c-a)
    hits,tri = index.query(shapely.points(points[:,(0,2)]),predicate="intersects")
    mask = normal[tri,1] > 1.e-10
    hits,tri = hits[mask],tri[mask]
    err = np.full(len(points),np.inf)
    dif = np.sum(normal[tri]*(points[hits]-a[tri]),axis=1)/normal[tri,1]
    np.minimum.at(err,hits,np.abs(dif))
    if not grass:
        # Campus_Grade.py raises the paving itself up to 15 mm. Only a
        # negative residual on a raised face is consistent with that lift.
        allowance = np.isin(keys[tri],["Surface_12","Surface_17"]) & (dif < 0)
        assert np.all(np.abs(dif) < np.where(allowance,.0152,.0002))
    return err


def run():
    raw = json.loads((ROOT/"References/GIS/ubcv_campus_trees.geojson").read_text(encoding="utf8"))
    gis = {str(f["properties"]["OBJECTID"]): f["geometry"]["coordinates"] for f in raw["features"]}
    with (ROOT/"Documentation/Tree_Inventory.csv").open(encoding="utf-8-sig") as handle:
        inventory = list(csv.DictReader(handle))
    report = {}
    cells = set()
    for version,name,count in TILES:
        folder = ROOT/"Exports/Central"/version/"Ground"
        info = json.loads((folder/"index.json").read_text(encoding="utf8"))
        pose = np.concatenate(list(info["trees"].values())).reshape(-1,3,4)
        sites = pose[:,:,3]
        trees = [row for row in inventory if row["sector"] in info["files"]]
        source = np.array([[float(r["x"]),float(r["ground"]),-float(r["y"])] for r in trees])
        assert len(trees) == len(sites) == count
        assert np.isfinite(pose).all() and np.min(np.linalg.det(pose[:,:,:3])) > 0.
        hits = cKDTree(source).query(sites)[0]
        seen = cKDTree(sites).query(source)[0]
        assert max(hits.max(),seen.max()) < .0002
        places = defaultdict(list)
        errors = []
        for tree,(x,_,z) in zip(trees,source):
            uid = tree["source_id"]
            places[(x,z)].append(uid)
            if uid.startswith("peak_"):
                continue
            east,north = PROJ.transform(*gis[uid])
            errors.append(math.hypot(east-481536-x,north-5457152+z))
        duplicates = sorted(sorted(ids) for ids in places.values() if len(ids)>1)
        assert len(set(map(tuple,sites))) == len(places)
        assert max(errors) < .0002
        grass = defaultdict(list)
        total = groups = 0
        for key,xyz in turf(name):
            assert key not in cells
            cells.add(key)
            groups += 1
            total += len(xyz)
            sector = f"SEC_{key[0]//32+5:03}_{12-key[1]//32:03}"
            assert sector in info["files"]
            grass[sector].append(xyz[::16])
        tree_grade,grass_grade = [],[]
        for sec in info["files"]:
            if not sec.startswith("SEC_"):
                continue
            _,x,y = sec.split("_")
            selected = (sites[:,0]//256 == int(x)-5) & (-sites[:,2]//256 == int(y)-13)
            terrain = folder/(sec+".glb")
            tree_grade.extend(contacts(terrain,sites[selected],False))
            if grass[sec]:
                grass_grade.extend(contacts(terrain,np.concatenate(grass[sec]),True))
        assert len(tree_grade) == count
        report[version] = dict(trees=count, unique_sites=len(places), coincident_object_id_pairs=duplicates,
                               gis_points=len(errors), max_gis_to_register_m=max(errors),
                               max_register_to_game_m=float(max(hits)), max_tree_to_tin_m=float(max(tree_grade)),
                               beneath_raised_paving=int(np.sum(np.asarray(tree_grade)>.0002)),
                               cells=groups, grass_roots=total, grass_samples=len(grass_grade),
                               max_sample_to_lawn_m=float(max(grass_grade)))
    print(json.dumps(report, indent=2))
    for summary in report.values():
        assert summary["max_tree_to_tin_m"] < .0152 and summary["max_sample_to_lawn_m"] < .0002


if __name__ == "__main__":
    run()
