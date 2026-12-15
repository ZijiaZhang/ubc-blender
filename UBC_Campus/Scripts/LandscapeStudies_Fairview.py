"""East Campus Park, Thunderbird and Fairview. Pending user testing.

Hardscape 845 pins the play area. Field accounts describe rounded, interwoven
driftwood and an aggregate bed here. Existing atlas trees are left in place.
"""
from math import sin,cos,pi,tau,ceil
from random import Random
import bpy
from mathutils import Vector
import Garden_Materials as gm
from LandscapeStudies_Acadia import SCANS,rail
from LandscapeStudies_Bosque import FERN,frond
from LandscapeStudies_Community import Garden,boulder,STONE
from LandscapeStudies_Crescent import EDGE,SLAB,UP,CORE,WOOD,strip,edges
from LandscapeStudies_Engineering import Understory
from LandscapeStudies_Nest import radial,stalk
from Maquette import Form

MODULE="FairviewGardens"
VIEWS=("FairviewGarden","FairviewTrees")
DRIFT="East Park | Silvered cedar"
HEART="East Park | End grain"
SHINGLE="East Park | Gravel"
OUTLINE=((615.91,-964.22),(615.48,-963.26),(615.22,-962.24),(615.16,-960.67),
         (615.49,-959.13),(615.93,-958.18),(616.52,-957.31),(617.25,-956.56),
         (618.1,-955.93),(619.54,-955.29),(620.57,-955.07),(621.62,-955.03),
         (623.17,-955.3),(624.6,-955.96),(625.82,-956.95),(632.36,-964.37),
         (632.78,-965.34),(633.03,-966.37),(633.07,-967.96),(632.87,-969.),
         (632.49,-969.99),(631.95,-970.91),(631.26,-971.72),(629.99,-972.68),
         (629.03,-973.13),(628.01,-973.4),(626.42,-973.48),(625.37,-973.31),
         (623.89,-972.72),(622.61,-971.77))
FIRS=((612.6,-965.1),(614.63,-957.1),(618.5,-951.5),(626.52,-955.01),
      (633.91,-961.66),(635.329,-970.23),(628.767,-975.031),(619.242,-971.13))
NEEDLES=((.009,.038,.018),(.013,.055,.026),(.04,.089,.037),(.056,.112,.063))


def fir(f,g,p,h):
    """A tapering leader with fluted buttress roots and hanging sprays."""
    r=g.rng
    axis=UP+radial(r.random()*tau)*.016
    radius=h*.019
    f.stem(p-UP*.178,p+axis*1.072,radius*1.284,radius,WOOD,13)
    f.stem(p+axis*1.024,p+axis*h,radius,.029,WOOD,11)
    for i in range(9):
        d=radial(i*tau/9)
        a=p+axis*r.uniform(.211,.578)
        b=p+d*radius*r.uniform(2.397,3.168)-UP*.198
        f.stem(a,b,radius*.712,.076,WOOD,6)
    for i in range(47):
        t=(i+r.uniform(.125,.883))/47.
        v=radial(i*2.399+r.uniform(-.194,.194))
        side=UP.cross(v)
        a=p+axis*(h*(.276+.71*t))
        length=h*(.224-.205*t)*r.uniform(.77,1.079)
        b=a+(v-UP*.239)*length*.51
        c=a+(v+UP*(t*.213-.138))*length
        f.stem(a,b,radius*.26,radius*.139,WOOD,5)
        f.stem(b,c,radius*.14,.012,WOOD,4)
        base_colour=r.choice(NEEDLES)
        for j in range(15):
            x=(j+.73)/15.
            q=a.lerp(b,2*x) if x<.5 else b.lerp(c,2*x-1.)
            width=length*(.391-.22*x)*r.uniform(.768,1.163)
            d=v*.477+side*(1 if j%2 else -1)*.796
            mid=q+(d-UP*.366)*width*.54
            tip=q+(d-UP*r.uniform(.062,.597))*width
            w=UP.cross(d)*width*r.uniform(.123,.237)
            ridge=mid+UP*width*.068
            g.part((q,mid-w,ridge,mid+w,tip),[(0,1,2),(0,2,3),(1,4,2),(2,4,3)],
                   base_colour,[.367,.742,.818,1.093,1.328])
            for k in range(5):
                u=mid.lerp(tip,(k+.1)/5.)
                twig=u+w*(1.347 if k%2 else -1.347)-UP*width*.239
                g.part((u-w*.488,u+w*.488,twig,twig+d*width*.168),
                       [(0,1,2),(1,3,2)],base_colour,[.55,.797,1.149,.935])
            g.leaves+=6


