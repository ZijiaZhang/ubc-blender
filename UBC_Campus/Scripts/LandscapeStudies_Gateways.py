"""Neville Scarfe garden stream and northern storm basin. Pending user testing."""
from math import sin,cos,tau
from mathutils import Vector
from LandscapeStudies_Acadia import SCANS,CEDAR,rail
from LandscapeStudies_Community import Garden,boulder,STONE
from LandscapeStudies_Crescent import UP,EDGE,ZINC
from LandscapeStudies_Engineering import Understory
from LandscapeStudies_Nest import radial
from LandscapeStudies_Pathways import stream
from LandscapeStudies_Smith import pond
from LandscapeStudies_Wordsworth import water_assets,pad
from Maquette import Form


MODULE="GatewaysGardens"
VIEWS=("GatewaysWalk","GatewaysGreen")
RILL=(
    ((-155.02,-360.10),(-155.16,-361.17)),((-152.18,-361.04),(-153.18,-361.70)),
    ((-149.99,-362.45),(-150.98,-362.94)),((-148.61,-363.02),(-150.64,-363.23)),
    ((-148.51,-363.76),(-150.61,-363.93)),((-149.04,-364.48),(-150.08,-364.55)),
    ((-149.04,-374.50),(-150.07,-373.27)),((-150.59,-375.89),(-152.09,-374.65)),
    ((-151.78,-376.08),(-153.11,-376.90)),((-152.44,-378.30),(-153.47,-378.70)),
    ((-152.76,-379.08),(-154.46,-379.36)),((-154.02,-380.09),(-154.9,-380.24)),
    ((-154.04,-382.46),(-154.91,-382.47)),((-154.47,-383.22),(-155.37,-383.17)),
    ((-158.51,-388.53),(-158.22,-386.85)))
POOL=((-158.22,-386.85),(-159.83,-385.30),(-161.14,-384.88),(-162.38,-385.09),
      (-163.53,-386.01),(-164.03,-387.24),(-163.94,-388.41),(-163.06,-389.74),
      (-162.05,-390.27),(-159.79,-390.19),(-158.51,-388.53))


def fern(g,p,h,fronds=8):
    """Fold each pair of tapered leaflets about a curving central rib."""
    r=g.rng
    for j in range(fronds):
        d=radial(j*2.399963+r.uniform(-.18,.18))
        across=UP.cross(d)
        reach=h*r.uniform(.61,1.07)
        rise=r.uniform(.344,.736)*h
        def position(t):
            return p+UP*(rise*(1.62*t-.763*t*t))+d*(t*t*.802+.198*t)*reach
        previous=p
        tint=r.choice(((.039,.118,.027),(.039,.098,.026),(.063,.139,.039)))
        for k in range(1,13):
            t=k/12
            u=position(t)
            w=across*h*.005
            g.part([previous-w,previous+w,u+w,u-w],[(0,1,2),(0,2,3)],
                   (.162,.213,.071),[.38,.59,.84,.76])
            previous=u
            if k<3:continue
            for sign in (-1.,1.):
                blade=position(t-.022*sign)
                end=blade+reach*(d*.098+across*sign*(.013+.125*sin(t*.93*tau*.5)))
                middle=blade.lerp(end,.485)+UP*h*.017
                width=d*reach*(.011+.019*sin(t*tau*.5))
                g.part([blade,middle+width,middle+UP*h*.007,middle-width,end],
                       [(0,1,2),(0,2,3),(1,4,2),(2,4,3)],tint,[.41,.75,.62,1.13,1.28])


def crossing(site):
    f=Form()
    a=Vector((-156.217,-381.448))
    b=Vector((-152.914,-381.463))
    axis=(b-a).normalized().to_3d()
    side=UP.cross(axis)
    def point(t):
        p=a.lerp(b,t)
        return site.pt(*p,.047+.121*sin(t*tau*.5))
    # Short shallow timber footbridge over the narrow section.
    for i in range(23):
        p=point(i/23.)
        q=point((i+1)/23.)
        f.box((p+q)*.5,((q-p).length-.005,1.088,.073),CEDAR,
              (q-p).to_track_quat('X','Z').to_matrix())
        for sign in (-1.,1.):
            bolt=(p+q)*.5+UP*.032+side*.408*sign
            f.stem(bolt,bolt+UP*.009,.008,.008,ZINC,6)
    for sign in (-1.,1.):
        path=[point(i/6)+side*.484*sign for i in range(7)]
        for p in path[::2]:
            f.stem(p-UP*.157,p+UP*.731,.042,.039,CEDAR,8)
        for z in (.289,.744):
            rail(f,[u+UP*z for u in path],.032,CEDAR,8)
    return f


def build(scene):
    site=Garden(scene,"478 | Gateways · Scarfe stream",MODULE,"Scarfe stream",
                "VWF10013 and VWF10010. Scarfe Children's Garden, UBC Reports March 1987.")
    water_assets()
    stream(site,"Lower stream",RILL,10013)
    f,rock,g=pond(site,POOL,93.147,18013)
    r=g.rng
    for j in range(25):
        p=Vector((-161.712,-387.066,93.159))+radial(j*2.399)*(.153+.032*j)
        pad(g,p,j*1.427,.102,j%8==0)
    site.put("Pool",f)
    site.put("Stone rim",rock)
    site.put("Timber footbridge",crossing(site),True)
    north=Vector((-150.674,-344.898,93.631))
    outline=[tuple((north+radial(i*tau/32.)*1.871).xy) for i in range(32)]
    water,stone,rush=pond(site,outline,north.z,10010)
    for j in range(36):
        q=north+radial(j*2.4)*r.uniform(.049,1.381)
        boulder(stone,r,q-UP*.124,r.uniform(.091,.268),STONE)
    site.put("Rain basin",water)
    site.put("Wet gravel",stone)
    site.planting("Rain margin",rush)
    for x,y in ((-148.276,-367.77),(-151.655,-366.187),(-148.094,-373.171),
                (-150.442,-378.608),(-156.657,-383.565),(-148.234,-348.948),(-151.554,-349.69)):
        for j in range(13):
            q=Vector((x,y))+radial(j*2.4).xy*r.uniform(.056,1.379)
            if site.hit(*q)[1]!=6:continue
            fern(g,site.pt(*q,-.021),r.uniform(.308,.694),r.randint(5,8))
    site.planting("Ferns and lilies",g)
    site.view(VIEWS[0],(-154.466,-388.411),(-156.917,-385.786,.264),22.86)
    site.view(VIEWS[1],(-151.749,-382.153),(-154.511,-381.453,.408),21.357)
    return dict(cameras=list(VIEWS),water=["VWF10013","VWF10010"])
