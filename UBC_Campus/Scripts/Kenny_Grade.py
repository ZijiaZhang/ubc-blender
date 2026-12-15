"""Resolve the two outdoor levels at the north of Kenny, Garden metres.

UBC survey 8613LD (17 July 2025). See Documentation/Kenny_Grade.md.
The lower surfaces represent the pedestrian court under the recorded bridge.
The bridge and its access link are separate authored meshes.
"""
import json
from pathlib import Path

import bpy
import numpy as np

from Export_Central import read
from Library_Grade import rebuild

SECTOR='SEC_004_011'
X=(-241.,-238.,-235.43,-232.36,-230.76,-225.80,-223.38,-221.,-218.)
Y=(-369.,-365.8,-363.7,-359.,-353.82,-350.,-346.88,-346.76,-345.3,-342.,-339.,-336.)


def split(polygon,axis,cut):
    # Each point carries two plan coordinates and its original barycentric
    # weights. Split only those triangles crossing an actual break line.
    side=polygon[:,axis]-cut
    if side.min()>=-1e-8 or side.max()<=1e-8:
        return [polygon]
    left,right=[],[]
    for i,v in enumerate(polygon):
        a,b=side[i-1],side[i]
        if a*b<0:
            hit=polygon[i-1]+(v-polygon[i-1])*(a/(a-b))
            left.append(hit)
            right.append(hit)
        if b<=0:left.append(v)
        if b>=0:right.append(v)
    return [np.asarray(part) for part in (left,right) if len(part)>=3]


def ease(t):
    t=np.clip(t,0.,1.)
    return t*t*(3.-2.*t)


def height(x,y,z):
    # Lower drain 86.46, west and east flags 86.43 and 86.52.
    # Existing grades continue at the west walk and beyond the footprint.
    low=86.43+.09*np.clip((x+235.42)/10.2,0.,1.)
    low+=.026*np.clip((y+353.21)/5.66,0.,1.)
    low+=.134*ease((x+225.80)/2.42)
    lower=ease((x+241.)/5.57)*ease((-218.-x)/5.38)*ease((y+369.)/5.3)
    bottom=z+(low-z)*lower
    upper=ease((x+241.)/5.57)*ease((-218.-x)/7.8)*ease((-336.-y)/6.)
    top=z+(90.80-z)*upper
    return bottom+(top-bottom)*np.clip((y+346.88)/.12,0.,1.)


def apply(scene):
    source=next(o for o in scene.objects if o.get('sector_id')==SECTOR)
    frame=np.array(scene.objects['EPSG 32610 · Garden frame'].matrix_world)
    inverse=np.linalg.inv(frame)
    dg=bpy.context.evaluated_depsgraph_get()
    me=source.evaluated_get(dg).data
    xyz=read(me.vertices,'co',3)
    corners=read(me.loop_triangles,'loops',3,'i')
    ids=read(me.loops,'vertex_index',1,'i')[corners]
    mat=read(me.loop_triangles,'material_index',1,'i')
    local=xyz@inverse[:2,:3].T+inverse[:2,3]
    tri=local[ids]
    lo,hi=tri.min(axis=1),tri.max(axis=1)
    candidates=(hi[:,0]>X[0])&(lo[:,0]<X[-1])&(hi[:,1]>Y[0])&(lo[:,1]<Y[-1])
    keep=~candidates
    weights,sources=[],[]
    for k in np.flatnonzero(candidates):
        pieces=[np.column_stack([tri[k],np.eye(3)])]
        for axis,lines in enumerate((X,Y)):
            for c in lines:
                if lo[k,axis]<c<hi[k,axis]:
                    pieces=[q for poly in pieces for q in split(poly,axis,c)]
        for piece in pieces:
            for i in range(1,len(piece)-1):
                weights.append(piece[[0,i,i+1],2:])
                sources.append(k)
    if not weights:raise RuntimeError("No Kenny ground intersections")
    w=np.asarray(weights)
    src=np.asarray(sources)
    out=w@xyz[ids[src]]
    position=w@tri[src]
    out[:,:,2]=height(position[:,:,0],position[:,:,1],out[:,:,2])
    # Flattening a pre-existing 15 mm kerb may collapse a very short
    # vertical return. Discard these before exporting the contact surface.
    out=out.astype('f')
    mask=np.linalg.norm(np.cross(out[:,1]-out[:,0],out[:,2]-out[:,0]),axis=1)>1e-7
    return rebuild(scene,source,me,xyz,corners,ids,mat,keep,out[mask],w[mask],src[mask],tiered=True)


def export(scene,store):
    import Export_Central as central
    tile=next(o for o in scene.objects if o.get('sector_id')==SECTOR)
    previous=central.OUT
    try:
        central.OUT=Path(store)/'Approach'
        central.OUT.mkdir(parents=True,exist_ok=True)
        frame=np.array(scene.objects['EPSG 32610 · Garden frame'].matrix_world)
        # Remove legacy ground-cover roots only on the two paved levels.
        corners=((-235.43,-365.78),(-225.80,-365.78),(-225.80,-345.3),(-235.43,-345.3))
        ring=[]
        for x,y in corners:
            p=frame@np.array([x,y,0.,1.])
            ring.append([p[0],-p[1]])
        (central.OUT/'clearings.json').write_text(json.dumps([ring]),encoding='utf8')
        data=central.Glb(SECTOR)
        data.add(tile,'Terrain_'+SECTOR,'Ground')
        data.save()
    finally:
        central.OUT=previous
