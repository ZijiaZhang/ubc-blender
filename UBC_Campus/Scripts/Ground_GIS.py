"""Regrade the garden walk on the v003 TIN and derive edge samples. Run with workspace Python."""
from pathlib import Path
import numpy as np, shapely as s
from Scatter_Vegetation import anchor
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter1d
from scipy.interpolate import interp1d
def track():
    guide=np.array([[-35.58,-17.7],[-34.51,-16.54],[-33.22,-15.78],[-31.24,-14.06],[-29.6,-13.33],[-27.4,-13.08],[-26.75,-12.58],[-26.2,-11.2],[-24.9,-10.2],[-23.77,-8.55],[-22.75,-9.21],[-21.37,-10],[-20.3,-12.07],[-18.43,-12.12],[-15.58,-9.04],[-13.16,-9.03],[-11.7,-10.15],[-9.63,-12.17],[-8.5,-12.18]])
    dd=lambda p:np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]
    s=dd(guide)
    def res(p,dist,src=None):
        return interp1d(dd(p) if src is None else src,p,axis=0,fill_value='extrapolate')(dist)
    straight=res(guide,np.arange(-3,s[-1]+3,.04),s)
    smooth=gaussian_filter1d(straight,27,axis=0)[75:-75]
    u=dd(smooth)
    st=np.linspace(0,u[-1],int(u[-1]/.064)+1)
    xy=res(smooth,st,u)
    tt=res(smooth,st+.13,u)-res(smooth,st-.13,u)
    tt/=np.linalg.norm(tt,axis=1)[:,None]
    return st,xy,np.c_[-tt[:,1],tt[:,0]]

folder=Path(__file__).resolve().parents[1]/'Build'
out=folder/'Ground'
out.mkdir(exist_ok=True)
data=np.load(folder/'Garden'/'Terrain.npz')
v=data['xyz'].astype('d');f=data['tri'].astype(int);m=data['mat'].copy()
st,xy,N=track()
# Runs in metres along the walked line. Profile heights derived from the centre
# samples in the original 2m model, with small landings between the upper flights.
flights=[(2.50,5.58,80.575,81.738,7),(20.82,24.29,82.836,84.018,7),
         (24.95,27.23,84.083,84.924,5),(27.99,32.09,85.017,86.353,8)]
width=.926
ramp=np.array([[0,80.54],[1.81,80.544],[2.50,80.575],[5.58,81.738],[7.15,81.83],
               [9.2,81.99],[11.6,82.16],[14.5,82.409],[16.9,82.547],[19,82.613],
               [20.82,82.836],[24.29,84.018],[24.95,84.083],[27.23,84.924],
               [27.99,85.017],[32.09,86.353],[st[-1],86.498]])
def axes(q):
    p=interp1d(st,xy,axis=0)(q);n=interp1d(st,N,axis=0)(q)
    n/=np.maximum(1e-12,np.linalg.norm(n,axis=1))[:,None]
    return p,n
def height(q):return np.interp(q,*ramp.T)
steps=np.vstack([np.c_[np.linspace(a,b,n+1)[:-1],np.linspace(a,b,n+1)[1:],np.linspace(lo,hi,n+1)[1:],np.full(n,i)] for i,(a,b,lo,hi,n) in enumerate(flights)])
# Sample exact station lines at every joint so no slivers of subgrade can rise above the cap.
q=np.unique(steps[:,:2])
q=np.sort(np.r_[q,st[np.min(abs(st[:,None]-q),axis=1)>.013]])
p,n=axes(q)
left,right=p+width*n,p-width*n
cut=s.Polygon(np.vstack((left,right[::-1])))
assert cut.is_valid
work=(abs(v[f,:2].mean(axis=1)-[-22,-13])<[16.7,9.2]).all(axis=1)
ids=np.where(work)[0]
poly=s.polygons(v[f[ids],:2])
hit=ids[s.intersects(poly,cut)]
pieces=s.get_parts(s.difference(s.polygons(v[f[hit],:2]),cut),return_index=True)
trix,index=s.get_parts(s.constrained_delaunay_triangles(pieces[0]),return_index=True)
trix=s.get_coordinates(trix).reshape(-1,4,2)[:,:3]
types=m[hit[pieces[1][index]]]
edges=np.stack([right[:-1],right[1:],left[1:],left[:-1]],axis=1)
trix=np.concatenate((trix,edges[:,[0,1,2]],edges[:,[0,2,3]]))
types=np.r_[types,np.full(len(edges)*2,10)]
# Conform to the old TIN outside the walk, with a graded apron to the sides.
pts,remap=np.unique(np.round(trix.reshape(-1,2),7),axis=0,return_inverse=True)
z,_=anchor(v,f,pts)
tri=remap.reshape(-1,3)+len(v)
keep=~np.isin(np.arange(len(f)),hit)
v=np.vstack([v,np.c_[pts,z]])
f=np.vstack((f[keep],tri));m=np.r_[m[keep],types]
# Match existing vertices at the cut. Do not weld existing GIS boundaries elsewhere.
ix=np.where((abs(v[:,:2]-[-22,-13])<[17.,9.8]).all(axis=1))[0]
_,remap=np.unique(np.round(v[ix,:2],6),axis=0,return_inverse=True)
lut=np.arange(len(v));lut[ix]=ix[np.unique(remap,return_index=True)[1][remap]]
f=lut[f]
# Side blends use the nearest station on the centre line, including start and end caps.
line=s.LineString(xy)
q0=s.line_locate_point(line,s.points(v[ix,:2]));q0*=st[-1]/line.length
p0,n0=axes(np.clip(q0,0,st[-1]));r=np.linalg.norm(v[ix,:2]-p0,axis=1)
a=np.clip((r-width)/1.18,0,1)
b=np.clip((v[ix,0]+8.97)/.54,0,1)
w=(1-a*a*(3-2*a))*(1-b*b*(3-2*b))
v[ix,2]+=w*(height(q0)-v[ix,2])
# Keep grade exact on the two side rails including the final tied-in section.
tree=cKDTree(v[:,:2])
for side in [left,right]:
    dist,bid=tree.query(side)
    assert dist.max()<2.e-6
    v[lut[bid],2]=height(q)
