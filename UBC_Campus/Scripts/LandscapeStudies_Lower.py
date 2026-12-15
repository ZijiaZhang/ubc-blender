"""Lower Mall Precinct. Proposed rain garden in the lower courtyard.

Interpretation of DP25013. Field grades and mature trees are retained from
the existing survey. All additions represent a planned development.
Pending user testing.
"""
from math import ceil,cos,sin,pi,tau
from mathutils import Vector
import bpy
import Garden_Materials as gm
from LandscapeStudies_Acadia import CEDAR,SCANS,park_bench
from LandscapeStudies_Bosque import frond,FERN
from LandscapeStudies_Community import Garden,STONE,boulder
from LandscapeStudies_Crescent import EDGE,SLAB,ALLOY,ZINC,UP
from LandscapeStudies_Engineering import Understory
from LandscapeStudies_Nest import radial
from LandscapeStudies_Pathways import reed
from Maquette import Form


MODULE="LowerGardens"
VIEWS=("LowerGrove","LowerLinearPark")
PATH=((-529.876,-361.012),(-525.656,-357.617),(-519.173,-353.635),
      (-517.633,-348.125),(-518.167,-341.75),(-516.451,-335.431),
      (-517.022,-330.773),(-517.813,-325.926))
SPUR=((-517.318,-346.625),(-513.12,-347.003),(-507.614,-346.573),(-500.107,-342.747))
TREES=((-512.8,-359.3),(-523.8,-353.5),(-513.2,-325.4),(-520.8,-328.8),
       (-513.2,-333.4),(-513.3,-341.4),(-522.4,-341.2))
PATHMAT="Lower court | Gravel"
GREEN=((.028,.058,.026),(.045,.098,.053),(.087,.154,.041),(.083,.118,.032))


def spline(points,n=5):
    """Interpolate a walk centreline through a sequence of layout points."""
    pts=[Vector(p) for p in points]
    pts=[pts[0]]+pts+[pts[-1]]
    result=[]
    for a,b,c,d in zip(pts,pts[1:],pts[2:],pts[3:]):
        for k in range(n):
            t=k/n
            result.append(.5*(b*2+(c-a)*t+(a*2-b*5+c*4-d)*t*t+(b*3-c*3+d-a)*t*t*t))
    return result+[pts[-1]]


def trail(site,path,width,finish,edge,lift=.03):
    """Continuous ribbons with a narrow edging strip on each side."""
    f=Form()
    centres=[]
    for a,b in zip(path,path[1:]):
        a,b=Vector(a),Vector(b)
        m=max(1,ceil((b-a).length/.489))
        centres.extend(a.lerp(b,k/m) for k in range(m))
    centres.append(Vector(path[-1]))
    last=None
    for i,c in enumerate(centres):
        v=centres[min(len(centres)-1,i+1)]-centres[max(0,i-1)]
        side=Vector((-v.y,v.x)).normalized()
        w=width*.5
        row=[site.pt(*(c+side*y),lift+(.005 if abs(y)>w else 0.))
             for y in (-w-.086,-w,-.48*w,0.,w*.48,w,w+.086)]
        if last:
            for j in range(6):
                f.add((last[j],row[j],row[j+1],last[j+1]),[(0,1,2),(0,2,3)],
                      edge if j in (0,5) else finish)
            for j in (0,6):
                f.add((last[j],row[j],row[j]-UP*.118,last[j]-UP*.118),[(0,1,2,3)],edge)
        last=row
    return f


def shade_deck(site):
    f=Form()
    # Broad timber landing on the upstream side of the rain garden.
    for i in range(27):
        x=-510.301+i*.156
        a=site.pt(x,-345.304,.069)
        b=site.pt(x,-340.797,.069)
        f.box((a+b)*.5,((b-a).length,.146,.119),CEDAR,(b-a).to_track_quat('X','Z').to_matrix())
        for p in (a.lerp(b,.069),a.lerp(b,.932)):
            f.stem(p+UP*.057,p+UP*.061,.011,.01,ALLOY,6)
    centre=site.pt(-508.31,-341.518,.15)
    for j in range(8):
        f.box(centre+Vector((0.,j*.088-.308,.427)),(3.062,.081,.054),CEDAR)
    for x in (-1.366,.0,1.366):
        foot=centre+Vector((x,0.,.216))
        f.box(foot,(.133,.641,.431),ZINC)
    site.put("Cedar shade deck",f,True)


def rain(site,centre,rx,ry,seed,spine):
    f=Form()
    g=Understory(seed)
    r=g.rng
    for i in range(round(rx*ry*14.)):
        phi=i*2.399
        t=r.random()**.481
        q=Vector((centre[0]+rx*cos(phi)*t,centre[1]+ry*sin(phi)*t))
        if min((q-v).length for v in spine)<1.451:continue
        if any((q-Vector(v)).length<.552 for v in TREES):continue
        if -510.68<q.x<-505.96 and -345.859<q.y<-340.275:continue
        p=site.pt(*q,-.024)
        if t<.429:
            if i%3:boulder(f,r,p,r.uniform(.097,.288),STONE)
            else:reed(g,p,r.uniform(.57,.99))
        elif t<.771:
            if i%3==0:
                for k in range(3):
                    g.shoot(p,r.uniform(.377,.671),.382,r.choice(GREEN))
            else:g.sedge(p,r.uniform(.278,.645),.185)
        elif i%9==0:
            for k in range(6):
                frond(g,p,radial(k*tau/6+phi),r.uniform(.49,.725),r.choice(FERN))
        else:g.sedge(p,r.uniform(.239,.552),.133)
    site.put("Infiltration cobble "+str(seed),f)
    site.planting("Sedge margin "+str(seed),g)


def build(scene):
    site=Garden(scene,"378 | Lower Mall · Planned rain garden",MODULE,"Proposed garden",
                "UBC DP25013 landscape L1.01 and L7.01. Proposed only, approximate graded edges.")
    site.col["status"]="Planned development, no as-built claim"
    gm.materials[STONE]=bpy.data.materials[STONE]
    gm.meters[STONE]=1.174
    gm.basic(PATHMAT,(.295,.254,.194),.917,.0,PATHMAT)
    spine=spline(PATH)
    spur=spline(SPUR)
    site.put("Gravel spine",trail(site,spine,2.064,PATHMAT,EDGE))
    site.put("Seating link",trail(site,spur,1.659,SLAB,EDGE,.042))
    shade_deck(site)
    for i,(x,y,rx,ry) in enumerate(((-524.438,-343.965,5.316,9.117),
                                 (-509.471,-352.754,6.468,4.117),
                                 (-511.015,-334.332,4.412,4.825))):
        rain(site,(x,y),rx,ry,410+i,spine+spur)
    site.put("Garden bench",park_bench(site.pt,-520.38,-350.225,-1.27),True)
    site.view(VIEWS[0],(-517.71,-346.526),(-507.863,-342.893,.481),28.364)
    site.view(VIEWS[1],(-517.12,-331.19),(-520.296,-343.724,.913),22.004)
    return dict(cameras=list(VIEWS),site="DP25013",proposed=True,trees_kept=len(TREES))
