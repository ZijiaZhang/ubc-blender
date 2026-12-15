"""Publish measured model coverage and a local, image-only render comparator."""
import csv,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
DOC=ROOT/'Documentation'
OUT=DOC/'Previews/v012'
def rows(p):
    with p.open(encoding='utf-8-sig') as f:return list(csv.DictReader(f))
def load(p):return json.loads(p.read_text(encoding='utf-8'))
def inventory():
    data=load(OUT/'Build.json')['Envelope']
    doors=rows(ROOT/'Build/Elevations/Doorways.csv')
    assert len(doors)==285 and max(float(d['shift']) for d in doors)<=1.7
    index={r['code']:r for r in rows(DOC/'Facade_Routes.csv')}
    items={r['code']:r for r in data['entries']}
    tagged={'CHEM':'ChemMall','ANGU':'BusinessMall','DLAM':'BusinessMall','BART':'ArtsMall','LASR':'ArtsMall'}
    assert len(index)==449 and not items.keys() & data['preserved'].keys()
    assert items.keys() | data['preserved'].keys()==index.keys()
    with (DOC/'Envelope_Studies.csv').open('w',encoding='utf-8-sig',newline='') as f:
        keys=['code','uid','name','district','v012_scope','v013_frontage','region','family','surface','walls','bays','entrances','max_projection_m','triangles','refs']
        w=csv.DictWriter(f,keys);w.writeheader()
        for k,r in sorted(index.items()):
            m=items.get(k,{})
            if m:assert m['uid']==r['uid']
            rec={i:r[i] for i in ('code','uid','name','district')}
            rec.update(m)
            rec['v012_scope']='inferred, unverified' if m else data['preserved'][k]
            if k in tagged:rec.update(v012_scope='frontage study, partially referenced',region=tagged[k])
            rec['v013_frontage']={'OAB':'AdminMall','MATH':'MathMall','MATX':'MathMall','AUDI':'TheatreMall'}.get(k,'')
            dist=[float(d['shift']) for d in doors if d['code']==k]
            assert len(dist)==m.get('entrances',0)
            if dist:rec['max_projection_m']=max(dist)
            w.writerow(rec)
    print('Entries',len(items),'buildings with entrances',len(set(d['code'] for d in doors)),
          'max shift',max(float(d['shift']) for d in doors))
def check(OUT):
    before,after=[load(OUT/('Godot'+variant)/'Capture.json') for variant in ('Before','After')]
    assert len(after)==6 and before==after,'Comparison poses, lighting, or frame metadata differ'
    assert not load(OUT/'Walks.json')['errors']
    for k in before:
        for folder in ('','GodotBefore','GodotAfter'):
            assert (OUT/folder/(k+'.png')).stat().st_size>100000
    print(OUT.name,'Six matched viewpoints and lighting settings')
    paths=load(OUT/'Walks.json')
    walks=[v for k,v in paths.items() if isinstance(v,dict) and 'forward_m' in v]
    assert all(v['grounded'] and not v['air_ticks'] for v in walks)
    print(len(walks),sum(w['forward_m'] for w in walks),'m')
    if OUT.name=='v013':
        assert len(walks)==14 and len(paths['cameras'])==12
        assert all(f['lighting']['overcast']>.9 for f in after.values())
        assert all((OUT.parent/'v012'/'Campus'/d/(k+'.png')).is_file()
            for k in 'KAIS_W APR1_E ACD1_E WHM2_E MOA_S ALUM_W GEOG_E NEST_W BIOL_E'.split() for d in ('','Before'))
if __name__=='__main__':
    inventory()
    check(OUT)
    check(OUT.parent/'v013')
