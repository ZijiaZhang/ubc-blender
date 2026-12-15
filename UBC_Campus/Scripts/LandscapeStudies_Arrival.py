"""Patient Park at the western hospital path. Pending user testing."""
from math import pi
from mathutils import Vector
from LandscapeStudies_Acadia import SCANS,park_bench
from LandscapeStudies_College import inside
from LandscapeStudies_Community import Garden,boulder,STONE
from LandscapeStudies_Crescent import UP,SLAB,EDGE
from LandscapeStudies_Gateways import fern
from LandscapeStudies_Lower import trail
from LandscapeStudies_Nest import radial
from LandscapeStudies_Smith import pond
from LandscapeStudies_Wordsworth import water_assets,pad


MODULE="ArrivalGardens"
VIEWS=("ArrivalGreen","ArrivalWalk")
POOL=((261.29,-563.06),(259.56,-564.82),(258.33,-564.56),(257.33,-565.84),
      (256.11,-566.),(255.49,-566.75),(256.88,-568.26),(258.8,-568.14),(262.56,-564.27))
LOOP=((259.24,-578.),(259.78,-575.28),(256.38,-571.06),(248.33,-570.88),
      (245.60,-574.8),(245.75,-578.))
# Three small groups tucked into the surveyed planting area beside the pond.
CLUMPS=((255.142,-564.887,1.629,1.316),(261.446,-565.571,1.277,2.051),
        (253.683,-569.224,2.844,.757))


def build(scene):
    site=Garden(scene,"508 | Arrival · Patient Park",MODULE,"Patient Park",
                "UBCV Patient Park Pool VWF10026, bed 2304 and public route 2816.")
    water_assets()
    water,rocks,g=pond(site,POOL,95.422,10026)
    r=g.rng
    for i in range(37):
        c=Vector((257.652,-567.458,95.434)) if i<24 else Vector((260.85,-564.647,95.434))
        p=c+radial(i*2.4)*r.uniform(.146,.864)
        if inside(POOL,*p.xy):pad(g,p,r.random()*6.28,r.uniform(.061,.117),i%9==0)
    for x,y,w,h in CLUMPS:
        for j in range(73):
            d=radial(j*2.4)*r.random()**.5
            p=site.pt(x+d.x*w,y+d.y*h,-.024)
            if site.hit(*p.xy)[1]!=6 or inside(POOL,*p.xy):continue
            if j%13==0:boulder(rocks,r,p-UP*.13,r.uniform(.257,.457),STONE)
            elif j%4==1:fern(g,p,r.uniform(.321,.791),5)
            else:g.sedge(p,r.uniform(.144,.326),.174)
    site.put("Water",water)
    site.put("Margin stone",rocks)
    site.planting("Shade margin",g)
    site.put("Path",trail(site,LOOP,1.747,SLAB,EDGE))
    for i,(x,y,a) in enumerate(((254.641,-572.407,.018),(258.32,-571.232,-.869))):
        site.put("Rest seat "+str(i+1),park_bench(site.pt,x,y,a),True)
    site.view(VIEWS[0],(256.197,-570.986),(258.505,-566.445,.096),25.23)
    site.view(VIEWS[1],(250.252,-570.919),(256.571,-571.161,.417),24.631)
    return dict(cameras=list(VIEWS),water="VWF10026",route=2816)
