"""Convert raw per-vertex Cycles illumination to linear outdoor occlusion for Godot."""
from pathlib import Path
import json
import numpy as np

base=Path(__file__).resolve().parents[1]
out=base/'Exports'/'Central'/'v006'/'Lighting'
meta=json.loads((out/'ArchitectureTargets.json').read_text('utf-8'))
data=np.load(out/'ArchitectureBake.npz')
light=data['rgb'].astype('d')
normal=data['normals']
faces=data['triangles']
assert len(light)==sum(item['vertices'] for item in meta)
# Preserve the real-time environment's sky gradient. Compare each vertex to
# broad open-sky values at the same inclination, then retain indirect colour
# only weakly to avoid amplifying the blue cast twice.
expected=np.interp(normal[:,2],[-1.,-.55,0.,.55,1.],[.38,.51,.80,.995,1.084])
lum=light.mean(1)
scaled=(.79*lum[:,None]+.21*light)/expected[:,None]
scaled=np.clip(scaled,.0,1.115)
# Avoid hard edge bleeding. Only indices sharing both position and split
# normals in the original glTF surface can exchange irradiance.
count=np.bincount(faces.ravel(),minlength=len(light)).astype('d')
for j in range(2):
    mean=scaled[faces].mean(1)
    accum=np.zeros_like(scaled)
    for axis in range(3):
        np.add.at(accum,faces[:,axis],mean)
    avg=accum/np.maximum(1.,count[:,None])
    scaled=.46*scaled+.54*avg
# Limit same-surface contact darkening under previously baked albedo patina.
# In particular, tiny recessed bevels can return fully occluded samples.
scaled=.39+.65*np.power(scaled,.65)
scaled[count==0]=1.
rgba=np.ones((len(light),4),'<f4')
rgba[:,:3]=np.clip(scaled/1.12,.0,1.)
assert np.isfinite(rgba).all()
rgba.tofile(out/'ArchitectureLight.bin')
report=dict(scene='UBC_Phase2_v006.blend',source='Godot/World/Street/Architecture.scn',
    target='Godot/World/Street/LitArchitecture.scn',engine='Cycles',passes=['DIFFUSE_DIRECT','DIFFUSE_INDIRECT'],
    surfaces=len(meta),vertices=len(light),triangles=len(faces),receiver_offset_m=.0012,
    inward_m=.002,samples=int(data['samples']),seconds=round(float(data['seconds']),2),
    excluded='Glass, water, spray and highly metallic materials',unsampled=int(np.sum(count==0)),
    raw_percentiles=np.percentile(lum,[0,10,25,50,75,90,100]).round(4).tolist(),
    multiplier_percentiles=np.percentile(scaled.mean(1),[0,10,25,50,75,90,100]).round(4).tolist())
(out/'ArchitectureBake.json').write_text(json.dumps(report,indent=2),encoding='utf8')
print('Architecture light transfer',report,flush=True)
