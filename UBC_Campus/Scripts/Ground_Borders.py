"""Measure planted edges of the refined TIN, sample dressing in continuous local metres."""
from pathlib import Path
import numpy as np, shapely as s
from scipy.spatial import cKDTree
from Scatter_Vegetation import anchor
dest=Path(__file__).resolve().parents[1]/'Build'/'Ground'
d=np.load(dest/'Site.npz')
v,f,m=d['xyz'],d['tri'],d['mat']
c=v[f,:2].mean(axis=1)
active=(c[:,0]>-81)&(c[:,0]<45)&(c[:,1]>-39)&(c[:,1]<11)
edges=f[active][:,[[0,1],[1,2],[2,0]]].reshape(-1,2)
mat=np.repeat(m[active],3)
sort=np.argsort(edges.min(axis=1).astype(np.int64)*len(v)+edges.max(axis=1))
a,b=sort[:-1],sort[1:]
hit=(edges[a]==edges[b,::-1]).all(axis=1)
i,j=a[hit],b[hit]
sel=np.isin(mat[j],[5,6])
i,j=np.where(sel,j,i),np.where(sel,i,j)
sel=np.isin(mat[i],[5,6])&np.isin(mat[j],[10,17])
i=i[sel];j=j[sel]
ends=v[edges[i],:2];p=ends[:,0];delta=ends[:,1]-p
length=np.linalg.norm(delta,axis=1)
n=np.column_stack([-delta[:,1],delta[:,0]])/np.maximum(.000001,length[:,None])
# Bind grit and regrowth to the measured slope, reject impossible position/material combinations.
rng=np.random.default_rng(61491)
near=np.where(((p[:,0]>-38)&(p[:,0]<8)&(p[:,1]>-26)&(p[:,1]<-7)),1.,.15)
print('Border length',round(length.sum(),2),'m')
def sample(per_m,lo,hi):
    idx=np.repeat(np.arange(len(p)),rng.poisson(per_m*near*length))
    xy=p[idx]+rng.random((len(idx),1))*delta[idx]
    offset=rng.uniform(lo,hi,len(idx))
    xy+=n[idx]*offset[:,None]
    return np.column_stack((xy,offset,mat[i[idx]],mat[j[idx]],n[idx]))
crumb=sample(226,-.057,.105);grass=sample(72,.002,.135);weed=sample(7.2,.012,.16)
# Granite chips within lightly recessed aggregate landings.
path=f[(m==10)&(c[:,0]>-36)&(c[:,0]<-9)&(c[:,1]>-18)&(c[:,1]<-6.9)]
A,B,C=v[path,:2].transpose(1,0,2)
area=.5*np.abs((B[:,0]-A[:,0])*(C[:,1]-A[:,1])-(B[:,1]-A[:,1])*(C[:,0]-A[:,0]))
k=np.repeat(np.arange(len(path)),rng.poisson(122*area))
uv=rng.random((len(k),2));uv[uv.sum(axis=1)>1]=1-uv[uv.sum(axis=1)>1]
ps=A[k]+(B[k]-A[k])*uv[:,0:1]+(C[k]-A[k])*uv[:,1:2]
trail=np.c_[ps,np.full((len(ps),5),-1.)]
offsets=np.cumsum([len(x) for x in (crumb,grass,weed)])
full=np.vstack([crumb,grass,weed,trail])
z,h=anchor(v,f,full[:,:2])
result=np.column_stack([full[:,:2],z,full[:,2:],m[h]])
step=d['steps'];cross=d['cross'];w=d['width'].item()
sides=cross[:,:,0]
L=sides+(w+.02)*cross[:,:,1];R=sides-(w+.02)*cross[:,:,1]
foot=s.union_all(s.polygons(np.stack([R[:,0],R[:,1],L[:,1],L[:,0]],axis=1)))
z0=~s.contains_xy(foot.buffer(.01),result[:,0],result[:,1])
gather={}
for nm,arr in zip(['crumb','grass','weed','trail'],np.split(np.c_[result,z0],offsets)):
    code=arr[:,8]
    allow=(arr[:,-1]>0)&((code==10) if nm=='trail' else np.isin(code,[5,6,10] if nm=='crumb' else [5,6]))
    x,y=arr[:,0],arr[:,1]
    field=.5*np.sin(2.6*x+5.2*y)+.29*np.cos(4*y+7.4*x)+.29*np.sin(11.6*y-7*x)
    if nm=='crumb':
        spill=(arr[:,-1]>0)&(code==17)&(arr[:,3]>-.039)&(field>.24)
        arr[spill,2]+=.015
        allow|=spill
    if nm=='grass':allow&=field>-.46
    if nm=='weed':allow&=field>.18
    gather[nm]=arr[allow,:-1]
    print(nm,len(gather[nm]))
# Along the route the old outline has changed. Query distance when fitting existing understory.
outline=s.Polygon(d['walk'])
line=s.segmentize(outline.boundary,.038)
np.savez_compressed(dest/'Edge.npz',**gather,route=np.array(line.coords))
