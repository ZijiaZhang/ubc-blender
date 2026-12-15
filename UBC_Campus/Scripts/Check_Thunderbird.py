"""Check v016 geographic alignment, exports, dual-engine frames and walks."""
import csv, hashlib, math, struct, sys
from pathlib import Path
from pyproj import Transformer
from Engineering_Views import project
from Check_Science import read,frame

ROOT=Path(__file__).resolve().parents[1]
DOC=ROOT/'Documentation'
OUT=DOC/'Previews/v016'
SRC=ROOT/'Exports/Central/v016'
PANO={
    'SouthernNorth':(49.260552,-123.2493124,332.,'CIHM0ogKEICAgIDL0oWglAE','UBC Studios 2019-07'),
    'SouthernSouth':(49.2598981,-123.2487787,332.,'CIHM0ogKEICAgIDyzdn2Mg','date unconfirmed'),
    'ThunderbirdWalk':(49.2593213,-123.248172,321.,'htNfSRe80nCqjpDxcNbaDg','Google 2024-08')}


def stations():
    rows=list(project(SRC))
    assert len(rows)==len(set(row[0] for row in rows))==13
    trans=Transformer.from_crs(4326,32610,always_xy=True)
    with (OUT/'Sightlines.csv').open('w',encoding='utf-8',newline='') as f:
        out=csv.writer(f,lineterminator='\n')
        out.writerow('view module godot_x godot_y godot_z easting northing lat lon true_heading_deg pitch_deg hfov_deg origin nearest_pano_search reference_id offset_m heading_residual_deg'.split())
        for row in rows:
            extra=['','','']
            if row[0] in PANO:
                lat,lon,heading,code,source=PANO[row[0]]
                delta=math.dist(row[5:7],trans.transform(lon,lat))
                residual=(row[9]-heading+180)%360-180
                print(row[0],round(delta,4),round(residual,4))
                assert delta<.03 and abs(residual)<.1
                row[12]=source
                extra=[code,round(delta,4),round(residual,4)]
            out.writerow(row+extra)


def validate():
    cams={}
    triangles=meshes=bodies=0
    for tag in read(SRC/'Modules.json'):
        folder=SRC/tag
        model=read(folder/(tag+'.json'))
        tests=read(folder/'Validation.json')
        with (folder/(tag+'.bin')).open('rb') as f:
            assert hashlib.file_digest(f,'sha256').hexdigest()==model['sha256']==tests['sha256']
        assert not tests['errors'] and tests['totals']['triangles']==model['triangles']
        triangles+=model['triangles']
        meshes+=tests['totals']['meshes'];bodies+=tests['totals']['colliders']
        cams.update(model['cameras'])
    print(triangles,'triangles',meshes,'meshes',bodies,'colliders')
    ground=read(SRC/'Ground/index.json')
    assert len(ground['seams'])==6 and len(ground['files']['Context'])==35
    assert max(t['max_step_m'] for t in ground['seams'])<.0151
    assert sum(map(len,ground['trees'].values()))==1072
    turf=ROOT/'Godot/World/Street/ThunderbirdTurf.bin'
    with turf.open('rb') as f:
        magic,cell,count,step=struct.unpack('<4sIII',f.read(16))
        assert (magic,cell,count,step)==(b'UBG5',8,1846,48)
        n=0
        for i in range(count):
            x,z,offset,amount,lo,hi=struct.unpack('<hhIIff',f.read(20))
            assert 0<=x<96 and 64<=z<128 and (x>=64 or z>=96)
            assert offset==16+20*count+n*step and hi>=lo
            n+=amount
        assert n==827127 and offset+amount*step==turf.stat().st_size
    captures=read(OUT/'GodotAfter/Capture.json')
    assert len(cams)==13 and set(cams)==set(captures)
    for name,(eye,axis,lens) in cams.items():
        spec=captures[name]
        assert math.dist(eye,spec['pose']['origin_m'])<.001
        assert math.dist(axis,[-v for v in spec['pose']['z']])<.0001
        assert abs(math.degrees(2*math.atan(18/lens))-spec['fov_deg'])<.001
        assert frame(OUT/(name+'.png'))==(1200,681)
        assert frame(OUT/'GodotAfter'/(name+'.png'))==(1920,1090)
    night=read(OUT/'Dusk/SelectionCapture.json')
    assert set(night)=={'SouthernNorth','ThunderbirdWalk'}
    for name,frame_data in night.items():
        assert frame_data['lighting']['sun_energy']==0
        assert math.dist(frame_data['pose']['origin_m'],cams[name][0])<.001
        assert frame(OUT/'Dusk'/(name+'.png'))==(1920,1090)
    for file in ('Walks','Walks_v014_recheck','Walks_v015_recheck'):
        data=read(OUT/(file+'.json'))
        assert not data['errors'],data['errors'][:6]
        if file=='Walks':assert len(data['crossings'])==12 and len(data['cameras'])==13 and len(data['walks'])>=74
        print(file,len(data['walks']),round(data['walked_m'],3),'m',
              sum(r['air_ticks'] for r in data['walks'].values()),'air ticks')


if __name__=='__main__':
    if '--project' in sys.argv:stations()
    else:validate()
