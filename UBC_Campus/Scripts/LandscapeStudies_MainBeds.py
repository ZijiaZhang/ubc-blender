"""Main Mall. Two irregular mixed borders and the low Henry Angus planter.

Preserve the holly, cypress and pine survey hosts as well as three v016
building planters. Garden frame in metres. Pending user testing.
"""
from math import tau,cos,sin,ceil,sqrt
import bpy
from mathutils import Vector
import Garden_Materials as gm
from LandscapeStudies_Community import Garden
from LandscapeStudies_Crescent import EDGE,SLAB,UP
from LandscapeStudies_Engineering import Understory
from LandscapeStudies_Nest import radial,stalk,leaf
from LandscapeStudies_NestPlaza import twig
from LandscapeStudies_SouthernRoots import SCANS as GROUND
from LandscapeStudies_Acadia import SCANS as GARDEN
from Maquette import Form


MODULE="MainBeds"
VIEWS=("ChemBeds","SauderBeds")
SCANS={**GROUND,**GARDEN}
SOIL="Garden | Earth"
# Garden centres, two semi-axes, summer height and foliage group.
# Bed 11931 swings in towards the wall close to y -139 m. Keep the
# narrow grass path clear and leave the holly and cypress trunks open.
NORTH=(
    (-44.11,-132.28,1.42,1.83,2.48,1),(-48.92,-132.48,1.21,1.48,1.02,2),
    (-44.13,-135.73,1.35,1.86,1.86,2),(-46.56,-137.11,1.81,1.81,1.43,0),
    (-44.91,-140.15,1.74,2.03,2.18,1),(-47.53,-141.77,1.28,1.54,.93,2),
    (-45.93,-144.35,2.27,2.59,1.94,0),(-48.62,-146.49,1.08,1.71,1.21,1),
    (-43.57,-148.82,1.41,2.23,1.28,0),(-46.28,-149.24,1.91,1.97,1.73,2),
    (-49.16,-150.17,1.38,2.18,1.16,1),(-47.55,-153.35,1.72,1.91,1.12,1),
    (-44.43,-153.18,1.51,2.42,1.22,0),(-45.66,-156.18,1.51,1.31,.91,2))
SOUTH=(
    (-45.59,-166.94,1.69,1.31,1.01,0),(-43.59,-170.65,1.43,2.01,1.85,1),
    (-46.07,-170.82,1.77,2.47,2.26,2),(-45.45,-174.44,2.19,1.89,1.05,0),
    (-43.73,-177.01,1.58,1.39,1.84,1),(-46.23,-177.69,1.39,1.82,1.52,2),
    (-44.76,-180.24,1.89,1.68,1.34,0),(-46.51,-182.31,1.07,1.27,.94,1),
    (-43.57,-183.58,1.77,1.72,1.11,1),(-45.22,-186.49,1.56,2.33,1.09,2),
    (-43.54,-190.26,1.45,2.01,1.17,0),(-46.81,-189.16,.88,1.44,.68,1))
TONES=((.025,.066,.024),(.063,.126,.024),(.041,.099,.045))


def crown(g,p,rx,ry,h,tint):
    """Branching whorls along a deeply scalloped broadleaf crown."""
    rng=g.rng
    phase=rng.random()*tau
    bark=(.074,.046,.024)
    trunk=p+UP*h*.32
    stalk(g,p,trunk,.064,bark)
    rings=9
    n=28
    def point(a,t):
        k=.89+.062*sin(7*a+phase+1.75*t)+.046*cos(11*a-1.81*t)
        r=sqrt(max(0.,1.-t*t))*k
        return p+Vector((cos(a)*r*rx,sin(a)*r*ry,h*(.545+.435*t+.036*sin(a*6+phase))))
    v=[]
    faces=[]
    shade=[]
    # Dark, occluded inner leaves beneath the full-length rolled tips.
    for j in range(rings):
        t=-.97+j*1.944/(rings-1)
        for k in range(n):
            a=tau*(k+.5*(j%2))/n
            v.append(point(a,t)+radial(a)*rng.uniform(-.075,.011))
            shade.append(rng.uniform(.51,.93)*(.68+.31*t))
            if j:
                i=j*n+k
                l=j*n+(k+1)%n
                faces.extend(((i-n,l-n,i),(i,l-n,l)))
    v.append(p+UP*h*.997)
    shade.append(.939)
    for k in range(n):
        faces.append(((rings-1)*n+k,(rings-1)*n+(k+1)%n,rings*n))
    g.part(v,faces,tint,shade)
    for j in range(105):
        a=j*2.39996+phase
        t=rng.uniform(-.81,1.)
        q=point(a,t)
        d=radial(a)
        mid=trunk.lerp(q,.77)
        tip=q+d*rng.uniform(.023,.099)+UP*rng.uniform(.004,.107)
        stalk(g,mid,tip,.013,bark)
        for k in range(6):
            u=radial(a+k*2.39996+j*.19)
            brightness=rng.uniform(.7,1.41)*(1.+.24*t)
            colour=tuple(x*brightness for x in tint)
            leaf(g,tip,u,rng.uniform(-.107,.039),rng.uniform(.132,.242),
                 rng.uniform(.052,.107),colour)
        if j%3==0:
            # Slender pale bud scale at the centre of this year's leaves.
            stalk(g,tip,tip+UP*.046+d*.009,.011,(.211,.162,.054))


