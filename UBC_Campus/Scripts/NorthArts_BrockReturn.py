"""Brock Hall East Wing, service court and south entry. Pending user testing."""
from math import pi, sin, cos, atan2, hypot

from NorthArts_Architecture import assembly, surfaces

from NorthArts_Detail import out, lettering, glass_canopy

MODULE = "BrockTerrace"
VIEWS = ("BrockTerraceFront","BrockEastHall",)
UIDS = ("VBL10331",)
TAG = "BRCKT | "
SCANS = surfaces(TAG,1.011)


def build(scene):
    m=assembly(scene,TAG,MODULE,"534 | Brock Hall · east wing arrival",
               "BRCK VBL10331. 2019 UBC Studios views of approach to record 710. UBC landscape beds 3682, 4202.",
               UIDS,SCANS,residential=False)
    block,face,g,light,portal=m.block,m.face,m.g,m.light,m.portal
    core,trim,roof,clad,site=m.core,m.trim,m.roof,m.cladding,m.terrace
    steel,pale,edge,cast=m.steel,m.pale,m.edge,m.cast

    yellow=m.paint("Traffic yellow",(.697,.427,.017),.442,.125)
    blue=m.paint("Enamel blue",(.013,.058,.152),.428,.192)
    dark=m.paint("Charcoal",(.043,.046,.052),.491,.362)
    # V021 used the measured bow and recessed glass. Place the two
    # supports on its projecting lintel, either side of the existing pair.
    x,y=176.762,50.695
    b=face(x,y,0.)
    for s in (-1.,1.):
        u=x+s*1.344
        v=49.514
        z=g(u,v)
        core.stem((u,v,z-.116),(u,v,88.426),.139,.139,pale,18)
        trim.stem((u,v,z-.086),(u,v,z+.149),.158,.158,edge,18)
        trim.stem((u,v,88.298),(u,v,88.397),.166,.166,steel,18)
        b(trim,s*.476,.362,85.096,.878,.086,.174,steel)
        for dz in (.379,1.127,2.061):
            trim.stem(b.point(s*.912,.373,84.953+dz),b.point(s*.912,.373,85.039+dz),.021,.021,steel,8)
    b(trim,0.,1.518,88.467,3.136,.081,.206,edge)
    for j in range(4):
        b(trim,(j-1.5)*.684,.821,88.376,.224,.198,.041,m.white)
    for j in range(8):
        b(trim,0.,.388+j*.054,84.969,2.116,.024,.014,steel)
    # Keep the 5.326 m approach open. The sign stands on the eastern
    # planting line outside the existing gridded pavement.
    x,y=180.593,44.616
    z=g(x,y)
    b=face(x,y,-.183)
    b(core,0.,0.,z+1.283,1.489,.172,2.054,blue)
    b(trim,0.,-.017,z+2.308,1.527,.204,.063,steel)
    for u in (-.641,.641):
        b(core,u,0.,z+.134,.122,.146,.362,dark)
    for t,k in (("BROCK HALL",1.958),("East Wing",1.548),("Student Services",1.092)):
        lettering(trim,b,0.,.104,z+k,t,.163 if k>1.3 else .119,m.white,1.066)
    for x in (174.917,177.173,179.576):
        y=43.753
        z=g(x,y)
        core.stem((x,y,z-.121),(x,y,z+.883),.091,.091,yellow,12)
        trim.stem((x,y,z+.881),(x,y,z+.938),.092,.057,yellow,12)
        trim.stem((x,y,z+.632),(x,y,z+.682),.094,.094,pale,12)
        trim.stem((x,y,z-.053),(x,y,z+.111),.143,.143,steel,12)
    # Sit the timber benches just inside the paired planted beds.
    for side,x in ((-1.,173.118),(1.,180.681)):
        for y in (30.296,34.271,38.239):
            z=g(x,y)
            block(core,x-.174,x+.175,y-.726,y+.726,z-.083,z+.37,m.base)
            for i in range(6):
                t=x+(i-2.5)*.087
                block(clad,t-.039,t+.039,y-.919,y+.919,z+.382,z+.441,m.ash)
            for s in (-1.,1.):
                t=y+s*.699
                block(trim,x-.242,x+.243,t-.032,t+.031,z+.314,z+.396,dark)
                trim.stem((x+.226*side,t,z+.351),(x+.28*side,t,z+.847),.025,.025,steel,8)
            for k in range(3):
                x0=x+(.231+.017*k)*side
                block(clad,x0-.026,x0+.029,y-.911,y+.913,z+.541+.112*k,z+.633+.112*k,m.ash)
    for x in (173.427,180.524):
        for i in range(3):
            y=45.914+1.137*i
            z=g(x,y)
            for s in (-1.,1.):
                m.rail.stem((x,y+.307*s,z-.061),(x,y+.307*s,z+.543),.027,.027,steel,9)
                trim.stem((x,y+.307*s,z),(x,y+.307*s,z+.041),.091,.091,steel,9)
            for k in range(12):
                a,b=k*pi/12,(k+1)*pi/12
                m.rail.stem((x,y+.307*cos(a),z+.543+.307*sin(a)),
                            (x,y+.307*cos(b),z+.543+.307*sin(b)),.027,.027,steel,8)
    for x in (173.606,180.283):
        for j in range(19):
            y=24.376+j*.958
            h=g(x,y)
            block(clad,x-.101,x+.106,y-.473,y+.473,h-.114,h+.269,cast)
            block(trim,x-.123,x+.121,y-.472,y+.472,h+.268,h+.331,pale)
    return m.publish(((VIEWS[0],175.454,25.359,(177.117,45.621,86.655),23.113),
                      (VIEWS[1],178.113,40.514,(176.761,50.783,86.836),21.33)))
