"""Frederic Wood Theatre, maple court and west approach. Pending user testing."""
from math import pi, sin, cos, atan2, hypot

from NorthArts_Architecture import assembly, surfaces

from NorthArts_Detail import out, lettering, glass_canopy

MODULE = "WoodGarden"
VIEWS = ("WoodGardenFront","WoodGardenWest",)
UIDS = ("VBL10405",)
TAG = "FRWOG | "
SCANS = surfaces(TAG,1.015)


def build(scene):
    m=assembly(scene,TAG,MODULE,"454 | Crescent Road · Frederic Wood side approaches",
               "FRWO VBL10405. Existing WoodMall bays, survey beds 2888 and 2893, UBC July 2019.",
               UIDS,SCANS,residential=False)
    block,face,g,light,portal=m.block,m.face,m.g,m.light,m.portal
    core,trim,roof,clad,site=m.core,m.trim,m.roof,m.cladding,m.terrace
    steel,pale,edge,cast=m.steel,m.pale,m.edge,m.cast

    from NorthArts_Theatre import BEDS, SOUTH, NORTH, PITCH, FRONT
    bronze=m.paint("Bronze strap",(.177,.122,.074),.334,.543)
    tan=m.paint("Fallen leaf",(.281,.168,.041),.803,.012)
    silver=m.paint("Aluminium",(.37,.415,.447),.311,.561)
    # Cast seat caps broaden the existing narrow edge towards the soil.
    # Remain entirely above the original well collider. Keep the central
    # planting, tree positions, lamp and timber seat of WoodMall intact.
    for x0,x1,y0,y1 in BEDS:
        x,y=(x0+x1)*.5,(y0+y1)*.5
        z=g(x,y)
        for p,q in (((x0,y0),(x1,y0)),((x1,y0),(x1,y1)),
                    ((x1,y1),(x0,y1)),((x0,y1),(x0,y0))):
            b,w=m.run(*p,*q)
            # Mitres at the four corners, followed by three narrow joints.
            for j in range(4):
                u0=(j/4-.5)*w+.006
                u1=((j+1)/4-.5)*w-.006
                pts=[(u0,.027),(u1,.027),(u1-(.339 if j==3 else 0.),-.343),
                     (u0+(.339 if j==0 else 0.),-.343)]
                verts=[b.point(t,d,z+h) for h in (.416,.478) for t,d in pts]
                clad.add(verts,[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],pale)
                b(trim,(u0+u1)*.5,-.234,z+.398,u1-u0-.137,.142,.036,edge)
            for _ in range(33):
                u=m.rng.uniform(-w*.367,w*.367)
                d=m.rng.uniform(-.758,-.388)
                t=m.rng.uniform(.023,.075)
                c=m.rng.choice([m.warm,tan,m.soil])
                pts=[b.point(u+v*t,d+q*t,z+h) for v,q,h in
                     ((-1.,0.,.298),(.162,-.692,.303),(1.,.019,.302),(.233,.587,.303),(.134,0.,.323))]
                m.plants.add(pts,[(0,4,1),(1,4,2),(2,4,3),(3,4,0)],c)

    # Retain all six glazed timber pairs. Add the projecting shoes, pivot
    # covers and individual threshold strips to the two public ends.
    for x,y,a in ([(FRONT,SOUTH+(i+.5)*PITCH,pi/2) for i in (0,5)]+
                  [(FRONT-(i+.5)*PITCH,v,ang) for i in range(2) for v,ang in ((SOUTH,0.),(NORTH,pi))]):
        b=face(x,y,a)
        z=g(x,y)
        for sign in (-1.,1.):
            u=sign*.439
            b(trim,u,.091,z+.154,.811,.038,.187,bronze)
            b(trim,u,.111,z+.242,.812,.019,.023,silver)
            b(trim,sign*.767,.086,87.892,.166,.119,.136,bronze)
            for h in (.381,1.064,1.876):
                m.rail.stem(b.point(.879*sign,.089,z+h),b.point(.879*sign,.089,z+h+.124),
                            .022,.022,silver,8)
            for d in (.149,.207,.265):
                b(trim,u,d,z+.033,.876,.017,.021,silver)
            b(m.doors,u,.116,87.873,.331,.097,.106,steel)
            trim.stem(b.point(u,.183,87.889),b.point(.58*sign,.209,88.138),.016,.016,silver,7)
        b(trim,1.076,.098,z+1.178,.168,.147,.257,m.iron)
        b(trim,1.076,.177,z+1.176,.097,.041,.157,steel)
    for j in range(6):
        y=SOUTH+(j+.5)*PITCH
        block(trim,-149.46,-147.087,y-.154,y+.154,91.916,91.986,m.iron)
        block(trim,-149.34,-147.198,y-.081,y+.081,91.882,91.918,m.white)
    # Workshop doors, at the low side of the slope. The surveyed openings,
    # facade relief, slab and service lights belong to the theatre module.
    for x,y,a in ((-206.548,189.627,-pi/2),(-206.548,183.312,-pi/2),
                  (-205.113,178.157,0.),(-191.974,178.157,0.),
                  (-184.576,171.029,-pi/2),(-180.362,156.254,0.),
                  (-172.870,165.589,pi/2),(-171.267,169.145,0.),(-187.354,176.177,0.)):
        b=face(x,y,a)
        p=b.point(0.,.243,0.)
        z=g(p.x,p.y)
        b(site,0.,.343,z-.141,1.472,.719,.326,m.deck)
        b(trim,0.,.167,z+.129,.911,.046,.197,silver)
        b(trim,0.,.181,z+1.669,.349,.057,.098,m.iron)
        for j in range(3):
            b(trim,-.498,.147,z+.224+j*.845,.048,.085,.127,m.zinc)
        for j in range(5):
            b(trim,0.,.406+j*.052,z+.029,1.237,.027,.018,steel)
        if x<-191.:
            b(roof,0.,.581,z+2.543,1.716,1.294,.092,m.zinc)
            for s in (-1.,1.):
                m.rail.stem(b.point(s*.658,.134,z+2.868),b.point(s*.658,1.092,z+2.576),.019,.019,steel,7)
                b(trim,s*.658,.091,z+2.887,.084,.132,.163,silver)
    return m.publish(((VIEWS[0],-139.176,171.824,(-145.423,181.652,87.345),23.011),
                      (VIEWS[1],-217.087,182.826,(-206.561,187.595,84.05),21.843)))
