"""Brockhouse Park splash pad, south of Wesbrook Community Centre.

UBCV concrete playground 846 and neighbourhood route 2702, Garden metres.
Seasonal equipment is depicted in summer. Pending user testing.
"""
from functools import lru_cache
from math import sin,cos,tau,ceil
from random import Random
import bpy
import numpy as np
from mathutils import Vector
from Campus_Access import Grade,camera,group
import Garden_Materials as gm
from LandscapeStudies_Acadia import CEDAR,SCANS,rail,park_bench
from LandscapeStudies_Crescent import ALLOY,EDGE,ZINC,SLAB,UP
from LandscapeStudies_Engineering import Understory
from LandscapeStudies_Nest import radial
from LandscapeStudies_Village import IRON,BRONZE,SPRAY,WATER
from Maquette import Form
from Mall_North import _mesh


MODULE = "CommunityGardens"
VIEWS = ("WesbrookSpray","WebberPath")
CENTER = Vector((292.93,-1905.64))
RILL = ((302.63,-1904.78),(305.01,-1906.57),(307.84,-1909.22),(309.22,-1912.37),
        (309.59,-1915.65),(310.37,-1918.63),(311.14,-1920.92),(312.73,-1922.62),
        (314.72,-1923.97),(315.01,-1926.22))
RED = "Brockhouse | Red enamel"
SHADE = "Brockhouse | Sail"
CANVAS = "Brockhouse | Warm white"
STONE = "Brockhouse | River basalt"


class Garden:
    """Drape a public space onto the registered terrain using local points."""
    def __init__(self,scene,title,tag,prefix,source):
        self.frame=scene.objects["EPSG 32610 · Garden frame"]
        self.matrix=self.frame.matrix_world.copy()
        self.site=Grade(scene)
        self.col=group(scene,title,tag)
        self.col["source"]=source
        self.prefix=prefix
        self.hit=lru_cache(maxsize=132000)(self._hit)
        for name in (ALLOY,EDGE,SLAB,ZINC,CEDAR,IRON,BRONZE,SPRAY,WATER):
            gm.materials[name]=bpy.data.materials[name]
            gm.meters[name]=1.84 if name==CEDAR else 2.37
    def _hit(self,x,y):
        return self.site.hit(*(self.matrix@Vector((x,y,0.))).xy)
    def pt(self,x,y,d=0.):
        return Vector((x,y,self.hit(x,y)[0]+d))
    def put(self,label,f,solid=False):
        if not f.f:return
        ob=gm.asset(self.col,self.prefix+" | "+label,f,0.,np.mean(f.v,axis=0))
        ob.parent=self.frame
        if solid:ob["collider"]="mesh"
        return ob
    def planting(self,label,g):
        if not g.faces:return
        ob=_mesh(self.col,self.frame,self.prefix,np.asarray(g.points),np.asarray(g.faces,"i"),
                 "Wells | Summer foliage",{"Patina":np.asarray(g.color)})
        ob.name=ob.data.name=self.prefix+" | "+label
    def view(self,name,eye,target,lens):
        camera(self.col,name,self.pt(*eye,1.65),self.pt(*target),lens).parent=self.frame


def boulder(f,rng,p,width,finish):
    # Inclined strata and a flattened weathered top.
    yaw=rng.uniform(0.,tau)
    lean=radial(yaw+.57)*rng.uniform(.031,.163)
    ratio=rng.uniform(.61,.98)
    scale=rng.uniform(.472,.831)
    n=rng.randint(6,9)
    pts=[]
    faces=[]
    for j,(elev,radius) in enumerate(((-.54,.818),(.16,1.),(.82,.765),(1.,.441))):
        for i in range(n):
            angle=yaw+tau*(i+rng.uniform(-.143,.143))/n
            u=Vector((cos(angle),ratio*sin(angle),0.))*rng.uniform(.82,1.13)*radius
            pts.append(p+(u+lean*elev+UP*scale*(elev+.146*u.x))*width)
        if j:
            for i in range(n):
                a=j*n+i
                b=j*n+(i+1)%n
                faces.extend([(a-n,b-n,b),(a-n,b,a)])
    faces.append(tuple(range(3*n,4*n)))
    faces.append(tuple(reversed(range(n))))
    f.add(pts,faces,finish)


