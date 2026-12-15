"""Orchard Commons social stair and lawn quadrangle, pending user testing."""
from mathutils import Vector
from LandscapeStudies_Acadia import SCANS,CEDAR
from LandscapeStudies_Community import Garden
from LandscapeStudies_Crescent import EDGE,SLAB,UP,ALLOY
from LandscapeStudies_Engineering import Understory
from LandscapeStudies_Lower import trail
from LandscapeStudies_Nest import radial
from Maquette import Form
import Braeburn_Landing

MODULE="OrchardGardens"
VIEWS=("OrchardStairs","OrchardGreen")
WALK=(
    ((-252.94,-729.036),(-223.48,-729.433)),
    ((-223.42,-729.517),(-223.438,-767.426)),
    ((-223.407,-767.432),(-252.927,-767.658)),
    ((-252.928,-767.715),(-253.063,-729.029)))


def timber(f,x,y,z,width,depth):
    n=max(1,round(depth/.095))
    for i in range(n):
        f.box((x,y-depth*.5+(i+.5)*depth/n,z),(width,depth/n-.007,.042),CEDAR)
        for sign in (-1.,1.):
            u=Vector((x+(width*.5-.066)*sign,y-depth*.5+(i+.5)*depth/n,z+.02))
            f.stem(u,u+UP*.004,.006,.006,ALLOY,6)


def south(site):
    f=Form()
    g=Understory(10567)
    r=g.rng
    for i in range(338):
        x=r.uniform(-251.352,-225.249)
        y=r.uniform(-765.458,-763.438)
        p=site.pt(x,y,-.033)
        if i%4==0:
            for k in range(4):
                g.shoot(p,r.uniform(.371,.748),.283,r.choice(((.093,.161,.047),(.029,.078,.037))))
        else:g.sedge(p,r.uniform(.218,.436),.14)
    for x in (-247.76,-238.53,-229.27):
        p=site.pt(x,-762.628)
        f.box(p+UP*.127,(2.307,.613,.49),EDGE)
        timber(f,x,p.y,p.z+.384,2.347,.664)
    # Existing Persian ironwood is the sole survey point in lawn 1501.
    base=Vector((-227.9,-755.7))
    for i in range(71):
        q=base+radial(i*2.399).xy*r.uniform(.336,.927)
        g.sedge(site.pt(*q,-.017),r.uniform(.104,.242),.202)
    site.put("South timber seats",f,True)
    site.planting("Meadow strip",g)


def build(scene):
    site=Garden(scene,"408 | Orchard · Social steps",MODULE,"Orchard landscape",
                "UBCV lawn 1501, strip 10567, routes 680/578/5744/5748/5357, DP24010 landscape.")
    for i,line in enumerate(WALK):
        site.put("Quadrangle route "+str(i+1),trail(site,line,1.994,SLAB,EDGE))
    # The fifth route now runs on the upper deck, clear of the sloping ground.
    Braeburn_Landing.create(site.col, site.frame)
    south(site)
    site.view(VIEWS[0],(-235.56,-729.55),(-233.72,-719.187,.642),26.992)
    site.view(VIEWS[1],(-246.117,-767.421),(-237.425,-754.384,.75),28.166)
    return dict(cameras=list(VIEWS),lawn=1501,border=10567,terrace_levels=[87.80,90.50])
