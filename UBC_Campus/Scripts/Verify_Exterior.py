"""Offline integrity checks. The preview set does not certify as-built detail."""
import csv, json, hashlib, collections
from pathlib import Path
from PIL import Image
BASE=Path(__file__).resolve().parents[1]
D=BASE/'Documentation'
Q=D/'Previews/v011'
def read(path):return json.loads(path.read_text(encoding='utf-8-sig'))
def table(name):
    with (D/name).open(encoding='utf-8-sig') as f:return list(csv.DictReader(f))
def verify():
    coverage=read(Q/'Coverage.json')
    faces=table('Facade_Review.csv')
    seen=table('Campus_Observations.csv')
    pending=table('Exterior_Pending.csv')
    assert len({r['pano'] for r in seen})==len(seen)==coverage['observations']
    assert len(faces)==1796 and set(collections.Counter(r['uid'] for r in faces).values())=={4}
    assert {r['uid'] for r in pending}=={r['uid'] for r in faces if r['model']=='mass' and r['observations']}
    assert len(pending)==coverage['pending_with_reference']
    counts={}
    for folder in ['Perimeter','Orbit']:
        ref={r['camera'] for r in faces if folder=='Orbit' or r['x']}
        assert set(read(Q/folder/'Views.json'))==ref
        hashes=set()
        for name in ref:
            path=Q/folder/(name+'.jpg')
            with Image.open(path) as im:
                assert im.size==(640,360)
                im.load()
            hashes.add(hashlib.sha256(path.read_bytes()).hexdigest())
        counts[folder]={'images':len(ref),'unique':len(hashes)}
    for light in ['','Cloud']:
        a,b=[read(Q/('Godot'+light+key)/'Views.json') for key in ['Before','After']]
        assert a==b and len(a)==6
        for key in a:
            files=[Q/('Godot'+light+folder)/(key+'.png') for folder in ['Before','After']]
            assert files[0].read_bytes()!=files[1].read_bytes()
            for name in files+[Q/('Soft' if light else '')/(key+'.png')]:
                with Image.open(name) as im:
                    assert abs(im.width/im.height-1.76)<.012
                    im.verify()
    stations=read(Q/'GodotStations/Views.json')
    assert len(stations)==18
    for k in stations:
        with Image.open(Q/'GodotStations'/(k+'.png')) as im:
            assert im.size==(1440,816)
            im.verify()
    exported=BASE/'Exports/Central/v011'
    mods={}
    for key in read(exported/'Modules.json'):
        info=read(exported/key/(key+'.json'))
        assert info['sha256']==hashlib.sha256((exported/key/(key+'.bin')).read_bytes()).hexdigest()
        assert (BASE/'Godot/World/Street'/(key+'.scn')).is_file()
        mods[key]={k:info[k] for k in ('triangles','meshes','pavers','paving_area_m2','colliders')}
    walks=read(Q/'Walks.json')
    assert not walks['errors']
    tests=[v for v in walks.values() if isinstance(v,dict) and 'forward_m' in v]
    assert len(tests)==8 and all(t['grounded'] and not t['air_ticks'] and not t.get('blocked') for t in tests)
    assert read(Q/'Film.json')['streams'][0]['nb_frames']=='720'
    report=dict(contact_sheets=counts,modules=mods,matched_pose_pairs=12,station_images=len(stations),
               capsule_tests=len(tests),walked_m=round(sum(t['forward_m'] for t in tests),2),
               checks_in_both_directions=sum(t.get('stations',0) for t in tests),
               all_sides=len(faces),surveyed=len(seen),mass_only_with_reference=len(pending))
    (Q/'Verification.json').write_text(json.dumps(report,indent=2))
    print(report)
if __name__=='__main__':verify()
