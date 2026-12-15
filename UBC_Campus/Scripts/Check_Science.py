"""Reconcile saved Blender cameras, EPSG:32610, the F11 observation and Godot.
Use --project after the Blender export and no flags after the Godot captures.
"""
from pathlib import Path
import csv
import hashlib
import json
import math
import struct
import sys
from Engineering_Views import project

ROOT=Path(__file__).resolve().parents[1]
DOC=ROOT/'Documentation'
OUT=DOC/'Previews/v015'
SRC=ROOT/'Exports/Central/v015'


def read(path):
    return json.loads(path.read_text(encoding='utf8'))


def stations():
    with (DOC/'Campus_Observations.csv').open(encoding='utf-8-sig') as f:
        f11, = (row for row in csv.reader(f) if row[0]=='F11')
    # Fields 19 and 20 are the stored UTM easting and northing.
    target=(float(f11[19]),float(f11[20]))
    assert math.dist(target,(481721.249163,5456734.428093)) < .002
    rows=list(project(SRC))
    assert len({row[0] for row in rows})==len(rows)==6
    with (OUT/'Sightlines.csv').open('w',encoding='utf8',newline='') as f:
        out=csv.writer(f)
        out.writerow('view module godot_x godot_y godot_z easting northing lat lon true_heading_deg pitch_deg hfov_deg origin nearest_pano_search distance_to_F11_m'.split())
        for row in rows:
            offset=round(math.dist(row[5:7],target),3)
            out.writerow(row+[offset])
            print(row[0],row[7:10],offset)


def frame(path):
    with path.open('rb') as f:
        assert f.read(8)==b'\x89PNG\r\n\x1a\n'
        f.seek(16)
        return struct.unpack('>II',f.read(8))


def check_doors():
    # Intersect the rendered surface, not a simplified physics box.
    from pyproj import Transformer
    survey=read(ROOT/'References/Buildings/ubcv_building_entraces.geojson')['features']
    wgs_to_utm=Transformer.from_crs(4326,32610,always_xy=True)
    entrances=read(OUT/'Walks.json')['entrances']
    for key,uid in [('AquaticMall','VBL10087'),('BeatyMall','VBL10086')]:
        point, = (r['geometry']['coordinates'] for r in survey if
                  r['properties']['BLDG_UID']==uid and r['properties']['ENTRANCE_TYPE']=='Main'
                  and r['properties']['STATUS']=='Current')
        east,north=wgs_to_utm.transform(*point)
        x,_,z=entrances[key]['facade']['position']
        de,dn=481536+x-east,5457152-z-north
        residual=math.hypot(de,dn)
        print(key,'main entrance surface vs GIS in m, E N distance',*(round(t,3) for t in (de,dn,residual)))
        assert residual<1.,(key,point,de,dn)


def check():
    check_doors()
    cams={}
    for tag in read(SRC/'Modules.json'):
        path=SRC/tag
        export=read(path/(tag+'.json'))
        validation=read(path/'Validation.json')
        with (path/(tag+'.bin')).open('rb') as f:
            assert hashlib.file_digest(f,'sha256').hexdigest()==export['sha256']==validation['sha256']
        assert not validation['errors'] and validation['totals']['triangles']==export['triangles']
        cams.update(export['cameras'])
    before=read(OUT/'GodotBefore/Capture.json')
    after=read(OUT/'GodotAfter/Capture.json')
    assert before==after and set(cams)==set(after) and len(cams)==6
    for key,(eye,axis,lens) in cams.items():
        spec=after[key]
        assert math.dist(eye,spec['pose']['origin_m'])<.001
        assert math.dist(axis,[-v for v in spec['pose']['z']])<.0001
        assert abs(math.degrees(2*math.atan(18/lens))-spec['fov_deg'])<.001
        name=key+'.png'
        assert frame(OUT/name)==(1400,795)
        a,b=OUT/'GodotBefore'/name,OUT/'GodotAfter'/name
        assert frame(a)==frame(b)==(1920,1090) and a.read_bytes()!=b.read_bytes()
    dusk=read(OUT/'Dusk/SelectionCapture.json')
    assert set(dusk)=={'ScienceSouth','ScienceNorth'}
    for name,shot in dusk.items():
        assert shot['lighting']['sun_energy']==0 and shot['lighting']['elevation_deg'] < -1.
        assert math.dist(shot['pose']['origin_m'],cams[name][0])<.001
        assert frame(OUT/'Dusk'/(name+'.png'))==(1920,1090)
    for filename,n in [('Walks.json',14),('Walks_v014_recheck.json',22)]:
        data=read(OUT/filename)
        assert not data['errors'] and len(data['walks'])==n
        assert all(w['grounded'] for w in data['walks'].values())
        print(filename,n,'legs',round(data['walked_m'],3),'m',sum(w['air_ticks'] for w in data['walks'].values()),'air ticks')
    print('Verified science modules, cameras, dusk lighting and controller.')


if __name__=='__main__':
    if '--project' in sys.argv:stations()
    else:check()
