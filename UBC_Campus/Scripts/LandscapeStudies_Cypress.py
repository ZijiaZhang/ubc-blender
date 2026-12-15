"""Mundell Park greenway and water garden. Pending user testing."""
from math import tau
from mathutils import Vector
from LandscapeStudies_Acadia import SCANS,park_bench,rail
from LandscapeStudies_Community import Garden
from LandscapeStudies_Crescent import UP,EDGE,SLAB
from LandscapeStudies_Lower import trail
from LandscapeStudies_Nest import radial
from LandscapeStudies_Pathways import stream,FLASH
from LandscapeStudies_Smith import pond,boardwalk
from LandscapeStudies_Wordsworth import water_assets,pad
from Maquette import Form


MODULE="CypressGardens"
VIEWS=("CypressWalk","CypressEntry")
RILLS=(
    (((330.39,-2057.82),(331.18,-2057.54)),((330.46,-2055.38),(332.20,-2054.83))),
    (((335.37,-2073.57),(337.52,-2072.80)),((332.25,-2063.68),(334.49,-2062.94))))
BASINS=(
    ((342.57,-2083.24),(345.19,-2083.70),(346.54,-2083.31),(352.56,-2079.93),(353.75,-2077.68),
     (353.75,-2076.56),(353.02,-2075.17),(350.90,-2074.04),(349.85,-2074.04),(348.65,-2074.18),
     (345.88,-2075.57),(343.56,-2078.28),(342.04,-2081.25),(342.11,-2082.51)),
    ((362.96,-2055.89),(361.97,-2058.),(359.97,-2060.15),(358.51,-2062.54),(353.55,-2065.58),
     (352.62,-2066.90),(352.49,-2069.28),(353.55,-2072.33),(354.61,-2074.04),(356.33,-2075.10),
     (358.51,-2075.37),(362.41,-2072.99),(364.13,-2072.99),(365.59,-2073.58),(366.51,-2073.05),
     (367.57,-2071.66),(365.79,-2067.43),(365.72,-2065.05),(365.99,-2063.73),(366.78,-2062.67),
     (369.61,-2061.32),(368.29,-2058.11),(367.26,-2057.01),(364.53,-2055.84)),
    ((338.97,-2077.56),(337.01,-2078.08),(335.82,-2080.06),(334.10,-2081.19),(332.65,-2081.25),
     (330.,-2082.11),(327.55,-2086.81),(326.3,-2086.81),(325.24,-2092.90),(325.64,-2094.22),
     (326.50,-2094.42),(327.29,-2095.48),(328.41,-2096.07),(330.27,-2094.35),(333.71,-2094.35),
     (338.27,-2092.37),(338.27,-2091.57),(339.22,-2091.11),(345.48,-2089.19),(345.88,-2087.94),
     (344.62,-2086.61),(343.30,-2086.08),(340.06,-2083.37)))
ROUTE=((354.67,-2090.96),(349.30,-2079.82),(341.33,-2071.71),(337.56,-2060.13))


def spray(f,centre,r):
    for i in range(25):
        direction=radial(i*2.399967)
        spread=r.uniform(.311,1.006)
        rise=r.uniform(.71,1.31)*(1.5-spread*.73)
        path=[]
        for j in range(16):
            t=j/15.
            p=centre+direction*(spread*t)+UP*(rise*4*t*(1.-t))
            path.append(p)
            if j>8:
                q=p+radial(i+j*.475)*r.uniform(.006,.055)
                f.stem(q,q+UP*.022,.007,.005,FLASH,5)
        rail(f,path[:9+i%6],r.uniform(.007,.019),FLASH,5)
        rail(f,[centre+radial(i*2.399967+k*.024)*spread for k in range(11)],.005,FLASH,5)


def build(scene):
    site=Garden(scene,"448 | Cypress · Mundell Park",MODULE,"Mundell Park",
                "UBCV VWF10059 five water bodies, routes 3112 and 4611.")
    water_assets()
    # Narrow head of the rill widens immediately beyond the west crossing.
    north=(((331.56,-2060.66),(333.72,-2059.88)),((330.39,-2057.82),(332.97,-2056.98)),
           RILLS[0][-1])
    for i,banks in enumerate((north,RILLS[1])):
        stream(site,"North channel "+str(i+1),banks,90591+i)
    for i,(outline,h) in enumerate(zip(BASINS,(80.082,80.096,80.033))):
        water,rocks,plants=pond(site,outline,h,10059+i)
        if i:
            x,y=((359.475,-2068.061),(334.291,-2088.894))[i-1]
            spray(water,Vector((x,y,h+.011)),plants.rng)
            x,y=((364.448,-2060.414),(330.234,-2092.34))[i-1]
            for j in range(37):
                p=Vector((x,y,h+.009))+radial(j*2.399)*(.167+j*.025)
                pad(plants,p,j*.811,plants.rng.uniform(.076,.149),j%12==0)
        site.put("Pool "+str(i+1),water)
        site.put("Rock margin "+str(i+1),rocks)
        site.planting("Shore "+str(i+1),plants)
    site.put("Pond crossing",boardwalk(site,((351.35,-2084.072),ROUTE[1],ROUTE[2]),1.933))
    site.put("Rill crossing",boardwalk(site,((334.893,-2060.977),(330.799,-2062.277)),1.765))
    site.put("North approach",trail(site,ROUTE[2:],1.941,SLAB,EDGE))
    site.put("South approach",trail(site,(ROUTE[0],(351.35,-2084.072)),1.941,SLAB,EDGE))
    for i,(x,y,a) in enumerate(((342.298,-2067.347,-1.244),(350.713,-2086.945,1.974))):
        site.put("Seat "+str(i+1),park_bench(site.pt,x,y,a),True)
    site.view(VIEWS[0],(346.308,-2076.689),(358.542,-2068.817,.591),27.487)
    site.view(VIEWS[1],(350.804,-2082.981),(334.499,-2088.917,.516),28.421)
    return dict(cameras=list(VIEWS),water="VWF10059",routes=[3112,4611])
