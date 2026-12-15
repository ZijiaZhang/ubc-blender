"""Bake a compact list of low-level lit panes from the Blender street export.

Only optical coordinates from Blender are used. The real-time light budget
stays independent of the number of buildings. No fixture measurements are
implied. Run in the project venv after an exterior production export.
"""
import json
from pathlib import Path
import sys
import struct

import numpy as np
import shapely as shp
from Geo import Heights, read

BASE=Path(__file__).resolve().parents[1]
MALL=BASE/'Exports/Central'
DEST=BASE/'Godot/World/Street/WindowSpill.json'


def transfer():
    result={}
    for lookup in ['PaneUV.bin','PonderosaUV.bin','HousingUV.bin']:
        path=DEST.with_name(lookup)
        if not path.exists():continue
        with path.open('rb') as file:
            while header:=file.read(8):
                length,count=struct.unpack('<II',header)
                tag,label,i=file.read(length).decode('utf8').split('\t')
                result.setdefault(tag,{})[label,int(i)]=np.frombuffer(file.read(8*count),'<f4').reshape((-1,2))
    return result


def panes(folder,tag,override):
    file=folder/tag/tag
    package=json.loads(file.with_suffix('.json').read_text(encoding='utf-8-sig'))
    if not override and not any(key.startswith('Parallax | Window ') for key in package['materials']):return
    with file.with_suffix('.bin').open('rb') as stream:
        def values(channel,width,dtype='<f4'):
            offset,length=layer[channel]
            stream.seek(offset)
            return np.frombuffer(stream.read(length),dtype).reshape(-1,width)
        for mesh in package['geometry']:
            transform=np.asarray(mesh['xform']).reshape(3,4)
            for number,layer in enumerate(mesh['layers']):
                st=override.get((mesh['label'],number))
                if st is None:
                    if not layer['mat'].startswith('Parallax | Window ') or 'uv' not in layer:continue
                    st=values('uv',2).copy()
                    st[:,1]=1.-st[:,1]
                faces=values('index',3,'<i4')
                raw=st[faces]
                cell=np.floor(raw[:,0])
                tile=cell%4.
                size=np.maximum(np.floor(cell*.25)*.125,.40)
                # Same fixed shade, occupancy and dimmer phase as WindowLayers.
                choice=(tile@[.4331,.7697])%1.
                phase=(size@[.179,.283]+choice*3.173)%1.
                area=size[:,0]*size[:,1]
                use=(choice>=.47)&(area>=.72)&(size[:,1]>=.875)
                use&=np.all(np.ptp(raw,axis=1)>.88,axis=1)
                if not np.any(use):continue
                face=faces[use]
                xyz=values('xyz',3)[face]
                middle=.5*(xyz.min(1)+xyz.max(1))@transform[:,:3].T+transform[:,3]
                normal=values('normal',3)[face[:,0]]@transform[:,:3].T
                yield np.column_stack((middle,normal[:,0],normal[:,2],tile[use,1]>=2.,phase[use],area[use]))


def previous_groups(version):
    # Published exports are immutable. Fall back to rebuilding when asked to
    # replay another revision or when an earlier optical transfer was updated.
    registry=BASE/'Godot/Scripts/StreetEditions.gd'
    if version<=38 or not registry.exists() or not DEST.exists():return None
    if f'const LATEST := "v{version-1:03d}"' not in registry.read_text(encoding='utf8'):
        return None
    stamp=DEST.stat().st_mtime_ns
    for source in [Path(__file__),BASE/'Scripts/Geo.py',
                   *(DEST.with_name(n) for n in ('PaneUV.bin','PonderosaUV.bin','HousingUV.bin'))]:
        if source.stat().st_mtime_ns>stamp:return None
    return json.loads(DEST.read_text(encoding='utf8'))


def project(version,append=False):
    from Street_Editions import publish
    ground=Heights()
    mass=shp.union_all([g for _,g in read('buildings')])
    shp.prepare(mass)
    groups=previous_groups(version) if append else None
    first=version if groups is not None else 15
    if groups is None:groups={}
    transfers=transfer() if first==15 else {}
    for rev in range(first,version+1):
        folder=MALL/f'v{rev:03}'
        for tag in json.loads((folder/'Modules.json').read_text(encoding='utf-8-sig')):
            if tag=="ResidenceMall":continue
            groups.pop(tag,None)
            loops=list(panes(folder,tag,transfers.get(tag,{})))
            if not loops:continue
            pts=np.vstack(loops)
            plus=pts[:,[0,2]]+pts[:,3:5]*1.22
            minus=pts[:,[0,2]]-pts[:,3:5]*1.22
            valid=shp.contains_xy(mass,minus[:,0],-minus[:,1])
            valid&=~shp.contains_xy(mass,plus[:,0],-plus[:,1])
            valid&=np.linalg.norm(pts[:,3:5],axis=1)>.98
            height=pts[:,1]-ground.sample(plus*[1.,-1.])
            valid&=(height>.90)&(height<3.55)
            # Keep the strongest opening on each short stretch of wall.
            # Preserve opposing sides on shallow wings and at open arcades.
            chosen={}
            for x,y,z,nx,nz,home,dimmer,area in pts[valid]:
                key=(int(x//3.25),int(z//3.25),round(nx),round(nz))
                power=min(1.,area*.32)*(.72+.43*dimmer)
                if key in chosen and chosen[key][-1]>=power:continue
                chosen[key]=[round(float(v),4) for v in
                    (x+.105*nx,y,z+.105*nz,nx,nz,home,dimmer,power)]
            if chosen:groups[tag]=list(chosen.values())
    publish(DEST,json.dumps(groups,separators=(',',':'))+'\n')
    print('Window spill',len(groups),'facades',sum(map(len,groups.values())),'candidate pools')


if __name__=='__main__':
    project(int(sys.argv[1]),append="--append" in sys.argv[2:])