A,B,C=v[f,:2].transpose(1,0,2)
ar=(B[:,0]-A[:,0])*(C[:,1]-A[:,1])-(C[:,0]-A[:,0])*(B[:,1]-A[:,1])
f[ar<0]=f[ar<0,::-1]
good=abs(ar)>2.e-10
m=m[good];f=f[good]
# Narrow remnants of the older polygon become the adjacent lawn or planting bed.
cent=v[f,:2].mean(axis=1)
mask=(m==10)&(cent[:,0]>-34.76)&(cent[:,0]<-8.95)&(cent[:,1]>-18)&(cent[:,1]<-6.4)
outside=mask&~s.contains_xy(cut,cent[:,0],cent[:,1])
plant=np.where(np.isin(m,[5,6]))[0]
m[outside]=m[plant[cKDTree(cent[plant]).query(cent[outside])[1]]]
unique,remap=np.unique(f,return_inverse=True)
v=v[unique];f=remap.reshape(f.shape)
# Section samples describe the top of the stone modules, with an inset drainage joint.
def slices(q):
    p,n=axes(q)
    return np.stack((p,n),axis=1)
cross=slices(steps[:,:2].ravel()).reshape(len(steps),2,2,2)
# Join coincident sector vertices before extracting the turf fringe. If these
# seams are left open, the grass algorithm sees the tile seams as footpaths.
pairs=cKDTree(v[:,:2]).query_pairs(.00002,output_type='ndarray')
assert np.max(np.abs(v[pairs[:,0],2]-v[pairs[:,1],2]),initial=0)<.0001
lut=np.arange(len(v))
for i,j in pairs:lut[max(i,j)]=min(lut[max(i,j)],min(i,j))
for i in range(5):lut=lut[lut]
f=lut[f]
keep=(np.diff(np.sort(f,axis=1),axis=1)>0).all(axis=1)
f=f[keep];m=m[keep]
used,remap=np.unique(f,return_inverse=True)
v=v[used];f=remap.reshape(f.shape)
# Retain the more precise xyz for anchoring. Blender receives single-precision coordinates.
np.savez_compressed(out/'Site.npz',xyz=v,tri=f.astype('i'),mat=m,steps=steps,cross=cross,
                    width=width,q=q,left=left,right=right,grade=height(q),walk=np.array(cut.exterior.coords))
print('Site',len(v),len(f),'triangles',round(cut.area,2),'m2',len(steps),'risers')
# Changed area only. Existing buildings and tree stems are never moved.
d=np.load(folder/'Garden'/'Terrain.npz')
def total(v,f):
    a,b,c=v[f,:2].astype(float).transpose(1,0,2)
    return (.5*abs((b[:,0]-a[:,0])*(c[:,1]-a[:,1])-(c[:,0]-a[:,0])*(b[:,1]-a[:,1]))).sum()
delta=total(v,f)-total(d['xyz'],d['tri'])
print('Plan area difference',delta)
assert abs(delta)<.0005
