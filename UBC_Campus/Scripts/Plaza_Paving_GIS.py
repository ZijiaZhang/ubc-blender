"""Precompute the individual units on the v003 triangulated grade with Shapely 2.2."""
from pathlib import Path
import hashlib
import numpy as np
import shapely as s

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'Build'/'Paving'
DATA=ROOT/'Build'/'Garden'/'Terrain.npz'
OUT.mkdir(parents=True,exist_ok=True)
COURTS=[('Mall',(-85,-35,-66,0),(-66.97,-17.69),.60,.60,.282),
        ('Plaza',(-7,-36,43,8),(12.25,-17.95),.60,.60,.245),
        ('Pond',(-49,-25,-36,-10),(-42.4,-20.41),.45,.45,.21)]

def parts(geom,area):
    geom=s.get_parts(geom)
    return geom[(s.get_type_id(geom)==3)&(s.area(geom)>area)]

def lay(area,origin,dx,dy,border=False,stagger=False):
    x0,y0,x1,y1=area.bounds
    u,v=origin
    seeds=np.mgrid[int(np.floor((x0-u)/dx)):int(np.ceil((x1-u)/dx)),
                    int(np.floor((y0-v)/dy)):int(np.ceil((y1-v)/dy))].reshape(2,-1)
    a,b=seeds
    x=u+a*dx;y=v+b*dy
    if stagger:
        # A half-bond along Y. Include the sheared starter unit in odd files.
        y=y+(a%2)*(.5*dy)
        starter=(a%2==1)&(b==b.min())
        x,y=np.r_[x,x[starter]],np.r_[y,y[starter]-dy]
    if border:
        x=x-dx*.27
        y=y-dy*.19
        extra=np.concatenate([np.array([x.max()+dx,t])[:,None] for t in np.unique(y)],axis=1)
        x,y=np.hstack([np.array([x,y]),extra])
        extra=np.concatenate([np.array([t,y.max()+dy])[:,None] for t in np.unique(x)],axis=1)
        x,y=np.hstack([np.array([x,y]),extra])
    grid=s.box(x,y,x+dx,y+dy)
    s.prepare(area)
    grid=grid[s.intersects(area,grid)]
    pieces=parts(s.intersection(grid,area),.00125)
    # 6 mm sand joint and eased upper edge.
    pieces=parts(s.buffer(pieces,-.00185 if stagger else -.003,join_style='mitre',mitre_limit=1.3),.001)
    return s.orient_polygons(pieces)

def triangles(geom):
    # Preserve all TIN creases under a unit. No centroid or bilinear approximation.
    polys,ids=s.get_parts(geom,return_index=True)
    ok=(s.get_type_id(polys)==3)&(s.area(polys)>1e-10)
    polys=polys[ok];ids=ids[ok]
    facets,pk=s.get_parts(s.constrained_delaunay_triangles(polys),return_index=True)
    keep=s.area(facets)>1e-10
    xy=s.get_coordinates(s.orient_polygons(facets[keep])).reshape(-1,4,2)[:,:3]
    return xy,ids[pk[keep]]

