"""Westpoint and the lower Coast homes. Pending user testing."""
from math import pi, sin, cos, atan2, hypot

from NorthArts_Architecture import assembly, surfaces

MODULE = "Westpoint"
VIEWS = ("CoastTown","WestpointFront",)
UIDS = ("VBL10399","VBL10277","VBL10305",)
TAG = "WESTPOINT | "
SCANS = surfaces(TAG,0.98)


def build(scene):
    m=assembly(scene,TAG,MODULE,"364 | Chancellor · Coast and Westpoint",
               "UBC COSD COST WSPT, doors 395 and 517. Bastion Westpoint and Coast, townhome listings and HRDEM.",
               UIDS,SCANS,residential=True)
    block,face,g,light,portal=m.block,m.face,m.g,m.light,m.portal
    core,trim,roof,clad,site=m.core,m.trim,m.roof,m.cladding,m.terrace
    steel,pale,edge,cast=m.steel,m.pale,m.edge,m.cast

    silver=m.paint("Dark silver",(.183,.204,.212),.355,.554)
    timber=m.paint("Oiled boards",(.22,.122,.056),.56,.062)
    graphite=m.paint("Frame",(.028,.031,.033),.341,.38)
    def guard(b,u,d,z,width):
        b(m.rail,u,d,z+.513,width,.038,.951,m.panel)
        b(m.rail,u,d,z+1.032,width+.078,.078,.057,steel)
        n=max(1,round(width/1.362))
        for i in range(n+1):
            b(m.rail,u+width*(i/n-.5),d,z+.506,.047,.061,1.047,steel)
    def balcony(b,u,z,width,depth):
        b(clad,u,depth*.5,z,width+.122,depth+.144,.18,pale)
        guard(b,u,depth,z+.094,width)
        for s in (-1,1):
            b(m.rail,u+s*width*.5,depth*.5,z+.611,.042,depth-.055,.988,m.panel)
            b(m.rail,u+s*width*.5,depth*.5,z+1.118,.052,depth,.058,steel)
    def flat(x0,x1,y0,y1,h,key=pale,base=84.628):
        block(core,x0,x1,y0,y1,base,h,key)
        block(roof,x0-.356,x1+.396,y0-.391,y1+.372,h-.041,h+.131,m.membrane)
        block(trim,x0-.413,x1+.439,y0-.436,y1+.399,h-.231,h-.041,pale)
    # Westpoint survey west returns. The roof includes the single high core
    # at X 334–347. The shopfront occupies two residential floor heights.
    flat(324.531,372.431,163.739,167.367,107.741,cast)
    flat(326.309,343.914,167.352,182.278,107.758,cast)
    flat(343.881,372.457,167.325,184.172,107.772,pale)
    flat(372.394,387.796,164.554,184.021,107.753,cast)
    flat(323.524,326.345,167.357,180.856,107.796)
    flat(321.978,323.559,170.942,177.409,107.661,edge)
    flat(334.274,347.482,167.882,176.207,112.782,cast,107.635)
    block(roof,337.08,344.904,169.571,174.695,112.784,113.21,steel)
    for i in range(4):
        light(face(340.883,167.882,0.),(i-1.5)*2.935,108.651,1.488,2.941,2,steel)
    # The deep corner balconies wrap the east and west ends. Between them,
    # the south facade alternates full-height frames and small upper lights.
    def band(x,y,a,w,n,base,phase):
        b=face(x,y,a)
        for i in range(n):
            pitch=w/n
            u=(i-(n-1)*.5)*pitch
            style=(phase+i)%5
            for j in range(5):
                z=base+j*2.883
                if style in (0,3):
                    light(b,u,z+.263,pitch-.401,2.291,3,steel)
                    balcony(b,u,z,pitch-.054,1.398)
                else:
                    b(clad,u,.227,z+1.47,pitch-.039,.572,2.884,cast if style==4 else pale)
                    light(b,u,z+.314,pitch-.741,2.164,3,steel,.544)
                    b(trim,u,.556,z+.098,pitch-.071,1.318,.161,pale)
                    if style==1:
                        guard(b,u,1.045,z+.167,pitch-.119)
            b(roof,u,.531,107.705,pitch+.044,1.968,.183,pale)
    band(348.494,163.739,0.,47.711,12,93.221,2)
    band(380.11,164.554,0.,15.109,4,93.229,0)
    band(387.796,174.296,pi/2,19.165,5,93.203,0)
    band(365.803,184.109,pi,43.419,11,93.221,1)
    band(335.083,182.278,pi,17.235,4,93.22,0)
    band(321.978,174.161,-pi/2,6.117,2,93.212,4)
    for y in (169.186,179.097):
        band(323.524,y,-pi/2,3.093,1,93.205,0)
    # Street portals and suspended glass entry canopies.
    for x,h in ((330.56,88.085),(339.508,88.193)):
        b=face(x,163.739,0.)
        portal(b,0,h,1.924)
        light(b,0,h+3.042,2.587,1.728,3,steel)
        b(roof,0,1.134,h+3.284,3.843,2.407,.062,m.panel)
        for side in (-1,1):
            b(trim,side*1.731,1.136,h+3.238,.069,2.365,.122,silver)
            m.rail.stem(b.point(side*1.739,2.297,h+3.328),
                        b.point(side*1.739,.068,h+4.346),.027,.027,steel,8)
        for i in range(6):
            b(trim,0,.154+i*.407,h+3.253,3.842,.071,.083,steel)
    for x,w,n in ((326.786,4.195,2),(335.036,5.961,3),(356.668,30.964,12)):
        b=face(x,163.739,0.)
        for i in range(n):
            u=(i-(n-1)*.5)*w/n
            light(b,u,88.351,w/n-.163,4.616,2,steel)
            b(trim,u,.133,91.16,w/n-.038,.157,.127,pale)
    for x,y,a,n,w in ((380.134,164.554,0.,4,14.967),(387.796,174.301,pi/2,5,18.796),
                      (365.851,184.111,pi,12,42.987),(335.081,182.278,pi,5,16.727),
                      (321.978,174.16,-pi/2,2,6.105)):
        b=face(x,y,a)
        for i in range(n):
            light(b,(i-(n-1)*.5)*w/n,88.623,w/n-.491,4.097,3,steel)
    # Bike stands, exposed aggregate planting edge and small outdoor tables.
    for i in range(5):
        x=331.919+i*.933
        y=160.291
        h=g(x,y)
        for j in range(9):
            t=pi*j/8
            p=(x,y+.518*cos(t),h+.311+.521*sin(t))
            if j:m.rail.stem(q,p,.034,.034,steel,8)
            q=p
        for side in (-1,1):
            m.rail.stem((x,y+.518*side,h-.042),(x,y+.518*side,h+.336),.034,.034,steel,8)
    h=g(326.382,160.655)
    block(site,324.636,328.442,160.137,161.281,h-.413,h+.469,edge)
    m.plant(326.581,160.688,3.354,.81,33,.552,.746)
    for x in (344.132,346.436):
        h=g(x,161.395)
        m.rail.stem((x,161.395,h+.719),(x,161.395,h+.792),.413,.414,steel,20)
        m.rail.stem((x,161.395,h),(x,161.395,h+.741),.053,.053,steel,9)
        for side in (-1.,1.):
            u=x+.699*side
            block(clad,u-.192,u+.192,161.164,161.633,h+.432,h+.494,m.ash)
            block(clad,u-.027+.178*side,u+.027+.178*side,161.171,161.629,h+.476,h+.867,m.ash)
            for s in (-1.,1.):
                m.rail.stem((u,161.395+s*.147,h-.037),(u,161.395+s*.147,h+.457),.024,.024,steel,8)

    # Four house fronts follow the skewed outer edge of the planted court.
    p1=(251.299,353.388)
    p2=(217.062,345.228)
    b,w=m.run(*p1,*p2)
    h=83.544
    pts=[(216.988,335.047),(251.276,341.495),p1,p2]
    m.prism(core,pts,74.933,h,cast)
    m.prism(roof,pts,h-.113,h+.161,m.membrane)
    b(trim,0,.098,h-.333,w,.247,.72,pale)
    for i in range(4):
        u=(i-1.5)*w/4
        q=b.point(u+2.549,.264,0.)
        z=g(q.x,q.y)+.086
        portal(b,u+2.549,z,1.311,1)
        b(clad,u-.716,.247,h-2.426,4.456,.596,3.522,pale)
        light(b,u-.714,h-3.631,3.548,2.704,3,graphite,.614)
        light(b,u+2.444,h-3.631,1.696,2.704,2,graphite)
        b(trim,u+2.517,.471,h-3.913,2.123,1.019,.167,graphite)
        b(site,u-.969,2.394,z+.095,5.732,.353,.856,cast)
        b(trim,u-.973,2.403,z+.567,5.764,.347,.108,pale)
        for k in range(28):
            v=u-.961+(k-13.5)*.197
            b(m.rail,v,2.394,z+.841,.043,.058,.511,graphite)
            p=b.point(v,1.566,0.)
            m.plant(p.x,p.y,.12,.32,3,.949,1.318)
        b(m.rail,u-.964,2.389,z+1.133,5.718,.072,.081,graphite)
        for s in (-1.,1.):
            b(trim,u+2.513+s*.716,2.394,z+.419,.295,.314,1.594,cast)
            b(trim,u+2.513+s*.716,2.394,z+1.217,.357,.379,.116,pale)
        for j in range(9):
            b(m.rail,u+2.508+(j-4)*.142,2.361,z+.553,.046,.067,1.053,graphite)
        for v in (.129,.856,1.079):
            b(m.rail,u+2.508,2.391,z+v,1.264,.068,.072,graphite)
    rear,w=m.run(*pts[0],*pts[1])
    for j in range(8):
        light(rear,(j-3.5)*w/8,h-2.997,3.374,2.366,3,graphite)
    for i in (1,3):
        b,w=m.run(*pts[i],*pts[(i+1)%4])
        for j in range(3):
            light(b,(j-1)*w/3,h-3.196,2.15,2.352,2,graphite)
    flat(220.816,224.013,331.797,336.893,87.63,edge,76.832)
    # Chancellor Boulevard paired returns. Each is anchored independently,
    # with shorter upslope service elevations and a narrower garden end.
    for i,(x0,x1,y0,y1,top) in enumerate(((189.605,205.603,354.231,373.702,86.062),
            (208.71,225.103,359.189,378.719,86.295),(227.61,244.137,364.183,383.661,86.673),
            (246.587,263.591,367.693,388.074,86.883),(265.195,281.914,371.347,390.982,87.141))):
        x=(x0+x1)*.5
        y=(y0+y1)*.5
        flat(x0,x1,y0+1.482,y1-2.199,top,cast,71.666)
        flat(x0+4.072,x1-.217,y1-2.221,y1,top-.082,pale,71.68)
        flat(x0+.173,x1-4.117,y0,y0+1.498,top-3.317,edge,72.041)
        for a,t,w in ((-pi/2,x0,y1-y0-3.824),(pi/2,x1,y1-y0-3.813)):
            wall=face(t,y-.342,a)
            for j in range(4):
                for k in range(3):
                    light(wall,(j-1.5)*w/4,top-8.973+k*3.095,1.821,2.073,2,graphite)
        b=face(x+1.941,y1,pi)
        for side in (-1.,1.):
            u=side*2.906
            z=g(x+1.94-u,y1)+.082
            portal(b,u,z,1.098,1)
            for j in range(2):
                h=top-6.322+j*3.095
                light(b,u,h+.337,3.821,2.312,3,graphite)
                if j==0:balcony(b,u,h,4.741,1.213)
            b(trim,u,.657,z+3.135,3.144,1.497,.177,timber)
            p=face(x-1.913,y0,0.)
            light(p,u,top-5.991,3.263,1.827,3,graphite)
            p(clad,u,.117,top-7.619,4.388,.263,2.418,edge)
            for j in range(9):
                p(trim,u,.267,top-8.633+j*.254,4.326,.057,.041,steel)
            m.plant(x+side*5.284,y1+.939,2.346,.668,14)
        guard(b,0.,.287,top+.071,11.546)
    return m.publish(((VIEWS[0],233.955,359.529,(234.752,349.974,81.361),18.418),
                      (VIEWS[1],332.929,144.372,(338.552,164.327,96.738),17.894)))
