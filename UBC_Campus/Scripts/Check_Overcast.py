"""Audit actual Cycles and Forward+ files. Does not rewrite older review captures."""
from pathlib import Path
import json, struct, subprocess
from concurrent.futures import ThreadPoolExecutor
import numpy as np
base=Path(__file__).resolve().parents[1]/'Documentation'/'Previews'
src=base/'v008'
out=base/'Godot_Overcast'
views='OakBark,OakBase,OakFork,LibraryReturn,VergeWalk,NorthVerge,StreetNorth,SouthWalk,TowerTurn,GrassBank,NorthLanding,SouthLawn,FountainWalk,NorthAllee,FlagReturn'.split(',')
old='StreetNorth,VergeWalk,GrassBank,NorthLanding,SouthWalk,SouthLawn,FountainWalk,LibraryReturn,NorthAllee,NorthVerge,FlagReturn'.split(',')
def info(path):
    return json.loads(path.read_text(encoding='utf8'))
def read(path):
    with path.open('rb') as f:
        assert struct.unpack('>II',f.read(24)[16:24])==(1600,908),path
        f.seek(-8,2)
        assert f.read(4)==b'IEND',path
    pix=subprocess.check_output(['ffmpeg','-v','error','-threads','1','-i',str(path),'-filter_threads','1','-vf','scale=160:91:flags=area','-pix_fmt','rgb24','-f','rawvideo','-'])
    return np.frombuffer(pix,'u1').astype('f').reshape(91,160,3)
def delta(x,y):return round(float(np.abs(x-y).mean()),3)
for d,sky,bake in [(out,True,True),(out/'Unbaked',True,False),(out/'Constant',False,True)]:
    r=info(d/'Renders.json')
    assert not r['errors'] and r['lightmap_enabled']==bake and r['sdfgi']==sky
    assert r['sky_cards']>0 and r['bark_finishes']>0 and r['taa'] and r['msaa'] and r['ssao']
    assert all(r[v]['size']==[1600,908] for v in views)
v=info(out/'Validation.json')
assert v['rays_hit_of_4096']==4096 and not v['errors'] and v['trees']==1109
report={}
def check(name):
    f=name+'.png'
    ref,both,flat,unbaked=[read(d/f) for d in [src,out,out/'Constant',out/'Unbaked']]
    item=dict(sky_change=delta(both,flat),bake_change=delta(both,unbaked),
              difference_to_cycles=delta(ref,both),constant_to_cycles=delta(ref,flat))
    if name in views[:9]: item['cycles_surface_change']=delta(ref,read(src/'Before'/f))
    if name in old:item['old_godot_to_cycles']=delta(read(base/'Godot_Street'/f),ref)
    assert item['sky_change']>0.01 and item['bake_change']>0.001,(name,item)
    return name,item
with ThreadPoolExecutor(4) as pool:report=dict(pool.map(check,views))
keys=set(k for row in report.values() for k in row)
means={k:round(float(np.mean([r[k] for r in report.values() if k in r])),3) for k in sorted(keys)}
means['matched_11_new']=round(float(np.mean([report[k]['difference_to_cycles'] for k in old])),3)
output=dict(metric='Mean absolute difference, 8-bit RGB, 160x91 area downsampling. Surface change over 9 views, old Godot over 11. No perceptual score.',means=means,views=report)
(out/'Comparison.json').write_text(json.dumps(output,indent=2))
print(means)
