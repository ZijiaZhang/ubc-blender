"""Rose Garden Parkade north face and Rodney Graham pavilion approach. Pending user testing."""
from math import pi, sin, cos, atan2, hypot

from NorthArts_Architecture import assembly, surfaces

MODULE = "RosePark"
VIEWS = ("RoseParkFront","TimeMachineFront",)
UIDS = ("VBL10054","VBL10051",)
TAG = "ROSE | "
SCANS = surfaces(TAG,1.012)


def build(scene):
    m=assembly(scene,TAG,MODULE,"384 | North Mall · Parkade and pavilion",
               "UBC PARR and RSCU. PARR driveway 175 and walks 681,685,686,716. RSCU walk 692. Street observations.",
               UIDS,SCANS,residential=False)
    block,face,g,light,portal=m.block,m.face,m.g,m.light,m.portal
    core,trim,roof,clad,site=m.core,m.trim,m.roof,m.cladding,m.terrace
    steel,pale,edge,cast=m.steel,m.pale,m.edge,m.cast

    # The hidden survey extrusion and existing Flag Pole Plaza deck are
    # intentionally untouched. Only the exposed wall gets a collision face.
    smoke=m.paint("Garage shadow",(.012,.016,.019),.696,.032)
    ochre=m.paint("Safety yellow",(.687,.397,.045),.487,.182)
    moss=m.paint("Ivy",(.044,.089,.023),.577,.01)
    steelblue=m.paint("Blue stripe",(.027,.109,.201),.387,.344)
    chalk=m.paint("Striping",(.733,.711,.644),.628,.042)
    def retaining(p,q,top):
        b,w=m.run(*p,*q)
        b(core,0,-.299,(76.179+top)*.5,w+.047,.634,top-76.179,cast)
        b(trim,0,.045,top+.09,w+.124,.843,.209,pale)
        for i in range(max(1,round(w/2.21))):
            u=w*(i/max(1,round(w/2.21))-.5)
            b(trim,u,.034,top-2.391,.028,.064,4.91,edge)
            for v in (.671,1.73,2.833,3.977):
                b(trim,u+.361,.047,top-v,.063,.034,.059,m.base)
        for i in range(round(w*6.2)):
            u=m.rng.uniform(-w*.5,w*.5)
            for j in range(m.rng.randint(2,8)):
                loc=b.point(u+m.rng.uniform(-.088,.084),.208,top+.17-j*.142)
                m.plants.crown(loc,(.194,.184,.218),m.rng.choice((moss,m.foliage[0],m.foliage[1])),m.rng,1)
    for p,q,top in (((-52.871,315.537),(-55.644,315.537),83.387),
                    ((-58.412,315.537),(-63.903,315.537),83.387),
                    ((-63.903,315.537),(-63.903,317.227),83.311),
                    ((-63.903,317.227),(-71.054,319.091),83.463),
                    ((-71.054,319.091),(-77.419,319.116),83.551),
                    ((-77.419,319.116),(-84.672,317.447),83.436),
                    ((-84.672,317.447),(-84.672,315.791),83.254),
                    ((-84.672,315.791),(-95.747,315.82),83.166)):
        retaining(p,q,top)
    # Three lanes east of the rounded glazing and the single western return.
    # The ground model rises across the threshold. Keep the apron outside
    # that break and stop at the dim recess at the street-facing plane.
    for x,y,w in ((-61.589,317.096,2.824),(-65.632,318.331,3.146),
                  (-69.19,318.982,3.248),(-87.231,316.649,3.509)):
        h=g(x,y+.122)
        head=81.278
        b=face(x,y,pi)
        b(core,0.,-.176,(h+head)*.5,w+.214,.418,head-h+.241,smoke)
        b(trim,0,.238,head+.104,w+.572,.848,.327,edge)
        b(trim,0,.629,head+.189,w+.603,.137,.149,pale)
        for side in (-1.,1.):
            b(core,side*(w*.5+.053),.179,(h+head)*.5,.248,.641,head-h+.621,cast)
            b(trim,side*(w*.5+.069),.536,h+.465,.191,.119,.969,ochre)
        for j in range(7):
            b(trim,0,.061,head-.318-j*.244,w-.049,.047,.052,m.iron)
        b(trim,0,.357,head-.069,w-.112,.071,.117,steelblue)
        for k in (-1.,1.):
            b(trim,k*w*.316,.589,head-.055,.241,.109,.079,m.white)
    # North-facing curved glazed booth at the end of the central island.
    cx,cy=-74.326,319.097
    xys=[(cx+3.129*cos(j*pi/14),cy+2.696*sin(j*pi/14)) for j in range(15)]
    m.prism(core,xys,76.824,81.527,edge)
    m.prism(roof,[(cx+3.411*cos(j*pi/14),cy+2.974*sin(j*pi/14)) for j in range(15)],
            81.366,81.657,steel)
    for p,q in zip(xys,xys[1:]):
        b,w=m.run(*p,*q)
        light(b,0,78.194,w-.055,2.798,1,steel)
        b(trim,0,.021,81.226,w+.017,.313,.188,pale)
    portal(face(cx,321.792,pi),0,77.127,1.332,1)
    # Raised east stair alongside the lane. The first tread starts at the
    # lower end of hardscape 716 and terminates at the garden deck.
    x0,x1=-58.446,-55.613
    low=g(-57.04,325.546)+.018
    rise=(82.957-low)/35
    for i in range(35):
        y=325.613-i*.367
        z=low+(i+1)*rise
        block(site,x0,x1,y-.379,y,z-1.904,z,m.deck)
        block(trim,x0-.016,x1+.016,y-.078,y+.019,z-.056,z+.003,pale)
    for x in (x0+.104,x1-.104):
        m.guard((x,325.504,low),(x,312.829,82.957))
    for x,y in ((-91.47,321.87),(-57.703,327.418)):
        z=g(x,y)
        m.rail.stem((x,y,z-.071),(x,y,z+3.463),.079,.056,m.iron,11)
        m.rail.stem((x,y,z+3.39),(x,y,z+3.491),.083,.179,steel,11)
        m.plants.crown((x,y,z+3.639),(.224,.226,.243),m.white,m.rng,2)
    # Stripe the two branches of driveway 175 without spanning the island.
    for lo,hi in ((-89.197,-77.635),(-70.882,-59.991)):
        n=round((hi-lo)/.868)
        for i in range(n):
            x=lo+(i+.5)*(hi-lo)/n
            for j in range(3):
                y=324.372+j*.764
                pts=[(a,c,g(a,c)+.015) for a,c in
                     ((x-.216,y),(x+.216,y),(x+.216,y+.765),(x-.216,y+.765))]
                clad.add(pts,[(0,1,2),(0,2,3)],chalk)

    # Rodney Graham Landau Pavilion. The earlier glazed shell is retained.
    # The survey edges set the directions of the new cap and corner piers.
    pts=[(-46.8998,39.3166),(-39.8041,41.3958),(-43.08,52.5776),(-50.1757,50.4984)]
    z=88.554
    for i,(p,q) in enumerate(zip(pts,pts[1:]+pts[:1])):
        b,w=m.run(*p,*q)
        b(trim,0,.183,91.853,w+.431,.47,.133,pale)
        b(trim,0,.165,91.949,w+.452,.513,.069,steel)
        b(trim,0,.192,88.812,w+.373,.531,.075,cast)
        b(trim,0,.162,88.762,w+.377,.464,.066,m.base)
        if i in (1,3):
            for side in (-1.,1.):
                u=(w*.5-.291)*side
                b(core,u,.106,90.193,.528,.516,3.166,pale)
                b(trim,u,.228,88.684,.541,.367,.183,edge)
                b(trim,u,.241,91.732,.539,.383,.114,steel)
        if i==2:
            # Small square vision panel on the opaque outer door.
            u=.692
            b(m.doors,u,.196,89.959,1.337,.229,2.283,edge)
            b(m.doors,u,.328,89.928,1.139,.082,2.096,steel)
            b(m.doors,u,.378,90.319,.497,.054,.478,m.iron)
            b(m.panes,u,.411,90.319,.399,.019,.39,m.glass[1])
            b(m.doors,u-.426,.461,89.862,.039,.082,.421,m.zinc)
            b(m.doors,u,.399,88.939,1.105,.031,.153,m.zinc)
            b(trim,u,.364,88.807,1.581,.426,.044,pale)
    # Survey hardscape 692 wraps around the narrow grass insert.
    p=(-48.665,50.941)
    q=(-44.474,52.169)
    b,w=m.run(*q,*p)
    for j in range(4):
        for i in range(5):
            pts=[]
            for x,y in ((0,0),(.833,0),(.833,.973),(0,.973)):
                v=b.point((i-2)*.841+x-.415,.105+j*.98+y,0)
                pts.append((v.x,v.y,g(v.x,v.y)+.018))
            clad.add(pts,[(0,1,2),(0,2,3)],m.deck)
    x,y=-44.119,54.64
    h=g(x,y)
    m.rail.stem((x,y,h-.083),(x,y,h+3.138),.054,.036,steel,11)
    m.rail.stem((x,y,h+3.073),(x,y,h+3.244),.117,.211,m.iron,11)
    m.plants.crown((x,y,h+3.348),(.184,.184,.182),m.white,m.rng,2)
    return m.publish(((VIEWS[0],-68.416,331.198,(-73.917,317.998,80.569),15.94),
                      (VIEWS[1],-33.808,50.687,(-44.916,45.747,90.131),21.349)))
