"""Pack collection 29 and other named exterior modules from the open study.

Tag each direct child collection scene.collection.children with a unique ASCII
identifier in col['godot_module']. Include any cameras. Meshes are visual by
default. Set ob['collider']='mesh' for concave collision or add unit-scale
empties with ['collider']='box', ['size_m']=[x,y,z] in Blender axes.
On visual meshes 'box' or 'cylinder' (radius_m, height_m) are anchored at
the base. Optional offset_m changes shape centre in local Blender XYZ.
Set ob['skip_godot']=True to keep an asset Blender-only.
"""
from pathlib import Path
import hashlib
import json
import os
import sys
import bpy
import numpy as np

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from Export_Mall_North import paving
from Export_Street_Details import Stream, xform, CHANGE

ROOT = Path(__file__).resolve().parents[1]
DEST = ROOT / 'Exports/Central/v009'
SCANS = {
    'Library Garden | Weathered plaza units': ('Ground/concrete_pavement_02_Diffuse.jpg', [1.07, 1.135, 1.266]),
    'Garden | Cedar': ('Architecture/fine_grained_wood_base.jpg', [.71, .66, .57]),
    'Garden | Coping': ('Architecture/concrete_wall_007_base.jpg', [.71, .67, .65]),
    'S Mall | Fieldstone': ('Architecture/concrete_wall_007_base.jpg', [.90, .87, .895]),
    'Garden | Cast': ('Architecture/concrete_wall_008_base.jpg', [1.47, 1.56, 1.94]),
    'Buchanan | Dry basin': ('Architecture/concrete_wall_007_base.jpg', [.118, .119, .127]),
    'Stones | Silver granite': ('Architecture/concrete_wall_007_base.jpg', [1.08,1.095,1.02]),
    'Stones | Bentgrass': ('Ground/leafy_grass_Diffuse.jpg', [.185,.334,.168]),
    'Court | Asphalt': ('Architecture/gravel_concrete_02_base.jpg', [1., 1., 1.]),
    'Stones | Silver granite': ('Architecture/concrete_wall_007_base.jpg', [1.35, 1.31, 1.26]),
    'Stones | Bentgrass': ('Ground/leafy_grass_Diffuse.jpg', [.46, .59, .37]),
}
FITTINGS = {'Slatted seat': 'Bench', 'Pedestrian light': 'Lamp', 'Great Trek Cairn': 'Cairn'}
KINDS = {'':'Detail','mesh':'Trimesh','box':'Box','cylinder':'Cylinder'}


def primitive(ob, collider):
    if collider not in ('box','cylinder'):
        return {}
    assert np.allclose(ob.matrix_world.to_scale(), (1,1,1), atol=.0001), ob.name
    if collider == 'box':
        x, y, height = map(float, ob['size_m'])
        assert min(x,y,height)>0, ob.name
        spec = dict(size=[x,height,y])
    else:
        radius, height = float(ob['radius_m']), float(ob['height_m'])
        assert min(radius,height)>0, ob.name
        spec = dict(radius=radius,height=height)
    centre = 0. if ob.type == 'EMPTY' else height*.5
    u,v,w = map(float, ob.get('offset_m', (0.,0.,centre)))
    spec.update(offset=[u,w,-v], kind=KINDS[collider])
    return spec


def camera(ob):
    # Central.gd consumes eye, normalized view direction and lens in millimetres.
    w = np.asarray(ob.matrix_world)
    d = -w[:3, 2] + w[:3, 1] * ob.data.shift_y * ob.data.sensor_width / ob.data.lens
    eye = CHANGE[:3, :3] @ w[:3, 3]
    forward = CHANGE[:3, :3] @ d
    assert ob.data.type == 'PERSP' and ob.data.lens > 0 and np.isfinite(forward).all()
    return [eye.tolist(), (forward / np.linalg.norm(forward)).tolist(), float(ob.data.lens)]


