"""Marine Drive courtyard, pending user testing.

The registered pool envelope crosses path 2038 at the door of MAR1.
Leave a clear traversable strip on the west edge, inside its footprint.
"""
from math import ceil,pi,cos,sin,tau
import bpy
from mathutils import Vector
import Garden_Materials as gm
from LandscapeStudies_Acadia import SCANS,rail,park_bench
from LandscapeStudies_Bosque import frond,FERN
from LandscapeStudies_Community import Garden
from LandscapeStudies_Crescent import EDGE,SLAB,UP,apron,ALLOY,ZINC
from LandscapeStudies_Engineering import Understory
from LandscapeStudies_Nest import radial
from LandscapeStudies_Village import WATER
from LandscapeStudies_Pathways import FLASH
from Maquette import Form


MODULE="MarineGardens"
VIEWS=("MarineGreen","MarineTerrace")
LEVEL=80.521
POOL=((-416.87,-467.742),(-409.033,-467.702),(-409.048,-454.914),(-416.879,-454.882))
LIP="Marine | Dark pool edge"
LANDING=((-418.011,-472.611),(-406.507,-472.549),(-406.486,-461.226),
         (-408.825,-461.208),(-408.809,-467.994),(-417.008,-468.013),
         (-417.01,-461.465),(-418.011,-461.47))


def basin(site):
    water=Form()
    edge=Form()
    points=[Vector((*q,LEVEL)) for q in POOL]
    water.add(points,[(0,1,2),(0,2,3)],WATER)
    for i,p in enumerate(points):
        q=points[(i+1)%4]
        n=ceil((q-p).length/.93)
        rotation=(q-p).to_track_quat("X","Z").to_matrix()
        for j in range(n):
            a,b=p.lerp(q,j/n),p.lerp(q,(j+1)/n)
            width=(b-a).length
            c=(a+b)*.5
            base=site.pt(*c.xy,-.114)
            top=c+UP*.084
            edge.box((top+base)*.5,(width-.005,.156,top.z-base.z),LIP,rotation)
            edge.box(top+UP*.041,(width-.005,.194,.082),EDGE,rotation)
    # Two groups of short reflective arcs on otherwise quiet dark water.
    for x,y in ((-413.57,-462.239),(-412.117,-458.341)):
        centre=Vector((x,y,LEVEL+.003))
        for j in range(11):
            points=[centre+radial(q*.038+j*1.774)*(.112+j*.121) for q in range(23)]
            rail(water,points,.005,FLASH,4)
    site.put("Pool rim",edge,True)
    site.put("Still water",water)
    site.put("Landing paving",apron(LANDING,site.pt))


def beds(site):
    g=Understory(1864)
    r=g.rng
    for x0,y0,x1,y1 in ((-421.662,-454.351,-409.661,-452.563),
                        (-408.529,-460.624,-406.374,-453.41),
                        (-439.212,-461.766,-437.61,-453.11)):
        for i in range(round((x1-x0)*(y1-y0)*4.47)):
            x,y=r.uniform(x0,x1),r.uniform(y0,y1)
            if site.hit(x,y)[1]!=6:continue
            p=site.pt(x,y,-.042)
            if i%7==0:
                for k in range(7):
                    frond(g,p,radial(k*tau/7+i*.173),r.uniform(.364,.661),r.choice(FERN))
            elif i%3:
                g.sedge(p,r.uniform(.23,.557),.17)
            else:
                for k in range(6):
                    g.shoot(p,r.uniform(.377,.82),.318,r.choice(FERN))
    site.planting("Courtyard ferns",g)


def build(scene):
    site=Garden(scene,"368 | Marine Drive · Reflection court",MODULE,"Marine court",
                "UBCV VWF10028, route 2038, beds 1864 and 10703.")
    gm.materials[FLASH]=bpy.data.materials[FLASH]
    gm.meters[FLASH]=1.2
    gm.basic(LIP,(.073,.093,.096),.731,.08,LIP)
    basin(site)
    beds(site)
    for i,x in enumerate((-414.847,-410.731)):
        site.put("Seat "+str(i+1),park_bench(site.pt,x,-469.326,pi),True)
    site.view(VIEWS[0],(-407.39,-465.215),(-413.412,-459.022,.403),22.682)
    site.view(VIEWS[1],(-412.922,-471.324),(-413.026,-464.535,.397),23.23)
    return dict(cameras=list(VIEWS),pond="VWF10028",door_path=2038)
