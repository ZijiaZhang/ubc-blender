"""Buchanan Tower, East Mall and court approaches. Pending user testing."""
from math import pi, sin, cos, atan2, hypot

from NorthArts_Architecture import assembly, surfaces

from NorthArts_Detail import out, lettering, glass_canopy

MODULE = "BuchananApproach"
VIEWS = ("TowerPromenade","TowerSteps",)
UIDS = ("VBL10324",)
TAG = "BUTOP | "
SCANS = surfaces(TAG,1.021)


def build(scene):
    m=assembly(scene,TAG,MODULE,"524 | Buchanan Tower · promenade thresholds",
               "BUTO VBL10324. Survey 733, 533 and 241, R12, 2024 Street View, hardscape 692.",
               UIDS,SCANS,residential=False)
    block,face,g,light,portal=m.block,m.face,m.g,m.light,m.portal
    core,trim,roof,clad,site=m.core,m.trim,m.roof,m.cladding,m.terrace
    steel,pale,edge,cast=m.steel,m.pale,m.edge,m.cast

    dark=m.paint("Blackened bronze",(.039,.041,.043),.337,.61)
    zinc=m.paint("Satin metal",(.387,.427,.451),.342,.487)
    aggregate=m.paint("Grey aggregate",(.226,.226,.215),.691,.012)
    # The east and west screens were fitted in BuchananTower. Put each
    # new sill and grille on the exact plane used by those earlier leaves.
    for x,y,a in ((95.495,113.7762,pi/2),(55.195,114.8405,-pi/2),(84.276,126.172,pi)):
        b=face(x,y,a)
        z=g(x,y)
        n=1 if a==pi else 2
        w=1.172 if n==1 else 2.151
        pitch=(w-.11)/n
        for k in range(n):
            t=pitch*(k-(n-1)*.5)
            b(trim,t,.029,z+.165,pitch-.107,.026,.049,zinc)
            b(trim,t,.098,z+2.114,.279,.067,.108,steel)
            trim.stem(b.point(t,.15,z+2.114),b.point(t+.271,.209,z+2.258),.021,.021,steel,8)
            for j in range(4):
                b(trim,t+(j-1.5)*pitch*.211,.03,z+1.311,.051,.029,.048,m.panel)
        for s in (-1.,1.):
            u=s*(w/2+.063)
            b(trim,u,.103,(z+87.531)*.5,.082,.126,87.531-z,steel)
            for j in range(3):
                trim.stem(b.point(u,.163,z+.294+j*.817),
                          b.point(u,.163,z+.426+j*.817),.018,.018,zinc,8)
        b(trim,w/2+.241,.087,z+1.172,.165,.154,.331,dark)
        b(trim,w/2+.241,.169,z+1.241,.119,.019,.076,m.panel)
        b(trim,0.,.078,87.549,w+.397,.332,.091,steel)
        for t in (-.281,.281):
            b(trim,t,.144,87.478,.199,.163,.061,m.iron)
            b(trim,t,.158,87.439,.141,.124,.029,m.white)
        if a==pi/2:
            continue
        if n>1:
            b(site,0.,.388,z-.142,w+.414,.781,.329,m.grit)
            for j in range(10):
                b(trim,0.,.197+.056*j,z+.031,w+.269,.026,.034,steel)
            for j in range(16):
                b(trim,((j+.5)/16-.5)*(w+.121),.466,z+.047,.014,.553,.018,dark)
        else:
            # The narrow break in bed 11905 is reserved for this service exit.
            for j in range(6):
                v=126.408+j*.392
                h=g(x,v)
                block(site,x-.638,x+.638,v-.19,v+.19,h-.114,h+.028,m.grit)
                block(trim,x-.634,x+.634,v+.164,v+.186,h+.022,h+.039,steel)
    for x,y in ((101.27,97.155),(99.809,128.186)):
        r=1.433 if y<110. else 1.506
        for i in range(24):
            t=i*pi/12
            u=x+(r+.149)*cos(t)
            v=y+(r+.149)*sin(t)
            h=g(u,v)
            b=face(u,v,t+pi*.5)
            b(trim,0.,0.,h+.023,.221,.194,.032,dark)
            for j in range(5):
                b(trim,(j-2)*.043,0.,h+.043,.017,.188,.022,steel)
    # Weather joints on the fair-faced spine, stopping above the
    # original screened entrance and below the double row of apertures.
    for x,y,a in ((95.495,114.422,pi/2),(55.195,114.525,-pi/2)):
        b=face(x,y,a)
        for j in range(8):
            u=(j-3.5)*1.204
            b(trim,u,.028,87.823,.018,.046,.434,edge)
            for s in (-1.,1.):
                trim.stem(b.point(u+.327*s,.012,87.772),b.point(u+.327*s,.051,87.772),.021,.021,aggregate,7)

    # The 2026 East Mall view shows a raised threshold with three short
    # rises. The terrain is the older, nearly level forecourt, so the
    # entire flight and ramp stand above it. Keep the west sill at grade.
    b=face(95.495,113.7762,pi*.5)
    z=g(95.495,113.7762)+.427
    portal(out(b,.261),0.,z,2.152)
    b(site,0.,1.093,z-.323,6.628,2.207,.648,m.deck)
    b(clad,0.,.372,87.709,6.674,.89,.666,cast)
    lettering(trim,b,0.,.842,87.741,"BUCHANAN TOWER",.431,dark,1.151)
    for i in range(3):
        d=2.401+i*.404
        h=z-(i+1)*.129
        b(site,0.,d,h-.255,6.629,.408,.511,m.grit)
        b(trim,0.,d+.158,h+.001,6.58,.046,.017,steel)
    for u in (-3.136,-.159,.159,3.136):
        for d,h in ((1.657,z),(3.596,z-.387)):
            m.rail.stem(b.point(u,d,h-.088),b.point(u,d,h+.895),.024,.024,zinc,8)
            m.rail.stem(b.point(u,d,h-.022),b.point(u,d,h+.061),.068,.068,steel,9)
        for h in (.579,.894):
            p=[b.point(u,d,z+h-v) for d,v in ((1.657,0.),(2.118,0.),(3.471,.387),(3.596,.387))]
            for v,w in zip(p,p[1:]):
                m.rail.stem(v,w,.028,.028,zinc,9)
    end=g(96.692,105.356)+.038
    verts=[b.point(u,d,h) for u,h in ((-8.419,end),(-3.314,z)) for d in (.306,2.193)]
    site.add(verts+[(x,y,h-.541) for x,y,h in verts],
             [(0,1,3,2),(4,6,7,5),(0,4,5,1),(1,5,7,3),(2,3,7,6),(0,2,6,4)],cast)
    for d in (.424,2.073):
        for i in range(5):
            t=i/4
            u=-8.417+t*5.103
            h=end+t*(z-end)
            m.rail.stem(b.point(u,d,h-.017),b.point(u,d,h+.941),.026,.026,zinc,9)
            m.rail.stem(b.point(u,d,h-.023),b.point(u,d,h+.063),.061,.061,steel,10)
        for h in (.663,.939):
            m.rail.stem(b.point(-8.417,d,end+h),b.point(-3.314,d,z+h),.026,.026,zinc,8)
    return m.publish(((VIEWS[0],107.846,118.347,(95.924,113.762,87.137),23.418),
                      (VIEWS[1],103.823,108.117,(97.215,113.718,85.733),19.863)))
