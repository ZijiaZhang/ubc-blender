"""Lasserre to Buchanan, W. Robert Wyman Plaza. Exterior, garden metres.

UBC VBL10042 / VBL10323; hardscape 692 + 2885..2888, bed 2814,2820,2830,2831.
Crosswalk courses, planting and elevations above grade are visual estimates.
References:
 https://planning.ubc.ca/sites/default/files/2024-08/File_AnnotatedSiteMap_MAIN.pdf
 https://www.library.ubc.ca/archives/pdfs/ubcreports/UBC_Reports_1995_10_05.pdf#page=3
 https://legacies.alumni.ubc.ca/plaques-signs-and-symbols-2/
"""
from pathlib import Path
from math import sin, cos, tau, radians
import bpy, sys, random
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

sys.path.insert(0,str(Path(__file__).resolve().parent))
from Campus_Access import group, camera
import Garden_Materials as gm
from Maquette import Form
from Mall_North import _read, _mesh

CENTRE = (-79.411,75.758)
# Inner and outer arcs least-squares fit independently to projected GIS vertices.
# Keep the original asymmetric mouth widths and the four diagonal entrances.
# Each tuple: centre X, centre Y, radius, start angle, end angle, degrees CCW.
BAYS = {
  2885: ((-79.366,75.3327,2.8049,-121.031,-57.234),(-79.5641,75.5154,5.4997,-124.811,-51.212),(-79.2516,75.7895,8.9447,-128.738,-51.595)),
  2886: ((-79.6601,75.6515,3.0851,146.509,206.683),(-79.772,75.701,5.3441,141.286,216.188),(-79.3395,75.8247,8.8946,141.439,218.615)),
  2887: ((-78.9812,75.7592,2.9221,-28.021,28.369),(-79.4439,75.7815,5.4379,-33.095,32.646),(-79.1411,75.8595,8.9297,-39.995,38.719)),
  2888: ((-79.3436,75.9523,3.0679,60.378,115.832),(-79.5637,75.5988,5.5698,54.334,120.669),(-79.2075,75.8297,8.9929,51.283,129.166)),
}


class Surface:
    def __init__(self,scene,frame):
        o=scene.objects['ENV_SEC_004_013_Ground'].evaluated_get(bpy.context.evaluated_depsgraph_get())
        m=o.data
        mat=np.asarray(frame.matrix_world.inverted() @ o.matrix_world)
        v=_read(m.vertices,'co',3,'f') @ mat[:3,:3].T + mat[:3,3]
        t=_read(m.loops,'vertex_index',1,'i').reshape(-1,3)
        near=((v[:,0]>-119)&(v[:,0]<-32)&(v[:,1]>31)&(v[:,1]<158))[t].any(axis=1)
        self.types=np.array([a.get('surface_index',-1) for a in m.materials])[_read(m.polygons,'material_index',1,'i')[near,0]]
        vi,indices=np.unique(t[near],return_inverse=True)
        self.tree=BVHTree.FromPolygons(v[vi].tolist(),indices.reshape(-1,3).tolist(),all_triangles=True)

    def __call__(self,x,y):
        hit=self.tree.ray_cast((x,y,97.),(0,0,-1),20.)
        if hit[0] is None: raise ValueError(('Off terrain',x,y))
        return hit[0].z

    def tile(self,xy):
        cast=self.tree.ray_cast
        def h(x,y):
            p,n,i,_=cast((x,y,97.),(0,0,-1),20.)
            return p.z if p and self.types[i]==17 else np.nan
        return np.fromiter((h(x,y) for x,y in xy.reshape(-1,2)),dtype='f').reshape(xy.shape[:-1])


