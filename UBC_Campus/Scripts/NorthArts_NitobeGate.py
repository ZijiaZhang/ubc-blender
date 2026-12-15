"""Nitobe Memorial Garden east gate, timber and basalt details. Pending user testing."""
from math import pi, sin, cos, atan2, hypot

from NorthArts_Architecture import assembly, surfaces

from NorthArts_Detail import out, lettering, glass_canopy

MODULE = "NitobeEntrance"
VIEWS = ("NitobeGateSouth","NitobeWalk",)
UIDS = ("VBL10230",)
TAG = "NITOE | "
SCANS = surfaces(TAG,0.988)


def build(scene):
    m=assembly(scene,TAG,MODULE,"554 | Lower Mall · Nitobe garden entrance",
               "NITO VBL10230. UBC Global Engagement entrance photograph, Open Corners, UBC Botanical Garden restoration.",
               UIDS,SCANS,residential=False)
    block,face,g,light,portal=m.block,m.face,m.g,m.light,m.portal
    core,trim,roof,clad,site=m.core,m.trim,m.roof,m.cladding,m.terrace
    steel,pale,edge,cast=m.steel,m.pale,m.edge,m.cast

    gx,gy=-403.2645,109.3587
    z=g(gx,gy)
    b=face(gx,gy,pi/2)
    stain=m.paint("Weathered sugi",(.185,.112,.083),.696,.023)
    indigo=m.paint("Black stain",(.035,.034,.031),.718,.04)
    iron=m.paint("Blacked straps",(.071,.068,.063),.524,.429)
    tile=m.paint("Blue slate",(.091,.112,.128),.492,.021)
    moss=m.paint("Moss",(.11,.138,.068),.785,.012)
    # The visitor sign faces the lane and is set on the lintel, clear of
    # the original opening. Preserve the weathered timber of the old gate.
    b(clad,0.,.179,z+2.416,1.642,.108,.721,m.ash)
    for t,k in (("NITOBE",.202),("MEMORIAL",0.),("GARDEN",-.196)):
        lettering(trim,b,.067,.245,z+2.418+k,t,.193,indigo,1.152)
    for s in (-1.,1.):
        b(trim,s*.798,.208,z+2.423,.044,.079,.667,stain)
        for h in (2.249,2.588):
            trim.stem(b.point(s*.754,.239,z+h),b.point(s*.754,.261,z+h),.016,.016,iron,7)
        # Stub ends of the shoulder beam and paired steel straps on the
        # returned leaves, each with three bolt heads per leg.
        b(clad,s*1.478,.048,z+2.329,.359,.807,.187,m.ash)
        b(clad,s*1.479,.401,z+2.328,.291,.253,.193,stain)
        for k in range(7):
            b(trim,s*1.479,.533,z+2.274+k*.019,.271,.019,.009,m.warm)
        for h in (.342,1.738):
            b(trim,s*1.467,.147,z+h,.143,.057,.179,iron)
            m.rail.stem(b.point(s*1.358,.023,z+h-.107),b.point(s*1.358,.023,z+h+.107),.033,.033,iron,9)
            b(trim,s*1.39,-.403,z+h,.059,.781,.101,iron)
            for d in (-.179,-.428,-.729):
                trim.stem(b.point(s*1.372,d,z+h),b.point(s*1.326,d,z+h),.021,.021,steel,8)
        b(trim,s*1.463,.136,z+.167,.373,.149,.052,edge)
    # Recessed narrow side leaf beside the gate, visible in the exterior
    # photograph. The existing perimeter remains continuous behind it.
    u=2.22
    h=g(gx,gy+u)
    b(clad,u,.156,h+.815,1.213,.15,1.642,stain)
    for i in range(8):
        b(trim,u+(i-3.5)*.139,.252,h+.824,.132,.069,1.593,m.ash)
    b(trim,u,.294,h+1.644,1.444,.217,.119,stain)
    b(trim,u+.448,.304,h+.866,.151,.109,.053,iron)
    for q,r in ((-10.351,-1.575),(1.581,6.751)):
        h=g(gx,gy+(q+r)*.5)
        n=round((r-q)/.258)
        for j in range(n):
            t=q+(j+.5)*(r-q)/n
            trim.stem(b.point(t,-.272,h+1.787),b.point(t,.272,h+1.742),.061,.067,tile,9)
            trim.stem(b.point(t,.264,h+1.744),b.point(t,.283,h+1.743),.041,.041,edge,9)
        b(trim,(q+r)*.5,.117,h+.709,r-q,.148,.077,stain)
        for j in range(n//2):
            t=q+(j+.5)*(r-q)/(n//2)
            if 1.576<t<2.984:
                continue
            for k in range(2):
                w=(r-q)/(n//2)
                b(trim,t,.149,h+.192+.283*k,w-.024,.09,.274,m.rng.choice((edge,m.base,cast)))
    # Individual rounded threshold stones sit on the original ground.
    # A broad granite pad remains at the centre of the entrance.
    for i in range(21):
        for j in range(17):
            x=gx-.914+i*.109
            y=gy-.939+j*.113+(i%2)*.047
            if ((x-gx-.173)/.457)**2+((y-gy)/.382)**2<1.:
                continue
            r=m.rng.uniform(.045,.066)
            m.plants.crown((x,y,g(x,y)+.012),(r,r*.865,r*.546),m.rng.choice((edge,m.base,m.grit,cast)),m.rng,1)
    m.plants.crown((gx+.177,gy,g(gx+.177,gy)+.012),(.486,.385,.056),cast,m.rng,2)
    for j in range(26):
        y=m.rng.uniform(102.488,107.474)
        x=gx+m.rng.uniform(.198,.442)
        r=m.rng.uniform(.066,.153)
        m.plants.crown((x,y,g(x,y)+.013),(r,r*1.19,r*.737),moss,m.rng,1)
    # Counter sill and ticket window below the retained kiosk roof.
    x,y=-401.128,113.589
    h=g(x,y)
    b=face(-399.914,113.519,pi*.5)
    b(clad,0.,.193,h+.806,3.241,.52,.088,m.ash)
    b(trim,0.,.458,h+.791,3.278,.034,.083,stain)
    for s in (-1.,1.):
        trim.stem(b.point(1.288*s,.167,h+.486),b.point(1.288*s,.403,h+.773),.041,.041,stain,4)
    return m.publish(((VIEWS[0],-397.163,105.607,(gx,gy,z+1.638),22.874),
                      (VIEWS[1],-410.661,109.377,(gx,gy,z+1.324),23.629)))
