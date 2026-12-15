"""Chancellor Place median and roundabout, pending user testing.

On Theology Mall the southern VWF10075 pool remains active. The northern
VWF10074 is a former fountain, now a planted feature in an open grass verge.
"""
from math import ceil,cos,sin,tau
from random import Random
import bpy
from mathutils import Vector
import Garden_Materials as gm
from LandscapeStudies_Acadia import SCANS,rail
from LandscapeStudies_College import blossom
from LandscapeStudies_Community import Garden
from LandscapeStudies_Crescent import EDGE,UP,SLAB,edges
from LandscapeStudies_Engineering import Understory
from LandscapeStudies_Nest import radial,stalk
from LandscapeStudies_Village import SPRAY,WATER,BRONZE,BARK,canopy
from Maquette import Form


MODULE = "TheologyGardens"
VIEWS = ("IonaGarden","ChapelWalk")
POOL = ((402.608,307.03),(406.508,307.16),(406.298,313.456),(402.398,313.326))
CENTER = Vector((404.76,376.4))
RIM = 85.224
LEAVES = ((.066,.147,.023),(.091,.175,.032),(.037,.102,.016),(.144,.217,.036))
PETALS = ((.674,.113,.172),(.806,.302,.091),(.711,.261,.243),(.541,.046,.176))
BOX = "Chancellor | Dense foliage"
PALE = "Chancellor | Birch"


def hedge(f,g,pt,path,width,height):
    """A shaded dense centre and loose leaf silhouettes on the clipped faces."""
    r=g.rng
    for a,b in zip(path,path[1:]):
        a,b=Vector(a),Vector(b)
        d=(b-a).normalized()
        side=Vector((-d.y,d.x))
        n=max(1,ceil((b-a).length/.413))
        for i in range(n):
            u,v=a.lerp(b,i/n),a.lerp(b,(i+1)/n)
            mid=pt(*((u+v)*.5),height*.46)
            rot=Vector((*d,0.)).to_track_quat('X','Z').to_matrix()
            f.box(mid,((v-u).length+.012,width,height+.054),BOX,rot)
            for _ in range(51):
                p=u.lerp(v,r.random())
                y=r.uniform(-.522,.522)
                h=height
                if r.random()<.53:
                    y=.504 if r.random()<.5 else -.504
                    h*=r.uniform(.141,1.046)
                base=pt(*(p+side*width*y),h+r.uniform(-.018,.018))
                delta=radial(r.random()*tau)*r.uniform(.028,.057)
                s=UP.cross(delta)*.652
                g.part((base-delta,base-s,base+delta,base+s+UP*.012),
                       [(0,1,2),(0,2,3)],r.choice(LEAVES),[.67,.93,1.081,1.217])
                g.leaves+=1


def rose(g,p,h,tint):
    r=g.rng
    for j in range(3):
        g.shoot(p,h*r.uniform(.547,.889),.18,r.choice(LEAVES))
    for j in range(2):
        head=p+radial(r.random()*tau)*.114+UP*h*r.uniform(.913,1.174)
        stalk(g,p,head,.009,(.083,.121,.039))
        blossom(g,head,r.uniform(.051,.084),tint)


def planted_island(site):
    f=Form()
    g=Understory(14779)
    r=g.rng
    circle=[CENTER+radial(tau*k/37).xy*1.327 for k in range(38)]
    hedge(f,g,site.pt,circle,.644,.542)
    for i in range(86):
        d=radial(i*2.399).xy
        q=CENTER+d*r.uniform(.027,.837)
        rose(g,site.pt(*q,-.026),r.uniform(.552,.764),r.choice(PETALS))
    for i in range(246):
        p=CENTER+radial(i*2.399).xy*r.uniform(1.732,2.473)
        p=site.pt(*p,-.038)
        g.sedge(p,r.uniform(.217,.438),.182)
        if i%3:continue
        q=p+UP*r.uniform(.432,.612)
        stalk(g,p,q,.007,(.169,.213,.035))
        for j in range(6):
            v=radial(j*tau/6+r.uniform(-.13,.13))
            w=v.cross(UP)*.017
            end=q+v*.068+UP*.038
            g.part((q,end-w,end+w,end+.02*v),[(0,1,2),(1,3,2)],(.845,.421,.029),
                   [.514,.874,1.07,1.116])
    site.put("Clipped ring",f)
    site.planting("Daylilies and roses",g)


