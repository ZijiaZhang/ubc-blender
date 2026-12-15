"""Reference settled heavy geometry in an existing incremental Blender file.

Keep the current scene, editable collection tree, transforms, glass, driven
materials, cameras, survey records and collision objects local. Only static
mesh data in previously published modules can move to the source library.
"""
from collections import defaultdict
from pathlib import Path
import json

import bpy

ROOT=Path(__file__).resolve().parents[1]


def reuse(scene, revision):
    edition=f'v{revision:03d}'
    library=ROOT/f'Blender/UBC_Phase2_{edition}.blend'
    published=set()
    for number in range(15,revision+1):
        file=ROOT/f'Exports/Central/v{number:03d}/Modules.json'
        if file.exists():
            published.update(json.loads(file.read_text(encoding='utf-8-sig')))
    owners=defaultdict(list)
    for group in scene.collection.children:
        if group.library or group.hide_render or group.get('godot_module') not in published:continue
        for obj in group.all_objects:
            if obj.library or obj.type!='MESH' or obj.get('collider'):continue
            data=obj.data
            if data.library or data.shape_keys or data.animation_data or data.use_fake_user:continue
            if len(data.polygons)<640:continue
            if any(m and (m.name.startswith(('Parallax |','Exterior |','Street | Reflected daylight'))
                        or m.animation_data or (m.node_tree and m.node_tree.animation_data))
                   for m in data.materials):continue
            owners[data.name].append(obj)
    if not owners:return
    # The source is an older, closed milestone, never the current blend file.
    with bpy.data.libraries.load(str(library),link=True,relative=True) as (source,linked):
        keys=sorted(set(source.meshes).intersection(owners))
        linked.meshes=list(keys)
    count=0
    for mesh in linked.meshes:
        if mesh is None:continue
        key=mesh.name
        for obj in owners[key]:
            old=obj.data
            if (len(old.vertices)!=len(mesh.vertices) or len(old.polygons)!=len(mesh.polygons)
                    or len(old.loops)!=len(mesh.loops) or len(old.materials)!=len(mesh.materials)):
                continue
            if [m.name if m else '' for m in old.materials]!=[m.name if m else '' for m in mesh.materials]:
                continue
            obj.data=mesh
            count+=1
    if count:scene['Static mesh library '+edition]='//'+library.name
    print('Reused mesh data',edition,count,flush=True)
    return dict(source=library.name,objects=count)