def chemistry(site):
    for number,plans in ((11931,NORTH),(11932,SOUTH)):
        g=Understory(number)
        for x,y,rx,ry,h,t in plans:
            crown(g,site.pt(x,y,-.049),rx,ry,h,TONES[t])
        site.planting("Rounded broadleaf shrubs "+str(number),g)
    g=Understory(119316)
    rng=g.rng
    # Mixed low skirt at the grass seam. The existing TIN controls all root
    # elevations. No material is assigned to the existing paths or steps.
    for strand in (((-51.27,-130.71),(-50.32,-133.44),(-49.38,-136.18),(-48.93,-139.05),
                    (-49.55,-144.8),(-50.81,-147.53),(-51.05,-150.49),(-49.63,-155.4)),
                   ((-48.14,-167.57),(-47.75,-192.32))):
        for a,b in zip(strand,strand[1:]):
            a,b=Vector(a),Vector(b)
            for j in range(round((b-a).length*7)):
                q=a.lerp(b,rng.random())
                q.x+=rng.uniform(.273,.613)
                z,m,_=site.hit(*q)
                if m!=6:continue
                p=Vector((*q,z-.018))
                if j%4:g.sedge(p,rng.uniform(.227,.453),.108)
                else:twig(g,p,rng.uniform(.17,.26),True)
    site.planting("Lawn seam",g)


def sauder(site):
    gm.materials[SOIL]=bpy.data.materials[SOIL]
    gm.meters[SOIL]=1.72
    # Survey 2445. Each corner intersects the neighbouring offset lines.
    poly=[Vector(xy) for xy in ((-101.08,-249.11),(-105.44,-246.06),
                                (-105.44,-258.32),(-101.08,-258.32))]
    inward=[]
    for i,p in enumerate(poly):
        a=(p-poly[i-1]).normalized()
        b=(poly[(i+1)%4]-p).normalized()
        inward.append(Vector((-a.y-b.y,a.x+b.x))/(1.+a.dot(b)))
    def corner(i,d):return poly[i]+inward[i]*d
    # Dark toe, inset key and warm exposed aggregate nosing.
    walls,fill=Form(),Form()
    profile=((.093,-.128),(.093,.065),(.013,.065),(.013,.371),
             (.021,.382),(.213,.382),(.219,.376),(.219,-.123))
    for i in range(4):
        j=(i+1)%4
        n=ceil((poly[j]-poly[i]).length/1.88)
        for bay in range(n):
            points=[]
            for end in (.002,.998):
                for d,h in profile:
                    xy=corner(i,d).lerp(corner(j,d),(bay+end)/n)
                    points.append(site.pt(*xy,h))
            walls.add(points,[(v,v+8,(v+1)%8+8,(v+1)%8) for v in range(8)]
                      +[tuple(range(8)),tuple(reversed(range(8,16)))],SLAB)
    # A graded soil surface behind the cast pieces. Existing fine vegetation
    # and the atlas pine keep their ground positions.
    g=Understory(6282445)
    rng=g.rng
    def uv(u,v):
        left=corner(2,.197).lerp(corner(1,.197),v)
        right=corner(3,.197).lerp(corner(0,.197),v)
        return left.lerp(right,u)
    for j in range(28):
        for i in range(11):
            corners=[site.pt(*uv((i+s)/11.,(j+t)/28.),.291)
                     for s,t in ((0,0),(1,0),(1,1),(0,1))]
            fill.add(corners,[(0,1,2),(0,2,3)],SOIL)
            x,y=uv((i+rng.uniform(.29,.71))/11.,(j+rng.uniform(.23,.77))/28.)
            if hypot2(x+102.199,y+248.111)<.381:continue
            p=site.pt(x,y,.242)
            h=.532+.068*sin(y*2.52+x)+rng.uniform(-.043,.058)
            for k in range(2):
                twig(g,p+radial(k*3.14+y)*.063,h,rng.random()<.23)
            if (i+j)%3==0:g.shoot(p,h*.88,.213,TONES[2])
    site.put("Angus angled planter",walls,True)
    site.put("Planting soil",fill)
    site.planting("Angus clipped groundcover",g)


def hypot2(x,y):
    return x*x+y*y


def build(scene):
    site=Garden(scene,"628 | Main Mall · Chemistry D and Henry Angus",MODULE,"Main beds",
                "UBCV 11931, 11932, 2445. UBC Studios July 2019 and June 2022.")
    chemistry(site)
    sauder(site)
    site.view(VIEWS[0],(-60.417,-168.71),(-46.05,-160.78,1.435),29.73)
    site.view(VIEWS[1],(-98.472,-250.208),(-103.769,-252.552,.661),25.44)
    return dict(cameras=list(VIEWS),beds=[11931,11932,2445])
