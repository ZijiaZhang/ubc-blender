"""Non-destructive south plaza grading on the existing UTM terrain vertices."""
from pathlib import Path
import json
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
STORE=ROOT/'Exports/Central/v010'
NAMES=['SEC_004_012','SEC_005_012','SEC_004_013','SEC_005_013']
FRAME=np.array([[.88294759286,.46947156279],[-.46947156279,.88294759286]])
BASE=np.array([10.44009164,55.54872128])
START=48.12
WEST=-56.935
EAST=-53.635
SEATS=[-37.71,-39.91,-41.914,-43.62,-45.627,-47.702]
PITCH=1.458
RISE=.165
LEVEL=84.50

def corrections():
    changed={}
    for key in NAMES:
        with np.load(ROOT/'Build/Campus'/(key+'.npz')) as source:
            xyz=source['xyz'].astype(float)
            tri=source['tri'];labels=source['mat']
        x,y=((xyz[:,:2]-BASE)@FRAME.T).T
        s=-y-START
        old=xyz[:,2]
        z=old.copy()
        hard=np.zeros(len(z),bool)
        hard[tri[labels==17].ravel()]=True
        apron=hard&(x>=-62.586)&(x<=-37.695)&(y<-39.70)&(y>=-47.81)
        apron|=hard&(x>=-62.586)&(x<-56.934)&(y<-47.80)&(y>=-50.72)
        z[apron]=LEVEL
        # Match stair bearing / hardscape edge. Leave the original grid outside
        # the concrete and cedar structures untouched, including the high path.
        shaft=(x>=WEST-.04)&(x<=EAST+.04)&(s>-.42)&(s<16.56)
        seats=(x>=EAST-.05)&(s>=-.42)&(s<PITCH*6+.22)
        end=np.array(SEATS)[np.clip((s/PITCH).astype(int),0,5)]
        seats &= (x<=end+.10)|(hard&(x<=-37.695))
        mask=shaft|seats
        z[mask]=LEVEL+np.maximum(0,s[mask]-.55)*.335
        z[shaft & (s>=14.58)]=89.385
        # A few triangles on the east ends of the benches extend into the
        # planting. Limit their high vertices to avoid breaking through boards.
        for j,e in enumerate(SEATS):
            m=(x>=EAST-.1)&(x<=e+.12)&(s>=j*PITCH-.06)&(s<=(j+1)*PITCH+.12)
            z[m]=np.minimum(z[m],LEVEL+.495*(j+1)-.105)
        for i in np.where(abs(z-old)>.00005)[0]:
            changed[tuple(xyz[i])]=float(z[i])
    return changed

def write(changed):
    STORE.mkdir(parents=True,exist_ok=True)
    p=STORE/'Grade.json'
    p.write_text(json.dumps([[*v,z] for v,z in changed.items()],indent=1))
    print('Height edits',len(changed),'max delta',max(abs(k[2]-v) for k,v in changed.items()))

def apply(scene):
    changed=corrections()
    done=set()
    tally={}
    for o in scene.objects:
        if o.get('sector_id') not in NAMES:continue
        a=np.empty((len(o.data.vertices),3),dtype='f')
        o.data.vertices.foreach_get('co',a.ravel())
        indices=np.where((a[:,0]>-40)&(a[:,0]<20)&(a[:,1]>-40)&(a[:,1]<12))[0]
        matches=[(int(i),tuple(a[i].astype(float))) for i in indices if tuple(a[i]) in changed]
        if not matches:continue
        assert not o.data.shape_keys
        o.shape_key_add(name='Basis',from_mix=False)
        grade=o.shape_key_add(name='Stair C | seat foundations and terrace',from_mix=False)
        for i,k in matches:
            grade.data[i].co.z=changed[k]
            done.add(k)
        grade.value=1
        tally[o['sector_id']]=len(matches)
    assert len(changed)==len(done),(len(changed),len(done))
    write(changed)
    return tally
if __name__=='__main__':write(corrections())