def gravel(site):
    f=Form()
    r=Random(845)
    centre=Vector((624.122,-964.267))
    for a,b in edges(OUTLINE):
        a,b=Vector(a),Vector(b)
        n=max(1,ceil((a-b).length/.498))
        for i in range(n):
            # Clockwise boundary, so walk from b back to a for the top faces.
            p,q=a.lerp(b,(i+1)/n),a.lerp(b,i/n)
            prev=(site.pt(*centre,.025),)*2
            for j in range(1,22):
                l,rim=[site.pt(*centre.lerp(u,j/21),.025) for u in (p,q)]
                f.add([prev[0],l,rim,prev[1]],[(0,1,2)] if j==1 else [(0,1,2),(0,2,3)],SHINGLE)
                prev=(l,rim)
            p,q=prev
            v=q-p
            f.box((p+q)*.5,(v.length-.004,.152,.156),EDGE,v.to_track_quat("X","Z").to_matrix())
            for j in range(9):
                t=r.uniform(.136,.979)
                x=centre.lerp(p.xy.lerp(q.xy,r.random()),t)
                boulder(f,r,site.pt(*x,.022),r.uniform(.021,.052),STONE if j%2 else SLAB)
    site.put("Fine aggregate and rim",f)


def egg(f,p,radius,angle):
    d=radial(angle)
    axis=(UP+d*.498).normalized()
    across=UP.cross(d)
    right=across.cross(axis)
    verts=[]
    faces=[]
    for j in range(13):
        a=-1.518+j*3.036/12.
        centre=p+axis*sin(a)*radius*1.34
        for k in range(16):
            ring=right*cos(k*tau/16)+across*sin(k*tau/16)
            verts.append(centre+ring*radius*cos(a)*(1.-.124*sin(a)))
            if j:
                i=j*16+k
                b=j*16+(k+1)%16
                faces.append((i-16,b-16,b,i))
    faces.extend((tuple(reversed(range(16))),tuple(range(192,208))))
    f.add(verts,faces,HEART)


def nest(site):
    f=Form()
    r=Random(4241)
    p=site.pt(622.67,-962.942,.01)
    def log(route,width):
        for k,(a,b) in enumerate(zip(route,route[1:])):
            h=width*(1.-.389*k/(len(route)-1))
            axis=(b-a).normalized()
            f.stem(a-axis*.041,b+axis*.041,h,h*.951,DRIFT,10)
            if k==len(route)-2:
                f.stem(b+axis*.042,b+axis*.053,h*.914,h*.893,HEART,10)
    for i in range(23):
        a=i*tau/23
        if abs(a-.66)<.389:continue
        d=radial(a)
        loc=p+d*r.uniform(2.581,2.884)
        root=site.pt(*loc.xy,-.252)
        high=root+UP*r.uniform(1.367,2.168)+d*.369
        log((root,root+UP*.582-d*.097,high),r.uniform(.094,.167))
    for i in range(6):
        for j in range(6):
            a=1.085+j*.896
            route=[]
            for k in range(6):
                angle=a+.211*k
                height=.245+.206*i+.118*sin(angle*3.+i)+.123*cos(angle*2.784-i)
                centre=p+radial(angle)*(2.437+.095*i+.093*sin(angle*5.1+j))+UP*height
                route.append(centre)
            log(route,r.uniform(.083,.144))
    for j in range(5):
        a=r.uniform(1.079,5.672)
        loc=p+radial(a)*2.814+UP*r.uniform(.623,1.217)
        end=loc+radial(a)*r.uniform(1.215,2.087)
        log((loc,(loc+end)*.5+UP*.332,site.pt(*end.xy,-.087)),.143)
    for i,radius in enumerate((.351,.524,.434)):
        d=radial(i*2.189)
        centre=site.pt(*(p+d*.796).xy,radius*1.271)
        egg(f,centre,radius,.319+i*1.972)
    for i in range(11):
        d=radial(i*2.399)
        q=site.pt(*(Vector((628.37,-968.613))+d.xy*r.uniform(.492,2.336)))
        boulder(f,r,q,r.uniform(.248,.716),STONE)
    site.put("Cedar nest, eggs and climbing rock",f,True)


def build(scene):
    site=Garden(scene,"318 | Fairview · East Campus Park",MODULE,"East Campus Park",
                "UBCV hardscape 845. UBC Graduate School and Vancouver Playgrounds field accounts.")
    for name in (STONE,WOOD,CORE):
        gm.materials[name]=bpy.data.materials[name]
        gm.meters[name]=1.452
    gm.basic(DRIFT,(.356,.247,.166),.792,.0,DRIFT)
    gm.basic(HEART,(.428,.303,.161),.751,.0,HEART)
    gm.basic(SHINGLE,(.287,.239,.185),.911,.0,SHINGLE)
    gravel(site)
    nest(site)
    f=Form()
    g=Understory(1146)
    rng=g.rng
    for x,y in FIRS:
        fir(f,g,site.pt(x,y),rng.uniform(13.662,20.46))
        for j in range(9):
            u=Vector((x,y))+radial(j*2.399).xy*rng.uniform(.671,1.542)
            v=site.pt(*u,-.017)
            if j%3:
                g.sedge(v,rng.uniform(.224,.481),.219)
            else:
                for k in range(7):
                    frond(g,v,radial(k*tau/7),rng.uniform(.481,.768),rng.choice(FERN))
    site.put("Douglas fir branches",f)
    site.planting("Evergreen canopy and fern",g)
    site.view(VIEWS[0],(629.029,-959.197),(623.34,-962.477,.89),23.749)
    site.view(VIEWS[1],(618.435,-969.848),(623.447,-962.884,2.218),19.454)
    return dict(cameras=list(VIEWS),playground=845,estimated_firs=len(FIRS))
