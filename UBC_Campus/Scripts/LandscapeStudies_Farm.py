"""Farm rows, small orchard and covered cultivation. Pending user testing.

The registered plot perimeters locate in-ground beds. Cultivars, spacings,
tunnel positions in parcel 3654 and the seasonal colour are estimates.
"""
from math import ceil,cos,pi,sin,tau
from mathutils import Vector
import bpy
import Garden_Materials as gm
from LandscapeStudies_Acadia import SCANS,rail
from LandscapeStudies_Community import Garden
from LandscapeStudies_Crescent import UP,ALLOY,WOOD,CORE
from LandscapeStudies_Engineering import Understory
from LandscapeStudies_Nest import radial,stalk
from Maquette import Form

MODULE="FarmGardens"
VIEWS=("FarmRows","FarmOrchard")
SOIL="Farm | Dark loam"
PEARL="Farm | Diffusing film"
CLEAR="Farm | Glazed end"
FRUIT="Farm | Apples"
VEG=((.051,.117,.024),(.102,.221,.062),(.178,.281,.066),(.069,.143,.044))
# Long axis, cross axis and plot limits. Neither growing nor camera
# positions extend onto the roadway or the Farm Centre market canopy.
PLOTS=(((44.48,-2066.92),(59.77,-2091.58),(69.62,-2084.54),(54.5,-2060.69)),
       ((21.72,-2072.73),(61.15,-2134.46),(79.26,-2123.03),(41.76,-2062.54)),
       ((87.92,-2183.85),(72.78,-2161.57),(41.79,-2180.94),(56.2,-2203.69)))
ORCHARD=((-23.76,-2089.91),(-6.85,-2117.42),(34.,-2099.11),(17.63,-2073.39))
GREENHOUSE=((-18.76,-2070.99),(-33.89,-2050.89),(-41.83,-2056.87),(-26.7,-2076.97))
TUNNELS=((79.16,-2117.25),(92.35,-2138.34),(113.29,-2125.26),(100.11,-2104.16))


def along(ring,t,w):
    a,b,c,d=map(Vector,ring)
    return a.lerp(b,t).lerp(d.lerp(c,t),w)


