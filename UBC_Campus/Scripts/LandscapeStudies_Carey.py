"""The courtyard between Carey Centre and the occupied hall, pending user testing.

Retain the current public paths around bed 3254 and the two links across
3250. UBC's proposed wider prayer walk informs the planted margins only.
"""
from math import pi,tau
import bpy
import Garden_Materials as gm
from LandscapeStudies_Acadia import SCANS,park_bench
from LandscapeStudies_Bosque import frond,FERN
from LandscapeStudies_Community import Garden,boulder,STONE
from LandscapeStudies_Crescent import EDGE,SLAB,ZINC,UP,strip,apron
from LandscapeStudies_Engineering import Understory
from LandscapeStudies_Theology import rose
from LandscapeStudies_Nest import radial
from Maquette import Form

MODULE="CareyGardens"
VIEWS=("CareyPath","CareyGrove")
FLOWERS=((.786,.651,.573),(.56,.188,.226),(.644,.421,.558))
SHADE=((.061,.133,.039),(.067,.104,.026),(.11,.154,.039))
# Open U-shaped route around the hall, excluding the planting island.
PAVING=(
    ((548.075,252.618),(547.919,240.156),(547.935,232.988),(543.717,228.195),
     (540.715,228.185),(540.718,225.119),(543.133,225.099),(543.964,226.304),
     (549.671,226.174),(549.677,239.397),(550.933,239.423),(550.965,241.047),
     (549.715,241.046),(549.669,264.325),(551.441,264.326),(551.438,266.858),
     (549.671,266.866),(549.589,274.448),(543.078,274.299),(542.089,275.307),
     (542.057,284.122),(540.093,284.122),(540.174,275.414),(539.387,274.388),
     (528.598,274.375),(528.565,272.482),(548.045,272.49)),
    ((528.578,250.987),(547.961,250.989),(547.985,252.579),(528.577,252.604)),
    ((549.749,225.666),(570.679,225.627),(570.655,227.984),(549.755,228.251)),
    ((544.334,238.066),(547.814,238.066),(547.808,240.171),(544.331,240.159)))
# Four discrete groups arranged along the edges rather than filling the
# centre with repeated herbaceous masses. Estimated position of the seats.
REST=((532.118,253.302,0.),(547.23,261.154,-pi/2),(535.56,271.72,pi))
RECTS=((529.854,253.32,547.464,256.17),(530.017,269.118,547.445,271.972),
       (545.133,256.231,547.446,269.067),(530.236,248.67,543.398,250.324),
       (544.981,240.846,547.305,250.324),(550.275,242.796,551.105,263.537),
       (512.823,278.018,539.348,282.754),(543.836,278.061,565.967,282.852))


def courtyard(site):
    for i,poly in enumerate(PAVING):
        site.put("Route "+str(i+1),apron(poly,site.pt))
    f=Form()
    for a,b in (((548.22,252.882),(548.173,272.236)),((529.579,252.443),(547.913,252.413)),
                ((529.624,272.638),(547.832,272.661)),((549.442,241.239),(549.401,263.688))):
        strip(site.pt,a,b,.092,f,EDGE,.025)
    site.put("Granite inlay",f)
    lamps=Form()
    for x,y in ((547.589,254.25),(547.557,269.37),(546.94,246.213),
                (547.38,236.684),(537.682,252.984),(530.268,271.89),(540.427,272.006)):
        p=site.pt(x,y)
        for a,b,r,mat in ((-.068,.012,.111,EDGE),(.012,.707,.066,ZINC),
                          (.707,.813,.052,SLAB),(.813,.858,.071,ZINC)):
            lamps.stem(p+UP*a,p+UP*b,r,r,mat,12)
    site.put("Low path lights",lamps)
    for i,v in enumerate(REST):
        site.put("Seat "+str(i+1),park_bench(site.pt,*v),True)


def planting(site):
    f=Form()
    g=Understory(3254)
    rng=g.rng
    for i,(x0,y0,x1,y1) in enumerate(RECTS):
        for k in range(round((x1-x0)*(y1-y0)*1.742)):
            x=rng.uniform(x0,x1)
            y=rng.uniform(y0,y1)
            if any(abs(x-u)<1.269 and abs(y-v)<1.27 for u,v,_ in REST):continue
            if site.hit(x,y)[1]!=6:continue
            p=site.pt(x,y,-.027)
            if k%18==0:
                boulder(f,rng,p,rng.uniform(.19,.342),STONE)
            elif k%11==0:
                for j in range(6):
                    frond(g,p,radial(j*tau/6+.33*k),rng.uniform(.385,.653),rng.choice(FERN))
            elif k%6==0:
                rose(g,p,rng.uniform(.483,.704),FLOWERS[(i+k//12)%3])
            elif k%3==0:
                for j in range(4):
                    g.shoot(p,rng.uniform(.41,.881),.335,rng.choice(SHADE))
            else:
                g.sedge(p,rng.uniform(.229,.594),.102)
    site.put("Rock outcrops",f)
    site.planting("Woodland borders",g)


def build(scene):
    site=Garden(scene,"298 | Carey · Courtyard walk",MODULE,"Carey grounds",
                "UBCV 6729, 3254, 3239, 3250, 3274, 3256. DP22001 L1 and L2 palette.")
    gm.materials[STONE]=bpy.data.materials[STONE]
    gm.meters[STONE]=1.4
    courtyard(site)
    planting(site)
    site.view(VIEWS[0],(548.874,243.261),(547.705,254.985,.948),25.579)
    site.view(VIEWS[1],(541.182,273.507),(535.84,268.69,.54),24.236)
    return dict(cameras=list(VIEWS),paths=[1173,1624,3570],seats=len(REST))
