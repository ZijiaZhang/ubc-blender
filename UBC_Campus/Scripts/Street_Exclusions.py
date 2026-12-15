"""Recover the original plant instances superseded by the new planters and stone seat.

Hidden objects in Blender do not reliably expose an evaluated world matrix. Read
the exact Godot instance positions and repeat the two original mask tests.
"""
from pathlib import Path
import ast,json
import numpy as np

BASE=Path(__file__).resolve().parents[1]

def superseded():
    folder=BASE/'Exports/Central/v005/Trees'
    specs=json.loads((folder/'plants.json').read_text('utf8'))
    buf=(folder/'plants.bin').read_bytes()
    xz=[]
    for spec in specs:
        if spec['kind']=='tree':continue
        start,size=spec['transform']
        xz.append(np.frombuffer(buf,'<f4',size//4,start).reshape(-1,12)[:,[3,11]])
    p=np.vstack(xz)
    t=np.deg2rad(28)
    xy=(p.astype(float)*[1,-1]-[10.44009164,55.54872128])@np.array([[np.cos(t),-np.sin(t)],[np.sin(t),np.cos(t)]])
    x,y=xy.T
    u,v=x-18.352,np.abs(y+17.68)
    mask=(u>-1)&(u<np.where(v>1.97,.95,1.92))&(v<6.15)
    src=ast.parse((BASE/'Scripts/Street_Planters.py').read_text('utf8'))
    beds=next(ast.literal_eval(h.value) for h in src.body if isinstance(h,ast.Assign) and h.targets[0].id=='BEDS')
    for oid,a,b,r,*_ in beds:
        mask|=(x-a)**2+(y-b)**2 < (r+np.where((a>-80)&(x<a),.43,.12))**2
    return p[mask].tolist()

if __name__=='__main__':
    target=BASE/'Exports/Central/v006/Details/Street.json'
    data=json.loads(target.read_text('utf8'))
    exclusions=superseded()
    assert len(exclusions)==len(data['exclude'])
    data['exclude']=exclusions
    target.write_text(json.dumps(data,ensure_ascii=False,indent=1),encoding='utf8')
    print('Matched hidden plants',len(exclusions))