def paving(col,frame,ground,zone,rect,rng):
    """Bounded laying fields, staggered courses and rebated returns at old joints."""
    x0,y0,x1,y1=rect
    nx,ny=round((x1-x0)/.315),round((y1-y0)/.157)
    dy=(y1-y0)/ny
    dx=(x1-x0)/nx
    i,j=np.mgrid[:nx+1,:ny].reshape(2,-1)
    left=x0+dx*(i-.5*(j%2))
    x=np.stack((left,left+dx,left+dx,left),axis=-1).clip(x0,x1)
    y=y0+dy*(j[:,None]+np.array([0,0,1,1]))
    xy=np.stack((x,y),axis=2)[x[:,0]<x1-.01]
    # The v007 north strips are fixed. Respect both their end joints as well
    # as the curved bed boundaries and diagonal pedestrian entries.
    if zone=='Memorial':
        x,y=xy[:,:,0],xy[:,:,1]
        keep=((x.max(axis=1)<-92.56)|(x.min(axis=1)>-86.54)|(y.max(axis=1)<=90.193))
        keep&=((x.max(axis=1)<-72.62)|(x.min(axis=1)>-66.61)|(y.max(axis=1)<=89.964))
        xy=xy[keep]
    inset=np.array([[1,1],[-1,1],[-1,-1],[1,-1]])
    shoulders=xy+inset*rng.uniform(.00185,.0023,(len(xy),1,1))
    levels=ground.tile(np.concatenate([shoulders,shoulders.mean(axis=1,keepdims=True)],axis=1))
    ok=np.isfinite(levels).all(axis=1)
    shoulders=shoulders[ok]
    n=len(shoulders)
    heights=levels[ok,:4]
    top=heights+np.maximum(0.,levels[ok,4]-heights.mean(1))[:,None]+rng.uniform(.0049,.00645,(n,1))
    xyz=np.empty((n,12,3))
    xyz[:,:4,:2]=xyz[:,4:8,:2]=shoulders
    xyz[:,8:,:2]=shoulders+inset*rng.uniform(.0021,.00275,(n,1,1))
    xyz[:,:4,2]=heights-.011
    xyz[:,4:8,2]=top-.002
    xyz[:,8:,2]=top
    pattern=[[8,9,10],[8,10,11]]
    for k in (0,4):
        for a in range(4):
            b=(a+1)%4+k
            pattern.extend([[a+k,b,b+4],[a+k,b+4,a+k+4]])
    faces=(np.arange(n)[:,None,None]*12+np.array(pattern)).reshape(-1,3)
    src=np.array([[0,0],[1,0],[1,1],[0,1]])
    uv=(rng.integers(0,6,(n,1,2))+.038+np.vstack((src+.005,src,src+.014*inset))*.924)/6
    q=shoulders.mean(1)
    shade=np.clip(rng.normal(.805,.061,n)+.042*np.sin(.93*q[:,0]+.64*q[:,1]),.55,1.06)
    warmth=rng.normal(0,.022,n)
    tone=np.repeat(np.stack((shade+warmth,shade,shade-warmth),axis=1)[:,None,:],12,axis=1)
    tone[:,:4]*=.28
    tone[:,4:8]*=.758
    attrs={'Batch tone':tone.reshape(-1,3),'Arris':np.tile([0.]*4+[1.]*4+[0.]*4,n)}
    ob=_mesh(col,frame,'Crossing '+zone,xyz.reshape(-1,3),faces,'Library Garden | Weathered plaza units',attrs,uv.reshape(-1,2))
    ob.name=ob.data.name='Lasserre | '+zone+' courses'
    ob['field_units']=n
    ob['border_units']=0
    ob['horizontal_area_m2']=float(np.sum((xy[ok,1,0]-xy[ok,0,0])*dy))
    return n


def arc(spec,u):
    x,y,r,a,b=spec
    th=radians(a+(b-a)*u)
    return Vector((x+r*cos(th),y+r*sin(th)))


def strip(f,p,q,profile,mat,u0=.001,u1=.999,count=36):
    """Profile from close to far, CCW around the cross-section."""
    vertices=[]
    for i in range(count+1):
        u=u0+(u1-u0)*i/count
        a,b=arc(p,u),arc(q,u)
        for d,z in profile:
            pt=a.lerp(b,d)
            vertices.append((pt.x,pt.y,z if not callable(z) else z(*pt)))
    n=len(profile)
    faces=[tuple(range(n)),tuple(range(n*count,n*(count+1)))[::-1]]
    for i in range(count):
        for j in range(n):
            a=i*n+j
            b=i*n+(j+1)%n
            faces.append((a,a+n,b+n,b))
    f.add(vertices,faces,mat)


def slab(f,p,q,a,b,low,high,mat,**opts):
    strip(f,p,q,[(a,low),(b,low),(b,high),(a,high)],mat,**opts)

