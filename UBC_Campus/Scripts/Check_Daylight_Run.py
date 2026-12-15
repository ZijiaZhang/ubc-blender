"""Check continuity, stage metadata and the actual H.264 decode, without touching the renders."""
from pathlib import Path
from PIL import Image
import numpy as np
import json,subprocess
root=Path(__file__).resolve().parents[1]
out=root/'Documentation/Previews/Ultra'
def read(name): return json.loads((out/(name+'.json')).read_text())
def sample(name):
    with Image.open(out/(name+'.png')) as im:
        assert im.size==(2560,1440)
        return np.asarray(im.convert('RGB').resize((320,180)),np.float32)
frames=read('Comparison')
assert not frames['warnings']
assert len(frames['frames'])>=47
assert read('Stages')['shadow_settings']['map']==8192
assert read('Performance')['NearGrass']['near_filter']
assert not read('Performance')['Native']['near_filter']
assert read('Timeline')['last_lamps']>0 and read('Residence')['buildings']==1
for i in range(2,10):
    m=next(v for k,v in read('Stages').items() if k.startswith('%02d_'%i))
    assert abs(m['altitude']-47.885)<.0001 and abs(m['bearing']-208.256)<.0001
pairs={}
for a,b in [('CheckNight','CheckReturn'),('CheckNight','CheckViews'),
            ('11_FinalNight','Night'),('12_FinalRain','Rain'),('10_FinalSunset','Sunset')]:
    pairs[b]=round(float(np.abs(sample(a)-sample(b)).mean()),3)
    assert pairs[b]<4.,(a,b,pairs[b])
for k in ['11_FinalNight','12_FinalRain']:
    m=read('Evening')[k]
    assert m['direct']==0 and m['night']==1 and m['sdfgi']
clip=out/'Library_Dusk.mp4'
raw=subprocess.check_output(['ffmpeg','-v','error','-xerror','-i',str(clip),'-vf','scale=160:90,format=gray','-f','rawvideo','-'])
movie=np.frombuffer(raw,dtype=np.uint8).reshape((-1,90,160))
assert len(movie)==len(read('Film')['sequence'])==480
delta=np.abs(np.diff(movie.astype('float32'),axis=0)).mean(axis=(1,2))
data=dict(locked_images=len(frames['frames']),view_error=pairs,
          video_frames=len(movie),maximum_adjacent_frame_mae=float(delta.max()),
          peak_frame=int(delta.argmax())+1,median_frame_mae=float(np.median(delta)))
print(data)
(out/'Validation.json').write_text(json.dumps(data,indent=2))
