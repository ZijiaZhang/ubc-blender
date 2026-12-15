"""Mary Bollert Hall and Norman MacKenzie House. Pending user testing."""
from math import pi, sin, cos, atan2, hypot

from NorthArts_Architecture import assembly, surfaces

MODULE = "MarineHouses"
VIEWS = ("BollertFront","NormanFront",)
UIDS = ("VBL10201","VBL10233",)
TAG = "NW MARINE | "
SCANS = surfaces(TAG,1.017)


def build(scene):
    m=assembly(scene,TAG,MODULE,"324 | Northwest Marine · Bollert and MacKenzie",
               "UBC MBOL MCKH, doors 158 494 550 705 708. UBC Archives, Global News 2015 and HRDEM.",
               UIDS,SCANS,residential=False)
    block,face,g,light,portal=m.block,m.face,m.g,m.light,m.portal
    core,trim,roof,clad,site=m.core,m.trim,m.roof,m.cladding,m.terrace
    steel,pale,edge,cast=m.steel,m.pale,m.edge,m.cast

    clay=m.paint("Clay tiles",(.549,.198,.091),.572,.033)
    stucco=m.paint("Apricot stucco",(.532,.341,.172),.754,.01)
    eaves=m.paint("Eaves",(.631,.526,.347),.581,.043)
    sash=m.paint("Espresso",(.077,.048,.033),.415,.217)
    # Refer all dimensions to the main 16.92 degree ridge axis.
    a=.295283164
    b=face(-492.71,283.0,a)
    def plane(u,v,t):
        p=b.point(u,-v,0.)
        return face(p.x,p.y,a+t)
    def wing(x0,x1,v0,v1,h,rise,key):
        x=(x0+x1)*.5
        v=(v0+v1)*.5
        p=b.point(x,-v,0.)
        w=x1-x0
        d=v1-v0
        b(core,x,-v,(73.911+h)*.5,w,d,h-73.911,key)
        b(trim,x,-v,h-.141,w+.345,d+.361,.255,eaves)
        # Clay barrel tiles. The visible runs shorten toward the hips.
        over=.566
        t=max(.176,(w-d)*.5)
        for side in (-1.,1.):
            points=[b.point(x-w*.5-over,-v+side*(d*.5+over),h),
                    b.point(x+w*.5+over,-v+side*(d*.5+over),h),
                    b.point(x+t,-v,h+rise),b.point(x-t,-v,h+rise)]
            roof.add(points,[(0,1,2,3) if side>0 else (0,3,2,1)],clay)
            end=b.point(x+side*t,-v,h+rise)
            p1=b.point(x+side*(w*.5+over),-v-d*.5-over,h)
            p2=b.point(x+side*(w*.5+over),-v+d*.5+over,h)
            roof.add([p1,p2,end],[(0,2,1) if side>0 else (0,1,2)],clay)
            roof.stem(p1,end,.118,.118,clay,8)
            roof.stem(p2,end,.118,.118,clay,8)
            roof.stem(*points[:2],.121,.121,eaves,8)
            n=round((w+2*over)/.254)
            for i in range(1,n):
                u=(i/n-.5)*(w+2*over)
                f=max(0.,(abs(u)-t)/(w*.5+over-t))
                roof.stem(b.point(x+u,-v+side*(d*.5+over),h),
                          b.point(x+u,-v+side*(d*.5+over)*f,h+rise*(1.-f)),.046,.046,clay,5)
        roof.stem(b.point(x-t,-v,h+rise),b.point(x+t,-v,h+rise),.133,.133,clay,9)
    wing(.127,24.095,-9.36,.239,82.646,2.479,stucco)
    wing(24.059,50.216,-5.248,4.147,82.308,2.342,stucco)
    wing(50.206,60.899,-5.211,4.162,79.138,1.681,stucco)
    b(core,20.893,-2.707,77.052,11.104,8.314,6.406,stucco)
    b(core,10.447,9.573,77.862,9.694,.833,7.832,stucco)
    b(core,19.778,9.942,77.848,8.811,1.331,7.837,stucco)
    b(roof,17.69,2.917,84.114,2.463,1.832,3.562,stucco)
    b(roof,17.69,2.917,85.954,2.693,2.141,.286,eaves)
    # The semicircular surveyed garden return is broken into glazed facets.
    q=b.point(20.911,-6.716,0.)
    ring=[(q.x,q.y)]
    for j in range(16):
        t=pi*j/15
        p=b.point(20.911+5.539*cos(t),-6.716-5.338*sin(t),0.)
        ring.append((p.x,p.y))
    m.prism(core,ring,74.213,79.826,stucco)
    m.prism(roof,ring,79.777,80.098,m.membrane)
    for j in range(15):
        wall,w=m.run(*ring[j+1],*ring[j+2])
        light(wall,0.,76.526,w-.133,2.792,1,eaves)
    for u,v,t,n,pitch,base in ((37.177,-5.248,0.,12,1.762,79.636),(38.036,4.143,pi,9,2.261,79.696),
                               (10.391,-9.975,0.,4,2.163,79.882),(.144,-4.65,-pi/2,4,1.862,79.916)):
        wall=plane(u,v,t)
        for j in range(n):
            x=(j-(n-1)*.5)*pitch
            light(wall,x,base,pitch*.671,1.641,1,sash)
            if j%2 or t==pi:
                light(wall,x,76.817,pitch*.69,1.587,2,eaves)
        wall(trim,0,.196,base-.179,n*pitch+.164,.404,.264,eaves)
    for u,v,t in ((55.514,-5.211,0.),(55.527,4.162,pi),(60.898,-.642,pi/2)):
        for j in range(3):
            light(plane(u,v,t),(j-1)*2.57,76.824,1.653,1.463,2,eaves)
    wall=plane(21.915,-10.602,0.)
    z=g(-468.873,279.938)+.088
    portal(wall,0,z,1.803)
    for j in range(3):
        light(wall,(j-1)*1.458,79.788,.891,1.784,1,sash)
    wall(roof,.301,2.113,z+3.447,7.518,4.491,.396,eaves)
    wall(trim,.301,2.11,z+3.697,7.674,4.583,.151,cast)
    for u in (-2.943,3.588):
        wall(core,u,3.799,z+1.481,.528,.638,3.608,stucco)
        wall(trim,u,3.799,z+3.123,.768,.851,.229,eaves)
    for i in range(11):
        p=b.point(26.682+i*2.474,6.479,0.)
        m.plant(p.x,p.y,2.257,1.195,18,.387,.825)

    # Mary Bollert Hall. The long roof plane is at 78.8 m for almost the
    # full 52.9 m frontage. Two main glazing tiers follow that constraint.
    a=-.546157063
    b=face(-7.137,405.17,a)
    b(core,26.433,-6.103,74.054,52.893,12.167,9.397,m.cream)
    b(core,14.899,-14.089,74.023,9.899,4.079,9.325,cast)
    for x,y,w,d,h in ((26.43,6.124,53.631,12.868,78.793),(14.903,14.327,10.483,4.022,78.638)):
        b(roof,x,-y,h,w,d,.19,m.membrane)
        b(trim,x,-y,h-.209,w+.079,d+.093,.242,edge)
        for side in (-1,1):
            b(trim,x,-y+side*(d*.5),h+.068,w+.094,.124,.193,steel)
    red=m.paint("Red panels",(.281,.052,.034),.587,.091)
    wall=plane(26.45,.019,0.)
    wall(clad,0,.055,71.668,52.853,.169,2.097,edge)
    wall(trim,0,.11,75.534,52.865,.249,.193,pale)
    for j in range(16):
        u=(j-7.5)*3.251
        for k in range(2):
            if k==0 and j in (1,2,5,6):continue
            light(wall,u,72.927+k*3.186,2.628,1.752,3,steel)
            wall(trim,u,.139,74.879+k*3.186,2.896,.294,.127,pale)
        wall(trim,u+1.599,.068,75.527,.128,.263,5.981,cast)
        wall(clad,u,.049,75.757,2.592,.125,.382,red)
    wall=plane(26.45,12.187,pi)
    wall(clad,0,.045,71.773,52.858,.163,2.041,edge)
    wall(roof,0,.419,78.424,53.617,1.292,.159,pale)
    for centre,n in ((-19.945,7),(-9.393,4),(.903,7),(21.45,5)):
        for j in range(n):
            u=centre+(j-(n-1)*.5)*1.557
            light(wall,u,75.998,1.107,2.114,1,steel)
            wall(trim,u,.193,75.876,1.279,.412,.086,pale)
    for u in (-21.801,-15.234,-10.213,-4.673,2.734,22.653):
        light(wall,u,73.062,2.864,1.779,3,steel)
    p=wall.point(17.59,.11,0.)
    h=g(p.x,p.y)
    wall(m.doors,17.59,.083,h+1.13,1.078,.181,2.323,m.iron)
    wall(trim,18.924,.109,h+1.557,1.136,.281,.997,edge)
    for i in range(13):
        wall(trim,18.924,.271,h+1.137+i*.069,1.057,.084,.037,m.zinc)
    wall(trim,11.587,3.939,78.447,10.543,.691,.341,m.iron)
    for j in range(29):
        u=17.335+j*.302
        p=wall.point(u,1.86,0.)
        h=g(p.x,p.y)
        m.plants.crown((p.x,p.y,h+.189),(.254,.293,m.rng.uniform(.264,.383)),edge,m.rng,1)
    p,q=wall.point(17.245,1.889,0.),wall.point(25.886,1.889,0.)
    m.guard((p.x,p.y,g(p.x,p.y)+.354),(q.x,q.y,g(q.x,q.y)+.354))
    for u,z0 in ((6.707,71.994),(20.088,72.412)):
        wall=plane(u,.019,0.)
        portal(wall,0,z0,1.994)
        for side in (-1,1):
            light(wall,side*1.911,z0+.208,1.403,2.624,2,steel)
            wall(clad,side*2.827,.241,z0+1.513,.238,.679,3.171,cast)
        wall(roof,0,1.093,z0+3.253,6.012,2.331,.194,steel)
        wall(trim,0,1.116,z0+3.104,5.897,2.27,.127,pale)
        wall(site,0,.839,z0-.347,5.835,1.893,.694,m.deck)
    for u,v,t in ((-.014,5.542,-pi/2),(52.873,5.137,pi/2)):
        wall=plane(u,v,t)
        p=wall.point(0,.204,0)
        z=g(p.x,p.y)+.058
        portal(wall,0,z,1.834)
        wall(roof,0,.831,z+3.118,3.611,1.994,.179,edge)
        for i in (-1.,1.):
            for j in range(2):
                light(wall,i*3.533,73.07+3.049*j,1.862,1.763,2,steel)
        light(wall,0,76.146,1.7,1.816,2,steel)
    for u,v,t,n in ((14.902,16.131,pi,3),(9.951,14.183,-pi/2,1),(19.856,14.143,pi/2,1)):
        wall=plane(u,v,t)
        for k in range(2):
            for j in range(n):
                light(wall,(j-(n-1)*.5)*3.08,72.834+k*3.141,2.486,1.711,3,steel)
    for u in (2.246,11.827,16.01,23.85,29.43,41.871,46.765):
        p=b.point(u,1.156,0.)
        m.plant(p.x,p.y,2.318,1.051,20,.333,.719)
    return m.publish(((VIEWS[0],1.089,380.925,(10.476,395.054,75.487),20.155),
                      (VIEWS[1],-459.834,264.929,(-470.091,280.541,79.668),20.884)))