def well(col,p,q,r,stone,trim,bloom,ground,rng):
    # Five cast segments per tier. Leave a thin shadow reveal between pours.
    outside=q
    north=p==BAYS[2888][0]
    # Two v010 established shrubs overhang the wall line. Retain their
    # positions and narrow the seating on the north and west sectors.
    shrink=.52 if north else (.645 if p==BAYS[2886][0] else 1.)
    q=tuple(a+(b-a)*shrink for a,b in zip(p,q))
    low=89.015
    upper=89.430
    top=90.035
    def base(x,y):return ground(x,y)-.085
    for j in range(5):
        opts=dict(u0=j/5+.0006,u1=(j+1)/5-.0006,count=6)
        lowered=north and j<2
        rear=[(.989,upper-.076)] if lowered else [(.989,top-.075),(.887,top-.075),(.887,upper-.076)]
        strip(stone,p,q,[(.012,base),(.989,base)]+rear+
                       [(.456,upper-.076),(.456,low-.076),(.012,low-.076)],'Cast',**opts)
        for a,b,z in [(.002,.455,low),(.446,.998 if lowered else .887,upper),(.877,.999,top)]:
            if lowered and z==top: continue
            strip(trim,p,q,[(a+.003,z-.082),(b,z-.082),(b,z-.008),(b-.004,z),
                             (a+.004,z),(a,z-.009),(a,z-.075)],'Coping',**opts)
    # Bedded shadow at the deck-to-riser junction. Curved toe at the outside planting.
    for a,z in ((.011,88.676),(.455,low),(.886,upper)):
        slab(trim,p,q,a-.002,a+.001,z,z+.021,'Damp',u0=.401 if north and z==upper else .002)
    slab(trim,outside,r,.958,.998,base,lambda x,y:ground(x,y)+.058,'Coping')
    # Bronze donor plates. Individual names are not reconstructed.
    slab(trim,p,q,.879,.887,upper+.133,top-.161,'Bronze',u0=.413,u1=.587,count=10)
    slab(trim,p,q,.878,.879,upper+.143,top-.171,'GreenPatina',u0=.416,u1=.584,count=10)
    for y in (.186,.219,.252,.285,.318,.351):
        slab(trim,p,q,.877,.878,upper+y,upper+y+.004,'Bronze',u0=.448,u1=.552,count=8)
    # A low, clipped skirt behind the open flower margin. L01, March 2018.
    q=outside
    hh=lambda h:lambda x,y: ground(x,y)+h
    for i in range(12):
        strip(bloom,q,r,[(.596,base),(.78,base),(.78,hh(.374)),(.765,hh(.466)),
                         (.61,hh(.466)),(.596,hh(.368))],'Leaf0_0',u0=i/12+.002,u1=(i+1)/12-.002,count=5)
    for i in range(940):
        t=rng.uniform(.016,.984)
        a,b=arc(q,t),arc(r,t)
        top_face=rng.random()<.6
        pt=a.lerp(b,rng.uniform(.616,.762) if top_face else rng.uniform(.778,.783))
        z=ground(*pt)+(rng.uniform(.45,.483) if top_face else rng.uniform(.1,.39))
        c=Vector((*pt,z))
        th=rng.uniform(0,tau)
        u=Vector((.036*cos(th),.036*sin(th),rng.uniform(-.022,.036)))
        v=Vector((-.023*sin(th),.023*cos(th),.009))
        bloom.add([c-u,c-v,c+u,c+v],[(0,1,2,3)],'Leaf0_'+str(i%4))
    # Early-summer flower drifts only along the open outer margin of each bed.
    for j in range(35):
        t=(j+.75)/36
        a,b=arc(q,t),arc(r,t)
        xy=a.lerp(b,rng.uniform(.80,.926))
        root=Vector((*xy,ground(*xy)-.013))
        for i in range(10):
            th=i*2.4+rng.random()*.4
            d=Vector((cos(th),sin(th),0))
            n=Vector((-d.y,d.x,0))
            h=rng.uniform(.132,.30)
            mid=root+d*.073+Vector((0,0,h*.74))
            tip=root+d*rng.uniform(.125,.187)+Vector((0,0,h))
            bloom.add([root,mid-.046*n,mid+Vector((0,0,.023)),mid+.046*n,tip],
                      [(0,1,2),(0,2,3),(1,4,2),(2,4,3)],'Leaf0_'+str(i%4))
        if sin(16*t)+rng.random()>.12:
            for i in range(6):
                a0=tau*rng.random()
                top0=root+Vector((.084*cos(a0),.084*sin(a0),rng.uniform(.235,.344)))
                bloom.stem(root,top0,.0026,.0018,'Leaf0_0',3)
                for k in range(5):
                    d=Vector((cos(k*tau/5),sin(k*tau/5),.55))
                    n=Vector((-d.y,d.x,0))
                    m=top0+d*.022
                    bloom.add([top0,m-n*.012,top0+d*.031,m+n*.012],[(0,1,2,3)],
                              'Heather' if sin(t*43)>.04 else 'Ochre')


