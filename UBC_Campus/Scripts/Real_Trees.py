"""Linked Cycles canopy models for the exterior garden. See Documentation/Trees.md."""
from pathlib import Path
from zlib import crc32

import bpy
import numpy as np

ROOT = Path(__file__).resolve().parents[1] / 'Textures' / 'Vegetation' / 'Trees'
LEAF_SCALE = {
    'tree_small_02': 1.74,
    'jacaranda_tree': 2.16,
    'fir_tree_01': 1.65,
    'fir_sapling_medium': 1.9,
}


def _variant(row):
    index = crc32(str(row['id']).encode()) % 2
    if str(row['kind']).lower() == 'conifer':
        asset = 'fir_sapling_medium' if row['h'] < 10 else 'fir_tree_01'
        return asset, asset + ('_a' if index else '_b') + '_LOD1', False
    if row['h'] >= 10 or row['w'] >= 8:
        return 'jacaranda_tree', 'jacaranda_tree_LOD1', False
    return 'tree_small_02', 'tree_small_02_LOD1', bool(index)


def _leaf_growth(mesh, asset):
    """Increase local foliage cover without stretching the branches or texture UVs."""
    coords = np.empty((len(mesh.vertices), 3), dtype=np.float32)
    mesh.vertices.foreach_get('co', coords.ravel())
    # Find connected mesh islands by repeatedly merging endpoints.
    edges = np.empty((len(mesh.edges), 2), dtype=np.int32)
    roots = np.arange(len(mesh.vertices), dtype=np.int32)
    mesh.edges.foreach_get('vertices', edges.ravel())
    while len(edges):
        edges = roots[edges]
        edges = edges[edges[:, 0] != edges[:, 1]]
        np.minimum.at(roots, edges.ravel(), np.repeat(edges.min(axis=1), 2))
        roots = roots[roots]
    # Select leaf and needle islands by material. Large trees keep the
    # original bark, deadwood and trunk geometry at their original scale.
    starts = np.empty(len(mesh.polygons), dtype=np.int32)
    material = np.empty_like(starts)
    loops = np.empty(len(mesh.loops), dtype=np.int32)
    mesh.polygons.foreach_get('material_index', material)
    mesh.polygons.foreach_get('loop_start', starts)
    mesh.loops.foreach_get('vertex_index', loops)
    slots = [i for i, m in enumerate(mesh.materials)
             if '_leaves' in m.name or '_twig' in m.name]
    mask = np.zeros(len(roots), dtype=bool)
    mask[roots[loops[starts[np.isin(material, slots)]]]] = True
    keep = mask[roots]
    _, index = np.unique(roots[keep], return_inverse=True)
    centres = np.column_stack([np.bincount(index, weights=v) for v in coords[keep].T])
    centres /= np.bincount(index)[:, None]
    coords[keep] += (coords[keep] - centres[index]) * (LEAF_SCALE[asset] - 1)
    mesh.vertices.foreach_set('co', coords.ravel())
    mesh.update()
    for slot in slots:
        mat = mesh.materials[slot]
        if '_leaves' in mat.name:
            _leaf_tone(mat, asset)


def _leaf_tone(mat, asset):
    # Each instance has its own early autumn hue via object random.
    tree = mat.node_tree
    for node in list(tree.nodes):
        if node.type != 'GROUP' or 'Hue' not in node.inputs:
            continue
        base = .463 if asset == 'tree_small_02' else .50
        random = tree.nodes.new('ShaderNodeObjectInfo')
        random.location = node.location + type(node.location)((-520, -680))
        for i, (name, lo, hi) in enumerate((('Hue', base - .043, base + .018),
                                            ('Value', 1.0, 1.33))):
            tone = tree.nodes.new('ShaderNodeMapRange')
            tone.location = node.location + type(node.location)((-280, -600 - 290*i))
            tone.inputs['To Min'].default_value = lo
            tone.inputs['To Max'].default_value = hi
            tree.links.new(random.outputs['Random'], tone.inputs['Value'])
            tree.links.new(tone.outputs['Result'], node.inputs[name])


def _shape(mesh, reshape):
    coords = np.empty((len(mesh.vertices), 3), dtype=np.float32)
    mesh.vertices.foreach_get('co', coords.ravel())
    if reshape:
        # A second growth habit. Bend the leader and sweep upper limbs,
        # leaving trunk flare and the base at the surveyed tree position.
        x, y, z = coords.T
        t = np.maximum(0, z / z.max())
        angle = t*t * .84
        c, s = np.cos(angle), np.sin(angle)
        scale = 1.0 + t * (.35 - .48*t)
        coords[:, 0], coords[:, 1] = ((x*c - y*s) * scale + .31*t*t,
                                     (x*s + y*c) * scale - .09*t)
        mesh.vertices.foreach_set('co', coords.ravel())
        mesh.update()
    mesh['tree_width'] = float(np.ptp(coords[:, :2], axis=0).mean())
    mesh['tree_height'] = float(coords[:, 2].max())


def _sources(variants):
    by_asset = {}
    meshes = {}
    for asset, name, reshape in variants:
        key = 'UBC_Garden_' + name + ('_swept' if reshape else '')
        if key in bpy.data.meshes and 'tree_width' in bpy.data.meshes[key]:
            meshes[(asset, name, reshape)] = bpy.data.meshes[key]
        else:
            by_asset.setdefault(asset, {}).setdefault(name, {})[reshape] = key
    for asset, requested in by_asset.items():
        path = ROOT / asset / (asset + '_1k.blend')
        with bpy.data.libraries.load(str(path), link=False) as (src, dest):
            dest.objects = list(requested)
        for name, source in zip(requested, dest.objects):
            if source is None:
                raise RuntimeError(f'{name} missing from {path}')
            _leaf_growth(source.data, asset)
            for i, reshape in enumerate(sorted(requested[name])):
                mesh = source.data.copy() if i else source.data
                mesh.name = requested[name][reshape]
                _shape(mesh, reshape)
                meshes[(asset, name, reshape)] = mesh
            bpy.data.objects.remove(source)
    return meshes


def build(collection, rows):
    """Add survey trees to collection, keeping all input coordinates in metres."""
    rows = list(rows)
    meshes = _sources(sorted({_variant(r) for r in rows}))
    objects = []
    for r in rows:
        key = _variant(r)
        mesh = meshes[key]
        name = 'VEG_Tree_' + str(r['id'])
        obj = collection.objects.get(name)
        if obj is None:
            obj = bpy.data.objects.new(name, mesh)
            collection.objects.link(obj)
        else:
            obj.data = mesh
        width = float(r['w']) / mesh['tree_width']
        obj.scale = width, width, float(r['h']) / mesh['tree_height']
        obj.location = float(r['x']), float(r['y']), float(r['z'])
        obj.rotation_euler = 0, 0, float(r.get('yaw', 0))
        obj['tree_id'] = str(r['id'])
        obj['taxa'] = str(r.get('taxa', ''))
        obj['visual_proxy'] = key[0]
        objects.append(obj)
    return objects