def splash(pt):
    surface,f=Form(),Form()
    r=Random(846)
    def place(a,rise,lift):
        return pt(*(CENTER+radial(a).xy*rise),lift)
    # Radial grooves leave a concrete rim around the jet heads.
    for k in range(30):
        lo,hi=tau*k/30.+.0005,tau*(k+1)/30.-.0005
        prev=None
        for j in range(31):
            radius=.273+.394*j
            pts=[place(lo+(hi-lo)*i/6,radius,.018) for i in range(7)]
            if prev:
                for x in range(6):
                    surface.add([prev[x],pts[x],pts[x+1],prev[x+1]],[(0,1,2),(0,2,3)],
                                EDGE if j in (8,23,29) else SLAB)
            prev=pts
    p=pt(*CENTER,.020)
    surface.stem(p-UP*.028,p+UP*.011,.28,.28,IRON,32)
    for k in range(19):
        u=(k-9)*.027
        v=(.264**2-u*u)**.5
        surface.box(p+Vector((u,0.,.016)),(.013,2.*v,.014),ZINC)
    for radius,count in ((2.314,6),(4.73,12),(7.72,9)):
        for j in range(count):
            a=j*tau/count+.157*radius
            p=place(a,radius,.023)
            surface.stem(p-UP*.03,p+UP*.009,.103,.103,ZINC,16)
            surface.stem(p+UP*.009,p+UP*.014,.035,.035,BRONZE,12)
            surface.stem(p+UP*.014,p+UP*.016,.012,.012,IRON,9)
            if j%3==0:continue
            h=r.uniform(.43,1.37)
            d=radial(a)*r.uniform(-.402,-.091)
            points=[p+d*t/12+UP*(h*(1.-(1.-t/12)**2)) for t in range(13)]
            rail(f,points,.014,SPRAY,6)
            for k in range(28):
                t=r.random()**1.57
                drop=points[-1]+radial(r.uniform(0.,tau))*(.03+.212*t)-UP*(t*t*h)
                f.stem(drop,drop+UP*r.uniform(.02,.075),.009,.004,SPRAY,5)
    return surface,f


def wheel(pt,x,y):
    f=Form()
    centre=pt(x,y,.589)
    def polar(a,u,v):
        return centre+Vector((u,cos(a)*v,sin(a)*v))
    for u in (-.436,.436):
        f.box(centre+Vector((u,0.,-.353)),(.082,.098,.826),ZINC)
        f.stem(polar(0.,u-.065,0.),polar(0.,u+.062,0.),.089,.089,RED,14)
    f.stem(polar(0.,-.56,0.),polar(0.,.56,0.),.029,.029,ZINC,12)
    f.stem(polar(0.,-.281,0.),polar(0.,.281,0.),.117,.117,RED,20)
    for i in range(12):
        a=i*tau/12+.103
        blade=[polar(a+shift,u,radius) for u in (-.264,.264)
               for radius,shift in ((.332,.0),(.494,.02),(.521,.082),(.464,.105),(.328,.065))]
        f.add(blade,[tuple(reversed(range(5))),tuple(range(5,10))]+
              [(j,(j+1)%5,5+(j+1)%5,5+j) for j in range(5)],RED)
        for u in (-.256,.256):
            f.stem(polar(a,u,.058),polar(a,u,.476),.023,.02,RED,7)
    for u in (-.239,.239):
        rail(f,[polar(j*tau/48,u,.368) for j in range(49)],.022,RED,7)
    return f


def channel(pt):
    water,rock=Form(),Form()
    r=Random(60382)
    route=list(map(Vector,RILL))
    old=None
    count=0
    for i,(a,b) in enumerate(zip(route,route[1:])):
        length=(b-a).length
        n=ceil(length/.271)
        q0=(b-route[max(0,i-1)]).normalized()
        q1=(route[min(i+2,len(route)-1)]-a).normalized()
        for j in range(n):
            t=j/n
            p=a.lerp(b,t)
            v=q0.lerp(q1,t).normalized()
            side=Vector((-v.y,v.x))
            w=.724+.084*sin(tau*t+i)
            q=[pt(*(p+side*w*k),.017 if abs(k)>1. else .035)
               for k in (-1.45,-1.,-.51,.0,.51,1.,1.45)]
            if old:
                for k in range(6):
                    water.add([old[k],q[k],q[k+1],old[k+1]],[(0,1,2),(0,2,3)],
                              WATER if 0<k<5 else EDGE)
            old=q
            for s in (-1,1):
                if (j+(1 if s==1 else 0))%4 and r.random()>.096:continue
                k=p+side*s*(w+.247+r.uniform(-.039,.104))
                if (k-Vector((309.59,-1915.65))).length<.86:continue
                boulder(rock,r,pt(*k),r.uniform(.259,.624),r.choice((STONE,EDGE)))
                count+=1
    for k in (1,3,6,7,11,12,15,17,21,24,25,29):
        p=CENTER+radial(k*tau/30.).xy*r.uniform(10.2,11.94)
        boulder(rock,r,pt(*p),r.uniform(.377,.847),STONE if k%3 else EDGE)
        count+=1
    return water,rock,count