def centre_piece(f):
    x,y=CENTRE
    def ring(z,h,a,b,m):
        f.stem((x,y,z),(x,y,z+h),a,b,m,56)
    ring(88.54,.176,.628,.633,'Cast')
    ring(88.716,.026,.633,.619,'Coping')
    ring(88.742,.019,.55,.55,'Bronze')
    ring(88.761,.004,.522,.522,'GreenPatina')
    ring(88.765,.004,.483,.483,'Bronze')
    ring(88.769,.002,.463,.463,'GreenPatina')
    for j in range(48):
        a=j*tau/48
        l=.421 if j%4==0 else .436
        f.stem((x+l*cos(a),y+l*sin(a),88.773),(x+.45*cos(a),y+.45*sin(a),88.773),.004,.004,'Bronze',5)


def title(col,form,p,q):
    from Buck_Enrichment import print_line
    lettering=Form()
    print_line(col,lettering,(0,0,0),'W. ROBERT WYMAN PLAZA',.268,'Carbon')
    size=max(x for x,y,z in lettering.v)
    for x,y,z in lettering.v:
        t=.5+.34*x/size
        a,b=arc(p,t),arc(q,t)
        pt=a.lerp(b,.9914)
        form.v.append((*pt,89.741+z))
    offset=len(form.v)-len(lettering.v)
    form.f.extend(tuple(j+offset for j in face) for face in lettering.f)
    form.m.extend(lettering.m)


def fittings(col,frame,ground):
    from Buck_Enrichment import print_line
    from mathutils import Matrix
    def place(f,name,xy,diam,h):
        obj=gm.asset(col,'Lasserre | '+name,f)
        obj.parent=frame
        obj.location=(*xy,ground(*xy))
        obj['collider']='cylinder'
        obj['radius_m']=diam/2
        obj['height_m']=h
        return obj
    for i,xy in enumerate([(-96.74,83.25),(-84.76,49.37)]):
        post=Form()
        for a,b,r,s,key in [(-.09,.104,.159,.152,'Pewter'),(.104,.42,.122,.093,'Slate'),
                             (.42,5.55,.089,.058,'Slate'),(5.55,5.69,.061,.093,'Pewter'),
                             (5.69,5.86,.17,.236,'Dial'),(5.86,5.91,.387,.344,'Slate'),
                             (5.91,6.02,.345,.104,'Pewter')]:
            post.stem((0,0,a),(0,0,b),r,s,key,18)
        for z in (3.26,5.31):
            post.stem((0,0,z),(.957,0,z),.019,.017,'Pewter',8)
            post.stem((0,0,z-.033),(0,0,z+.033),.09,.09,'Pewter',16)
        v=[]
        for row in range(21):
            for j in range(9):
                v.append((.123+j*.098,.028*sin(1.28*j+row*.31)*sin(tau*.025*row),3.27+.1015*row))
        faces=[(a,a+1,a+10,a+9) for a in range(180) if a%9!=8]
        post.add(v,faces,'Blue')
        post.add([(x,y+.003,z) for x,y,z in v],[q[::-1] for q in faces],'Blue')
        for side in (-1,1):
            words=Form()
            print_line(col,words,(0,0,0),'UBC',.284,'Dial')
            letters=[]
            for x,y,h in words.v:
                u=.524-side*x
                z=4.871+h
                y=.028*sin(1.28*(u-.123)/.098+(z-3.27)/.1015*.31)*sin(tau*.025*(z-3.27)/.1015)
                letters.append((u,y+.012*side,z))
            post.add(letters,words.f,'Dial')
        place(post,('Wyman','Main Mall')[i]+' banner standard',xy,.249,5.96)
    sign=Form()
    sign.stem((0,0,-.063),(0,0,3.096),.056,.045,'Slate',14)
    sign.stem((0,0,-.045),(0,0,.12),.106,.09,'Pewter',10)
    for j,(word,z) in enumerate([('MEMORIAL RD',2.91),('MAIN MALL',2.636)]):
        r=Matrix.Rotation(j*tau/4,3,'Z')
        sign.box((0,0,z),(1.334,.083,.21),'Pewter',r)
        sign.box((0,0,z),(1.315,.088,.193),'Blue',r)
        txt=Form()
        print_line(col,txt,(0,-.047,z),word,.126,'Dial')
        for direction in (1,-1):
            sign.add([r@Vector((x*direction,y*direction,a)) for x,y,a in txt.v],txt.f,'Dial')
    place(sign,'Memorial Rd and Main Mall',(-96.67,86.42),.19,3.11)
    # The L02 west lawn. Simple red barrel with yellow outlet caps.
    f=Form()
    for z,h,r,t,key in [(-.084,.171,.225,.225,'Slate'),(.087,.041,.208,.208,'Red'),
                         (.128,.533,.159,.159,'Red'),(.661,.047,.201,.201,'Red'),
                         (.708,.092,.171,.107,'Yellow'),(.8,.037,.107,.056,'Yellow'),
                         (.837,.045,.032,.032,'Pewter')]:
        f.stem((0,0,z),(0,0,z+h),r,t,key,16)
    for th in (0,tau/4,-tau/4):
        d=Vector((cos(th),sin(th),0))
        m=Vector((0,0,.46))
        for a,b,r,key,n in [(.127,.213,.086,'Red',14),(.213,.256,.097,'Yellow',14),(.256,.287,.043,'Yellow',6)]:
            f.stem(m+a*d,m+b*d,r,r,key,n)
    place(f,'West lawn hydrant',(-84.84,41.81),.457,.89)


