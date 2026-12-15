"""Export existing v011 distant window studies only, without changing the scene.

Run on UBC_Phase2_v011.blend with Blender 4.5 after the three route exports.
Pass --module=Backdrop to Pack_Mall_South.gd. The parent build owns Modules.json.
"""
import json
import sys
from pathlib import Path
from types import SimpleNamespace

import bpy
import numpy as np

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import Export_Mall_South as transport


def read(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))


def run():
    scene = bpy.context.scene
    assert scene['ground_version'] == 'v011' and scene.unit_settings.scale_length == 1
    assert (scene['Easting'], scene['Northing']) == (481536, 5457152)
    base = transport.ROOT / 'Exports/Central'
    ground = read(base / 'v006/Ground/index.json')['files']['Context']
    # Some studies were already linked to dedicated facade modules. Also
    # check the shipped manifests, in case collection membership changes.
    used = set()
    for version in ('v009', 'v010', 'v011'):
        for tag in read(base / version / 'Modules.json'):
            if tag != 'Backdrop':
                for row in read(base / version / tag / (tag + '.json'))['geometry']:
                    used.add(row['label'])
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    collection = next(c for c in scene.collection.children if c.name.startswith('23 | Mall backdrop'))
    rows, bays = [], {}
    for ob in collection.objects:
        if ob.type != 'MESH' or not ob.name.endswith(' | Distant bay study') or ob.hide_render:
            continue
        if ob.name in used or any(c.get('godot_module') for c in ob.users_collection):
            print('Already in Godot', ob.name, flush=True)
            continue
        code = ob.name.split(' | ')[0]
        shell = next(o for o in scene.objects if o.name.startswith('BLD_' + code + '_'))
        uid = ob['uid_source']
        assert uid == shell['uid'] == ground[shell.name]['uid'] and uid not in bays
        assert not ob.get('collider') and not ob.get('skip_godot')
        # Compare the saved shell's actual world bounds with the installed
        # ground package. No rebuilding, nudging or duplicate support solids.
        world = np.asarray(shell.matrix_world)
        pts = np.asarray(shell.bound_box) @ world[:3, :3].T + world[:3, 3]
        pts = pts[:, [0, 2, 1]] * [1., 1., -1.]
        ref = ground[shell.name]
        assert np.allclose([pts.min(0), pts.max(0)], [ref['minimum'], ref['maximum']],
                           atol=.001, rtol=0), code
        rows.append(ob)
        bays[uid] = int(ob['window_bays'])
    assert {'BUCH', 'BUTO', 'LASR'} <= {o.name.split(' | ')[0] for o in rows}
    transport.DEST = base / 'v011'
    # Read-only subset preserves evaluated transforms and all material slots.
    subset = SimpleNamespace(name=collection.name, all_objects=rows)
    summary = transport.export_module('Backdrop', subset, dg)
    assert summary['meshes'] == len(rows) and summary['colliders'] == 0
    manifest = read(transport.DEST / 'Backdrop/Backdrop.json')
    for ob, entry in zip(rows, manifest['geometry'], strict=True):
        assert entry['kind'] == 'Detail' and entry['label'] == ob.name
        assert entry['xform'] == transport.xform(ob)
        assert entry['label'] not in used
    print('Context studies', bays, 'total bays', sum(bays.values()), flush=True)


if __name__ == '__main__':
    run()
