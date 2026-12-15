"""Project v018 cameras with --project. After packing, renders and walks, run
without flags to reconcile the two engines against the Blender exports.
"""
import argparse
import csv
import hashlib
import math
from pathlib import Path

from PIL import Image
from Check_Science import frame, read
from Engineering_Views import project


ROOT = Path(__file__).resolve().parents[1]
VERSION = 'v018'
OUT = ROOT / 'Documentation/Previews' / VERSION
SRC = ROOT / 'Exports/Central' / VERSION
STREET = ROOT / 'Godot/World/Street'
MODULES = {'DesignMall','MacMillanMall','HomesMall','ScarfeMall','WoodMall',
           'LadhaMall','NineMall','ThunderbirdKerbs','SouthernRoots'}
FIELDS = ('view module godot_x godot_y godot_z easting northing lat lon '
          'true_heading_deg pitch_deg hfov_deg origin nearest_pano_search').split()

# v018 inherits the verified v016 southern extension, v014 south and v005
# centre. Pin the input meshes and loaded packs instead of duplicating them.
GROUND = {
    'Context.glb': '7f248371f29cefbba52d85cdf3df8a47e368799be264522da89d1dfcfd4afedf',
    'SEC_005_009.glb': '43c0f16ec9221491448754a4980851a6420bf53b3cc216eff6349da6b82117fb',
    'SEC_006_009.glb': '697782f9b715edd90ffba54de47bc0f4147fc125e733fc99f1f01105de95237b',
    'SEC_007_009.glb': '965350538bc2efa8bf894bceccb58051c8a03f89cadeac05161cf32735d363fd',
    'SEC_007_010.glb': 'e9db67a042c41f5c4984b1c05687f2587a886c1e267075e31eecbd4cc8f85c22',
}
PACKS = {
    'Ground.scn': '311d84295c10ab7e7477d538b4aaab77fc3bf9ae77d2318c90e368f1de2670be',
    'SouthTerrain.scn': '7e7f6ad9852f09e57d40bbbf7c66c6975327c04c2912df1c78796770c4646ff9',
    'ThunderbirdTerrain.scn': '5cd6861b855865dd72280fbd8057d59ad5743fb3b613a0ddccae0508af747cc4',
    'ThunderbirdTurf.bin': 'e03d714d50ffa2c88b6b066e4e8518957a4f16d1cf8a6bd962230a13fc79d0a5',
}


