"""Join the full sector grids and the saved v004 study before separating any render batches.
Run in the GIS environment. Coordinates are campus world metres. No change to input archives."""
from Geo import ROOT,BUILD,ROT,TOWER,tiles
import numpy as np
from scipy.spatial import cKDTree
import json
OUT=ROOT/'Build'/'Campus'
OUT.mkdir(exist_ok=True,parents=True)

def area(v,f):
    a,b,c=v[f,:2].astype('d').transpose(1,0,2)
    return .5*((b[:,0]-a[:,0])*(c[:,1]-a[:,1])-(b[:,1]-a[:,1])*(c[:,0]-a[:,0]))

def edges(f):
    return f[:,[[0,1],[1,2],[2,0]]].reshape(-1,2)
def keys(e):
    return np.minimum(*e.T).astype('int64')*2**32+np.maximum(*e.T)
def pairs(e):
    k=keys(e);order=k.argsort();a,b=order[:-1],order[1:]
    p=k[a]==k[b]
    if np.any(p[1:]&p[:-1]):
        raise RuntimeError('Non-manifold edge',int(np.sum(p[1:]&p[:-1])))
    mask=np.ones(len(e),bool)
    a=a[p];b=b[p]
    mask[a]=False;mask[b]=False
    return a,b,np.where(mask)[0]
def on_boundary(xy):
    return ((xy[:,0]==-1280)|(xy[:,0]==2304)|(xy[:,1]==-3328)|(xy[:,1]==1536))
def unmatched(v,f):
    e=edges(f)
    a,b,k=pairs(e)
    assert (e[a]==e[b,::-1]).all()
    xy=v[e[k],:2].mean(axis=1)
    return k[~on_boundary(xy)]
def load_all():
    xyz=[];idx=[];mat=[];offset=0;sec=[]
    for i,(name,x,y) in enumerate(tiles()):
        with np.load(BUILD/(name+'.npz')) as d:
            v=d['xyz'].astype('d');f=d['tri'];m=d['mat']
        if -256<=x<256 and -256<=y<=256:
            c=((v[:,:2]-TOWER)@ROT.T)[f].mean(axis=1)
            keep=~((c[:,0]>-123)&(c[:,0]<165)&(abs(c[:,1])<145))
            f,m=f[keep],m[keep]
        xyz.append(v);idx.append(f+offset);mat.append(m);sec.append(np.full(len(m),i,'i'))
        offset+=len(v)
    with np.load(OUT.parent/'Ground'/'Site.npz') as d:
        v,f,m=d['xyz'],d['tri'],d['mat']
    v[:,:2]=v[:,:2]@ROT+TOWER
    xy=v[f,:2].mean(axis=1)
    garden=(np.floor(xy[:,0]/256).astype(int)+5)*19+np.floor(xy[:,1]/256).astype(int)+13
    v=np.vstack((*xyz,v))
    f=np.vstack((*idx,f+offset))
    m=np.concatenate((*mat,m)).astype('u1')
    sec=np.concatenate((*sec,garden)).astype('i')
    used,idx=np.unique(f,return_inverse=True)
    v=v[used];f=idx.reshape(f.shape).astype('i')
    # Join identical XY and use the same elevation on both sides. Garden cut
    # never reaches the edited grade. Merge tiny floating-point round trips.
    proximity=cKDTree(v[:,:2]).query_pairs(2.5e-5,output_type='ndarray')
    dz=abs(v[proximity[:,0],2]-v[proximity[:,1],2])
    print('Shared vertices',len(dz),'max z difference',dz.max(),v[proximity[dz.argmax()]],flush=True)
    assert dz.max()<.00007
    lut=np.arange(len(v),dtype='i')
    np.minimum.at(lut,proximity[:,1],proximity[:,0].astype('i'))
    ids,remap=np.unique(lut[f],return_inverse=True)
    return v[ids],remap.reshape(f.shape).astype('i'),m,sec

def stitch(v,f,m,sec):
    # The garden subdivided its TIN once. Split matching outer triangles at the
    # new midpoints, preserving the original planes, area and class labels.
    for iteration in range(9):
        open_id=unmatched(v,f)
        print('Join pass',iteration,'unmatched interior edges',len(open_id),flush=True)
        if not len(open_id):return v,f,m,sec
        e=edges(f)[open_id]
        ids=np.unique(e)
        xy=v[ids,:2]
        p,q=v[e,:2].transpose(1,0,2)
        centre=(p+q)*.5
        search=cKDTree(xy)
        nearby=search.query_ball_point(centre,np.linalg.norm(q-p,axis=1)*.500001+2e-6)
        rows=np.repeat(np.arange(len(e)),[len(r) for r in nearby])
        candidates=ids[np.concatenate(nearby).astype(int)]
        keep=(candidates!=e[rows,0])&(candidates!=e[rows,1])
        rows,candidates=rows[keep],candidates[keep]
        d=q[rows]-p[rows];r=v[candidates,:2]-p[rows]
        u=(d*r).sum(axis=1)/(d*d).sum(axis=1)
        error=np.linalg.norm(r-u[:,None]*d,axis=1)
        fit=(error<.000025)&(u>.001)&(u<.999)
        sel=open_id[rows[fit]]
        if not len(sel):
            print('Unmatched',v[e[:6]],flush=True)
            raise ValueError('Check the central triangulation for holes')
        face,k=np.unique(sel//3,return_index=True)
        a,b=e[rows[fit][k]].T
        c=f[face,(sel[k]+2)%3]
        mid=candidates[fit][k]
        near=np.linalg.norm(v[mid,:2]-(v[a,:2]+v[b,:2])/2,axis=1)<.000025
        v[mid[near]]=(v[a[near]]+v[b[near]])/2
        f[face]=np.column_stack((a,mid,c))
        f=np.vstack([f,np.column_stack((mid,b,c))])
        m=np.r_[m,m[face]];sec=np.r_[sec,sec[face]]
    raise RuntimeError('Unresolved T-junctions')

def run():
    v,f,m,sec=stitch(*load_all())
    a=area(v,f)
    print(len(v),len(f),a.min(),a.sum(),np.count_nonzero(a<=0),flush=True)
    assert np.all(a>0) and abs(a.sum()-17432576)<.0001
    np.savez(OUT/'Union.npz',xyz=v,tri=f,mat=m,sector=sec)
if __name__=='__main__':run()
