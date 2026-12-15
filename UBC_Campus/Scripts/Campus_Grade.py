"""Fit a shallow raised pavement section and close every exposed side.
This is separate from the unchanged class and area audit on Union.npz."""
import numpy as np
from scipy.spatial import cKDTree
from Campus_TIN import area,edges,pairs,keys,OUT,ROT,TOWER,tiles,unmatched
from pathlib import Path
import json
d=np.load(OUT/'Union.npz')
v,f,m,sec=(d[k] for k in ('xyz','tri','mat','sector'))
e=edges(f)
i,j,boundary=pairs(e)
left,right=m[i//3],m[j//3]
sel=left>right
soft,hard=np.where(sel,j,i),np.where(sel,i,j)
contact=(m[soft//3]<10)&(m[hard//3]>=10)&(m[hard//3]<=17)
ss,hh=soft[contact],hard[contact]
ea=e[ss]
a,b=v[ea].transpose(1,0,2)
other=v[f[ss//3,(ss+2)%3]]
normal=np.cross(b-a,other-a);normal/=np.linalg.norm(normal,axis=1)[:,None]
assert (normal[:,2]>0).all()
length=np.linalg.norm((b-a)[:,:2],axis=1)
# The v004 grass and gravel margins already carry close detail in this window.
local=((a[:,:2]+b[:,:2])*.5-TOWER)@ROT.T
x,y=local.T
detail=(x>-81)&(x<45)&(y>-39)&(y<11)&np.isin(m[ss//3],[5,6])&np.isin(m[hh//3],[10,17])
keep=~detail
np.savez(OUT/'Edges.npz',a=a[keep],b=b[keep],normal=normal[keep],hard=m[hh[keep]//3],soft=m[ss[keep]//3])
print('Grass edges',len(ea),length.sum(),'additional',keep.sum(),length[keep].sum(),flush=True)

# Only split diagonals with two contact endpoints. A continuous colour field
# should not paint a stripe across the middle of a walk between these endpoints.
verge=np.zeros(len(v),bool);verge[ea.ravel()]=True
bisect=verge[e].all(axis=1)
bisect[ss]=False;bisect[hh]=False
# Leave survey slivers undivided. A rounded f32 centroid outside the narrowest
# triangles would invert part of the fan far from the campus origin.
alt=2*area(v,f)/np.linalg.norm(v[e[:,0],:2]-v[e[:,1],:2],axis=1).reshape(-1,3).max(axis=1)
thin=alt<.0028
bisect[np.repeat(thin,3)]=False
together=bisect[i]&bisect[j]
bisect[i]=together;bisect[j]=together
splits=np.where(bisect)[0]
ab=e[splits]
skey,ii,inverse=np.unique(keys(ab),return_index=True,return_inverse=True)
mid=v[ab[ii]].mean(axis=1)
midid=np.full(len(e),-1,'i')
midid[splits]=inverse+len(v)
midid=midid.reshape(-1,3)
# Where all three sides touch landscaping, keep a clean sample in the middle.
touch=verge[f].all(axis=1)&(midid<0).all(axis=1)&~thin
alter=np.where((midid>=0).any(axis=1)|touch)[0]
# Subdivide the perimeter to a common centre, retaining the original grade.
centre=v[f[alter]].mean(axis=1)
c=np.arange(len(alter),dtype='i')+len(v)+len(mid)
use=np.ones(len(f),bool);use[alter]=False
tris=[f[use]];ms=[m[use]];sects=[sec[use]]
for k in range(3):
    p=f[alter,k];q=f[alter,(k+1)%3];r=midid[alter,k]
    with_mid=r>=0
    tris.append(np.c_[p,np.where(with_mid,r,q),c])
    ms.append(m[alter]);sects.append(sec[alter])
    tris.append(np.c_[r[with_mid],q[with_mid],c[with_mid]])
    ms.append(m[alter[with_mid]]);sects.append(sec[alter[with_mid]])
v=np.vstack([v,mid,centre]);f=np.vstack(tris);m=np.concatenate(ms);sec=np.concatenate(sects)
print('Contact refinement',len(alter),'faces now',len(f),flush=True)
# Segment distance field in metres. Vertex values can extend past the shader's
# clamped range. This narrows the falloff consistently on both 2 and 8 m grid cells.
parts=np.maximum(1,np.ceil(length/.09).astype('i'))
rows=np.repeat(np.arange(len(parts)),parts)
t=(np.arange(len(rows))-np.repeat(np.cumsum(parts)-parts,parts))/parts[rows]
points=a[rows,:2]+(b[rows,:2]-a[rows,:2])*t[:,None]
idx=cKDTree(points)
distance=idx.query(v[:,:2],workers=6,distance_upper_bound=4.)[0].clip(max=4.)
distance[ea.ravel()]=0.
del idx,points,rows,t
# Distance to a true edge in addition to its midpoints guards against false
# boundary marks at sector crossings or the edge of the garden study.
e=edges(f);i,j,boundary=pairs(e)
walk=np.isin(m,[12,16,17])
pair=walk[i//3]^walk[j//3]
top=np.where(walk[i[pair]//3],i[pair],j[pair])
a,b=e[top].T
count=np.bincount(e[top].ravel(),minlength=len(v))
xy=(v[:,:2]-TOWER)@ROT.T
x,y=xy.T
def inside(x0,y0,x1,y1,r):
    return np.maximum.reduce([x0-x,y0-y,x-x1,y-y1])<=r
# Do not raise a second bed under any of the physical courses, including TIN
# vertices of triangles straddling their cuts.
protect=inside(-85,-35,-66,0,.08)|inside(-7,-36,43,8,.08)|inside(-49,-25,-36,-10,.08)
protect[np.unique(f[walk&protect[f].any(axis=1)])]=True
lift=(count<=2)&~protect
# At singular contacts where four different boundaries meet, join at grade.
height=.015*lift
rim=(count>0)&lift
dup=np.where(rim)[0]
island=np.zeros(len(v),bool);island[f[walk]]=True
inner=island&(count==0)
v[inner,2]+=height[inner]
ids=np.arange(len(v),dtype='i')
ids[dup]=np.arange(len(dup))+len(v)
v=np.vstack([v,v[dup]+np.c_[np.zeros((len(dup),2)),height[dup]]])
distance=np.r_[distance,distance[dup]]
f[walk]=ids[f[walk]]
# Explicit vertical skirts face away from the high side. Taper a return into
# grade if just one of its endpoints is lifted.
A,B=ids[a],ids[b]
s=sec[top//3]
side=np.vstack([np.c_[a,b,A][a!=A],np.c_[b,B,A][b!=B]])
side_s=np.r_[s[a!=A],s[b!=B]]
n_top=len(f)
f=np.vstack([f,side])
sec=np.r_[sec,side_s]
m=np.r_[m,np.full(len(side),20,dtype='u1')]
print('Vertical faces',len(side),'checking closed support',flush=True)
assert not len(unmatched(v,f))
# Calculate normals once across the entire mesh, then split into 266 render
# meshes. Ignore the near-vertical lip in the tangent average.
def norms(v,f):
    a,b,c=v[f].transpose(1,0,2)
    r=np.cross(b-a,c-a)
    return r/np.maximum(np.linalg.norm(r,axis=1)[:,None],1.e-15)
up=norms(v,f[:n_top])
norm=np.zeros_like(v)
for k in range(3):np.add.at(norm,f[:n_top,k],up)
norm/=np.maximum(1e-14,np.linalg.norm(norm,axis=1))[:,None]
v32=v.astype('f')
ar=area(v32,f[:n_top])
print('Float32',ar.min(),(ar<=0).sum(),ar.sum(),'XY vs rectangle',float(ar.sum()-17432576),flush=True)
assert np.all(ar>0) and abs(ar.sum()-17432576.)<.0001
order=sec.argsort(kind='stable')
by_sec=np.split(order,np.cumsum(np.bincount(sec))[:-1])
stats={}
for (name,x,y),faces in zip(tiles(),by_sec):
    used,idx=np.unique(f[faces],return_inverse=True)
    p=v32[used]
    slots=m[faces]
    assert np.isfinite(p).all()
    np.savez(OUT/(name+'.npz'),xyz=p,tri=idx.reshape(-1,3).astype('i'),mat=slots,
             normal=norm[used].astype('f'),distance=distance[used].astype('f'))
    stats[name]=np.bincount(slots,minlength=21).tolist()
(OUT/'Grade.json').write_text(json.dumps(dict(faces_by_code=stats,all_contacts=int(len(ea)),
    verge_m=float(length.sum()),scatter_sites=int(keep.sum()),scatter_m=float(length[keep].sum()),
    return_faces=len(side),grade_faces=n_top,internal_open_edges=0,area_m2=ar.sum(),
    nonpositive_at_float32=int((ar<=0).sum())),indent=1))