def digest(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()


def ground():
    folder = SRC.parent / 'v016/Ground'
    assert not (SRC/'Ground').exists(), 'Unexpected new v018 terrain export'
    for base,files in ((folder,GROUND),(STREET,PACKS)):
        for name,expected in files.items():
            assert digest(base/name) == expected, base/name
    index = folder/'index.json'
    # Normalize Git checkout line endings before hashing text.
    assert hashlib.sha256(index.read_text(encoding='utf8').encode()).hexdigest() == (
        '350a52afd6743f3145635a33f6147f9bb93f8cc4c0cf5f3444cc9574f8fdee54'), index
    data = read(index)
    assert len(data['seams']) == 6 and max(r['max_step_m'] for r in data['seams']) < .0151
    assert len(data['files']['Context']) == 35 and sum(map(len,data['trees'].values())) == 1072
    print('Inherited ground, six seams, 35 context buildings and 1,072 tree records verified.')


def exports(packed,*,src=SRC,modules=MODULES):
    tags = read(src/'Modules.json')
    assert len(tags) == len(modules) and set(tags) == modules, tags
    cams,models = {},{}
    for tag in tags:
        folder = src/tag
        model = read(folder/(tag+'.json'))
        assert model['module'] == tag and model['source'] == f'UBC_Phase2_{src.name}.blend', tag
        binary = folder/(tag+'.bin')
        assert binary.stat().st_size == model['size'] > 0, binary
        assert digest(binary) == model['sha256'], binary
        assert len(model['geometry']) == model['meshes'] > 0, tag
        assert sum(layer['triangles'] for obj in model['geometry']
                   for layer in obj['layers']) == model['triangles'] > 0, tag
        assert model['cameras'], tag
        for name,(eye,axis,lens) in model['cameras'].items():
            assert name not in cams and name.isascii() and name.isalnum(), (tag,name)
            assert len(eye) == len(axis) == 3 and all(map(math.isfinite,(*eye,*axis,lens))), name
            assert lens > 0 and abs(math.hypot(*axis)-1) < 1e-5, name
            cams[name] = tag,eye,axis,lens
        if packed:
            check = read(folder/'Validation.json')
            assert not check['errors'] and check['sha256'] == model['sha256'], (tag,check['errors'])
            assert (STREET/(tag+'.scn')).stat().st_size > 0, tag
            for key in ('triangles','meshes','colliders','pavers','paving_clusters'):
                assert check['totals'][key] == model[key], (tag,key)
            assert set(check['cameras']) == set(model['cameras']), tag
            for key,(eye,axis,lens) in check['cameras'].items():
                verify_pose(cams[key],eye,axis,lens,key)
        models[tag] = model
    print(len(models),'modules,',len(cams),'views,',
          *(f"{sum(m[k] for m in models.values()):,} {k}" for k in ('triangles','meshes','colliders')))
    return cams,models


def verify_pose(camera,eye,axis,lens,key,fov=None):
    tag,expected,direction,mm = camera
    assert math.dist(expected,eye) < .001, (tag,key,'eye')
    assert math.dist(direction,axis) < .0001, (tag,key,'axis')
    assert abs(lens-mm) < .001, (tag,key,'lens')
    if fov is not None:
        assert abs(math.degrees(2*math.atan(18/mm))-fov) < .001, (tag,key,'FOV')


def stations(cams,write=False,*,src=SRC,out=OUT):
    rows = list(project(src))
    assert len(rows) == len(cams) and {r[0] for r in rows} == set(cams)
    for key,tag,*_ in rows:
        assert cams[key][0] == tag, key
    target = out/'Sightlines.csv'
    if write:
        out.mkdir(parents=True,exist_ok=True)
        with target.open('w',encoding='utf8',newline='') as f:
            writer = csv.writer(f,lineterminator='\n')
            writer.writerow(FIELDS)
            writer.writerows(rows)
        print('Projected',len(rows),'WGS84 stations to',target)
    else:
        with target.open(encoding='utf8',newline='') as f:
            assert list(csv.reader(f)) == [FIELDS]+[list(map(str,row)) for row in rows], (
                'Stale camera projection. Rerun with --project',target)


def png(path,dimensions):
    assert frame(path) == dimensions, path
    with Image.open(path) as im:
        im.verify()  # Also reject truncated PNGs and corrupt image chunks.
    with Image.open(path) as im:
        rgb = im.convert('RGB')
        assert any(b-a > 10 for a,b in rgb.getextrema()), ('Flat frame',path)
        return hashlib.sha256(rgb.tobytes()).digest()


def captures(cams,*,out=OUT):
    after = read(out/'GodotAfter/Capture.json')
    assert set(after) == set(cams), set(after)^set(cams)
    frames = {png(out/(name+'.png'),(1200,681)) for name in cams}
    assert len(frames) == len(cams), 'Duplicate Cycles capture'
    for label in ('GodotAfter','GodotBefore','Sun','Dusk'):
        folder = out/label
        if not folder.exists():
            continue
        # A complete main capture is mandatory. Comparison and weather
        # passes can legitimately contain only selected viewpoints.
        files = list(folder.glob('*Capture.json'))
        assert files, folder
        covered = set()
        for path in files:
            shots = read(path)
            assert shots and set(shots) <= set(cams), path
            if path.name == 'Capture.json':
                assert set(shots) == set(cams), path
            for name,spec in shots.items():
                pose = spec['pose']
                verify_pose(cams[name],pose['origin_m'],[-v for v in pose['z']],
                            spec['lens_mm'],name,spec['fov_deg'])
                assert (spec['width'],spec['height']) == (1920,1090), name
                image = folder/(name+'.png')
                pixel_hash = png(image,(1920,1090))
                if name not in covered:
                    assert pixel_hash not in frames, ('Duplicate frame',image)
                    frames.add(pixel_hash)
                lighting = spec['lighting']
                if label == 'GodotBefore':
                    assert spec == after[name], ('Unmatched comparison',name)
                    assert digest(image) != digest(out/'GodotAfter'/image.name), name
                elif label == 'Dusk':
                    assert lighting['sun_energy'] == 0 and lighting['elevation_deg'] < 0, name
                elif label == 'Sun':
                    assert lighting['sun_energy'] > 0 and lighting['overcast'] < .2, name
                elif label == 'GodotAfter':
                    assert lighting['sun_energy'] > 0 and lighting['overcast'] > .9, name
                covered.add(name)
        assert covered == {p.stem for p in folder.glob('*.png')}, folder
        print(label,len(covered),'frames and poses')


def walks(cams,models,*,out=OUT):
    data = read(out/'Walks.json')
    assert not data['errors'], data['errors'][:6]
    assert data['version'] == out.name and data['hz'] == 60
    assert set(data['modules']) == set(models) and set(data['cameras']) == set(cams)
    for tag,row in data['modules'].items():
        for key in ('triangles','meshes','colliders'):
            assert row['bodies' if key=='colliders' else key] == models[tag][key], (tag,key)
    cycle = data['camera_cycle']
    start = cycle['start_index']
    assert cycle['return_index'] == start and cycle['total'] >= start+len(cams)
    assert {r['index'] for r in data['cameras'].values()} == set(range(start,start+len(cams)))
    for key,view in data['cameras'].items():
        assert view['owner'] == cams[key][0], key
        verify_pose(cams[key],view['eye'],view['axis'],view['lens_mm'],key,view['fov_deg'])
    legs = data['walks']
    routes = set(data['terrain'])
    assert routes and set(legs) == routes | {key+'_return' for key in routes}
    for key,row in legs.items():
        assert row['grounded'] and not row['air_ticks'] and row['support_probes'] > 0, key
        assert row['forward_m'] > 0 and abs(row['forward_m']-row['expected_m']) <= .03, key
        assert row['max_drift_m'] <= .10 and row['max_step_m'] <= .23, key
    assert abs(data['walked_m']-sum(r['forward_m'] for r in legs.values())) < .001
    print(len(legs),'controller legs,',round(data['walked_m'],3),'m, no air ticks')
    return data


def validate(project_only=False):
    if not __debug__:
        raise RuntimeError('Validation requires Python assertions. Remove -O.')
    ground()
    cams,models = exports(packed=not project_only)
    stations(cams,write=project_only)
    if not project_only:
        captures(cams)
        walks(cams,models)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--project',action='store_true',help='write Sightlines.csv after the Blender export')
    validate(parser.parse_args().project)
