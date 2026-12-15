"""Coast’s two Iona blocks and stepped court facades. Pending user testing."""
from math import pi, sin, cos, atan2, hypot

from NorthArts_Architecture import assembly, surfaces

MODULE = "CoastApartments"
VIEWS = ("CoastEast","CoastWest",)
UIDS = ("VBL10300","VBL10297",)
TAG = "COAST | "
SCANS = surfaces(TAG,0.985)


def build(scene):
    m=assembly(scene,TAG,MODULE,"354 | Chancellor · Coast apartments",
               "UBC COSE COSW, pins 777 and 334. Bastion Coast elevations, court photographs, HRDEM.",
               UIDS,SCANS,residential=True)
    block,face,g,light,portal=m.block,m.face,m.g,m.light,m.portal
    core,trim,roof,clad,site=m.core,m.trim,m.roof,m.cladding,m.terrace
    steel,pale,edge,cast=m.steel,m.pale,m.edge,m.cast

    graphite=m.paint("Graphite",(.032,.039,.046),.317,.582)
    silver=m.paint("Silver ashlar",(.351,.362,.373),.692,.034)
    bronze=m.paint("Warm soffit",(.271,.128,.048),.553,.088)
    def glassguard(b,u,d,z,w):
        n=max(1,round(w/1.311))
        b(m.rail,u,d,z+.526,w,.044,.998,m.panel)
        b(m.rail,u,d,z+1.073,w+.091,.072,.062,graphite)
        for j in range(n+1):
            b(m.rail,u+w*(j/n-.5),d,z+.543,.055,.069,1.078,graphite)
    def balcony(b,u,h,w,d):
        b(clad,u,d*.5,h,w+.239,d+.26,.19,pale)
        glassguard(b,u,d,h+.072,w)
        for side in (-1.,1.):
            b(m.rail,u+w*.5*side,d*.5,h+.601,.044,d-.105,.987,m.panel)
            b(m.rail,u+w*.5*side,d*.5,h+1.148,.061,d,.066,graphite)
            b(m.rail,u+w*.5*side,.193,h+.601,.061,.083,1.081,graphite)
    def stone(b,u,w,h,depth):
        for k in range(8):
            n=1 if w<1.32 else 2
            for i in range(n):
                v=u+w*((i+.5)/n-.5)
                b(trim,v,depth+m.rng.uniform(.016,.034),h+.198+k*.392,
                  w/n-.016,.073,.376,m.rng.choice((cast,cast,silver,edge)))

    def facade(x,y,a,w,n,h,levels,phase=0,first=None,skip=()):
        b=face(x,y,a)
        pitch=w/n
        for i in range(n):
            if i in skip:continue
            u=(i-(n-1)*.5)*pitch
            style=(phase+i)%5
            for j in range(levels):
                base=h-(levels-j)*3.136
                if first is not None and base<first:continue
                if style==0:
                    light(b,u,base+.174,pitch-.769,2.581,3,graphite)
                    balcony(b,u,base,pitch-.039,1.774)
                    b(trim,u-pitch*.45,.199,base+2.282,.154,.114,.154,m.white)
                elif style==1:
                    b(clad,u,.389,base+1.563,pitch-.086,.814,3.141,cast)
                    light(b,u-.557,base+.339,pitch-.642-1.281,2.37,3,graphite,.812)
                    stone(b,u+pitch*.5-.589,1.049,base,.816)
                    b(trim,u,.604,base,pitch+.048,1.422,.149,pale)
                elif style==2:
                    light(b,u-.632,base+.427,pitch*.461,2.183,2,graphite)
                    light(b,u+pitch*.329,base+.236,.729,2.374,1,graphite)
                    b(trim,u,.203,base,pitch+.038,.586,.179,pale)
                elif style==3:
                    light(b,u,base+.113,pitch-.565,2.661,3,graphite)
                    balcony(b,u,base,pitch+.007,1.324)
                else:
                    b(clad,u,.248,base+1.557,pitch,.642,3.129,silver)
                    light(b,u,base+.448,pitch*.633,2.192,2,graphite,.612)
                    b(trim,u,.41,base+.101,pitch,.921,.143,pale)
            b(trim,u,.59,h-.137,pitch+.016,1.456,.156,bronze)
            b(roof,u,.583,h,pitch+.016,1.514,.166,pale)
        if h<98.5:
            glassguard(b,0,.273,h+.079,w-.114)
    def wing(x0,x1,y0,y1,h,key=pale):
        block(core,x0,x1,y0,y1,74.456,h,key)
        block(roof,x0-.428,x1+.401,y0-.408,y1+.421,h-.034,h+.139,m.membrane)
        block(trim,x0-.453,x1+.462,y0-.472,y1+.453,h-.152,h-.026,m.ash)
    # COSE. A high centre and lower entrance-facing shoulders. Individual
    # northward setbacks match the breaks at Garden Y 325, 338 and 346.
    wing(238.241,247.668,300.201,317.216,95.579,cast)
    wing(247.647,257.698,299.871,318.311,98.513)
    wing(257.668,262.837,300.754,318.414,98.61,cast)
    wing(262.817,272.164,299.832,318.374,98.144)
    wing(272.127,279.779,300.938,324.563,95.627,cast)
    wing(279.773,281.923,304.817,313.752,94.063)
    wing(257.216,272.161,318.269,328.853,97.863)
    wing(272.126,282.261,324.542,330.924,95.46)
    wing(257.251,279.991,328.768,337.488,95.519,cast)
    wing(257.277,280.218,337.462,346.373,93.29)
    wing(258.017,278.703,346.312,355.517,90.105)
    wing(264.622,278.696,355.449,357.116,89.913,cast)
    block(roof,248.388,261.78,304.086,316.664,98.439,100.886,edge)
    block(roof,248.103,262.079,303.839,316.968,100.792,101.064,steel)
    for x,y,w,n,h in ((242.953,300.201,9.367,2,95.58),(252.676,299.871,9.89,2,98.516),
                      (267.478,299.832,9.182,2,98.141),(275.953,300.938,7.428,2,95.624)):
        facade(x,y,0.,w,n,h,5 if h>96 else 4,1 if x<260 else 0)
    facade(238.241,308.705,-pi/2,16.972,4,95.581,4,3)
    facade(247.944,317.439,pi,18.948,4,95.425,5,0)
    for x,y,w,n,h in ((279.779,312.89,23.018,5,95.627),
                       (282.261,327.723,6.139,1,95.46),(279.991,334.218,6.365,1,95.52),
                       (280.218,341.885,8.62,2,93.29),(278.703,351.551,10.118,2,90.106)):
        facade(x,y,pi/2,w,n,h,5 if h>93 else 4,2)
    for x,y,w,h in ((257.216,323.601,10.366,97.856),(257.25,333.134,8.532,95.52),
                    (257.277,341.89,8.727,93.29),(258.017,350.83,9.019,90.105)):
        facade(x,y,-pi/2,w,2,h,5 if h>93 else 4,3)
    facade(271.591,357.116,pi,13.857,3,89.913,4)
    facade(261.349,355.517,pi,6.376,1,90.105,4)
    for x,y,w,h in ((264.664,328.853,14.712,97.863),(268.606,337.488,22.376,95.519),
                    (268.714,346.373,22.446,93.29)):
        facade(x,y,pi,w,round(w/4.66),h,1,2)

    # COSW. Offset foot at the west and a shorter tail on the downslope.
    wing(190.042,201.527,300.008,317.338,95.462,cast)
    wing(188.556,190.071,304.369,317.35,94.821)
    wing(201.484,212.424,300.477,319.954,98.423)
    wing(212.395,220.178,299.537,318.286,98.071,cast)
    wing(220.147,231.068,299.558,317.62,95.694)
    wing(189.247,201.511,317.305,326.296,93.253)
    wing(201.476,211.767,319.829,326.411,96.887)
    wing(192.703,211.763,326.288,333.863,92.963,cast)
    wing(192.768,211.751,333.799,339.745,89.816)
    wing(197.916,211.716,339.679,342.309,89.629)
    block(roof,203.773,215.296,303.88,315.806,98.015,100.91,cast)
    block(roof,203.563,215.537,303.655,316.114,100.809,101.087,steel)
    facade(195.757,300.008,0.,11.293,3,95.462,4,3)
    facade(204.111,300.477,0.,5.064,1,98.423,5,1)
    facade(216.229,299.537,0.,7.513,2,98.071,5,3)
    facade(225.628,299.558,0.,10.658,2,95.691,4,2)
    for x,y,w,n,h in ((188.556,310.856,12.754,3,94.821),(189.247,321.781,8.748,2,93.253),
                    (192.703,330.059,7.316,2,92.963),(192.768,336.77,5.723,1,89.816)):
        facade(x,y,-pi/2,w,n,h,4 if h<94 else 5,2)
    facade(231.068,308.524,pi/2,17.819,4,95.694,4,0)
    facade(221.417,317.958,pi,18.127,4,95.571,5,0)
    for x,y,w,h in ((211.767,323.219,6.032,96.887),(211.763,330.04,7.411,92.963),
                    (211.751,337.926,8.212,89.816)):
        facade(x,y,pi/2,w,2 if w>7 else 1,h,4 if h<94 else 5,3)
    facade(204.805,342.309,pi,13.672,3,89.629,4,1)
    for x,y,w,h in ((206.616,326.411,10.081,96.887),(202.231,333.863,18.837,92.963)):
        facade(x,y,pi,w,round(w/4.65),h,1,2)

    # Sheltered doors and projecting glazed canopies at the two Iona pins.
    for x,y in ((260.251,300.754),(209.607,300.477)):
        h=g(x,y)+.141
        b=face(x,y,0.)
        portal(b,0,h,1.99)
        for side in (-1.,1.):
            light(b,side*1.792,h+.149,1.141,2.727,1,graphite)
            b(trim,side*2.449,.204,h+1.688,.194,.439,3.793,graphite)
        b(roof,0,1.193,h+3.228,5.661,2.579,.078,m.panel)
        b(roof,0,1.193,h+3.129,2.703,2.579,.104,m.ash)
        for j in range(4):
            for side in (-1.,1.):
                b(trim,side*.809,.367+j*.604,h+3.067,.164,.165,.04,m.white)
        b(trim,0,2.487,h+3.183,5.763,.141,.179,graphite)
        for i in range(6):
            b(trim,(i-2.5)*1.109,1.224,h+3.168,.089,2.559,.152,graphite)
        b(site,0,.743,h-.337,4.938,1.572,.674,m.deck)
        for j in range(2):
            b(site,0,1.716+j*.396,h-.491-j*.147,4.971,.406,.661,cast)
        b(core,0,-.844,99.624,5.227,1.751,2.987,cast)
        b(roof,0,-.791,101.146,5.372,1.946,.18,steel)
        for i in range(5):
            light(b,0,h+3.314+i*2.933,3.969,2.649,4,graphite)
        for side in (-1.,1.):
            b(trim,side*2.191,.188,92.231,.212,.412,17.465,cast)
        for j in range(5):
            b(trim,(j-2)*.991,.294,93.715,.067,.14,14.663,graphite)
        for side in (-1,1):
            u=side*8.537
            low=g(x+u,y-2.416)
            b(site,u,2.493,low+.012,10.794,.829,1.119,cast)
            b(trim,u,2.499,low+.563,10.862,.899,.137,pale)
            m.plant(x+u,y-2.501,10.273,.503,54,.631,.907)
            b(m.rail,u,2.865,low+1.326,10.792,.064,.058,graphite)
            for i in range(55):
                b(m.rail,u+(i-27)*.198,2.865,low+.979,.033,.04,.709,graphite)
    return m.publish(((VIEWS[0],258.603,283.061,(260.251,301.149,89.903),18.612),
                      (VIEWS[1],209.401,282.739,(209.607,301.085,89.852),18.912)))
