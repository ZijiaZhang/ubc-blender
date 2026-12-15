"""Extract a local high-detail garden study without mutating Phase 1 GIS tiles."""
from Geo import *
from Scatter_Vegetation import anchor
def gather():
    pts=[];faces=[];idx=[];i=0
    for key,x,y in tiles():
        if not(-256<=x<256 and -256<=y<=256):continue
        with np.load(BUILD/(key+'.npz')) as t:
            v=t['xyz'].astype(float);v[:,:2]=(v[:,:2]-TOWER)@ROT.T
            f=t['tri'].astype(int)
            c=v[f,:2].mean(axis=1)
            ok=(c[:,0]>-123)&(c[:,0]<165)&(abs(c[:,1])<145)
            pts.append(v);faces.append(f[ok]+i);idx.append(t['mat'][ok]);i+=len(v)
    tri=np.vstack(faces)
    q,remap=np.unique(tri,return_inverse=True)
    return np.vstack(pts)[q],remap.reshape(tri.shape),np.concatenate(idx)
v,f,m=gather()
out=ROOT/'Build'/'Garden'
out.mkdir(parents=True,exist_ok=True)
names=json.loads((BUILD/'surface.json').read_text())['materials']
# Small grade transitions rely on tighter sampling than the 2m source grid.
# Refine the full clipped terrain once, splitting shared triangle edges consistently.
def refine(v,f,m):
    pairs=f[:,[[0,1],[1,2],[2,0]]].reshape(-1,2)
    edges,k=np.unique(np.sort(pairs,axis=1),axis=0,return_inverse=True)
    a,b,c=f.T; u,w,t=k.reshape(f.shape).T+len(v)
    return np.vstack((v,v[edges].mean(axis=1))),np.vstack([np.column_stack(y) for y in [(a,u,t),(u,b,w),(t,w,c),(u,w,t)]]),np.tile(m,4)
v,f,m=refine(v,f,m)
x,y,z=v.T
def grade(x1,x2,y1,y2,level,r=2):
    w=1-np.clip(np.maximum.reduce([x1-x,x-x2,y1-y,y-y2])/r,0,1)
    z[:]+=w*w*(3-2*w)*(level-z)
# An older bare-earth surface predates the constructed lower garden.
grade(-76,-66.6,-33,-2,89.45,1.9)
grade(-61,-51,-40,-2,84.50,2.8)
grade(-53,-38.6,-40,-27.45,84.48,1.25)
grade(-48.9,-34,-27.23,-11,80.54,2.85)
grade(-46.5,-38.15,-20.2,-11.51,80.43,.5)
grade(-39.5,-10.5,-32.75,-24.6,80.58+3.9*np.clip((x+31)/14.7,0,1),3)
grade(-39.5,-31,-27.4,-23.7,80.56,1)
grade(-2.9,2.9,-3,3,86.7231,2.3)
grade(8.0,16.5,-24.5,-11.5,86.46,2)
grade(19.,49.,-34.2,.5,86.4,4.9)
grade(-80,-67,-31,-1,89.45,1.75)
# classify independent of triangulation order
cx,cy,cz=v[f].mean(axis=1).T
m=m.astype(int)
m[(m==17)&(cx>-38)&(cx<-8)&(cy>-20)&(cy<-5)]=10
m[(m==0)&(cx>-6)&(cx<7)&(abs(cy)<4)]=16
m[(m==0)&(cx>20)&(cx<40)&(cy>-36)&(cy<1)]=17
m[(m==0)&(cx<-8)&(cy<-24)&(cy>-39)]=16
a,b,c=v[f].transpose(1,0,2)
area=np.abs(np.cross(b-a,c-a)[:,2])*.5
rng=np.random.default_rng(4629)
def scatter(mask,density):
    weights=area*mask; n=int(density*weights.sum())
    hit=rng.choice(len(f),n,p=weights/weights.sum())
    st=rng.random((n,2));st[st.sum(axis=1)>1]=1-st[st.sum(axis=1)>1]
    return a[hit]+(b-a)[hit]*st[:,0:1]+(c-a)[hit]*st[:,1:2]
near=(cx>=-72)&(cx<36)&(cy>=-49)&(cy<45)
garden=(m==6)&near&~((cx<-64)&(cy>-31)&(cy<-3))
bush=scatter(garden,.87)
low=scatter(garden,2.25)
distant=scatter((m==6)&~near&(cx<84)&(abs(cy)<86),.12)
lawn=scatter((m==5)&near,32)
inner=garden&(cx>-50)&(cx<29)&(cy>-25)&(cy<7)
drifts=scatter(inner,5.6)
rocks=scatter(inner,.23)
litter=scatter(np.isin(m,[5,10,16,17])&near,.30)
cameras=np.array([[-69,-13],[-70,-25],[-71,-5],[-40,-22],[-33,-5],[-15,6],[-8,-17],[-4,-19],[-53,-10],[-52,-19],[-72,-30],[-20,-17],[-67,-17],[-45,-22],[-30,1]])
def drape(points):
    points=np.array(points)
    return np.column_stack([points,anchor(v,f,points)[0]])
trees=[]
for rows in json.loads((BUILD/'trees.json').read_text(encoding='utf8')).values():
    for tx,ty,tz,h,w,yaw,k,uid,t,*_ in rows:
        tx,ty=(np.array([tx,ty])-TOWER)@ROT.T
        if not(-92<tx<143 and abs(ty)<114):continue
        trees.append(dict(x=tx,y=ty,z=tz,h=h,w=w,yaw=yaw,kind='Conifer' if k.startswith(('Conifer','Canopy')) else 'Broadleaf',id=uid,taxa=t))
for tree,(_,_,base) in zip(trees,drape([[t['x'],t['y']] for t in trees])):tree['z']=base
with (out/'Trees.json').open('w',encoding='utf8') as fp: json.dump(trees,fp,indent=1,ensure_ascii=False)
print(len(v),len(f),len(trees),len(bush),len(low),len(lawn))
cam=drape(cameras);print(cam)
# Collect the actual edges where the aggregate path meets soil or turf.
edge=np.sort(f[m==10][:,[[0,1],[1,2],[2,0]]].reshape(-1,2),axis=1)
pairs,count=np.unique(edge,axis=0,return_counts=True)
border=v[pairs[count==1]]
border=border[(border[:,0,0]>-37)&(border[:,0,0]<-7)&(border[:,0,1]>-20)&(border[:,0,1]<-4)]
# Profile for the stone flights along the polygon necks.
flight=np.array([(-34.8,-16.6,-31.5,-14.31,1.67),(-27.4,-12.94,-26.1,-10.54,1.49),(-18.48,-11.65,-16.31,-9.79,1.58),(-15.98,-9.51,-13.46,-9.25,1.51),(-12.8,-9.71,-9.11,-12.41,1.65)])
stations=[]
for x0,y0,x1,y1,w in flight:
    vec=np.array([x1-x0,y1-y0])
    side=np.array([-vec[1],vec[0]])/np.linalg.norm(vec)*w*.5
    steps=np.linspace([x0,y0],[x1,y1],16)
    stations.extend([p+side*offs for p in steps for offs in [-1,0,1]])
profile=drape(stations).reshape(-1,16,3,3)
np.savez_compressed(out/'Terrain.npz',xyz=v.astype('f'),tri=f.astype('i'),mat=m,names=names,bush=bush,low=low,distant=distant,grass=lawn,litter=litter,cameras=cam,border=border,rocks=rocks,drifts=drifts,profile=profile)
