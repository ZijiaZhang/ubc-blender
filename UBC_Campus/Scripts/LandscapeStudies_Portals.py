"""E. H. Lohbrunner Alpine Garden and Roseline Sturdy Amphitheatre.
Exterior water and planting study. Pending user testing.
"""
from math import tau,sin
import Garden_Materials as gm
from mathutils import Vector
from LandscapeStudies_Acadia import SCANS,rail
from LandscapeStudies_College import blossom
from LandscapeStudies_Community import Garden,boulder,STONE
from LandscapeStudies_Crescent import UP,EDGE,SLAB,ALLOY
from LandscapeStudies_Gateways import fern
from LandscapeStudies_Nest import radial,leaf
from LandscapeStudies_Pathways import FLASH
from LandscapeStudies_Shore import edges
from LandscapeStudies_Smith import pond
from LandscapeStudies_Village import WATER
from LandscapeStudies_Wordsworth import water_assets
from Maquette import Form


MODULE="AlpineGardens"
VIEWS=("AlpinePool","GardenPool")
ALPINE=((-247.22,-1596.89),(-248.05,-1598.21),(-248.26,-1600.11),(-247.54,-1602.17),(-245.9,-1604.92),
      (-242.28,-1604.57),(-240.65,-1601.57),(-238.3,-1598.69),(-238.75,-1597.65),(-242.84,-1595.72),
      (-244.38,-1595.76))
ROSELINE=((-268.4,-1485.96),(-270.93,-1484.81),(-273,-1486.42),(-273.92,-1488.72),(-272.31,-1490.33),
      (-268.4,-1490.1))
REFLECT="Amphitheatre | Polished steel"


def rock_garden(g,p,scale,bloom):
    r=g.rng
    rgb=r.choice(((.109,.197,.057),(.071,.172,.119),(.093,.134,.074)))
    for j in range(13):
        leaf(g,p,radial(j*2.3999),scale*(.016+.008*j),scale*(.157-.007*j),.049*scale,rgb)
    if bloom:
        blossom(g,p+UP*.092*scale,.042*scale,r.choice(((.713,.503,.654),(.617,.609,.53),(.619,.313,.037))))


def bank(site,f,g,outline,level,alpine):
    r=g.rng
    # The low side of the surveyed pond needs backing stones down to grade.
    for a,b in edges(outline):
        a,b=Vector(a),Vector(b)
        side=UP.cross((b-a).normalized().to_3d()).xy
        n=max(2,round((a-b).length/.472))
        for i in range(n):
            p=a.lerp(b,(i+.5)/n)
            outside=side*r.uniform(.208,.408)
            q=site.pt(*(p-outside))
            extent=level-q.z
            count=max(1,round(extent/.247))
            for j in range(count):
                at=q+UP*(extent*(j+.35)/count-.033)
                boulder(f,r,at,r.uniform(.222,.367),r.choice((STONE,STONE,EDGE)))
            if site.hit(*q.xy)[1] in (16,17):continue
            if alpine:
                for k in range(5):
                    u=site.pt(*(p-outside*r.uniform(1.512,3.85)),-.013)
                    if site.hit(*u.xy)[1] not in (16,17):
                        rock_garden(g,u,r.uniform(.614,1.227),r.random()<.277)
            elif i%2:fern(g,site.pt(*(p-outside*2.241),-.037),r.uniform(.244,.592),5)


def steel(f,p):
    # Simplified spun profile in the envelope reported by the artist.
    profile=((.283,-.451),(.289,.031),(.283,.102),(.161,.211),(.129,.518),(.128,.693),
             (.153,1.018),(.213,1.271),(.319,1.48),(.481,1.636),(.569,1.724),(.613,1.817),
             (.625,1.868),(.624,1.895),(.611,1.9),(.582,1.831),(.435,1.756),(.03,1.721))
    n=64
    verts=[]
    faces=[]
    for i,(radius,z) in enumerate(profile):
        for k in range(n):
            verts.append(p+radial(tau*k/n)*radius+UP*z)
            if i:
                a=(i-1)*n+k
                b=(i-1)*n+(k+1)%n
                faces.append((a,b,b+n,a+n))
    f.add(verts,faces,REFLECT)
    f.stem(p+UP*1.863,p+UP*1.892,.593,.607,WATER,64)
    rail(f,[p+UP*1.896+radial(tau*j/64.)*.622 for j in range(65)],.007,FLASH,5)
    for i in range(17):
        a=tau*i/17.
        arc=[p+UP*z+radial(a+.011*sin(j+a))*r for j,(r,z) in enumerate(profile[5:14])]
        rail(f,arc,.004,WATER,4)


def build(scene):
    site=Garden(scene,"568 | Portals · Botanical Garden waters",MODULE,"Alpine Garden",
                "UBCV VWF10071 and VWF10070. Roseline Sturdy Amphitheatre. Approximate profiles.")
    water_assets()
    gm.basic(REFLECT,(.529,.57,.592),.105,.93,REFLECT)
    for title,poly,height,key in (("Alpine Garden",ALPINE,76.302,10071),("Roseline",ROSELINE,75.512,10070)):
        wet,stones,plants=pond(site,poly,height,key)
        bank(site,stones,plants,poly,height,key==10071)
        if key==10070:
            f=Form()
            steel(f,Vector((-270.927,-1487.889,height)))
            ob=site.put("Reflecting cup",f)
            for face in ob.data.polygons:face.use_smooth=True
        site.put(title+" pond",wet)
        site.put(title+" rockwork",stones)
        site.planting(title+" waterside plants",plants)
    site.view(VIEWS[0],(-236.542,-1602.476),(-243.192,-1599.715,.19),22.552)
    site.view(VIEWS[1],(-264.925,-1487.779),(-270.756,-1487.81,1.226),26.903)
    return dict(cameras=list(VIEWS),water=["VWF10070","VWF10071"])