def make(zone,tin,*,running=False,folder=OUT):
    title,bbox,origin,dx,dy,band=zone
    rng=np.random.default_rng({'Mall':992,'Plaza':888,'Pond':501}[title])
    x0,y0,x1,y1=bbox
    t=tin[(tin[:,:,0].max(1)>=x0)&(tin[:,:,0].min(1)<=x1)&
          (tin[:,:,1].max(1)>=y0)&(tin[:,:,1].min(1)<=y1)]
    normal=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0])
    keep=abs(normal[:,2])>1e-10
    normal=normal[keep];t=t[keep]
    grad=-normal[:,:2]/normal[:,2,None]
    def drape(xy,ind):
        return t[ind,0,2,None]+((xy-t[ind,0,None,:2])*grad[ind,None,:]).sum(2)
    tris=s.polygons(t[:,:,:2])
    bounds=s.box(*bbox)
    if title=='Plaza':
        ring=s.Polygon([(14.4,-12.1),(10.1,-12.1),(8.5,-13.4),(8.5,-22.5),
                        (10.1,-23.8),(14.4,-23.8),(16,-22.5),(16,-13.4)])
        from shapely.affinity import scale
        bounds=bounds.difference(scale(ring,1.043,1.043,origin=origin))
    if title=='Pond':bounds=bounds.difference(s.box(-46.699,-20.399,-38.094,-11.401))
    field=s.coverage_union_all(tris).intersection(bounds)
    if not field.is_valid:raise ValueError('Invalid TIN boundary')
    # Offset the actual soil and lawn outline once, then split the outside return course.
    inner=field.buffer(-band,join_style='mitre',mitre_limit=1.6)
    border=field.difference(inner)
    units=lay(inner,origin,dx,dy,stagger=running)
    n=len(units)
    trim=.60 if running else None
    units=np.concatenate([units,lay(border,origin,trim or dx,trim or dy,True)])
    count=len(units)
    edges=s.boundary(units)
    arris=.0022 if running else .0045
    drop=.0021 if running else .0038
    cap=s.buffer(units,-arris,join_style='mitre',mitre_limit=1.55)
    bevel=s.difference(units,cap)
    # UVs stay within one of 36 scanned tiles. A second UV describes the perimeter.
    lo=s.bounds(units)[:,:2]
    tiles=rng.integers(0,6,(count,2))
    shade=rng.normal(1,.064,count).clip(.82,1.16)
    if running:
        shade[:n]*=.765
        shade[n:]*=1.12
    else:shade[n:]*=.78
    tone=rng.normal(.0,.023,count)
    raised=rng.uniform(.0133,.0169,count)
    uvscale=np.tile([dx,dy],(count,1))
    if running:uvscale[n:]=trim
    rows=[]
    q=s.intersection(tris,bounds)
    xy,idx=triangles(q)
    z=drape(xy,idx)
    # position XYZ, UV, local metric U/V, tint, warmth, chamfer mask, material id
    def emit(xy,z,mat,unit=None,edge=None):
        p=np.zeros((len(xy),3,11))
        p[:,:,:2]=xy;p[:,:,2]=z;p[:,:,10]=mat
        if unit is not None:
            rel=xy-lo[unit,None]
            p[:,:,3:5]=(tiles[unit,None]+.038+rel/uvscale[unit,None]*.924)/6.
            p[:,:,5:7]=rel/uvscale[unit,None]
            p[:,:,7]=shade[unit,None]
            p[:,:,8]=tone[unit,None]
            p[:,:,9]=edge
        else:
            p[:,:,3:5]=xy/.87
            p[:,:,7]=1
        rows.append(p)
    emit(xy,z+.0024,0)
    tree=s.STRtree(tris)
    for kind,shape in [(1,cap),(2,bevel)]:
        unit,tri=tree.query(shape,predicate='intersects')
        q=s.intersection(shape[unit],tris[tri])
        xy,src=triangles(q)
        ui=unit[src]
        zz=drape(xy,tri[src])+raised[ui,None]
        if kind==1:emit(xy,zz,1,ui,0.)
        else:
            # The small plaza pavers have a finer, shallower chamfer.
            dist=s.distance(s.points(xy),edges[ui,None])
            k=np.clip(1.-dist/arris,0.,1.)
            emit(xy,zz-drop*k,1,ui,k)
            for j in range(3):
                l=(j+1)%3
                ok=(dist[:,j]<1e-6)&(dist[:,l]<1e-6)
                for ids,delta in [([j,j,l],[0,1,1]),([j,l,l],[0,1,0])]:
                    side=xy[ok][:,ids]
                    top=zz[ok][:,ids]-drop
                    wall=top-np.array(delta)[None,:]*(raised[ui[ok],None]+.006)
                    emit(side,wall,2,ui[ok],1.)
    arr=np.vstack(rows).astype('f')
    assert np.all(np.isfinite(arr))
    # Share coincident coordinates independently of corner UVs and material attributes.
    points,indices=np.unique(arr[:,:,:3].reshape(-1,3),axis=0,return_inverse=True)
    face=indices.reshape(-1,3)
    keep=(face[:,0]!=face[:,1])&(face[:,1]!=face[:,2])&(face[:,0]!=face[:,2])
    meta=dict(name=title,field=n,border=count-n,area=field.area,stone=s.area(units).sum(),
              ground_source=hashlib.sha256(DATA.read_bytes()).hexdigest())
    np.savez_compressed(folder/(title+'.npz'),xyz=points,tri=face[keep].astype('i'),
                    loop=arr[keep,:,3:10],mat=arr[keep,0,10].astype('i'),**meta)
    print(meta,'triangles',keep.sum(),flush=True)

if __name__=='__main__':
    data=np.load(DATA)
    for site in COURTS:make(site,data['xyz'][data['tri'][data['mat']==17]].astype('d'))
