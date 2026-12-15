"""Cross-check v010 exports, paired cameras, projection table and deliverables."""
import csv,json,hashlib
from pathlib import Path
from PIL import Image
base=Path(__file__).resolve().parents[1]
export=base/'Exports/Central/v010'
d=base/'Documentation'
pre=d/'Previews/v010'
def load(f):
    return json.loads(f.read_text(encoding='utf-8-sig'))

tags=load(export/'Modules.json')
assert len(tags)==len(set(tags))==6
tallies={}
cameras={}
for tag in tags:
    path=export/tag
    meta=load(path/(tag+'.json'))
    checked=load(path/'Validation.json')
    assert not checked['errors'] and meta['module']==tag and meta['source']=='UBC_Phase2_v010.blend'
    assert meta['sha256']==hashlib.sha256((path/(tag+'.bin')).read_bytes()).hexdigest()==checked['sha256']
    assert (base/'Godot/World/Street'/(tag+'.scn')).stat().st_size>1000
    assert not (set(meta['cameras']) & set(cameras))
    cameras.update(meta['cameras'])
    for k,v in checked['totals'].items():tallies[k]=tallies.get(k,0)+v
for k in ['Walk','Walks','Stations']:
    assert not load(pre/(k+'.json'))['errors']
info=load(pre/'Stations.json')
assert info['grade_edits']==len(load(export/'Grade.json'))==1027
with (d/'IKB_Projection.csv').open(encoding='utf-8-sig') as fp: refs=list(csv.DictReader(fp))
assert [r['id'] for r in refs]==info['panoramas']
assert len(set(r['pano'] for r in refs))==19
locations=load(pre/'GodotStations/Views.json')
pairs=load(pre/'GodotBefore/Views.json')
assert pairs==load(pre/'GodotAfter/Views.json') and len(pairs)==27
assert len(locations)==38
for r in refs:
    raw='GPS_'+r['id']
    assert raw in locations and 'Frame_'+r['id'] in locations
    p=cameras[raw][0]
    assert abs(p[0]-float(r['godot_x']))<.0001 and abs(p[2]-float(r['godot_z']))<.0001
for key in info['posed_cameras']:
    assert key in cameras and key in pairs and (pre/(key+'.png')).is_file()
for tag,poses in [('Before',pairs),('After',pairs),('Stations',locations)]:
    for key in poses:
        with Image.open(pre/('Godot'+tag)/(key+'.png')) as im:
            assert str(im.size)==poses[key][2]
            im.verify()
for pic in pre.glob('*.png'):
    with Image.open(pic) as im:im.verify()
stream=load(pre/'Film.json')['streams'][0]
assert stream['nb_frames']=='840' and (pre/'IKB.mp4').stat().st_size>1000000
for name in ('IKB.html','IKB_Points.html','South_Steps.md','Progress.md'):
    assert (d/name).stat().st_size>1000
report=dict(modules=tags,totals=tallies,pose_pairs=len(pairs),station_pairs=len(refs),
            camera_count=len(cameras),images=len(list(pre.rglob('*.png'))),film=stream,errors=[])
(pre/'Validation.json').write_text(json.dumps(report,indent=2))
print(report)
