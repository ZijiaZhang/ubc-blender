"""Verify the complete two-version street gallery and record the file signatures."""
from pathlib import Path
import json, re, hashlib, xml.etree.ElementTree as ET
from struct import unpack
from zlib import crc32, decompress

root=Path(__file__).resolve().parents[1]/'Documentation'
folder=root/'Previews'/'v006'
html=(root/'Street_Study.html').read_text(encoding='utf8')
names=re.findall(r"^\['([a-zA-Z]+)','",html,flags=re.MULTILINE)
assert len(set(names))==len(names)==14
ET.parse(folder/'Plan.svg')
angles=json.loads((folder/'Angles.js').read_text(encoding='utf8').split('=',1)[1].strip().rstrip(';'))
saved=json.loads((folder/'Validation.json').read_text(encoding='utf8'))
assert set(names)<=set(angles)==set(saved['street_cameras'])
for camera in angles:
    assert abs(angles[camera][3]-saved['street_cameras'][camera]['lens_mm'])<.0001
def check(path):
    data=path.read_bytes()
    assert data[:8]==b'\x89PNG\r\n\x1a\n'
    i=8
    idat=[]
    while i<len(data):
        length,tag=unpack('>I4s',data[i:i+8])
        part=data[i+8:i+8+length]
        assert crc32(tag+part)==unpack('>I',data[i+length+8:i+length+12])[0],path
        i+=12+length
        if tag==b'IHDR':assert unpack('>IIBBBBB',part)==(1600,908,16,2,0,0,0)
        if tag==b'IDAT':idat.append(part)
    assert i==len(data) and tag==b'IEND'
    raw=decompress(b''.join(idat))
    assert len(raw)==908*(1600*6+1)
    return dict(path=path.relative_to(folder).as_posix(),bytes=len(data),
                sha256=hashlib.sha256(data).hexdigest(),pixels_sha256=hashlib.sha256(raw).hexdigest())
items={}
for name in names:
    items[name]=[check(p/(name+'.png')) for p in (folder/'Before',folder)]
assert len({x['pixels_sha256'] for pair in items.values() for x in pair})==2*len(names)
report=dict(matched_views=len(names),frame_count=2*len(names),version_order=['v005','v006'],
            dimensions=[1600,908],bits_per_channel=16,channels='RGB',views=items)
(folder/'Renders.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
print('Gallery PNGs passed',len(names)*2,'images',len(names),'matched views')
