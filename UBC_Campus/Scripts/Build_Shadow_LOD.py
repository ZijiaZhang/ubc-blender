"""Create opaque shadow-only clusters from the published metric street geometry.

Run with the project Python, then run Pack_Shadow_LOD.gd offline. No changes
to visual meshes, loaded scene paths, colliders, transforms or material data.
"""
from collections import defaultdict
from pathlib import Path
import json
import re

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
STREET = ROOT / 'Godot/Scenes/Street.tscn'
EXPORTS = ROOT / 'Exports/Central'
BUILD = ROOT / 'Build/StreetShadows'
# Never merge vertices on different objects. Cluster only within each
# source mesh. A separate 28 m cell groups draws with similar distance.
CELL = 28.
PITCH = .080
IGNORE = re.compile(r'\b(glass|shoji|parallax|canopy leaves|crown leaves|foliage|tree|leaves|shrubs?|'
                    r'hedge|water|pond|turf|grass|jet|spray|cascade|windblown|'
                    r'screen print|decals?|envelope|reflection|reflected|glazing|billboard|'
                    r'laminated|transparent|opal|fountain water)\b', re.I)


def active_modules():
    active = set(re.findall(r'path="res://World/Street/([^/"]+)\.scn"', STREET.read_text(encoding='utf8')))
    roots = {}
    for version in sorted(EXPORTS.glob('v[0-9][0-9][0-9]')):
        if version.name < 'v009':
            continue
        for folder in version.iterdir():
            key = folder.name
            if key in active and (folder / (key + '.json')).is_file():
                roots[key] = folder / key
    return roots


def layer_buffer(blob, ref, dtype):
    return np.frombuffer(blob, dtype, ref[1] // 4, ref[0]).reshape(-1, 3)


def cluster(positions, faces):
    lo = positions.min(axis=0)
    grid = np.floor((positions - lo) / PITCH).astype(np.int64)
    key = (grid[:, 0] << 32) | (grid[:, 1] << 16) | grid[:, 2]
    _, inverse, counts = np.unique(key, return_inverse=True, return_counts=True)
    inverse = inverse.ravel()
    verts = np.column_stack([np.bincount(inverse, weights=p) / counts for p in positions.T])
    triangles = inverse[faces]
    a, b, c = triangles.T
    triangles = triangles[(a != b) & (b != c) & (a != c)]
    if not len(triangles):
        return None
    # Remove coincident faces with identical indices and winding.
    # Keep opposite-facing sheets so open geometry still casts.
    a, b, c = triangles.T
    key = (a * len(verts) + b) * len(verts) + c
    keep = np.unique(key, return_index=True)[1]
    used, indices = np.unique(triangles[keep].ravel(), return_inverse=True)
    return verts[used], indices.reshape(-1, 3)


def candidates(row, blob):
    layers = row['layers']
    if row['kind'] == 'Walk' or row.get('far') or not layers:
        return None
    count = sum(layer['triangles'] for layer in layers)
    if count < 96 or IGNORE.search(row['label']) or any(IGNORE.search(x['mat']) for x in layers):
        return None
    pose = np.array(row['xform']).reshape(3, 4)
    pos, faces = [], []
    start = 0
    for layer in layers:
        points = layer_buffer(blob, layer['xyz'], '<f4')
        pos.append(points)
        faces.append(layer_buffer(blob, layer['index'], '<i4') + start)
        start += len(points)
    points = np.concatenate(pos) @ pose[:, :3].T + pose[:, 3]
    extent = np.ptp(points, axis=0)
    # Keep the large architectural shells, terrain and major roofs exact.
    if extent.max() > 52. or extent[1] > 26. or extent.max() < .18:
        return None
    faces = np.concatenate(faces)
    if np.linalg.det(pose[:, :3]) < 0:
        faces = faces[:, ::-1]
    simplified = cluster(points, faces)
    if simplified is None:
        return None
    corners, index = simplified
    if len(index) < 4 or (len(index) > count * .88 and len(layers) == 1):
        return None
    centre = .5 * (points.max(axis=0) + points.min(axis=0))
    return tuple(np.floor(centre / CELL).astype(int)), (row['label'], count, len(layers), corners, index)


def build():
    BUILD.mkdir(parents=True, exist_ok=True)
    records = []
    totals = dict(modules=0, clusters=0, source_objects=0, source_surfaces=0,
                  original_triangles=0, shadow_triangles=0, cell_metres=CELL, weld_metres=PITCH)
    with (BUILD / 'ShadowLOD.bin').open('wb') as stream:
        for module, path in sorted(active_modules().items()):
            doc = json.loads(path.with_suffix('.json').read_text(encoding='utf-8-sig'))
            if not doc.get('geometry') or not doc.get('sha256') or doc.get('module') != module:
                continue
            blob = path.with_suffix('.bin').read_bytes()
            groups = defaultdict(list)
            for row in doc['geometry']:
                item = candidates(row, blob)
                if item is not None:
                    groups[item[0]].append(item[1])
            shapes = []
            for members in groups.values():
                names, ntris, nsurfs, positions, indices = zip(*members)
                reduced = sum(map(len, indices))
                if reduced > .82 * sum(ntris) and sum(nsurfs) < 4:
                    continue
                # Compact all surfaces into one position-only caster using
                # a local origin, retaining buildings at their GIS locations.
                points = np.concatenate(positions)
                centre = (points.max(0) + points.min(0)) * .5
                points -= centre
                radius = float(np.linalg.norm(points, axis=1).max())
                offsets = np.cumsum([0] + [len(x) for x in positions[:-1]])
                faces = np.concatenate([idx + base for idx, base in zip(indices, offsets)])
                ref = [stream.tell(), len(points), len(faces)]
                stream.write(points.astype('<f4').tobytes())
                stream.write(faces.astype('<i4').tobytes())
                shapes.append(dict(names=names, triangles=ntris, centre=centre.tolist(), radius=radius, ref=ref))
                totals['source_objects'] += len(names)
                totals['source_surfaces'] += sum(nsurfs)
                totals['original_triangles'] += sum(ntris)
                totals['shadow_triangles'] += reduced
            if shapes:
                records.append(dict(module=module, sha256=doc['sha256'], clusters=shapes))
                totals['modules'] += 1
                totals['clusters'] += len(shapes)
            if totals['modules'] and totals['modules'] % 100 == 0 and shapes:
                print('Shadow modules', totals['modules'], flush=True)
    if not records:
        raise RuntimeError('No eligible published street geometry')
    (BUILD / 'ShadowLOD.manifest').write_text(json.dumps(records, ensure_ascii=False), encoding='utf8')
    print(json.dumps(totals), flush=True)
    (BUILD / 'ShadowLOD.stats').write_text(json.dumps(totals, indent=2) + '\n', encoding='utf8')


if __name__ == '__main__':
    build()