def export_module(name, col, dg):
    dest = DEST / name
    objects = []
    boxes = []
    cameras = {}
    pavers = 0
    area = 0.
    clusters = 0
    dest.mkdir(parents=True, exist_ok=True)
    # Publish a complete payload first, then its matching digest and manifest.
    tmp = dest / ('Payload-%d.tmp' % os.getpid())
    with tmp.open('w+b') as f:
        stream = Stream(f)
        for ob in col.all_objects:
            if ob.get('skip_godot'): continue
            collider = ob.get('collider', '')
            if ob.type == 'EMPTY' and collider in ('box','cylinder'):
                boxes.append(dict(label=ob.name,xform=xform(ob),**primitive(ob,collider)))
                continue
            if ob.hide_render: continue
            assert collider in KINDS, (ob.name,collider)
            if ob.type == 'CAMERA':
                cameras[ob.name] = camera(ob)
                continue
            if ob.type != 'MESH':
                continue
            evaluated = ob.evaluated_get(dg)
            mesh = evaluated.data
            pose = xform(evaluated)
            if 'south_field_units' in ob or 'north_field_units' in ob or 'field_units' in ob:
                key = next(prefix for prefix in ['south_','north_',''] if prefix+'field_units' in ob)
                n = int(ob[key + 'field_units']) + int(ob[key + 'border_units'])
                assert len(mesh.vertices) == n * 12 and n > 0, ob.name
                area += float(ob.get('horizontal_area_m2', 0.))
                exported = 0
                # Same metric 8 m clusters and UV atlas as North. Preserve each
                # physical bevel. Ground already supplies the continuous collider.
                for i, surf in paving(stream, mesh):
                    units, remainder = divmod(surf['triangles'], 10)
                    assert remainder == 0 and units > 0
                    exported += units
                    clusters += 1
                    objects.append(dict(label=ob.name+'-%02d' % i, xform=pose,
                                        layers=[surf], kind='Walk', units=units, far=0.))
                assert exported == n, ob.name
                pavers += exported
            else:
                kind = KINDS[collider]
                if name == 'South':
                    kind = next((v for k, v in FITTINGS.items() if k in ob.name), kind)
                layers = stream.regular(mesh)
                assert layers, ob.name
                # Byte-identical local assets may share one ArrayMesh. Mirrored
                # benches or individual finishes have distinct signatures.
                first = layers[0]['xyz'][0]
                end = f.tell()
                f.seek(first)
                signature = hashlib.sha256(f.read(end - first)).hexdigest()
                mats = ','.join(s['mat'] for s in layers)
                objects.append(dict(label=ob.name, xform=pose, layers=layers, kind=kind,
                                    asset=signature + mats, shape=primitive(ob,collider),
                                    far=30. if 'Windblown' in ob.name else 0.))
        for label, (file, tint) in SCANS.items():
            if label in stream.materials:
                stream.materials[label].update(tex=file, tint=tint)
        assert objects, col.name
        if name == 'South':
            assert {'SouthAllee','SouthCrossing'} <= set(cameras), tuple(cameras)
            assert pavers > 0 and clusters and 'Library Garden | Weathered plaza units' in stream.materials
        if name == 'Buchanan':
            assert {'BuchananPool','BuchananWest'} <= set(cameras), tuple(cameras)
        size = f.tell()
        f.seek(0)
        sha256 = hashlib.sha256(f.read()).hexdigest()
    summary = dict(meshes=len(objects), pavers=pavers, paving_clusters=clusters,
                   paving_area_m2=round(area, 3), cameras=cameras, size=size,
                   triangles=sum(layer['triangles'] for o in objects for layer in o['layers']),
                   colliders=len(boxes)+sum(o['kind'] not in ('Walk','Detail') for o in objects))
    manifest = dict(**summary, source=Path(bpy.data.filepath).name, module=name, collection=col.name, boxes=boxes,
                    geometry=objects, materials=stream.materials, sha256=sha256)
    index = tmp.with_suffix('.json')
    index.write_text(json.dumps(manifest, indent=1, ensure_ascii=False, allow_nan=False), encoding='utf8')
    tmp.replace(dest/(name+'.bin'))
    index.replace(dest/(name+'.json'))
    print(name+' export', summary, flush=True)
    return summary


def run(scene=None):
    scene = scene or bpy.context.scene
    assert scene.unit_settings.scale_length == 1
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    modules = {}
    reserved = {'ground','architecture','litarchitecture','details','trees','north','flag','gardentrim'}
    for col in scene.collection.children:
        name = 'South' if col.name.startswith('29 | Main Mall') else col.get('godot_module')
        if not name: continue
        assert name.isascii() and name.isalnum() and name[0].isalpha(), name
        assert name.lower() not in reserved, name
        reserved.add(name.lower())
        modules[name] = export_module(name,col,dg)
    if not modules:
        raise ValueError('No Main Mall south or named Godot exterior collection')
    (DEST/'Modules.json').write_text(json.dumps(list(modules), indent=2),encoding='utf8')
    return modules


if __name__ == '__main__':
    run()
