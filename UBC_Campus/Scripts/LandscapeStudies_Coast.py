"""Coast pedestrian court on Iona Drive, pending user testing.

Two shallow lawns face the long axis of the apartments. A narrow basin
within hardscape 721 follows the north–south opening between the wings.
"""
from math import pi,sin,cos,tau
import bpy
import Garden_Materials as gm
from mathutils import Vector
from LandscapeStudies_Acadia import SCANS,park_bench
from LandscapeStudies_Community import Garden
from LandscapeStudies_Crescent import EDGE,SLAB,UP,apron,strip
from LandscapeStudies_Engineering import Understory
from LandscapeStudies_Theology import rose,hedge,BOX
from LandscapeStudies_Village import WATER
from Maquette import Form

MODULE="CoastGardens"
VIEWS=("CoastCourtyard","CoastGreen")
FLOWERS=((.757,.643,.507),(.617,.288,.318),(.513,.411,.622))
SLABS=(
    ((234.747,296.32),(235.286,296.316),(235.163,300.058),(234.726,300.043)),
    ((233.414,300.084),(235.167,300.079),(235.14,311.931),(233.417,311.927)),
    ((233.432,311.992),(234.897,311.997),(234.901,317.982),(233.43,317.994)),
    ((233.728,318.066),(235.497,318.068),(235.503,320.648),(233.716,320.665)),
    ((216.36,321.32),(251.687,320.959),(251.634,322.471),(248.94,322.502),
     (248.914,323.537),(235.168,323.389),(232.182,323.343),(216.36,323.342)),
    ((232.176,323.462),(235.139,323.499),(235.11,325.46),(232.196,325.426)),
    ((233.396,325.49),(235.1,325.521),(235.093,331.313),(233.381,331.266)))


def basin(site):
    centre=Vector((235.724,314.510))
    f=Form()
    x,y=centre
    top=max(site.pt(x+a,y+b).z for a in (-.76,.76) for b in (-2.45,2.45))+.193
    for i in (-1.,1.):
        for j in range(8):
            p=Vector((x+.705*i,y-2.448+(j+.5)*.612,top))
            low=site.pt(*p.xy,-.104)
            f.box((p+low)*.5,(.108,.609,p.z-low.z),EDGE)
            f.box(p+UP*.038,(.136,.609,.076),SLAB)
        q=Vector((x,y+i*2.389,top))
        low=site.pt(*q.xy,-.104)
        f.box((q+low)*.5,(1.31,.118,q.z-low.z),EDGE)
        f.box(q+UP*.038,(1.266,.14,.076),SLAB)
    site.put("Pale stone rim",f,True)
    f=Form()
    f.box((x,y,top-.117),(1.314,4.685,.119),WATER)
    for j in range(4):
        f.box((x,y+.095+j*.506,top-.048),(.864,.373,.172),EDGE)
    f.stem((x,y-1.747,top-.082),(x,y-1.747,top+.039),.057,.046,SLAB,14)
    site.put("Basin and stepping stones",f)


def borders(site):
    g=Understory(3182)
    f=Form()
    r=g.rng
    for x0,x1,y in ((216.191,229.416,293.711),(240.805,254.983,294.302)):
        hedge(f,g,site.pt,[(x0,y),(x1,y)],.694,.603)
        for i in range(46):
            p=site.pt(r.uniform(x0,x1),y+r.uniform(.537,1.934),-.028)
            rose(g,p,r.uniform(.612,1.023),FLOWERS[(i//8)%3])
    for x0,x1,y in ((217.682,231.118,324.442),(236.281,247.605,324.487)):
        for i in range(82):
            x=r.uniform(x0,x1)
            p=site.pt(x,y+r.uniform(-.391,.311),-.018)
            distance=abs(x-(x0+x1)*.5)
            if distance<1.299:continue
            if i%5==0:rose(g,p,r.uniform(.303,.517),FLOWERS[0])
            else:g.sedge(p,r.uniform(.183,.334),.142)
        strip(site.pt,(x0,y-.841),(x1,y-.729),.109,f,EDGE,.031)
    site.put("Box and edging",f)
    site.planting("Court borders",g)


def build(scene):
    site=Garden(scene,"358 | Coast · Terraced courtyard",MODULE,"Iona courtyard",
                "UBCV 721, 3156, 3167, 3182 and Bastion Coast courtyard reference.")
    gm.materials[BOX]=bpy.data.materials[BOX]
    gm.meters[BOX]=1.1
    basin(site)
    borders(site)
    for i,poly in enumerate(SLABS):
        site.put("Inlaid walk "+str(i+1),apron(poly,site.pt))
    for i,x in enumerate((224.397,241.944)):
        site.put("Court seat "+str(i+1),park_bench(site.pt,x,324.285,.0),True)
    site.view(VIEWS[0],(234.312,318.631),(224.434,324.788,.575),23.584)
    site.view(VIEWS[1],(234.13,309.387),(235.643,314.604,.338),21.752)
    return dict(cameras=list(VIEWS),lawn=[3156,3167],water="inferred feature")
