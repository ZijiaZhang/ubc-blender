"""Chancellor Hall, Chancellor House and neighbouring residences. Pending user testing."""
from math import pi, sin, cos, atan2, hypot

from NorthArts_Architecture import assembly, surfaces

MODULE = "ChancellorHall"
VIEWS = ("ChancellorFront","ChancellorHouseFront",)
UIDS = ("VBL10290","VBL10271","VBL10387","VBL10385",)
TAG = "CHANC | "
SCANS = surfaces(TAG,0.985)


def build(scene):
    m=assembly(scene,TAG,MODULE,"314 | Chancellor · Iona apartments",
               "UBC CHHA CHHT CHOA CHOD, entrances 485 and 487, sectional DSM and DTM, Iona photographs.",
               UIDS,SCANS,residential=True)
    block,face,g,light,portal=m.block,m.face,m.g,m.light,m.portal
    core,trim,roof,clad,site=m.core,m.trim,m.roof,m.cladding,m.terrace
    steel,pale,edge,cast=m.steel,m.pale,m.edge,m.cast

    bronze=m.paint("Patina",(.25,.079,.039),.5,.375)
    water=m.paint("Quiet pool",(.066,.148,.175),.142,.52)
    olive=m.paint("Blind",(.132,.161,.144),.618,.021)
    granite=m.paint("Grey ashlar",(.332,.343,.349),.794,.021)
    def stone(b,u,w,lo,hi):
        k=lo
        while k<hi-.023:
            t=u-w*.5
            h=min(m.rng.choice((.22,.26,.296,.384,.425)),hi-k)
            while t<u+w*.5-.04:
                d=min(m.rng.uniform(.332,.914),u+w*.5-t)
                b(trim,t+d*.5,m.rng.uniform(.025,.051),k+h*.5,d-.013,.086,h-.013,
                  m.rng.choice((cast,cast,edge,granite,pale)))
                t+=d
            k+=h

    def balcony(b,u,h,w,deep=1.538,white=False):
        b(clad,u,deep*.5-.082,h,w,deep+.269,.245,pale)
        b(clad,u,deep*.5,h-.129,w-.112,deep-.128,.047,m.ash if not white else edge)
        b(m.rail,u,deep-.06,h+.597,w-.199,.042,.944,m.panel)
        b(m.rail,u,deep-.042,h+1.116,w-.062,.064,.061,steel)
        for v in (-1.,0.,1.):
            b(m.rail,u+v*(w*.5-.103),deep-.044,h+.589,.043,.092,1.078,m.iron)
            if v:
                b(m.rail,u+v*(w*.5-.103),deep*.488,h+.604,.048,deep-.185,.892,m.panel)
                b(m.rail,u+v*(w*.5-.103),deep*.488,h+1.113,.055,deep-.082,.063,steel)

    def rows(b,w,n,cap,levels,parity=0,white=False):
        pitch=w/n
        for i in range(n):
            u=(i-(n-1)*.5)*pitch
            has_deck=(i+parity)%3==0
            for j in range(levels):
                h=cap-(levels-j)*3.038
                if has_deck:
                    light(b,u,h+.189,pitch*.724,2.373,3,steel if white else m.iron)
                    if j or levels<3:balcony(b,u,h,pitch-.056,1.51,white)
                else:
                    b(clad,u,.147,h+1.532,pitch-.194,.371,3.042,pale if white else cast)
                    light(b,u,h+.599,pitch*.736,1.962,3,steel if white else m.iron,.386)
                    if m.rng.random()<.221:
                        b(trim,u,.572,h+2.224,pitch*.718,.041,.537,olive)
                    b(trim,u,.411,h+.063,pitch-.115,.133,.256,pale)
        b(roof,0,.407,cap+.007,w+.573,1.456,.202,pale)
        b(trim,0,.394,cap-.104,w+.358,1.351,.046,m.ash)

    def mass(x0,x1,y0,y1,h,key=cast):
        block(core,x0,x1,y0,y1,76.366,h,key)
        block(roof,x0-.317,x1+.302,y0-.291,y1+.307,h-.069,h+.111,m.membrane)
        for y in (y0-.321,y1+.311):
            block(trim,x0-.341,x1+.342,y-.043,y+.051,h-.096,h+.155,steel)

    # Stepped north terraces descend with grade toward Chancellor Mews.
    mass(428.045,439.333,304.359,307.029,94.189)
    mass(443.025,458.419,304.376,307.029,94.189)
    mass(428.917,458.424,307.023,325.513,94.184)
    mass(430.674,456.258,325.503,345.814,97.275)
    mass(430.792,455.879,345.808,354.813,95.007)
    mass(430.614,455.804,354.805,368.711,92.331)
    mass(443.268,449.959,368.689,369.608,91.462)
    block(core,430.803,455.836,307.816,325.521,94.156,97.267,pale)
    block(roof,429.751,456.889,306.737,325.68,97.221,97.409,m.membrane)
    block(roof,429.783,456.816,306.768,325.647,97.097,97.232,m.ash)
    block(roof,434.411,448.897,320.401,329.775,97.324,99.787,edge)
    block(roof,434.239,449.129,320.286,329.927,99.68,99.924,steel)
    for x,y,w,h,n in ((428.917,316.339,18.44,94.19,4),(458.424,316.339,18.44,94.19,4),
                      (430.674,335.657,20.302,97.276,5),(456.258,335.657,20.302,97.276,5),
                      (430.792,350.308,8.961,95.007,2),(455.879,350.308,8.961,95.007,2),
                      (430.614,361.755,13.745,92.331,3),(455.804,361.755,13.745,92.331,3)):
        rows(face(x,y,-pi/2 if x<445 else pi/2),w,n,h,4,1 if x<445 else 0)
    rows(face(443.273,307.816,0.),24.91,6,97.267,1)
    for x,y,w in ((436.864,368.711,12.45),(446.607,369.608,6.559),(452.891,368.711,5.659)):
        rows(face(x,y,pi),w,3 if w>7 else 2,91.463 if y>369 else 92.333,4)
    for y,h in ((345.814,97.275),(354.813,95.007)):
        b=face(443.489,y,pi)
        for i in range(6):
            light(b,(i-2.5)*4.06,h-1.973,3.129,1.545,3)
    # Portal at survey entrance 485. Lift the central masonry panel over
    # the recessed double height window, then run cedar louvres across it.
    z=g(441.86,307.001)+.06
    block(core,439.309,443.047,304.401,307.048,z+3.947,94.212,edge)
    b=face(441.86,307.023,0.)
    portal(b,0,z,1.983)
    light(b,-1.726,z+.118,1.203,2.733,1)
    for i in range(7):
        b(trim,-.733,1.767,z+3.106+i*.114,3.991,.197,.073,m.ash)
    for x in (438.768,443.673):
        m.rail.stem((x,302.938,z-.572),(x,302.938,z+3.979),.213,.213,pale,16)
    block(roof,432.601,446.822,302.207,306.994,z+3.856,z+4.022,steel)
    for x0,x1,n in ((428.049,439.299,2),(443.032,458.441,3)):
        b=face((x0+x1)*.5,304.357,0)
        w=x1-x0
        for u in (-1.,1.):
            stone(b,u*(w*.5-.476),.951,z-.362,94.129)
        for j in range(n):
            u=(j-(n-1)*.5)*(w-1.86)/n
            pitch=(w-1.86)/n
            light(b,u,z+.261,pitch-.36,2.729,3,m.iron,d=.115)
            for i in range(2):
                h=88.245+i*2.984
                light(b,u,h+.411,pitch-.536,2.032,3,m.iron,d=.138)
                if (x0<430 and j==0) or (x0>440 and j==2):
                    balcony(b,u,h,pitch-.139,1.337)
                else:
                    stone(b,u,pitch-.028,h-.488,h+.301)
            stone(b,u,pitch-.018,93.654,94.118)
    # Local private pool, separate from municipal VWF10075 to the west.
    h=max(g(x,y) for x in (445.188,454.607) for y in (301.042,303.635))+.181
    block(site,444.635,454.701,301.077,303.761,h-.785,h,edge)
    block(clad,444.846,454.497,301.299,303.563,h-.022,h+.045,water)
    for y in (301.153,303.645):
        block(trim,444.561,454.818,y-.163,y+.157,h-.03,h+.132,pale)
    for x in (444.713,454.645):
        block(trim,x-.154,x+.168,301.264,303.566,h-.058,h+.138,pale)
    m.plant(432.521,302.319,5.356,1.229,42)
    m.plant(456.695,302.127,2.472,1.136,24)
    # Row on Chancellor Mews. Split upper returns face the side court.
    mass(459.897,471.091,353.789,365.686,91.188,pale)
    mass(461.902,471.092,365.684,366.909,91.176)
    mass(465.643,471.092,366.899,367.717,91.153)
    rows(face(465.504,353.789,0),11.04,3,91.179,3)
    for x,y,a in ((459.897,359.608,-pi/2),(471.091,360.721,pi/2)):
        rows(face(x,y,a),11.611,3,91.179,3,1)
    for x,y in ((463.714,366.909),(468.273,367.717)):
        b=face(x,y,pi)
        h=g(x,y)+.742
        portal(b,0,h,1.128,1)
        for j in range(5):
            b(site,0,.173+j*.319,h-.657-j*.074,1.894,.338,1.296-j*.147,edge)
        b(trim,1.067,.174,h+.411,.447,.562,1.833,cast)
        m.plant(x+1.429,y+1.243,.625,1.371,14,.513,.841)
        for i in range(2):
            light(b,0,85.737+2.829*i,2.642,1.731,3,m.iron)

    # Chancellor House, 6015 Iona. Lower west return and stepped north
    # floor plates registered separately to the surface raster.
    mass(342.074,357.583,305.158,322.421,94.253,pale)
    mass(346.428,351.729,322.39,329.371,94.313,pale)
    mass(357.575,364.54,308.092,322.421,97.189,pale)
    mass(364.524,379.116,304.937,322.421,97.212,pale)
    mass(367.946,379.137,303.906,304.944,94.136)
    mass(351.707,380.049,322.41,340.974,97.132,pale)
    mass(379.108,379.984,314.326,322.446,97.121,pale)
    mass(351.668,380.17,340.966,350.711,94.982,pale)
    mass(351.559,380.228,350.703,359.151,92.174,pale)
    mass(343.083,380.345,359.145,368.225,89.085,pale)
    mass(341.921,343.097,361.677,368.356,88.613,pale)
    mass(373.826,380.372,368.205,370.791,88.987,pale)
    block(roof,355.557,364.907,320.184,328.881,97.182,99.962,cast)
    block(roof,355.277,365.175,320.038,329.193,99.832,100.114,steel)
    for x,y,h,n,w in ((342.074,313.836,94.253,4,17.099),(346.428,325.811,94.313,2,6.691),
                      (351.707,335.107,97.132,3,11.603),(351.668,345.842,94.982,2,9.523),
                      (351.559,354.94,92.174,2,8.212),(341.921,364.998,88.613,2,6.553),
                      (379.116,309.628,97.212,2,8.979),(379.984,327.647,97.121,6,26.344),
                      (380.17,345.842,94.982,2,9.362),(380.228,354.94,92.174,2,8.214),
                      (380.345,364.766,89.085,3,10.971)):
        rows(face(x,y,-pi/2 if x<360 else pi/2),w,n,h,3 if h<92 else 4,0,True)
    rows(face(358.439,368.225,pi),30.28,7,89.085,3,2,True)
    rows(face(377.104,370.791,pi),6.208,2,88.987,3,1,True)
    for y,h in ((340.974,97.132),(350.711,94.982),(359.151,92.174)):
        b=face(365.896,y,pi)
        for j in range(6):
            light(b,(j-2.5)*4.644,h-2.194,3.011,1.833,3,steel)
    for x,y,w,n in ((349.847,305.158,15.51,4),(366.249,304.937,3.26,1),
                    (373.541,303.906,11.089,3)):
        b=face(x,y,0.)
        for i in range(n):
            u=(i-(n-1)*.5)*w/n
            for j in range(3):
                h=85.129+j*3.024
                light(b,u,h+.625,w/n-.791,1.977,3,steel,d=.185)
                b(trim,u,.258,h+2.742,w/n-.326,.501,.117,pale)
                if j<2:
                    stone(b,u,w/n-.018,h-.191,h+.488)
            if x>369:
                light(face(x,304.937,0.),u,94.682,w/n-.882,1.973,3,steel)
    z=g(362.838,308.066)+.038
    b=face(362.838,308.092,0.)
    portal(b,0,z,1.957)
    light(b,-3.034,z+.116,3.862,3.03,3,steel)
    light(b,-1.733,z+3.245,6.105,2.587,5,steel)
    for i in range(2):
        light(b,-1.763,z+6.532+i*2.793,4.735,1.839,4,steel)
    block(roof,357.493,364.601,304.932,308.201,z+5.823,z+6.099,m.ash)
    block(trim,357.497,364.598,304.906,305.176,z+5.741,z+6.194,pale)
    for x,y in ((357.659,305.071),(364.419,305.104)):
        b=face(x,y,0.)
        stone(b,0,.709,z-.375,z+5.931)
    # Small paired copper-coloured sculptures and a glass-railed walk.
    for x in (358.514,359.673):
        y=304.411+(x-358.5)*.491
        h=g(x,y)
        m.rail.stem((x,y,h-.216),(x,y,h+.429),.198,.183,cast,10)
        m.rail.stem((x,y,h+.418),(x-.073,y,h+2.138),.121,.311,bronze,9)
        m.rail.stem((x-.073,y,h+2.131),(x+.052,y,h+2.357),.307,.111,bronze,9)
        m.rail.stem((x+.052,y,h+2.332),(x+.088,y,h+2.624),.147,.102,bronze,8)
    for j in range(15):
        y=300.04+j*.536
        h=z+(g(362.838,299.751)+.043-z)*(1.-j/14)
        block(site,361.628,364.021,y-.273,y+.274,h-.427,h,m.deck)
    for x in (361.734,363.916):
        m.guard((x,299.836,g(x,299.836)+.041),(x,307.763,z))
    for x,w,y in ((349.463,14.624,304.163),(372.401,13.662,302.902)):
        h=g(x,y)
        block(site,x-w*.5,x+w*.5,y-.362,y+.485,h-.446,h+.382,cast)
        block(trim,x-w*.5-.066,x+w*.5+.066,y-.399,y+.55,h+.338,h+.451,pale)
        m.plant(x,y,w-.173,.624,69,.48,.815)

    # Three individual duplexes on the north side. Ridge axes read from
    # the surface profile run north–south, perpendicular to the boulevard.
    for idx,(x,y,back,width,peak) in enumerate(((339.36,399.423,384.023,16.343,89.641),
            (358.596,401.11,383.074,16.783,87.937),(377.874,402.244,385.447,16.283,89.611))):
        eave=peak-3.447 if idx!=1 else peak
        block(core,x-width*.5,x+width*.5,back,y,75.026,eave,cast)
        block(core,x-5.441,x+5.444,back-2.05,back+.1,75.186,eave-.972,pale)
        pts=[(x-width*.5,back-.361,eave),(x,back-.361,peak),(x+width*.5,back-.361,eave),
             (x-width*.5,y+.439,eave),(x,y+.439,peak),(x+width*.5,y+.439,eave)]
        if idx==1:
            block(roof,x-width*.5-.359,x+width*.5+.328,back-.372,y+.473,eave-.17,eave+.117,m.membrane)
        else:
            roof.add(pts,[(0,1,4,3),(1,2,5,4)],m.membrane)
            roof.add(pts,[(0,2,1),(3,4,5)],cast)
            roof.stem(pts[1],pts[4],.133,.133,steel,8)
        for i in (-1.,1.):
            b=face(x,y,pi)
            portal(b,i*1.739,g(x-i*1.739,y)+.081,1.121,1)
            b(roof,i*1.786,.632,eave-4.449,2.553,1.588,.184,steel)
            for j in range(2):
                light(b,i*5.091,eave-5.474+j*2.994,3.13,1.683,3)
            if idx!=1:
                light(b,i*1.963,eave+.191,1.597,1.158,2)
            wall=face(x+i*width*.5,(back+y)*.5,i*pi/2)
            for j in range(3):
                for k in range(2):
                    light(wall,(j-1)*4.367,eave-5.212+k*2.933,1.639,1.563,2,steel)
            rear=face(x,back-2.05,0.)
            light(rear,i*2.749,eave-3.529,3.075,1.896,3,steel)
            rear(clad,i*2.748,.183,eave-5.627,4.485,.271,2.198,edge)
            for k in range(7):
                rear(trim,i*2.747,.339,eave-6.445+.268*k,4.412,.071,.043,steel)
    return m.publish(((VIEWS[0],441.537,286.766,(441.121,306.847,90.672),18.331),
                      (VIEWS[1],362.782,286.414,(362.137,307.932,90.492),18.561)))
