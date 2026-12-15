"""Verify v020 modules, shared ground, captured cameras and walked routes.

--terrain checks the shared v016 and v019 files. --project additionally
writes v020 sightlines from the Blender exports. With neither option the
checker compares both engines and validates all saved evidence read-only.
"""
from argparse import ArgumentParser
from pathlib import Path
import hashlib

import Check_Crossroads as checks
import Check_University as university


ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT/'Exports/Central/v020'
OUT = ROOT/'Documentation/Previews/v020'
VIEWS = {
    'BrimacombeMall':('BrimacombeFront','BrimacombeWest','EngineeringBridge'),
    'StoresMall':('StoresGreenhouse','StoresAnnex','StoresLane'),
    'HawthornMall':('CascaraLane','SumacWest','HawthornCourt'),
    'BookstoreMall':('BookstoreNorth','BookstoreEast'),
    'MusicMall':('MusicFront',),
    'SmithMall':('SmithFront','SmithSouth'),
    'SrcMall':('SrcNorth','SrcEntry'),
    'PoolMall':('PoolNorth','PoolSouth'),
    'StepPool':('UpperCrossing','LowerWeirs'),
    'BoulevardBeds':('PlaneWalk','DogwoodEdge'),
    'KeevilMall':('KeevilWest','KeevilEast'),
}


def ground():
    checks.ground()
    university.north()
    assert not (SRC/'Ground').exists(), 'Unexpected v020 terrain export'
    index = university.SRC/'Ground/index.json'
    assert hashlib.sha256(index.read_text(encoding='utf8').encode()).hexdigest() == (
        '0ae74bfd1b17fc5a1756ad4d6edf56e3ee7dc389d49314a9a782a85896123cf7'), index
    terrain = checks.STREET/'NorthTerrain.scn'
    assert checks.digest(terrain) == 'e2b2173fa993e30c0ee692dfe9895fe2396121d77f6f234e9dc7049cd8e6657b', terrain


def validate(project_only=False,terrain_only=False):
    if not __debug__:
        raise RuntimeError('Validation requires Python assertions. Remove -O.')
    ground()
    if terrain_only:
        return
    cameras,models = checks.exports(packed=not project_only,src=SRC,modules=set(VIEWS))
    assert list(models) == list(VIEWS), list(models)
    for tag,names in VIEWS.items():
        assert tuple(models[tag]['cameras']) == names, tag
    checks.stations(cameras,write=project_only,src=SRC,out=OUT)
    if project_only:
        return
    checks.captures(cameras,out=OUT)
    run = checks.walks(cameras,models,out=OUT)
    assert len(run['retired']) == 24 and len(run['prior_retired']) == 15
    assert run['camera_cycle']['start_index'] == 83
    assert len(run['walks']) == 90
    for name,view in run['cameras'].items():
        assert view['sightline']['range_m'] > 0, name
    rows = run['water_crossings']
    assert [r['surface'] for r in rows] == ['Bridge']*5+['Apron']*3
    for row in rows:
        x,y = row['station']
        if row['surface']=='Bridge':
            fraction = (x+9.309825)/(10.887442+9.309825)
            assert .10 < fraction < .92
            assert abs(y-(-286.28964+11.879587*fraction)) < .002
            height = 90.813-.089*fraction
        else:
            assert abs(x-93.8) < .001 and -278.01 < y < -275.99
            assert 1.30 <= row['clearance_m'] <= 1.46
            height = 86.888-.018*1.8-.0076*(y+280.)-.002
        assert abs(row['height_m']-height) <= .025
        assert abs(row['height_m']-row['ground_m']-row['clearance_m']) < .0001
    assert len({tuple(r['station']) for r in rows}) == 8
    print('Verified five bridge heights and three raised East Mall stations.')


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--project',action='store_true',help='project v020 views from Blender exports')
    mode.add_argument('--terrain',action='store_true',help='check the inherited terrain files only')
    args = parser.parse_args()
    validate(args.project,args.terrain)