def shade_sails(pt):
    # Four masts support two non-coplanar tensioned triangles. A bowed
    # perimeter cable and a dipped interior give the fabric its profile.
    f=Form()
    masts=Form()
    corners=[]
    for x,y,h in ((278.92,-1912.132,4.79),(284.163,-1916.59,3.437),
                  (278.224,-1920.419,4.573),(273.852,-1915.611,3.626)):
        p=pt(x,y,h)
        a=pt(x,y,-.232)
        masts.stem(a,p+UP*.166,.082,.066,ZINC,14)
        masts.stem(a,a+UP*.296,.137,.137,EDGE,12)
        masts.stem(p-UP*.065,p+UP*.044,.084,.084,IRON,11)
        corners.append(p)
    for i,tri in enumerate(((0,2,1),(0,3,2))):
        a,b,c=[corners[k] for k in tri]
        center=(a+b+c)/3.
        def sail(u,v):
            w=1.-u-v
            p=a*u+b*v+c*w
            return p.lerp(center,.076+.331*(u*v+u*w+v*w))-UP*(2.68*u*v*w)
        n=14
        for corner,u,v in ((a,1.,0.),(b,0.,1.),(c,0.,0.)):
            f.stem(corner,sail(u,v),.017,.017,ZINC)
        for j in range(n):
            for k in range(n-j):
                lo=sail(j/n,k/n)
                left=sail((j+1)/n,k/n)
                right=sail(j/n,(k+1)/n)
                pts=[lo,left,right]
                faces=[(0,1,2)]
                if k+j<n-1:
                    pts.append(sail((j+1)/n,(k+1)/n))
                    faces.append((1,3,2))
                back=[tuple(len(pts)+h for h in reversed(t)) for t in faces]
                f.add(pts+[p-UP*.006 for p in pts],faces+back,CANVAS if i else SHADE)
        for edge in (lambda t:sail(t,0.),lambda t:sail(0.,t),lambda t:sail(t,1.-t)):
            rail(f,[edge(j/n) for j in range(n+1)],.019,CANVAS,5)
    return masts,f


def build(scene):
    garden=Garden(scene,"228 | Wesbrook · Brockhouse Park",MODULE,"Brockhouse",
                  "UBCV hardscape 846 and planting bed 4804. UNA and Oct 2026 park photos.")
    for name,tint,rough,metal in ((RED,(.612,.024,.009),.302,.289),(CANVAS,(.607,.566,.427),.767,0.),
                                  (SHADE,(.049,.218,.293),.789,0.),(STONE,(.135,.144,.138),.821,0.)):
        gm.basic(name,tint,rough,metal,name)
    pt=garden.pt
    concrete,jets=splash(pt)
    garden.put("Spray pad",concrete)
    garden.put("Summer spray",jets)
    water,rocks,count=channel(pt)
    garden.put("Runoff channel",water)
    garden.put("Boulders",rocks,True)
    garden.put("Red wheel",wheel(pt,309.59,-1915.65),True)
    poles,sails=shade_sails(pt)
    garden.put("Masts",poles,True)
    garden.put("Fabric shade",sails)
    for i,(x,y,a) in enumerate(((278.31,-1916.581,2.581),(280.86,-1918.594,2.355),
                               (312.072,-1911.461,-1.432),(289.78,-1891.43,.116))):
        garden.put("Seat "+str(i+1),park_bench(pt,x,y,a),True)
    g=Understory(4804)
    for _ in range(382):
        x=g.rng.uniform(293.15,304.19)
        y=g.rng.uniform(-1894.71,-1883.21)
        if garden.hit(x,y)[1]!=6:continue
        p=pt(x,y,-.018)
        g.sedge(p,g.rng.uniform(.296,.583),.316)
        if g.rng.random()<.31:
            g.shoot(p,.618,.229,(.118,.194,.047))
    garden.planting("Sedges",g)
    garden.view(VIEWS[0],(298.02,-1898.556),(289.524,-1909.984,1.31),21.434)
    garden.view(VIEWS[1],(313.77,-1917.314),(309.59,-1915.65,.724),23.61)
    return dict(cameras=list(VIEWS),boulders=count,spray_heads=27,shade_sails=2,ornamental_wheels=1)