def raised(site,f,g,poly,n,density):
    rng=g.rng
    for i in range(n):
        l=along(poly,.047,(i+.5)/n)
        h=along(poly,.953,(i+.5)/n)
        span=(h-l).length
        d=(h-l).normalized()
        side=Vector((-d.y,d.x))
        colour=VEG[(i//3)%4]
        previous=None
        count=ceil(span/.814)
        for j in range(count+1):
            p=l.lerp(h,j/count)
            points=[site.pt(*(p+side*k),dz) for k,dz in
                    ((-.489,-.048),(-.291,.113),(0.,.134),(.271,.117),(.46,-.035))]
            if previous:
                for u in range(4):
                    f.add((previous[u],points[u],points[u+1],previous[u+1]),[(0,1,2),(0,2,3)],SOIL)
            previous=points
        if i%9==8:continue
        plants=round(span*density)
        for j in range(plants):
            p=l.lerp(h,(j+.36)/plants)+side*rng.uniform(-.099,.099)
            root=site.pt(*p,.089)
            for k in range(7):
                a=k*2.399+1.63*j
                d=radial(a)
                w=UP.cross(d)*rng.uniform(.033,.087)
                height=rng.uniform(.214,.312)*(1+.27*(i%3))
                tip=root+(d*.79+UP*rng.uniform(.547,1.152))*height
                m=root.lerp(tip,.63)+UP*rng.uniform(.043,.127)
                g.part((root,m-w,m+UP*.018,m+w,tip),[(0,1,2),(0,2,3),(1,4,2),(2,4,3)],
                       colour,[.343,.886,.762,1.18,1.27])
                g.leaves+=1


def apples(site):
    f=Form()
    g=Understory(3653)
    r=g.rng
    for i in range(4):
        for j in range(8):
            uv=along(ORCHARD,(j+1)/9,(i+1)/5)
            p=site.pt(*uv)
            top=p+radial(r.uniform(0.,tau))*.114+UP*r.uniform(1.717,2.242)
            f.stem(p-UP*.115,top,.089,.032,WOOD,8)
            for k in range(9):
                d=radial(2.399*k+.874*j)
                shoulder=p.lerp(top,.327+.059*k)
                tip=shoulder+d*r.uniform(.648,1.18)+UP*r.uniform(.663,1.134)
                mid=shoulder.lerp(tip,.483)-UP*.153
                f.stem(shoulder,mid,.042,.022,WOOD,6)
                f.stem(mid,tip,.024,.009,WOOD,5)
                for u in range(5):
                    start=mid.lerp(tip,u/5)
                    g.shoot(start,r.uniform(.252,.441),.389,r.choice(VEG[:2]))
                if k%2==0:
                    stem=mid.lerp(tip,r.uniform(.386,.902))
                    a=stem-UP*.087
                    f.stem(stem,a,.002,.002,WOOD,4)
                    f.stem(a,a-UP*.049,.023,.055,FRUIT,8)
                    f.stem(a-UP*.049,a-UP*.096,.055,.024,FRUIT,8)
    site.put("Heritage apple rows",f)
    site.planting("Orchard foliage",g)


def cover(site,f,ring,w0,w1,t0,t1):
    """Galvanized hoops set against a translucent-looking light cover."""
    last=None
    l=along(ring,t0,w0)
    b=along(ring,t1,w0)
    n=ceil((b-l).length/1.651)
    for i in range(n+1):
        t=t0+(t1-t0)*i/n
        a,c=along(ring,t,w0),along(ring,t,w1)
        centre=(a+c)*.5
        base=site.pt(*centre,.951)
        left=site.pt(*a,-.135)
        right=site.pt(*c,-.135)
        lateral=(c-a).to_3d()*.50
        arc=[left]+[base-lateral*cos(j*pi/16)+UP*2.326*sin(j*pi/16) for j in range(17)]+[right]
        rail(f,arc,.033,ALLOY,6)
        if last:
            for k in range(len(arc)-1):
                f.add((last[k],last[k+1],arc[k+1],arc[k]),[(0,1,2),(0,2,3)],PEARL)
            for k in (1,9,17):
                f.stem(last[k],arc[k],.042,.042,ALLOY,6)
        if i in (0,n):
            for k in range(len(arc)-1):
                f.add((base,arc[k],arc[k+1]),[(0,1,2)],CLEAR)
            f.add([left,base,right],[(0,1,2)],CLEAR)
            axis=(b-l).normalized().to_3d()*(.033 if i else -.033)
            for j in (-.925,.925):
                q=base+axis+lateral.normalized()*j
                f.stem(site.pt(*q.xy,-.131),q+UP*1.448,.046,.046,ALLOY,6)
            f.stem(base+axis-lateral.normalized()*.93+UP*1.448,
                   base+axis+lateral.normalized()*.93+UP*1.448,.046,.046,ALLOY,6)
        last=arc


def build(scene):
    site=Garden(scene,"328 | Farm · Food gardens",MODULE,"Farm fields",
                "UBCV hardscape 3545, crops 5136/3664/3667 and UBC Farm teaching orchard.")
    for name in (WOOD,CORE):
        gm.materials[name]=bpy.data.materials[name]
        gm.meters[name]=1.02
    for name,rgb,rough in ((SOIL,(.093,.055,.031),.914),(PEARL,(.633,.659,.611),.526),
                           (CLEAR,(.321,.372,.342),.372),(FRUIT,(.358,.088,.033),.51)):
        gm.basic(name,rgb,rough,.0,name)
    f=Form()
    g=Understory(5136)
    for poly,n,density in zip(PLOTS,(9,15,25),(2.231,1.443,1.539)):
        raised(site,f,g,poly,n,density)
    site.put("Loam ridges",f)
    site.planting("Summer vegetable blocks",g)
    apples(site)
    f=Form()
    cover(site,f,GREENHOUSE,.0,1.,.0,1.)
    for i in range(3):
        cover(site,f,TUNNELS,.073+.295*i,.319+.295*i,.268,.911)
    site.put("Greenhouse four and seasonal covers",f,True)
    site.view(VIEWS[0],(52.524,-2060.037),(56.21,-2073.663,.244),22.483)
    site.view(VIEWS[1],(13.14,-2073.025),(10.421,-2081.934,1.414),22.174)
    return dict(cameras=list(VIEWS),landscape_hard=[3545],estimated_orchard=True,
                plots=[5136,3664,3667,3653,3654])
