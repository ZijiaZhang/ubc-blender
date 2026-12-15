"""Green College fragrance garden and Cecil Green Park House pond.

Site boundaries UBCV soft 3218, 3221, hard 749, water feature VWF10027.
Keeps the earlier stairs, pergola and garden terraces intact. Pending user testing.
"""
from math import ceil,cos,pi,sin,tau
from random import Random
from mathutils import Vector
from LandscapeStudies_Acadia import SCANS,park_bench
from LandscapeStudies_Bosque import frond,FERN
from LandscapeStudies_Community import Garden,boulder,STONE
from LandscapeStudies_Crescent import UP,EDGE,SLAB,apron,edges,strip
from LandscapeStudies_Engineering import Understory
from LandscapeStudies_Nest import radial,stalk
from LandscapeStudies_Village import WATER
from Maquette import Form
import Garden_Materials as gm
import bpy


MODULE = "CollegeGardens"
VIEWS = ("GreenPerimeter","CecilGardens")
ROSE_GARDEN = (
    ((74.39,470.),(74.87,473.37),(62.32,475.29),(60.74,465.4),(73.42,463.32),
     (73.91,466.69),(72.7,466.86),(73.18,470.18)),
    ((82.66,471.05),(81.65,471.91),(80.79,472.37),(79.77,472.66),(76.08,473.2),
     (75.59,469.83),(79.39,469.24),(80.35,468.44),(80.53,467.66),(80.21,466.69),
     (79.16,466.01),(75.11,466.51),(74.63,463.14),(78.85,462.58),(80.25,462.78),
     (81.39,463.26),(82.45,464.06),(83.21,465.03),(83.77,466.33),(83.95,467.56),
     (83.82,468.79),(83.36,470.03)))
INNER = ((73.192,470.151),(72.72,466.889),(73.88,466.73),(74.386,470.),
         (75.539,469.824),(75.132,466.548),(79.12,466.047),(80.17,466.722),
         (80.482,467.663),(80.319,468.411),(79.364,469.201),(75.539,469.824),
         (74.386,470.))
PATH = ((60.295,464.374),(78.21,462.18),(80.64,462.1),(83.26,463.94),
        (84.61,466.82),(84.2,470.41),(82.28,472.95),(79.48,474.17),
        (74.91,474.52),(61.857,476.213),(60.295,464.374))
POND = ((-8.23,560.86),(-6.37,560.05),(-5.61,559.93),(-4.78,560.12),
        (-4.59,561.02),(-4.66,561.91),(-5.3,562.74),(-7.02,563.75),(-8.17,563.94),
        (-8.94,563.87),(-9.7,563.49),(-9.76,562.59),(-9.19,561.7))
ROSES = ((.422,.032,.058),(.695,.271,.224),(.667,.409,.302),(.491,.101,.188),(.756,.629,.492))
GREEN = ((.043,.078,.021),(.069,.126,.038),(.058,.136,.046),(.092,.139,.029))
LEAF = ((.079,.181,.074),(.118,.178,.069),(.083,.126,.048),(.062,.121,.049))
GOLD = (.697,.356,.031)


def inside(poly,x,y):
    return sum(1 for (a,b),(u,v) in edges(poly)
               if (b>y)!=(v>y) and x<a+(u-a)*(y-b)/(v-b))%2==1


def blossom(g,p,radius,colour,aquatic=False):
    """Overlapping petals with a rolled lip and a tighter inner whorl."""
    spin=g.rng.uniform(0.,tau)
    for n,scale,rise in ((9,1.,.447),(7,.667,.733),(5,.386,.791)):
        spin+=1.204
        for i in range(n):
            v=radial(spin+tau*i/n)
            right=UP.cross(v)
            width=radius*scale*(.241 if aquatic else .379)
            mid=p+(v*scale*.57+UP*rise*.73)*radius
            tip=p+(v*scale+UP*rise)*radius
            lip=tip+UP*.024*radius
            rim=width*(.34 if aquatic else .85)
            g.part([p,mid-right*width,mid+right*width,tip-right*rim,tip+right*rim,
                    lip+v*.088*radius],
                   [(0,1,2),(1,3,2),(2,3,4),(3,5,4)],colour,
                   [.326,.606,.813,.969,1.058,1.143])
    for i in range(6):
        v=radial(i*tau/6.)
        q=p+UP*.763*radius
        g.part([q,q+v*.182*radius,q+UP*.216*radius+UP.cross(v)*.17*radius],
               [(0,1,2)],GOLD,[.52,.78,1.])
    g.leaves+=21


