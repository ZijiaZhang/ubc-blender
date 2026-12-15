"""Leonard S. Klinck Building, Agricultural Road. Pending user testing."""
from math import pi, sin, cos, atan2, hypot

from NorthArts_Architecture import assembly, surfaces

MODULE = "KlinckHall"
VIEWS = ("KlinckFront","KlinckCourt",)
UIDS = ("VBL10252",)
TAG = "LSK | "
SCANS = surfaces(TAG,1.027)


def build(scene):
    m=assembly(scene,TAG,MODULE,"404 | Agricultural Road · Leonard S. Klinck",
               "LSK VBL10252, UBC Agricultural Road photos, nine entrances and 1 m HRDEM.",
               UIDS,SCANS,residential=False)
    block,face,g,light,portal=m.block,m.face,m.g,m.light,m.portal
    core,trim,roof,clad,site=m.core,m.trim,m.roof,m.cladding,m.terrace
    steel,pale,edge,cast=m.steel,m.pale,m.edge,m.cast

    turquoise=m.paint("West enamel",(.041,.237,.231),.478,.217)
    aged=m.paint("Red sill",(.208,.103,.072),.527,.16)
    chalk=m.paint("Steel sash",(.539,.513,.445),.385,.226)
    void=m.paint("Form joint",(.107,.10,.093),.746,.016)
    # The three wings follow the small changes in alignment along
    # Agricultural Road and the recess at the centre of the south court.
    for x0,x1,y0,y1 in ((-247.069,-222.93,-140.98,-114.148),
                        (-222.93,-216.606,-146.455,-114.148),
                        (-216.606,-193.118,-157.898,-114.148),
                        (-193.118,-165.142,-131.092,-114.148),
                        (-211.57,-192.38,-114.148,-112.119)):
        block(core,x0,x1,y0,y1,80.131,102.078,m.cream)
        block(roof,x0-.08,x1+.087,y0-.087,y1+.078,101.923,102.181,pale)
        block(roof,x0,x1,y0,y1,102.179,102.312,m.membrane)
    nose=[(-165.142,-125.46),(-161.44,-125.45),(-159.78,-123.83),
          (-159.79,-121.56),(-161.4,-119.99),(-165.142,-120.001)]
    m.prism(core,nose,84.704,102.086,cast)
    m.prism(roof,nose,102.056,102.316,m.membrane)
    # Triangular roof lights and two small pyramidal roof monitors.
    block(roof,-236.719,-217.926,-132.651,-122.521,102.288,103.571,cast)
    block(roof,-236.884,-217.804,-132.817,-122.391,103.499,103.771,steel)
    for y in (-129.843,-125.327):
        m.hip(-233.525,y,0.,3.077,2.927,103.784,.95,.047,m.panel)
    for i in range(3):
        x=-205.12+4.142*i
        p=[(x,y,102.331) for y in (-139.421,-129.177)]
        q=[(x+3.161,y,105.34) for y in (-139.421,-129.177)]
        t=[(x+4.112,y,102.327) for y in (-139.421,-129.177)]
        roof.add(p+q+t,[(0,2,3,1),(0,4,2),(1,3,5)],steel)
        roof.add(q+t,[(0,2,3,1)],m.glass[2])
        for j in range(10):
            y=-139.421+j*10.244/9
            roof.stem((x+3.141,y,105.403),(x+4.191,y,102.349),.047,.047,m.zinc,5)

    def sash(b,u,z,w,h,raised=False,old=False):
        # T-shaped transoms to the east, finer steel bars on the main block.
        b(trim,u,.059,z+h*.5,w+.106,.161,h+.074,m.black)
        b(m.panes,u,.152,z+h*.5,w-.043,.035,h-.051,m.rng.choice(m.glass))
        n=2 if raised or old else 3
        nr=1 if raised or old else 4
        key=m.iron if raised else chalk
        for j in range(n+1):
            b(trim,u+w*(j/n-.5),.205,z+h*.5,.054,.074,h+.091,key)
        for j in range(nr+1):
            b(trim,u,.202,z+h*j/nr,w+.047,.093,.047,key)
        if nr==1:
            b(trim,u,.204,z+h*.783,w+.047,.092,.048,key)
        elif m.rng.random()<.127:
            # Opening quarter light over a dark rectangular rebate.
            b(trim,u,.261,z+h*.114,w/n-.037,.096,h*.219,m.iron)
            for s in (-1.,1.):
                trim.stem(b.point(u+s*w/6,.246,z+h*.25),b.point(u+s*w/6,.569,z+.061),.027,.027,chalk,5)
            m.panes.add([b.point(u+t*w/6,.563 if a==0 else .238,z+.07+a*(h*.25-.064))
                         for t,a in ((-1,0),(1,0),(1,1),(-1,1))],[(0,1,2,3)],m.glass[4])
        b(trim,u,.236,z-.078,w+.149,.31,.113,aged)
        m.count["lights"]+=n
        m.count["bays"]+=1

    def wall(p,q,n,doors=(),old=False,tower=False,west=False):
        b,w=m.run(*p,*q)
        step=(w-.411)/n
        b(clad,0,.097,101.879,w+.194,.315,.582,m.cream)
        b(trim,0,.129,102.212,w+.311,.412,.146,pale)
        b(trim,0,.139,101.547,w+.176,.247,.078,edge)
        b(clad,0,.037,84.009,w+.01,.144,4.985,edge)
        b(trim,0,.11,86.454,w+.181,.335,.197,cast)
        for k in range(n+1):
            u=(k-n/2)*step
            b(clad,u,.134,94.069,.641 if tower else .403,.311,15.018,m.cream)
            if k%2==0:
                b(trim,u+.058,.296,94.058,.019,.021,14.963,edge)
            for z in (87.022,88.541,90.092,91.613,93.156,94.687,96.312,97.884,99.513,101.142):
                b(trim,u,.301,z,.416,.018,.016,edge)
        for i in range(n):
            u=(i-(n-1)/2)*step
            x,y,_=b.point(u,0,0)
            hole=any(abs(v-u)<step*.5+1.013 for v in doors)
            base=g(x,y)
            if west and abs(y+127.196)<2.811:
                # Three vertical glass-block strips between the service bays.
                for j in range(3):
                    v=u+(j-1)*step*.294
                    b(m.panes,v,.157,94.81,.241*step,.119,12.727,m.panel)
                    for k in range(32):
                        b(trim,v,.224,88.491+k*.397,.249*step,.052,.026,steel)
                    for s in (-1.,1.):
                        b(trim,v+s*.124*step,.227,94.808,.076,.089,12.771,pale)
                continue
            if base<85.498 and not hole:
                sash(b,u,84.591,step*.719,1.347,old=True)
            for level in range(4):
                if hole and level==0:
                    continue
                high=level==3
                z=87.614+level*3.603
                h=2.584 if high else (2.112 if old else 2.36)
                sash(b,u,z,step-(.939 if tower else .639),h,high,old)
                if level<3:
                    b(trim,u,.071,z+h+.265,step-.344,.169,.031,edge)
                if old and not high:
                    b(trim,u,.166,z+h+.104,step-.746,.163,.102,chalk)
        for u in doors:
            x,y,_=b.point(u,.146,0)
            h=86.79 if abs(x+184.594)<.5 else g(x,y)+.09
            portal(b,u,h,2.162)
            b(trim,u,.629,h+3.116,3.711,1.57,.19,cast)
            b(trim,u,1.417,h+3.083,3.786,.079,.236,steel)
            for s in (-1.,1.):
                b(clad,u+s*1.318,.207,h+1.561,.316,.417,3.146,m.cream)
            b(site,u,.389,h-.344,3.019,.822,.686,m.deck)
        return b
    north=wall((-165.142,-114.148),(-192.38,-114.148),8,(184.594-178.761,),True)
    north(trim,0,1.014,90.176,27.411,2.263,.354,cast)
    north(trim,0,2.147,90.199,27.561,.117,.26,pale)
    for j in range(7):
        north(clad,(j-3)*3.781,1.615,88.521,.331,.396,3.062,cast)
    block(site,-188.125,-180.623,-114.112,-111.084,86.148,86.791,m.deck)
    # Agricultural Road steps and cycle racks belong to StreetStudies_AgriculturalWest.
    wall((-192.38,-112.119),(-211.57,-112.119),5,(),tower=True)
    wall((-211.57,-114.148),(-247.069,-114.148),11)
    west=wall((-247.069,-114.148),(-247.069,-140.98),8,(134.206-127.564,127.232-127.564),west=True)
    for v in (-127.232,-134.206):
        h=g(-247.249,v)+.151
        y=-v-127.564
        for d in (-.534,.534):
            west(m.doors,y+d,.241,h+1.243,.912,.112,2.098,turquoise)
            west(trim,y+d,.307,h+1.591,.549,.078,.688,m.glass[0])
        west(site,y,.927,h-.309,2.962,1.932,.662,m.deck)
        for s in (-1.,1.):
            m.guard((-248.926,v+s*1.441,h),(-249.862,v+s*1.441,g(-249.862,v+s*1.441)))
    wall((-247.069,-140.98),(-222.93,-140.98),7)
    wall((-222.93,-140.98),(-222.93,-146.455),2,(143.981-143.717,))
    wall((-222.93,-146.455),(-216.606,-146.455),2)
    wall((-216.606,-146.455),(-216.606,-157.898),3,(149.088-152.176,))
    wall((-216.606,-157.898),(-193.118,-157.898),7,(-214.498+204.862,))
    wall((-193.118,-157.898),(-193.118,-131.092),8)
    wall((-193.118,-131.092),(-165.142,-131.092),8,(-186.371+179.13,),True)
    for p,q in zip(nose,nose[1:]):
        if hypot(p[0]-q[0],p[1]-q[1])>3.:
            wall(p,q,1,(-.309,) if p==nose[0] else (),True)
        else:
            wall(p,q,1,(),True)
    wall((-165.142,-131.092),(-165.142,-125.46),2,(),True)
    wall((-165.142,-120.001),(-165.142,-114.148),2,(),True)
    for x,w in ((-237.281,11.9),(-220.907,12.012),(-200.241,7.214)):
        y=-111.345 if x>-211 else -113.363
        m.plant(x,y,w,.893,62,.552,1.303)
    return m.publish(((VIEWS[0],-192.204,-96.218,(-184.503,-113.483,93.387),22.906),
                      (VIEWS[1],-177.804,-149.182,(-189.034,-131.994,93.208),20.046)))
