"""Audit the 11 pairs of stills against the matching Cycles renders."""
from pathlib import Path
import subprocess, json, struct
import numpy as np
base = Path(__file__).resolve().parents[1] / 'Documentation/Previews'
out = base / 'Godot_Street'
shots = 'StreetNorth VergeWalk GrassBank NorthLanding SouthWalk SouthLawn FountainWalk LibraryReturn NorthAllee NorthVerge FlagReturn'.split()
results = {}
for enabled, d in [(True,out), (False, out/'Unbaked')]:
    meta = json.loads((d/'Renders.json').read_text(encoding='utf8'))
    assert meta['lightmap_enabled'] == enabled and not meta['errors']
    assert all(meta[k]['size'] == [1600,908] for k in shots)
def read_png(path):
    with path.open('rb') as f:
        assert struct.unpack('>II',f.read(24)[16:24]) == (1600,908), path
    raw = subprocess.check_output(['ffmpeg','-v','error','-i',str(path),'-vf','scale=160:91:flags=area','-pix_fmt','rgb24','-f','rawvideo','-'])
    return np.frombuffer(raw,dtype=np.uint8).reshape(91,160,3).astype(np.float64)
for i,name in enumerate(shots):
    image = name + '.png'
    ref = read_png(base/('v006' if i < 8 else 'v007')/image)
    lit, plain = read_png(out/image), read_png(out/'Unbaked'/image)
    assert not np.array_equal(lit,plain),name
    results[name] = dict(bake_on=round(float(np.abs(ref-lit).mean()),3), bake_off=round(float(np.abs(ref-plain).mean()),3))
report = {'metric':'Mean absolute difference from Blender per 8-bit RGB channel, full frame area scaled to 160 x 91. Lower is closer. B excludes oak canopy shading.', 'views':results, 'average':{k:round(sum(v[k] for v in results.values())/len(results),3) for k in ('bake_on','bake_off')}}
(out/'Comparison.json').write_text(json.dumps(report,indent=2),encoding='utf8')
print(report)
