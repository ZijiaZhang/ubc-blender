"""Reconcile the v019 northern extension, exported modules and engine evidence.

Use --terrain after NorthArts_Terrain.py exports the three tile meshes.
Use --project after Build_University.py exports the cameras. Run without
flags after the Godot packs, controller tests and dual-engine captures.
"""
from argparse import ArgumentParser
from collections import Counter
from pathlib import Path
import struct
import numpy as np

import Check_Crossroads as checks
from Check_Science import read


ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT/'Exports/Central/v019'
OUT = ROOT/'Documentation/Previews/v019'
MODULES = {'CIRSMall','ChemPhysMall','TamarackMall','BuchananTower','OceanMall',
           'EngineeringEntries','EngineeringBeds','PiperPlaza','MeadowMall',
           'EaglesHedges','RecNorthMall','GateDetailMall'}
TILES = {'SEC_003_012':40600, 'SEC_003_013':34268, 'SEC_006_013':28323}
SEAMS = {
    ('SEC_003_012','SEC_004_012'):177,
    ('SEC_003_012','SEC_003_013'):194,
    ('SEC_003_013','SEC_004_013'):190,
    ('SEC_005_013','SEC_006_013'):170,
    ('SEC_006_012','SEC_006_013'):151,
}


def turf(index):
    spec = index['grass']
    path = checks.STREET/'NorthTurf.bin'
    assert path.name == spec['file'] and checks.digest(path) == spec['sha256'], path
    raw = path.read_bytes()
    assert len(raw) == spec['bytes'] and spec['cells'] == 434 and spec['tufts'] == 216568
    assert struct.unpack_from('<4sIII',raw) == (b'UBG5',8,434,48)
    cells,counts = Counter(),Counter()
    prior = set()
    offset = 16+20*spec['cells']
    for i in range(spec['cells']):
        x,z,start,n,lo,hi = struct.unpack_from('<hhIIff',raw,16+i*20)
        assert start == offset and (x,z) not in prior and n > 0, (x,z)
        prior.add((x,z))
        tile = f'SEC_{x//32+5:03}_{12-z//32:03}'
        assert tile in TILES, tile
        cells[tile] += 1
        counts[tile] += n
        poses = np.frombuffer(raw,'<f4',count=n*12,offset=start).reshape(n,3,4)
        assert np.isfinite(poses).all() and np.all(np.floor(poses[:,[0,2],3]/8) == [x,z]), (x,z)
        assert poses[:,1,3].min() == lo and poses[:,1,3].max() == hi, (x,z)
        offset += n*48
    assert offset == len(raw) and sum(counts.values()) == spec['tufts']
    for tile,row in index['tiles'].items():
        assert row['tufts'] == counts[tile] and cells[tile] == row['cells'] == row['ground_rays'], tile
        assert row['collapsed_faces'] == 0 and 0 <= row['max_contact_error_m'] < .00001, tile


def seams(rows):
    assert len(rows) == 5 and {tuple(r['pair']):r['matched'] for r in rows} == SEAMS
    assert all(row['max_step_m'] == 0 and row['step_ends'] == 0 for row in rows)


def north():
    folder = SRC/'Ground'
    data = read(folder/'index.json')
    assert data['release'] == 'v019' and data['source'] == 'UBC_Phase2_v018.blend'
    assert set(data['tiles']) == set(TILES) and set(data['files']) == set(TILES)|{'Context'}
    assert set(data['sha256']) == {name+'.glb' for name in data['files']}
    for name,checksum in data['sha256'].items():
        assert checks.digest(folder/name) == checksum, name
    for tile,count in TILES.items():
        layer, = data['files'][tile].values()
        assert layer['source'] == 'ENV_'+tile+'_Ground' and layer['triangles'] == count, tile
        i,j = map(int,tile[4:].split('_'))
        assert layer['minimum'][::2] == [(i-5)*256,(12-j)*256], tile
        assert layer['maximum'][::2] == [(i-4)*256,(13-j)*256], tile
    context = data['files']['Context']
    assert len(context) == len({r['uid'] for r in context.values()}) == 26
    # Five shells are owned by neighbouring tiles, but their footprint
    # bounds cross into the new ground and they must appear only once.
    existing = {row['uid'] for v in ('v006','v014','v016')
                for row in read(SRC.parent/v/'Ground/index.json')['files']['Context'].values()}
    limits = [data['files'][k]['Terrain_'+k] for k in TILES]
    for name,row in context.items():
        assert row['uid'] not in existing, name
        assert any(all(row['minimum'][i] < tile['maximum'][i] and
                       row['maximum'][i] > tile['minimum'][i] for i in (0,2))
                   for tile in limits), name
    assert sum(r['triangles'] for r in context.values()) == 2052
    assert len(set(data['facades'])) == len(data['facades']) == 24
    assert data['coincident_tree_objectids'] == {'6447':'6446','8017':'8005'}
    assert len(data['trees']) == 7
    trees = [pose for group in data['trees'].values() for pose in group]
    assert len(trees) == len({(p[3],p[11]) for p in trees}) == 822
    assert np.isfinite(np.asarray(trees)).all()
    by_tile = Counter(f'SEC_{int(p[3]//256)+5:03}_{12-int(p[11]//256):03}' for p in trees)
    assert by_tile == {k:v['trees'] for k,v in data['tiles'].items()}, by_tile
    seams(data['seams'])
    turf(data)
    print('North terrain verified. Three tiles, 882 shared edge vertices, 26 shells, '
          '822 tree transforms and 216,568 grass tufts.')


def validate(project_only=False,terrain_only=False):
    if not __debug__:
        raise RuntimeError('Validation requires Python assertions. Remove -O.')
    checks.ground()
    north()
    if terrain_only:
        return
    cameras,models = checks.exports(packed=not project_only,src=SRC,modules=MODULES)
    checks.stations(cameras,write=project_only,src=SRC,out=OUT)
    if project_only:
        return
    assert (checks.STREET/'NorthTerrain.scn').stat().st_size > 0
    checks.captures(cameras,out=OUT)
    run = checks.walks(cameras,models,out=OUT)
    assert len(run['retired']) == 15 and len(run['prior_retired']) == 19
    assert run['camera_cycle']['start_index'] == 61
    assert all(c['sightline']['range_m'] > 0 for c in run['cameras'].values())
    assert len(run['crossings']) == 10
    for name,row in run['crossings'].items():
        assert name in run['walks'] and row['first'] != row['second'], name
        assert 0 <= row['delta_at_60mm_m'] <= .035, name
        if not name.endswith('_return'):
            assert name+'_return' in run['crossings'], name
    extension = run['extension']
    seams(extension['seams'])
    assert extension['canopy'] == 822 and extension['extra_fronts'] == 24
    assert (extension['terrain_bodies'],extension['context_bodies']) == (3,26)
    assert (extension['valid_markers'],extension['absent_markers']) == (18,7)
    print('Verified ten northern boundary crossings.')


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--project',action='store_true',help='write projected stations after Blender export')
    mode.add_argument('--terrain',action='store_true',help='check only the inherited and new terrain files')
    args = parser.parse_args()
    validate(args.project,args.terrain)