def coping(site):
    # Four measured corners. Course offsets are level, the foot of each
    # module intersects the sloping ground. Slightly wider capstones.
    f=Form()
    r=Random(10075)
    def wall(a,b,w):
        a,b=Vector(a),Vector(b)
        span=(b-a).length
        rot=Vector((*(b-a),0.)).to_track_quat('X','Z').to_matrix()
        n=max(1,round(span/.526))
        for j in range(n):
            p=a.lerp(b,(j+.5)/n)
            f.box((*p,RIM-.066),(span/n-.006,w+.11,.132),SLAB,rot)
            base=site.pt(*p).z-.084
            for k in range(max(1,ceil((RIM-.132-base)/.155))):
                h=RIM-.132-(k+.5)*.155
                f.box((*p,h),(span/n-.008,w+r.uniform(.0,.007),.151),EDGE,rot)
    for a,b in edges(POOL):wall(a,b,.249)
    wall((400.51,310.057),(402.502,310.057),.456)
    wall((406.461,310.057),(408.208,310.057),.456)
    site.put("Split granite and coping",f,True)
    f=Form()
    surface=RIM-.18
    polygon=[Vector((*q,surface)) for q in POOL]
    f.add(polygon,[(0,1,2),(0,2,3)],WATER)
    for p,q in edges(polygon):
        f.add((p,q,q+UP*.141,p+UP*.141),[(0,1,2,3)],WATER)
    nozzle=Vector((404.453,310.243,surface))
    f.stem(nozzle-UP*.054,nozzle+UP*.025,.137,.118,BRONZE,17)
    for j in range(14):
        d=radial(j*2.4)
        height=r.uniform(.547,.882)
        reach=r.uniform(.121,.379)
        points=[]
        for i in range(23):
            t=i/22.
            q=nozzle+d*(.035+reach*t)+UP*height*4*t*(1-t)
            points.append(q)
            if i>7:
                drop=q+radial(r.uniform(.0,tau))*r.uniform(.028,.094)
                f.stem(drop,drop+UP*r.uniform(.011,.046),.008,.004,SPRAY,5)
        rail(f,points,.008,SPRAY,5)
    for radius in (.312,.453,.627,1.093):
        rail(f,[nozzle+radial(i*tau/64)*radius+UP*.004 for i in range(65)],.004,SPRAY,5)
    site.put("Basin and centre spray",f)


def median(site):
    g=Understory(3261)
    r=g.rng
    f,wood=Form(),Form()
    for x in (400.21,408.835):
        hedge(f,g,site.pt,[(x,306.23),(x,309.57)],.407,.384)
        hedge(f,g,site.pt,[(x,310.733),(x,314.732)],.409,.517)
    for x in (403.021,405.603):
        hedge(f,g,site.pt,[(x,315.632),(x,355.789)],.422,.456)
    for y in (315.63,355.765):
        hedge(f,g,site.pt,[(403.15,y),(405.551,y)],.412,.448)
    for j in range(89):
        y=316.028+.439*j
        for i in range(4):
            x=403.605+i*.469+r.uniform(-.116,.116)
            if min(abs(y-ty) for ty in (322.22,335.17,348.32))<.533 and abs(x-404.316)<.493:
                continue
            shade=PETALS[(j//8+i//3)%len(PETALS)]
            rose(g,site.pt(x,y,-.016),r.uniform(.477,.782),shade)
    site.put("Median box",f)
    site.planting("Median flowers",g)
    # The atlas has no tree points in the strip. Interpret three slender
    # white-barked deciduous accents from the street record.
    upper=Understory(3764)
    for y in (322.22,335.17,348.32):
        q=site.pt(404.316,y)
        canopy(wood,upper,q,1.057)
    wood.m=[PALE if name==BARK else name for name in wood.m]
    site.put("White bark",wood)
    site.planting("Summer crowns",upper)


def build(scene):
    site=Garden(scene,"288 | Theology · Chancellor Place gardens",MODULE,"Chancellor gardens",
                "UBCV VWF10075, VWF10074, 3261, 14779 and UNA neighbourhood landscape study.")
    gm.basic(BOX,(.032,.084,.021),.87,.0,BOX)
    gm.basic(PALE,(.468,.439,.375),.83,.0,PALE)
    coping(site)
    planted_island(site)
    median(site)
    site.view(VIEWS[0],(404.524,304.183),(404.487,310.345,1.104),22.952)
    site.view(VIEWS[1],(408.841,373.641),(404.647,376.08,.632),23.63)
    return dict(cameras=list(VIEWS),active="VWF10075",former="VWF10074",estimated_birches=3)
