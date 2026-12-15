"""Irving K. Barber Learning Centre south terrace and public doors. Pending user testing."""
from math import pi, sin, cos, atan2, hypot

from NorthArts_Architecture import assembly, surfaces

from NorthArts_Detail import out, lettering, glass_canopy

MODULE = "BarberService"
VIEWS = ("BarberServiceSouth","BarberServiceCourt",)
UIDS = ("VBL10080",)
TAG = "IBLCS | "
SCANS = surfaces(TAG,1.004)


def build(scene):
    m=assembly(scene,TAG,MODULE,"574 | Learning Centre · southern terrace",
               "IBLC VBL10080. 2019 UBC Studios pedestrian approach, south aerial oblique, door records 889–891 and landcover 4592.",
               UIDS,SCANS,residential=False)
    block,face,g,light,portal=m.block,m.face,m.g,m.light,m.portal
    core,trim,roof,clad,site=m.core,m.trim,m.roof,m.cladding,m.terrace
    steel,pale,edge,cast=m.steel,m.pale,m.edge,m.cast

    aluminium=m.paint("Matte metal",(.433,.485,.487),.367,.519)
    petrol=m.paint("Blue green",(.054,.153,.175),.218,.456)
    charcoal=m.paint("Charcoal frame",(.058,.066,.072),.334,.467)
    lime=m.paint("Lime furniture",(.418,.612,.055),.49,.13)
    # The 2019 south view confirms projecting curtain glazing above the
    # terrace. Keep the original Real_Barber lower roof and corner walls.
    for x0,x1,y,n in ((49.562,56.137,-72.431,4),(56.147,72.268,-72.576,10)):
        w=x1-x0
        x=(x0+x1)*.5
        b=face(x,y,0.)
        b(clad,0.,-.159,97.531,w,.362,12.146,charcoal)
        b(trim,0.,.084,103.67,w+.19,.483,.154,aluminium)
        for j in range(n):
            u=w*((j+.5)/n-.5)
            for k in range(6):
                z=92.477+k*2.004
                b(m.panes,u,.073,z,w/n-.059,.083,1.947,m.rng.choice([m.glass[1],m.glass[2],petrol]))
                if m.rng.random()<.262:
                    b(trim,u,.121,z+.647,w/n-.141,.014,.624,m.panel)
            b(trim,u,-.302,91.303,.135,.974,.184,steel)
            m.count["lights"]+=6
        for j in range(n+1):
            b(trim,(j/n-.5)*w,.154,97.493,.079,.167,12.156,aluminium)
        for k in range(7):
            b(trim,0.,.148,91.468+k*2.004,w,.158,.083,aluminium)
        for xx in (x0,x1):
            block(clad,xx-.064,xx+.065,y-.211,-71.294,91.402,103.697,pale)
        b(trim,0.,.173,91.367,w+.18,.362,.171,steel)
        m.count["bays"]+=n
    # The west terrace door group is tied to UBC point 889.
    b=face(57.75,-72.342,0.)
    h=g(57.75,-72.462)+.086
    b(clad,0.,-.019,(91.437+h)*.5,9.834,.263,91.437-h,charcoal)
    for s in (-1.,1.):
        for k in range(3):
            u=s*(1.817+k*1.239)
            b(m.panes,u,.188,h+1.538,1.144,.067,3.017,m.glass[(k+1)%4])
            b(trim,u+s*.605,.222,h+1.557,.088,.161,3.213,aluminium)
            b(trim,u,.219,h+2.318,1.174,.156,.062,aluminium)
    portal(out(b,.121),0.,h,2.268)
    b(trim,0.,.221,h+3.143,9.942,.312,.135,steel)
    b(trim,1.444,.327,h+1.21,.124,.123,.268,charcoal)
    for j in range(9):
        b(trim,0.,.466+.046*j,h+.017,2.417,.024,.023,steel)
    # The eastern half has a steep grade change across neighbouring
    # door records. Each threshold uses the TIN immediately outside.
    for x0,x1 in ((62.683,72.256),(72.259,82.459),(82.461,97.441)):
        x=(x0+x1)*.5
        w=x1-x0
        b=face(x,-72.29,0.)
        high=91.329 if x<72 else 103.587
        b(clad,0.,.088,(high+82.482)*.5,w,.185,high-82.482,edge)
        n=round(w/1.579)
        rows=round((high-82.482)/.773)
        for j in range(n):
            for k in range(rows):
                b(trim,(j-(n-1)*.5)*w/n,.183,82.482+(k+.5)*(high-82.482)/rows,
                  w/n-.014,.073,(high-82.482)/rows-.018,pale)
        b(trim,0.,.161,high+.024,w+.023,.358,.127,aluminium)
        if x>72:
            for k in range(3):
                light(b,0.,92.131+k*4.085,w*.689,.608,round(w/1.704),steel,.316)
    for x,y in ((82.519,-72.341),(86.997,-72.779)):
        b=out(face(x,-72.29,0.),.259)
        z=g(x,y)+.066
        portal(b,0.,z,1.138,1)
        b(site,0.,.374,z-.319,1.528,.811,.637,m.grit)
        b(roof,0.,.468,z+3.054,1.866,1.117,.172,steel)

    # The July 2019 station projects to (47.7914,-87.3245) m. The
    # splayed flight opens west of bed 4592, whose corner is (55.18,-76).
    x0,x1=49.097,61.959
    y0,y1=-75.086,-72.281
    for i in range(12):
        for j in range(3):
            x=x0+i*(x1-x0)/12
            y=y0+j*(y1-y0)/3
            block(site,x,x+(x1-x0)/12-.007,y,y+(y1-y0)/3-.008,h-.459,h,m.deck if i%4 else m.grit)
    block(clad,49.047,49.128,y0,y1,h-.638,h+.033,edge)
    block(site,54.832,61.97,-75.126,-75.013,h-1.793,h-.016,cast)
    block(trim,54.801,61.981,-75.154,-74.963,h-.096,h+.023,pale)
    # An eight-step flare changes width each tread. The low end follows
    # westward crossfall while the high end meets the level entrance slab.
    def tread(t,s):
        left=49.16-.898*t
        right=54.798+.287*t
        x=left+s*(right-left)
        y=y0-2.902*t
        foot=g(48.262+(55.085-48.262)*s,y0-2.902)+.056
        return x,y,h+t*(foot-h)
    for j in range(8):
        t=(j+1)/8
        for i in range(6):
            a=(i+.006)/6
            c=(i+.994)/6
            x0,y0f,z0=tread(t,a)
            x1,y1f,z1=tread(t,c)
            x2,y2,_=tread(t-.125,c)
            x3,y3,_=tread(t-.125,a)
            # The existing 1 m TIN smooths the historic flight. Raise
            # visible noses where necessary along the sampled grade.
            z0=max(z0,g(x0,y0f)+.039)
            z1=max(z1,g(x1,y1f)+.039)
            top=[(x0,y0f,z0),(x1,y1f,z1),(x2,y2,z1),(x3,y3,z0)]
            site.add(top+[(x,y,z-.641) for x,y,z in top],
                     [(0,1,2),(0,2,3),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0),(7,6,5,4)],m.grit)
            trim.stem((x0,y0f+.031,z0),(x1,y1f+.031,z1),.023,.023,steel,6)
    for s in (.041,.714,.781,.961):
        p,q=tread(0.,s),tread(1.,s)
        for t in (0.,.5,1.):
            x,y,z=tread(t,s)
            m.rail.stem((x,y,z-.114),(x,y,z+.946),.026,.026,aluminium,10)
            m.rail.stem((x,y,z-.014),(x,y,z+.042),.063,.063,steel,10)
        for t,k in ((p,1.),(q,-1.)):
            x,y,z=t
            m.rail.stem((x,y,z+.938),(x,y+k*.309,z+.938),.029,.029,aluminium,10)
            m.rail.stem((x,y+k*.309,z+.938),(x,y+k*.309,z+.79),.03,.03,aluminium,10)
        m.rail.stem((p[0],p[1],p[2]+.938),(q[0],q[1],q[2]+.938),.031,.031,aluminium,9)
    # Movable sets are placed away from the direct path to the door.
    for x,y in ((50.491,-73.427),(60.737,-73.469)):
        core.stem((x,y,h+.687),(x,y,h+.732),.382,.382,lime,24)
        core.stem((x,y,h+.018),(x,y,h+.713),.046,.044,charcoal,10)
        trim.stem((x,y,h+.009),(x,y,h+.046),.224,.224,steel,14)
        for side in (-1.,1.):
            u=x+side*.659
            for k in range(4):
                c=u+(k-1.5)*.101
                block(clad,c-.046,c+.047,y-.201,y+.202,h+.414,h+.451,lime)
            for s in (-1.,1.):
                for r in (-1.,1.):
                    m.rail.stem((u+.222*r,y+.193*s,h),(u-.172*r,y+.177*s,h+.416),.016,.016,lime,7)
                m.rail.stem((u+.184*side,y+.184*s,h+.402),(u+.252*side,y+.181*s,h+.815),.017,.017,lime,8)
            for k in range(3):
                t=u+(.216+.014*k)*side
                block(clad,t-.014,t+.014,y-.198,y+.198,h+.611+.071*k,h+.667+.071*k,lime)
    return m.publish(((VIEWS[0],47.7914,-87.3245,(51.801,-74.619,89.394),21.176),
                      (VIEWS[1],54.112,-82.127,(58.154,-72.781,89.646),19.442)))
