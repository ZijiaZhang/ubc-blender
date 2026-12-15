"""Oak turf between Koerner Plaza and Agricultural Road. Pending user testing.

Existing trunks, raised planting wells, shaded benches and paving remain in place.
"""
from math import tau,sin,cos
import bpy
from mathutils import Vector
import Garden_Materials as gm
from LandscapeStudies_Acadia import SCANS as GARDEN_SCANS
from LandscapeStudies_Community import Garden
from LandscapeStudies_Crescent import UP
from LandscapeStudies_Engineering import Understory
from LandscapeStudies_Nest import radial
from LandscapeStudies_SouthernRoots import SCANS as OAK_SCANS, Flecks, FLECK
from Maquette import Form


MODULE="MainMallGardens"
VIEWS=("MainMallCanopy","MainMallLawn")
SCANS={**GARDEN_SCANS,**OAK_SCANS}
BARK="Main Mall | Root bark"
SOIL="Garden | Earth"
# Registry OBJECTID, Garden X and Y, DBH in cm.
ROOTS=((1896,-95.036,-69.651,89),(5247,-94.728,-85.697,129),
       (2026,-64.495,-70.683,98),(1917,-65.662,-86.544,100))


def oak_materials():
    for name in (FLECK,SOIL):
        gm.materials[name]=bpy.data.materials[name]
        gm.meters[name]=1.43
    gm.basic(BARK,(.072,.048,.027),.918,.0,BARK)


def clover(g,p):
    r=g.rng
    for j in range(6):
        offset=radial(j*2.399)*r.uniform(.014,.071)
        u=p+offset+UP*r.uniform(.041,.088)
        for k in range(3):
            d=radial(k*tau/3.+j)*.026
            w=UP.cross(d)*.46
            points=[u,u+d*.61+w,u+d*.74+UP*.004,u+d*.61-w,u+d*1.15]
            g.part(points,[(0,2,1),(0,3,2),(1,2,4),(2,3,4)],
                   (.056,.149,.031),[.52,.96,.68,1.08,1.25])
        if j!=3:continue
        top=u+UP*.043
        g.part([p,p+offset.normalized()*.004,top],[(0,1,2)],(.136,.184,.065),[.48,.75,.83])
        for i in range(20):
            d=radial(i*2.4)*(.002+i*.00054)
            tip=top+d+UP*(.014-.00066*i)
            w=UP.cross(d.normalized())*.0035
            g.part([top-w,top+w,tip+w,tip-w],[(0,1,2),(0,2,3)],
                   (.749,.688,.485),[.38,.55,1.,1.27])


def tree_base(site,soil,wood,det,g,mark):
    key,x,y,dbh=mark
    p=site.pt(x,y)
    r=g.rng
    # Keep roots below the hedge/bed boundary, away from the public walk.
    radius=.994+.0072*dbh
    ring_count,n=6,55
    points,faces=[p+UP*.126],[]
    for i in range(n):
        a=tau*i/n
        d=radial(a)
        extent=radius*(1.+.127*sin(a*5+key)+.075*cos(a*9)+r.uniform(-.06,.06))
        while extent>.46 and site.hit(*(p+d*(extent+.116)).xy)[1]!=5:
            extent-=.112
        for j in range(1,ring_count+1):
            t=j/ring_count
            q=p+d*extent*t
            z=.046*(1.-t**3)+.085*(1.-t)**3
            points.append(site.pt(*q.xy,z+r.uniform(-.006,.006)))
        u=1+i*ring_count
        v=1+(i+1)%n*ring_count
        faces.append((0,u,v))
        for j in range(ring_count-1):
            faces.extend(((u+j,u+j+1,v+j+1),(u+j,v+j+1,v+j)))
    soil.add(points,faces,SOIL)
    for j in range(10):
        a=tau*j/10.+r.uniform(-.13,.13)
        d=radial(a)
        w=UP.cross(d)
        length=r.uniform(.62,1.016)*radius
        thick=r.uniform(.129,.249)
        prev=p+UP*.478+d*.176
        for i in range(1,9):
            t=i/8.
            q=p+d*(.17+t*length)+w*(.091*sin(6*t+j))
            u=site.pt(*q.xy,.497*(1.-t)**4+.064*(1.-t)-.041*t)
            width=thick*(1.-t)**1.36+.014
            wood.stem(prev,u,thick*(1.-(i-1)/8.)**1.36+.014,width,BARK,10)
            if 3<=i<6:
                det.lump(u+UP*width,d*.072,w*.012,UP,.011,(.126,.092,.047),r)
            prev=u
    for i in range(203):
        d=radial(r.uniform(.0,tau))
        q=p+d*radius*r.uniform(.528,1.471)
        z,mat,_=site.hit(*q.xy)
        if mat!=5:continue
        q.z=z+.026
        if i<27:
            det.dry_leaf(q,r)
        else:
            det.lump(q,d*r.uniform(.013,.048),UP.cross(d)*r.uniform(.004,.016),UP,
                     .008,r.choice(((.128,.068,.022),(.072,.056,.026),(.113,.098,.062))),r)
        if i%5==1:
            g.sedge(q-UP*.038,r.uniform(.061,.172),.24)
        if i%12==2:clover(g,q-UP*.043)


def build(scene):
    site=Garden(scene,"468 | Main Mall · Mature oak verge",MODULE,"Agricultural oak verge",
                "UBCV campus_trees 1896, 5247, 2026 and 1917. Lawns 2707 and 2720.")
    oak_materials()
    for i,trees in enumerate((ROOTS[:2],ROOTS[2:])):
        soil,wood,details=Form(),Form(),Flecks()
        grass=Understory(15588+i)
        for mark in trees:
            tree_base(site,soil,wood,details,grass,mark)
        side=("West","East")[i]
        site.put(side+" soil",soil)
        site.put(side+" roots",wood)
        site.planting(side+" turf",grass)
        pivot=site.pt(trees[0][1],trees[0][2]-8.)
        ob=details.finish(site.col,"Agricultural oak verge | Windblown "+side,pivot)
        ob.parent=site.frame
    site.view(VIEWS[0],(-89.625,-68.992),(-94.017,-72.487,.475),24.92)
    site.view(VIEWS[1],(-68.671,-86.638),(-64.381,-85.084,.683),23.93)
    return dict(cameras=list(VIEWS),oaks=[t[0] for t in ROOTS],lawns=[2707,2720])
