"""Leon and Thea Koerner University Centre and its two ornamental pools. Pending user testing."""
from math import pi, sin, cos, atan2, hypot

from NorthArts_Architecture import assembly, surfaces

MODULE = "UniversityCentre"
VIEWS = ("UniversityCentreFront","UniversityCentreWest",)
UIDS = ("VBL10093",)
TAG = "UCEN | "
SCANS = surfaces(TAG,0.999)


def build(scene):
    m=assembly(scene,TAG,MODULE,"374 | Crescent Road · University Centre",
               "UBC UCEN, 19 door pins, VWF10012 VWF10067, 2012 main level site plan, UBC Archives and HRDEM.",
               UIDS,SCANS,residential=False)
    block,face,g,light,portal=m.block,m.face,m.g,m.light,m.portal
    core,trim,roof,clad,site=m.core,m.trim,m.roof,m.cladding,m.terrace
    steel,pale,edge,cast=m.steel,m.pale,m.edge,m.cast

    oak=m.paint("Weathered teak",(.218,.108,.041),.596,.107)
    brass=m.paint("Dark bronze",(.081,.069,.047),.319,.537)
    water=m.paint("Pond",(.079,.156,.143),.141,.498)
    chalk=m.paint("Chalk",(.581,.588,.544),.618,.058)
    # Former faculty club. Assemble the upper plate, setback north-facing
    # dining frontage, and the east return at the garden edge.
    def plate(x0,x1,y0,y1,h,key=cast,lo=78.241):
        block(core,x0,x1,y0,y1,lo,h,key)
        block(roof,x0-.335,x1+.346,y0-.362,y1+.372,h-.018,h+.145,m.membrane)
        block(trim,x0-.392,x1+.391,y0-.391,y1+.404,h-.291,h-.012,pale)
    plate(-161.261,-118.879,254.627,270.886,92.895,m.cream)
    plate(-161.271,-118.879,270.869,277.521,89.931,cast)
    plate(-118.903,-115.984,258.453,276.502,90.145,pale)
    plate(-167.25,-161.242,252.537,279.947,89.655,edge)
    plate(-170.836,-167.223,255.564,268.111,87.146,edge)
    plate(-176.587,-170.822,255.563,259.916,86.872,cast)
    plate(-143.487,-136.442,251.119,254.658,90.333,pale)
    # Recess the opaque basement face beyond the pier line, preserving the
    # open north terrace. Openings align with individual lower garden pins.
    block(core,-159.074,-120.732,277.492,280.337,78.312,85.913,cast)
    block(roof,-159.199,-120.579,277.379,280.598,85.887,86.103,m.deck)
    block(trim,-158.967,-120.63,280.302,280.655,85.661,85.933,pale)
    block(roof,-161.723,-117.293,277.468,280.436,89.813,90.003,m.membrane)
    block(trim,-161.763,-117.283,280.421,280.557,89.605,89.936,pale)
    block(trim,-161.681,-117.344,277.433,280.471,89.514,89.731,m.ash)
    for x in (-158.903,-154.518,-150.387,-146.219,-142.641,-138.935,-135.256,-130.298,-125.66,-121.181):
        block(core,x-.131,x+.131,279.835,280.118,81.115,89.68,edge)
        block(trim,x-.179,x+.179,279.743,280.185,85.934,86.152,steel)
    b=face(-139.983,277.521,pi)
    for x in (-156.715,-144.398,-141.532,-137.191,-132.617,-121.572):
        portal(b,-139.983-x,86.071,1.448,1)
    for x,w in ((-159.313,2.206),(-151.041,8.799),(-139.474,2.14),
                (-135.187,2.121),(-127.232,8.701),(-119.697,1.282)):
        light(b,-139.983-x,86.192,w,3.076,max(1,round(w/1.573)),brass)
    for x in (-152.575,-140.036):
        portal(face(x,280.337,pi),0,g(x,279.883)+.117,1.791)
    for x in (-156.664,-149.108,-145.281,-136.364,-132.453,-128.579,-124.337):
        light(face(x,280.337,pi),0,82.753,2.722,2.447,2,brass)
    for j in range(12):
        x=-159.349+j*3.536
        light(face(x,270.886,pi),0,90.422,2.981,1.998,2,brass)
    # East end bends around the edge of the outdoor terrace.
    plate(-120.744,-98.859,280.387,288.605,87.835,cast)
    plate(-115.978,-110.982,276.487,280.397,88.129,pale)
    plate(-110.992,-99.432,279.11,280.414,87.883,edge)
    for x,y,a,n,w in ((-109.823,288.605,pi,7,21.64),(-98.859,284.5,pi/2,3,8.021),
                      (-115.984,267.442,pi/2,5,17.442)):
        for i in range(n):
            h=84.546 if y>280 else 86.365
            light(face(x,y,a),(i-(n-1)*.5)*w/n,h,w/n-.29,2.707,2,brass)
    portal(face(-117.842,280.387,0.),0,84.139,1.842)
    portal(face(-110.978,277.261,pi/2),0,84.311,1.629)
    portal(face(-117.668,258.453,0),0,86.051,1.949)
    for j in range(6):
        light(face(-105.23,279.11,0),(j-2.5)*1.836,84.523,1.512,2.83,2)
    # Cane-shaped west annex. Ring the enclosed pond on all four sides,
    # leaving the entire water footprint clear under open sky.
    plate(-177.762,-168.811,267.769,304.148,85.302,cast)
    plate(-179.344,-177.687,287.343,294.173,85.068,edge)
    plate(-174.439,-170.85,265.774,267.801,85.383,edge)
    plate(-168.839,-159.059,267.775,288.424,85.519,cast)
    plate(-168.866,-158.991,295.904,305.294,85.437,cast)
    plate(-159.57,-155.497,285.663,297.733,85.763,pale)
    for x,y,a,n,w in ((-177.762,277.299,-pi/2,6,18.873),(-177.762,299.016,-pi/2,3,9.512),
                      (-155.497,291.691,pi/2,4,11.937),(-159.059,284.299,pi/2,2,7.851),
                      (-168.811,292.102,pi/2,3,7.204),(-159.57,292.103,-pi/2,3,7.204),
                      (-164.21,288.424,pi,3,9.103),(-164.21,295.904,0,3,9.103)):
        b=face(x,y,a)
        for i in range(n):
            light(b,(i-(n-1)*.5)*w/n,82.061,w/n-.288,2.739,2,brass)
    portal(face(-167.924,305.294,pi),0,81.583,1.432,1)
    portal(face(-159.047,303.942,pi/2),0,81.451,1.378,1)
    for x,y in ((-173.403,304.148),(-170.66,304.148),(-164.398,305.294),(-161.52,305.294)):
        light(face(x,y,pi),0,81.994,2.26,2.557,2)
    portal(face(-170.836,263.032,-pi/2),0,82.219,1.311,1)
    portal(face(-174.439,266.458,-pi/2),0,81.862,1.129,1)
    # Crescent entrance and lower stone-and-glass wings.
    z=g(-136.446,252.005)+.053
    for x,a in ((-143.487,-pi/2),(-136.442,pi/2)):
        portal(face(x,252.429,a),0,z,1.872)
    red=m.paint("Crimson",(.391,.042,.027),.474,.106)
    block(clad,-143.464,-136.467,251.007,251.12,z-.136,89.981,red)
    light(face(-139.963,251.007,0.),0,z+.261,3.932,2.868,4,brass)
    for x in (-157.993,-153.926,-146.625,-132.815,-128.763,-124.718,-120.841):
        light(face(x,254.627,0.),0,86.974,3.254,2.516,3,brass)
    portal(face(-149.996,254.627,0.),0,85.972,1.864)
    for i in range(13):
        b=face(-159.469+i*3.238,254.627,0.)
        light(b,0,90.565,2.56,1.883,2,brass)
        b(trim,1.498,.179,91.25,.191,.383,2.543,edge)
    for i in range(4):
        x=-145.51+i*2.774
        h0,h1=(90.896,89.766) if i%2==0 else (89.766,90.896)
        p=[(x,245.714,h0),(x+2.774,245.714,h1),(x+2.774,254.69,h1),(x,254.69,h0)]
        roof.add(p+[(u,v,w-.236) for u,v,w in p],
                 [(0,1,2,3),(4,7,6,5),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],pale)
    for x in (-143.769,-136.193):
        block(core,x-.497,x+.497,246.491,247.198,z-.454,90.172,pale)
    for side in (-1,1):
        for i in range(3):
            x=-139.969+side*(6.491+i*.867)
            y=250.522
            h=g(x,y)
            for j in range(11):
                a=j*pi/10
                v=(x,y+.493*cos(a),h+.381+.493*sin(a))
                if j:m.rail.stem(previous,v,.033,.033,steel,8)
                previous=v
            for t in (-1,1):
                m.rail.stem((x,y+.493*t,h-.061),(x,y+.493*t,h+.402),.033,.033,steel,8)
    for i in range(6):
        h=86.064+i*.141
        block(site,-144.201,-135.713,242.616+i*.482,243.106+i*.482,h-.813,h,cast)
        block(trim,-144.213,-135.698,242.596+i*.482,242.687+i*.482,h-.057,h+.005,pale)
    for x in (-142.126,-137.803):
        m.guard((x,242.62,85.934),(x,245.55,h))
    for j in range(82):
        x=m.rng.uniform(-115.72,-114.616)
        y=m.rng.uniform(259.672,275.662)
        w=m.rng.uniform(.072,.197)
        m.plants.crown((x,y,g(x,y)+.038),(w,w*.776,w*.625),m.rng.choice((edge,cast,m.grit)),m.rng,1)
    block(roof,-116.025,-114.414,258.464,276.42,89.477,89.562,m.panel)
    for j in range(10):
        y=258.66+j*1.948
        block(trim,-116.116,-114.361,y-.051,y+.051,89.401,89.511,steel)
    for x,y,w,d in ((-146.983,253.78,3.072,.874),(-126.802,252.538,14.48,2.109),
                    (-158.844,253.533,3.11,.848),(-112.093,290.861,9.12,1.31)):
        m.plant(x,y,w,d,36)

    # UBC water 10012 follows the shallow pool outline and its small
    # projecting inlet. Decompose the concave ring into convex water cells.
    outline=[(-140.49,301.70),(-140.48,296.95),(-151.02,296.94),(-151.02,295.67),
             (-149.62,295.67),(-149.61,287.80),(-151.01,287.79),(-151.,286.52),
             (-138.54,286.54),(-138.08,287.99),(-134.74,291.44),(-133.67,293.33),
             (-133.44,294.40),(-133.47,295.47),(-134.43,297.90),(-137.01,297.90),(-137.02,301.71)]
    rect=[(-168.78,288.45),(-159.60,288.46),(-159.58,295.87),(-168.78,295.75)]
    for poly,cells in ((outline,((0,1,15,16),(1,2,3,4),(1,4,5,8,9),
                                 (5,6,7,8),(1,9,10,11,12,13,14,15))),(rect,((0,1,2,3),))):
        z=max(g(x,y) for x,y in poly)+.119
        if poly is outline:
            # North bridge spans the inlet between the open banks.
            block(site,-142.79,-134.844,298.583,300.137,z+.049,z+.218,cast)
            for y in (298.649,300.061):
                m.guard((-142.69,y,z+.212),(-134.933,y,z+.212))
            for x in (-146.279,-143.207,-140.134,-137.061,-133.984):
                for y in (298.526,300.134):
                    block(trim,x-.067,x+.067,y-.073,y+.073,z-.299,z+2.738,oak)
                block(trim,x-.087,x+.084,298.143,300.527,z+2.659,z+2.84,oak)
            for y in (298.452,300.202):
                block(trim,-146.691,-133.644,y-.087,y+.091,z+2.549,z+2.736,oak)
            for j in range(27):
                x=-146.546+j*.485
                block(trim,x-.058,x+.058,298.117,300.578,z+2.825,z+2.912,oak)
            m.rail.stem((-142.373,292.156,z),(-142.373,292.156,z+.712),.101,.045,m.white,9)
            for i in range(10):
                a=2*pi*i/10
                p=(-142.373,292.156,z+.724)
                for j in range(1,7):
                    t=j/6.
                    q=(-142.373+.331*t*cos(a),292.156+.331*t*sin(a),z+.724+.135*t-.832*t*t)
                    m.rail.stem(p,q,.017,.014,m.panel,5)
                    p=q
        for idx in cells:
            ring=[poly[i] for i in idx]
            m.prism(site,ring,z-1.284,z-.013,edge)
            m.prism(clad,ring,z-.016,z+.023,water)
        for p,q in zip(poly,poly[1:]+poly[:1]):
            b,w=m.run(*p,*q)
            b(site,0,.092,z-.238,w+.115,.272,.714,cast)
            b(trim,0,.064,z+.124,w+.142,.339,.093,pale)
    for x,y,w,d in ((-153.566,291.61,1.928,8.841),(-145.237,299.284,6.49,1.717),
                    (-131.664,293.631,1.473,5.492),(-129.064,284.516,8.636,.661)):
        m.plant(x,y,w,d,41,.196,.422)
    # Terrace slabs, low edge beams and metal rails. Draw neighbouring
    # paving at TIN grade in the narrow gap between the annex and main pool.
    for j in range(5):
        for i in range(18):
            x=-155.352+i*1.299
            y=280.641+j*1.083
            pts=[(u,v,g(u,v)+.019) for u,v in ((x,y),(x+1.288,y),(x+1.288,y+1.076),(x,y+1.076))]
            clad.add(pts,[(0,1,2),(0,2,3)],m.rng.choice((m.deck,m.deck,m.grit)))
    for x in (-158.694,-145.739,-132.641):
        m.guard((x,280.132,86.092),(x+11.312,280.132,86.092),1.062)
    return m.publish(((VIEWS[0],-139.505,235.721,(-140.061,252.341,89.248),21.113),
                      (VIEWS[1],-151.891,299.277,(-143.882,278.805,86.327),18.393)))
