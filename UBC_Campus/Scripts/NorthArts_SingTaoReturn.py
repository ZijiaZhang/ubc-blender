"""Sing Tao Building, Crescent Road and western ramp. Pending user testing."""
from math import pi, sin, cos, atan2, hypot

from NorthArts_Architecture import assembly, surfaces

from NorthArts_Detail import out, lettering, glass_canopy

MODULE = "SingTaoCrossing"
VIEWS = ("SingTaoWest","SingTaoRamp",)
UIDS = ("VBL10348",)
TAG = "STAOX | "
SCANS = surfaces(TAG,0.99)


def build(scene):
    m=assembly(scene,TAG,MODULE,"544 | Crescent Road · journalism approaches",
               "STAO VBL10348. UBC 753, 2018 and 2024 Street View, v024 SingTao entry levels.",
               UIDS,SCANS,residential=False)
    block,face,g,light,portal=m.block,m.face,m.g,m.light,m.portal
    core,trim,roof,clad,site=m.core,m.trim,m.roof,m.cladding,m.terrace
    steel,pale,edge,cast=m.steel,m.pale,m.edge,m.cast

    plum=m.paint("Plum end panel",(.105,.052,.087),.524,.142)
    satin=m.paint("Brushed aluminium",(.392,.448,.463),.322,.531)
    indigo=m.paint("Blue directional",(.026,.083,.179),.469,.113)
    # Join the west approach to the prior portal without disturbing the
    # lamp, sign or pale soffit of the projecting classroom.
    for x in (-242.889,-233.122):
        b=face(x,192.747,pi)
        z=g(x,193.04)+.014
        for s in (-1.,1.):
            u=s*1.874
            b(clad,u,.161,z+1.563,.147,.328,3.223,plum)
            b(trim,u,.332,z+1.514,.042,.084,2.966,satin)
            b(trim,s*.491,.215,z+.151,.882,.061,.043,satin)
            for h in (.341,1.131,2.077):
                trim.stem(b.point(s*.963,.234,z+h),b.point(s*.963,.234,z+h+.111),.019,.019,steel,9)
        b(trim,0.,.226,z+3.049,3.988,.209,.227,plum)
        for j in range(7):
            b(trim,0.,.366+.054*j,z+.038,2.141,.024,.021,steel)
        b(trim,-1.694,.247,z+1.196,.114,.14,.256,m.black)
        b(trim,-1.694,.332,z+1.271,.086,.046,.052,m.panel)
    for x in (-237.775,-228.81,-222.171):
        y=195.69
        z=g(x,y)
        for t,h,r,key in ((z+.114,.055,.252,steel),(84.741,.112,.266,pale),(84.881,.038,.348,satin)):
            trim.stem((x,y,t),(x,y,t+h),r,r,key,24)
    # The original walking strip undulates slightly in the TIN. Place
    # its low curb and guards on it in short segments, leaving the throat
    # to the west door unobstructed. Gate opening starts at y=194.2.
    for x in (-245.071,-241.682):
        start,end=195.684,206.864
        for j in range(10):
            a=start+(end-start)*j/10
            c=start+(end-start)*(j+1)/10
            y=(a+c)*.5
            z=g(x,y)
            block(site,x-.079,x+.078,a,c-.012,z-.196,z+.104,cast)
            for k in (.632,.927):
                m.rail.stem((x,a,g(x,a)+k),(x,c,g(x,c)+k),.026,.026,satin,9)
            for t in ([a,c] if j==9 else [a]):
                h=g(x,t)
                m.rail.stem((x,t,h+.082),(x,t,h+.923),.024,.024,steel,9)
                m.rail.stem((x,t,h+.081),(x,t,h+.155),.059,.059,satin,10)
    # Six dark treads within the existing two rails on the steeper
    # edge to the left of the main doors.
    for i in range(6):
        y=193.094+i*.679
        for j in range(3):
            x=-227.024+j*.462
            h=max(g(x+.219,y+.169),g(x+.219,y+.647))+.047
            block(site,x,x+.461,y,y+.675,h-.311,h,m.grit)
            block(trim,x+.019,x+.451,y+.018,y+.066,h-.014,h+.016,steel)
    for x in (-227.051,-225.603,-221.176,-220.19):
        y=193.071 if x< -224 else 190.919
        span=4.176 if x< -224 else 5.169
        for i in range(5):
            v=y+i*span*.25
            h=g(x,v)
            trim.stem((x,v,h+.011),(x,v,h+.081),.067,.067,satin,9)
    b=face(-240.601,200.794,pi)
    z=g(-241.088,200.794)
    b(trim,0.,.069,z+.904,.561,.024,.286,indigo)
    lettering(trim,b,0.,.089,z+.913,"Sing Tao",.117,m.white)
    # Three narrow return doors retain independent west, south and east grades.
    for x,y,a in ((-252.568,180.34,-pi*.5),(-222.631,187.63,0.),(-221.382,190.169,pi*.5)):
        b=face(x,y,a)
        p=b.point(0.,.214,0.)
        z=g(p.x,p.y)
        b(site,0.,.425,z-.119,1.534,.817,.338,m.deck)
        b(trim,0.,.248,z+2.991,1.584,.696,.083,satin)
        for u in (-.718,.718):
            b(trim,u,.112,z+1.531,.063,.131,3.062,steel)
    return m.publish(((VIEWS[0],-262.134,185.508,(-252.559,184.261,85.649),19.857),
                      (VIEWS[1],-243.224,208.683,(-242.861,193.461,82.411),21.054)))
