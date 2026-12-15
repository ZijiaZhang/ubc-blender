"""Loose fines, blades, small weeds and re-seated planting modules."""
import bpy,random,math
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
from Garden_Materials import Form,asset,basic

def bind(data,d):
    """Fit existing garden shrubs to the new TIN without relocating any surveyed tree."""
    pts,ids,ms=data['xyz'],data['tri'],data['mat']
    keep=(abs(pts[ids,:2].mean(axis=1)-[-22.,-12.])<[22.,12.]).all(axis=1)
    floor=BVHTree.FromPolygons(pts.tolist(),ids[keep].tolist(),all_triangles=True)
    route=d['route']
    tree=KDTree(len(route))
    for i,(x,y) in enumerate(route):tree.insert((x,y,0.),i)
    tree.balance()
    moved=0;cut=0;inside=0
    rx,ry=route[:-1].T;sx,sy=route[1:].T
    for col in [c for c in bpy.data.collections if c.name.startswith(('06 |','06b |'))]:
        for obj in list(col.objects):
            x,y,z=obj.location
            if x< -39 or x> -7 or y<-20 or y>-5:continue
            xy,_,dist=tree.find((x,y,0.))
            if dist>1.8:continue
            intersects=(ry>y)!=(sy>y)
            crossings=(sx[intersects]-rx[intersects])*(y-ry[intersects])/(sy[intersects]-ry[intersects])+rx[intersects]
            if np.count_nonzero(crossings>x)%2:
                out=Vector((xy.x-x,xy.y-y,0)).normalized()
                x=xy.x+out.x*.285;y=xy.y+out.y*.285
                obj.location.x=x;obj.location.y=y;dist=.285;inside+=1
            p,_,_,_=floor.ray_cast((x,y,125),(0,0,-1))
            if p is None:continue
            if 'rock' in obj.data.name.lower():
                obj.location.z=p.z-.101*obj.scale.z
            else:obj.location.z=p.z-.03
            moved+=1
            if dist>.66:continue
            # Keep the main clear width free, allow low foliage to drape over the planting strip.
            thick=obj.data.name.startswith('Shrub') or 'shrub_02' in obj.data.name
            amount=min(1.,(.14+dist)/(.89 if thick else .59))
            if amount<1:
                obj.scale*=amount;cut+=1
    print('Fitted original plantings',moved,'pulled back at edge',cut,'moved out of walk',inside,flush=True)

def build(col,d):
    rng=random.Random(1053);pi=math.pi;tau=math.tau;sin=math.sin;cos=math.cos
    colours=[(.093,.069,.044),(.128,.099,.064),(.044,.031,.018),(.109,.101,.088),
             (.192,.163,.126),(.245,.226,.185),(.099,.082,.066),(.329,.307,.265),(.112,.103,.1)]
    for i,rgb in enumerate(colours):basic('Grain%d'%i,rgb,.81)
    grass=[(.09,.143,.032),(.098,.157,.026),(.171,.171,.043),(.263,.185,.063),(.11,.137,.024),(.054,.126,.018)]
    for i,c in enumerate(grass):basic('Sward%d'%i,c,.71)
    # Angular flat aggregate. Different stone families for the planting beds and the pedestrian landings.
    for family in ['crumb','trail']:
        scatter=Form()
        for x,y,z,shift,kind,other,nx,ny,zone in d[family]:
            rocky=(zone==10)
            rad=.0026+(.012 if rocky else .016)*rng.random()**2.9
            if zone==17:rad*=.47
            if zone==6 and rng.random()<.215:rad*=1.74
            h=rad*rng.uniform(.29,.83);theta=rng.uniform(0,tau)
            pick=rng.choice([3,4,5,6,7,8]) if rocky else rng.choice([0,0,1,1,2,2,3,4,6])
            verts=[];length=rad*rng.uniform(1.,1.82)
            for i in range(5):
                a=tau*i/5
                u=cos(a)*length*rng.uniform(.68,1.19);v=sin(a)*rad*rng.uniform(.77,1.08)
                verts.append((x+u*cos(theta)-v*sin(theta),y+u*sin(theta)+v*cos(theta),z+rng.uniform(-.37,.35)*h))
            verts.extend([(x,y,z-h*.8),(x+cos(theta)*rad*.25,y+sin(theta)*rad*.25,z+h)])
            faces=[(i,(i+1)%5,6) for i in range(5)]+[((i+1)%5,i,5) for i in range(5)]
            scatter.add(verts,faces,'Grain%d'%pick)
        asset(col,'Granite fines | '+('Trail' if family=='trail' else 'Turf and bedding'),scatter)
    # Mixed sward at interruptions in the close-cut margin.
    f=Form()
    for x,y,z,shift,kind,other,nx,ny,zone in d['grass']:
        h0=rng.uniform(.032,.116)*(.72 if kind==5 else 1.23)
        for _ in range(rng.randrange(6,16)):
            h=h0*rng.uniform(.62,1.21);w=rng.uniform(.0016,.0033);a=rng.uniform(0,tau)
            p=Vector((x+rng.gauss(0,.011),y+rng.gauss(0,.011),z-.012))
            gap=shift+(p.x-x)*nx+(p.y-y)*ny
            if gap<.005:
                p.x+=nx*(.005-gap)
                p.y+=ny*(.005-gap)
            e=Vector((-sin(a),cos(a),0))*w
            bend=Vector((cos(a),sin(a),0))*h*rng.uniform(.19,.985)
            mid=p+Vector((0,0,h*.68))+.23*bend
            tip=p+Vector((0,0,h))+bend
            f.add([p-e,p+e,mid-e*.68,mid+e*.68,tip],[(0,1,3,2),(2,3,4)],'Sward%d'%rng.randrange(5))
    asset(col,'Turf | narrow margin tufts',f)
    f=Form()
    for x,y,z,*_ in d['weed']:
        p=Vector((x,y,z-.004))
        for i in range(rng.randrange(5,15)):
            a=rng.random()*tau
            mid=p+Vector((cos(a),sin(a),rng.uniform(.46,1.31)))*rng.uniform(.018,.044)
            f.stem(p,mid,.00096,.00072,'Sward4',4)
            for j in (-1,0,1):
                b=a+j*1.67
                L=rng.uniform(.009,.019)
                end=mid+Vector((cos(b),sin(b),rng.uniform(.06,.8)))*L
                side=Vector((-sin(b),cos(b),0))*(.387*L)
                r=mid.lerp(end,.68)+Vector((0,0,.0023))
                f.add([mid,r-side,r+side,end,r+Vector((0,0,-.002))],[(0,1,4),(1,3,4),(3,2,4),(2,0,4)],'Sward%d'%rng.choice([1,4,5]))
    asset(col,'Turf | volunteer clover',f)
