"""Export only the missing Blender geometry-node understory into runtime cells.

Run using Blender 4.5 with the v019 scene. No save, render or scene library edit.
See Documentation/Research/LandscapeStudies_Transfer.md for runtime settings.
"""
from collections import defaultdict
import json
from pathlib import Path
import struct

import bpy
import numpy as np


BASE = Path(__file__).resolve().parents[1]
OUT = BASE/"Godot/World/Street/Understory.bin"
CELL = 8
SOURCE = "Planting | Shrubs and low planting"
MAPPING = np.array([[1,0,0,0],[0,0,1,0],[0,-1,0,0],[0,0,0,1]],"f")
VIEWS = ("ScarfeFront","MacMillanNorth","WestLawnSteps")


def coverage():
    result = set()
    for edition in ("v006","v014","v016","v019"):
        path = BASE/"Exports/Central"/edition/"Ground/index.json"
        for key in json.loads(path.read_text(encoding="utf8"))["files"]:
            if key.startswith("SEC_"):
                _,i,j = key.split("_")
                result.add((int(i)-5,int(j)-13))
    assert len(result) == 18
    return sorted(result)


def extraction(scene, sectors):
    """Use a small isolated depsgraph and the source's exact point IDs and exclusions."""
    source = scene.objects[SOURCE]
    assert source.matrix_world.is_identity
    scratch = bpy.data.scenes.new("Understory transfer")
    obj = source.copy()
    mesh = source.data.copy()
    obj.data = mesh
    scratch.collection.objects.link(obj)
    graph = source.modifiers[0].node_group.copy()
    obj.modifiers[0].node_group = graph
    obj.modifiers[0].show_viewport = True
    try:
        # Preserve all original faces and indices. Only the distributor's camera
        # mask changes, leaving clearance, rotation, scale and all local cuts live.
        p = np.empty((len(mesh.polygons),3),"f")
        mesh.polygons.foreach_get("center",p.ravel())
        x,y = np.floor(p[:,:2]/256).T
        selected = np.zeros(len(p),bool)
        for i,j in sectors:
            selected |= (x==i)&(y==j)
        attr = mesh.attributes.new("StudySector","BOOLEAN","FACE")
        attr.data.foreach_set("value",selected)
        field = graph.nodes.new("GeometryNodeInputNamedAttribute")
        field.data_type = "BOOLEAN"
        field.inputs["Name"].default_value = attr.name
        rates = []
        for node in graph.nodes:
            if node.bl_idname != "GeometryNodeDistributePointsOnFaces":
                continue
            density = node.inputs["Density"]
            link, = density.links
            density.default_value = link.from_node.inputs[3].default_value
            rates.append(round(density.default_value,3))
            graph.links.remove(link)
            graph.links.new(field.outputs["Attribute"],node.inputs["Selection"])
        assert sorted(rates) == [.985,6.4]
        print("Selected",int(selected.sum()),"registered faces",flush=True)
        # Do not realize geometry or enumerate any other scene instances.
        data = defaultdict(list)
        with bpy.context.temp_override(scene=scratch,view_layer=scratch.view_layers[0]):
            bpy.context.view_layer.update()
            for inst in bpy.context.evaluated_depsgraph_get().object_instances:
                if inst.is_instance:
                    assert inst.parent.original == obj
                    data[inst.object.data.name].append(inst.matrix_world.copy())
        assert len(data)==22, data.keys()
        return data
    finally:
        bpy.data.scenes.remove(scratch)
        bpy.data.objects.remove(obj,do_unlink=True)
        bpy.data.node_groups.remove(graph)
        bpy.data.meshes.remove(mesh)


def collect(scene, data):
    """Preserve complete mapped shrubs and thin the small herbs at stable roots."""
    specs = BASE/"Exports/Central/v005/Trees/plants.json"
    models = {s["name"]:s["kind"] for s in json.loads(specs.read_text(encoding="utf8"))}
    names = sorted(data,key=lambda n: (models[n]!="shrub",n))
    assert [models[k] for k in names] == ["shrub"]*7+["herb"]*15
    eyes = np.array([o.matrix_world.translation for c in scene.collection.children
                     if c.get("godot_module") and not c.hide_render
                     for o in c.all_objects if o.type=="CAMERA" and not o.hide_render])
    # Keep the small, high-triangle scans at full density around the inspection
    # approaches. Elsewhere retain a repeatable subset of distributed instances.
    rng = np.random.default_rng(17801)
    rows, kinds = [],[]
    for k,key in enumerate(names):
        raw = np.asarray(data.pop(key),dtype="f")
        if models[key] == "herb":
            p = raw[:,:3,3]
            active = rng.random(len(p)) < .183
            for x,y,z in eyes:
                active |= ((p[:,0]-x)**2+(p[:,1]-y)**2+(p[:,2]-z)**2)<9.**2
            raw = raw[active]
        row = (MAPPING@raw@MAPPING.T)[:,:3,:]
        rows.append(row)
        kinds.append(np.full(len(row),k,dtype="i"))
    rows = np.concatenate(rows)
    keys = np.concatenate(kinds)
    roots = rows[:,:,3]
    assert np.isfinite(rows).all() and (np.linalg.det(rows[:,:,:3])>0).all()
    assert len(np.unique(roots,axis=0)) == len(roots)
    for name in VIEWS:
        focus = MAPPING[:3,:3] @ np.asarray(scene.objects[name].matrix_world.translation)
        mask = np.sum((roots-focus)**2,axis=1) < 20.**2
        print(name,"within 20m",int((mask&(keys<7)).sum()),"shrubs",int((mask&(keys>=7)).sum()),"herbs")
    print("Full shrubs",int((keys<7).sum()),"retained herbs",int((keys>=7).sum()),"approaches",len(eyes))
    return names,keys,rows


def pack(names, keys, rows):
    """UBP1, unsigned header, UTF-8 bank, 8-byte group records, 48-byte transforms."""
    u,v = np.floor(rows[:,[0,2],3]/CELL).astype("i").T
    order = np.lexsort((keys,v,u))
    sorted_keys = np.column_stack([u,v,keys])[order]
    first = np.flatnonzero(np.r_[True,(np.diff(sorted_keys,axis=0)!=0).any(axis=1)])
    counts = np.diff(np.r_[first,len(order)])
    groups = np.column_stack([sorted_keys[first],counts])
    assert groups.min()>=-32768 and groups.max()<32768
    meta = bytearray(struct.pack("<4sIIII",b"UBP1",CELL,len(names),len(rows),len(groups)))
    for name in names:
        label = name.encode("utf8")
        meta.extend(struct.pack("<H",len(label))+label)
    meta.extend(groups.astype("<i2").tobytes())
    meta.extend(np.ascontiguousarray(rows[order],"<f4").tobytes())
    print("Understory",len(groups),"batches on disk,",len(rows),"placements,",len(meta),"bytes",flush=True)
    return meta


def export(scene, path):
    source = scene.objects[SOURCE]
    assert scene["ground_version"] == "v019" and not source.library
    assert source.modifiers[0].node_group.name.startswith("Engineering |")
    data = extraction(scene,coverage())
    result = pack(*collect(scene,data))
    temp = path.with_suffix(".tmp")
    assert not temp.exists(), temp
    temp.write_bytes(result)
    temp.replace(path)


if __name__ == "__main__":
    export(bpy.context.scene,OUT)