def roses(site):
    kerb=Form()
    for i,poly in enumerate(ROSE_GARDEN):
        g=Understory(3218+3*i)
        r=g.rng
        for a,b in edges(poly):
            a,b=Vector(a),Vector(b)
            n=ceil((b-a).length/.748)
            for j in range(n):
                p,q=[site.pt(*a.lerp(b,t),.024) for t in ((j+.006)/n,(j+.994)/n)]
                kerb.box((p+q)*.5,((p-q).length,.133,.174),EDGE,(q-p).to_track_quat('X','Z').to_matrix())
        for j in range(22):
            for k in range(36):
                x=60.441+(k+r.uniform(.224,.762))*.677
                y=462.042+(j+r.uniform(.248,.798))*.647
                if not all(inside(poly,x+u,y+v) for u,v in ((.241,0.),(-.241,0.),(0.,.241),(0.,-.241))):
                    continue
                z,m,_=site.hit(x,y)
                if m!=6:continue
                p=Vector((x,y,z-.017))
                mid=.564+.134*sin(x*.68+y*.712)
                shade=r.choice(GREEN)
                petal=ROSES[int(x*.64+y*.283)%len(ROSES)]
                for k2 in range(4):
                    g.shoot(p,r.uniform(.663,1.077)*mid,.321,shade)
                count=1 if (j+k)%3 else 2
                for ii in range(count):
                    d=radial(r.uniform(0.,tau))
                    elbow=p+d*.108+UP*(mid*.537)
                    head=p+d*r.uniform(.074,.279)+UP*(mid+r.uniform(.034,.187))
                    stalk(g,p,elbow,.012,(.052,.069,.021))
                    stalk(g,elbow,head,.007,(.072,.113,.039))
                    blossom(g,head,r.uniform(.046,.084),petal)
        site.planting("Fragrance bed "+str(i+1),g)
    site.put("Rose borders",kerb)
    inlay=Form()
    for k,(a,b) in enumerate(zip(PATH,PATH[1:])):
        strip(site.pt,a,b,.176,inlay,EDGE,.019)
    site.put("Path ribbon",inlay)
    # The round-ended inset is divided at the crosswalk between both beds.
    site.put("East niche",apron(INNER[4:11],site.pt))
    site.put("West niche",apron(INNER[:4],site.pt))
    site.put("Garden bench",park_bench(site.pt,79.574,467.679,-1.716),True)


def water_garden(site):
    pool=Form()
    stones=Form()
    g=Understory(10027)
    rng=g.rng
    z=max(site.pt(x,y).z for x,y in POND)+.026
    center=Vector((-7.146,561.941,z))
    count=0
    for a,b in edges(POND):
        p,q=Vector((*a,z)),Vector((*b,z))
        pool.add([center,p,q,p-UP*.317,q-UP*.317],[(0,1,2),(1,3,4,2)],WATER)
        n=ceil((q-p).length/.463)
        for j in range(n):
            u=p.lerp(q,(j+.5)/n)
            r=rng.uniform(.186,.341)
            boulder(stones,rng,u+UP.cross((p-q).normalized())*r*.349,r,
                    rng.choice((STONE,EDGE,STONE)))
            count+=1
    site.put("Koi pool",pool)
    site.put("Waterline stones",stones,True)
    pads=[]
    for _ in range(203):
        x,y=rng.uniform(-9.5,-4.83),rng.uniform(560.2,563.71)
        size=rng.uniform(.083,.195)
        p=Vector((x,y,z+rng.uniform(.008,.018)))
        if (p-center).length<.738 or not inside(POND,x,y):continue
        if any((p-u).length<(size+sz)*.739 for u,sz in pads):continue
        if any(not inside(POND,x+(size+.21)*cos(a),y+(size+.21)*sin(a))
               for a in (0.,pi*.5,pi,1.5*pi)):continue
        pads.append((p,size))
        spin=rng.uniform(0.,tau)
        points=[p]
        for i in range(16):
            d=radial(spin+tau*i/16)
            points.append(p+d*rng.uniform(.94,1.06)*size+UP*rng.uniform(.002,.016))
        g.part(points,[(0,h+1,h+2) for h in range(15)],rng.choice(LEAF),
               [.712]+[rng.uniform(.813,1.227) for _ in range(16)])
        if len(pads)%5==1:
            head=p+UP*rng.uniform(.079,.144)
            stalk(g,p,head,.009,(.091,.157,.063))
            blossom(g,head,rng.uniform(.094,.143),(.741,.493,.531),True)
    site.planting("Lotus",g)
    return dict(estimated_stones=count,lotus_pads=len(pads),surface_m=z)


def border(site):
    g=Understory(3295)
    r=g.rng
    for i in range(24):
        for j in range(18):
            x=-14.41+(i+r.uniform(.194,.861))*.591
            y=556.947+(j+r.uniform(.128,.828))*.594
            if (x+7.26)**2+(y-561.983)**2<14.69:continue
            if x<-8.822 and 558.543<y<561.058:continue
            if site.hit(x,y)[1]!=6:continue
            p=site.pt(x,y,-.047)
            drift=cos(.542*x-.318*y)+sin(.854*y+.732*x)
            if drift<-.008:
                for k in range(5):
                    frond(g,p,radial(k*2.4),r.uniform(.437,.76),r.choice(FERN))
                continue
            for k in range(7):
                g.shoot(p,r.uniform(.539,1.066),.39,r.choice(GREEN))
    site.planting("Woodland border",g)


def build(scene):
    site=Garden(scene,"238 | Point Grey · Fragrance garden and lotus pond",MODULE,
                "College gardens","Green College 3218/3221. Cecil Green Park House VWF10027.")
    gm.materials[STONE]=bpy.data.materials[STONE]
    gm.meters[STONE]=1.236
    roses(site)
    report=water_garden(site)
    border(site)
    site.view(VIEWS[0],(74.643,468.027),(68.727,469.061,.742),24.234)
    site.view(VIEWS[1],(-10.173,559.812),(-7.26,561.874,.173),24.961)
    return dict(cameras=list(VIEWS),water=report,fragrance_beds=2)