def build(scene):
    frame=scene.objects['EPSG 32610 · Garden frame']
    col=group(scene,'53 | Main Mall · Wyman Plaza and Lasserre crossing','LassWalk')
    ground=Surface(scene,frame)
    col['sources']='UBC landscape_hard 692/2885..2888 · Wyman Plaza · UBC Reports 1995-10-05 p.3'
    for k in ('Coping','Cast','Damp','Pewter','Slate','Carbon','Blue','Dial','Bronze','GreenPatina','Leaf0_0','Leaf0_1','Leaf0_2','Leaf0_3'):
        m=bpy.data.materials['Garden | '+k]
        gm.materials[k]=m
        gm.meters[k]=m.get('metres_per_tile',1.)
    gm.basic('Red',(.412,.025,.009),.45,.21,title='Lasserre | Scarlet enamel')
    gm.basic('Yellow',(.76,.426,.019),.43,.22,title='Lasserre | Yellow enamel')
    gm.basic('Heather',(.127,.065,.342),.76,title='Lasserre | Violet petal')
    gm.basic('Ochre',(.761,.436,.042),.81,title='Lasserre | Gold petal')
    rng=np.random.default_rng(19951005)
    counts={}
    for zone,rect in [('Memorial',(-103.,61.824,-61.7,90.193)),('Buchanan',(-106.84,129.65,-58.92,138.384))]:
        counts[zone]=paving(col,frame,ground,zone,rect,rng)
    rng=random.Random(19951005)
    stone,trim,bloom,relief=Form(),Form(),Form(),Form()
    for uid,(p,q,r) in BAYS.items():
        well(col,p,q,r,stone,trim,bloom,ground,rng)
    title(col,relief,*BAYS[2885][:2])
    centre_piece(trim)
    fittings(col,frame,ground)
    for name,f,collision in [('Echo tiers',stone,True),('Coping and medallion',trim,True),
                              ('Bed margins',bloom,False),('Plaza identification',relief,False)]:
        ob=gm.asset(col,'Lasserre | '+name,f,0.,(*CENTRE,88.6))
        ob.parent=frame
        if collision:ob['collider']='mesh'
    for name,x,y,z,target,lens in [('LassRoute',-89.33,107.2,1.59,(-84.1,135.9,88.37),27.),
                                    ('LassTurn',-86.51,68.87,1.53,(-79.27,76.45,89.25),24.)]:
        camera(col,name,(x,y,ground(x,y)+z),target,lens).parent=frame
    bpy.context.view_layer.update()
    return dict(cameras=['LassRoute','LassTurn'],pavers=sum(counts.values()),zones=counts,
                paving_area_m2=round(sum(o.get('horizontal_area_m2',0) for o in col.objects),2),
                seating_bays=4,seat_tiers=2,flower_drifts=140,banners=2,hydrants=1,street_signs=1)

