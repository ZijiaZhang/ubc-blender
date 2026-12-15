"""Fit the parallax stack to existing panes in the linked campus skin.

This lightweight outside coating keeps v014 geometry, all inactive archives,
frame depths, door hardware and collision ownership untouched. Vertices are
emitted in original pane order for the Y-up companion in Godot.
"""
from pathlib import Path
import csv
import struct
import zlib

import bpy
import numpy as np
from Export_Street_Details import array,axis

BASE=Path(__file__).resolve().parents[1]
LAYER="170 | Exterior glazing on linked campus studies"
STORE=BASE/"Godot/World/Street/FrontageGlass.bin"


def eligible():
    with (BASE/"Documentation/Building_Inventory.csv").open(encoding="utf-8-sig") as file:
        for row in csv.DictReader(file):
            code=row["code"]
            # The garden entry, garage slit, glasshouse, boiler shed and sport
            # courts do not have the same optical model as a typical room.
            if row["usage"] in ("Parking","Operations","Athletics"):continue
            if code.startswith(("FRM","ENV","BOT","TRF","BON")):continue
            if code in ("CHAN","MOA","NITO","CEC","MSUB","BRDF","PUMP","ULOT","PARR"):continue
            home=row["usage"] in ("Housing","StudentHousing") or code.startswith(
                ("APR","VNR","WGR","TPR","MAR","FAR","THR"))
            yield code,home


def panes(source,home):
    mesh=source.data
    slots=[i for i,m in enumerate(mesh.materials) if m and m.name.startswith("Campus skin | Reflections ")]
    if not slots:return
    select=np.isin(array(mesh.polygons,"material_index",1,"i")[:,0],slots)
    select&=array(mesh.polygons,"loop_total",1,"i")[:,0]==4
    faces=np.flatnonzero(select)
    if not faces.size:return
    start=array(mesh.polygons,"loop_start",1,"i")[faces,0]
    loops=start[:,None]+np.arange(4)
    ids=array(mesh.loops,"vertex_index",1,"i")[:,0][loops]
    points=array(mesh.vertices,"co",3)[ids]
    right=points[:,1]-points[:,0]
    up=points[:,3]-points[:,0]
    width=np.linalg.norm(right,axis=1)
    height=np.linalg.norm(up,axis=1)
    # The panel generator places the lower-left corner first. Respect
    # shallow rail glass, transoms, service doors and tall opaque spandrels.
    ok=(up[:,2]>1.06)&(height<4.95)&(np.abs(right[:,2])<.01)&(width>.53)&(width<6.25)
    ok&=~((np.abs(height-1.907)<.002)&(width<1.32))
    if not np.any(ok):return
    points=points[ok]
    normal=np.cross(right[ok],up[ok])
    normal/=np.linalg.norm(normal,axis=1)[:,None]
    points+=normal[:,None,:]*.010
    size=np.stack((width[ok],height[ok]),axis=1)
    # Seed from building identity and the immutable survey panel ordinal.
    seed=zlib.crc32(source.name.encode("utf8"))
    h=faces[ok].astype("uint64")*2654435761+seed
    tile=((h^(h>>16)^(h>>11))%8).astype("i")+(8 if home else 0)
    offset=4*np.round(size*8)+np.stack((tile%4,tile//4),axis=1)
    uv=offset[:,None,:]+np.array([[12,12],[244,12],[244,244],[12,244]],'f')/256.
    return points.reshape(-1,3),np.repeat(normal,4,axis=0),uv.astype("f").reshape(-1,2)


def attach(scene,finishes):
    inventory=dict(eligible())
    # Retirement moves the host into a hidden top-level collection. Its
    # companion should vanish in that release, including viewport display.
    hosts={o.name:o for c in scene.collection.children if not c.hide_render
           for o in c.objects if "source_building" in o and not o.hide_render}
    group=scene.collection.children.get(LAYER)
    if group:
        for coating in group.objects:
            coating.hide_render=coating.hide_viewport=coating["host"] not in hosts
        return {"active_studies":sum(not o.hide_render for o in group.objects)}
    group=bpy.data.collections.new(LAYER)
    scene.collection.children.link(group)
    buf=bytearray()
    total=0
    for label,source in sorted(hosts.items()):
        code=label.split(" | ")[0]
        if code not in inventory:continue
        home=inventory[code]
        data=panes(source,home)
        if data is None:continue
        points,normals,uv=data
        n=len(points)
        mesh=bpy.data.meshes.new(code+" | Glazing film")
        mesh.vertices.add(n)
        mesh.vertices.foreach_set("co",np.ascontiguousarray(points,dtype='f').ravel())
        mesh.loops.add(n)
        mesh.loops.foreach_set("vertex_index",np.arange(n,dtype='i'))
        mesh.polygons.add(n//4)
        mesh.polygons.foreach_set("loop_start",np.arange(0,n,4,dtype='i'))
        mesh.update(calc_edges=True)
        mesh.uv_layers.new(name="Metric").data.foreach_set("uv",uv.ravel())
        tone=3 if home else 1
        mesh.materials.append(finishes[tone])
        obj=bpy.data.objects.new(mesh.name,mesh)
        group.objects.link(obj)
        obj.matrix_world=source.matrix_world.copy()
        obj["host"]=label
        obj["role"]="Exterior optical layer only, room use and lighting inferred"
        name=label.encode('utf8')
        buf.extend(struct.pack('<III',len(name),n,tone))
        buf.extend(name)
        for values in (axis(points),axis(normals),uv):
            buf.extend(values.astype('<f4',copy=False).tobytes())
        total+=n//4
    stage=STORE.with_suffix('.tmp')
    stage.write_bytes(buf)
    stage.replace(STORE)
    return {"active_studies":len(group.objects),"apertures":total,"film_offset_m":.01}
