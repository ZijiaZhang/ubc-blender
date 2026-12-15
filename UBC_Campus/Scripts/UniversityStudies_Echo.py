"""Echo · Gray Avenue and the shared court. Production pending testing."""
from math import sin,cos,pi
from UniversityStudies_House import House,SCANS
from UniversityStudies_HousingGIS import ECHO


def build(scene):
    s=House(scene,'Echo','458 | Gray Avenue · Echo','EchoMall','VBL10443',
            'UBC ECHO, 66, 186, DP20022 amendment, Village Gate Homes, UBC Properties court and roof')
    white,pearl,mortar,umber,coal,cast,drip,cedar,teak,pave,band=s.finishes
    dark=s.paint('Shadow rails',(.018,.026,.028),.458,.378)
    frost=s.paint('Privacy screen',(.366,.528,.518),.356,.118)
    grey=s.paint('Battens',(.086,.111,.123),.535,.169)
    orange=s.paint('Stained planks',(.457,.127,.031),.661,.034)
    grass=s.paint('Amenity turf',(.154,.212,.049),.828,.008)
    cyan=s.paint('Turquoise chair',(.016,.271,.325),.526,.212)
    scarlet=s.paint('Patio red',(.748,.059,.023),.494,.076)
    base=75.768
    top=95.331
    pitch=(top-base)/6
    s.volume('Three sides of the court',ECHO[0],70.227,top,pearl)
    for r,j,L,P,B,R in s.fronts(ECHO[0]):
        c=L*.5
        B(s.roof,c,.056,top+.087,L+.041,.246,.296,pearl)
        if L<.533:continue
        angled=j in (7,9,11,13)
        whiteframe=j in (0,17,20,23,28,31)
        B(s.wall,c,.048,base+2.348,L,.128,8.594,pearl)
        B(s.wall,c,.066,base+11.391,L,.159,9.911,grey if whiteframe else pearl)
        B(s.wall,c,.113,top-1.563,L,.266,3.077,white)
        if whiteframe:
            for v in (.369,L-.369):B(s.wall,v,.558,base+11.279,.738,1.169,9.869,white)
            for f in (2,5):B(s.wall,c,.536,base+f*pitch,L,1.226,.613,white)
        if L<2.606:continue
        if j==26:
            z=s.doors(P,B,c,3.184,dark)
            s.window(s.lights,B,c,.158,L-.634,z+2.838,z+5.684,5,dark)
            B(s.decor,c,1.595,z+3.562,L+.296,3.596,.297,grey)
            B(s.decor,c,1.562,z+3.375,L+.121,3.421,.109,cedar)
            s.lettering(s.decor,'5728',P(c,3.431,z+3.558),R,.742,white)
        margin=.881 if whiteframe else .092
        n=max(1,round((L-2*margin)/3.889))
        cell=(L-2*margin)/n
        for i in range(n):
            u=margin+i*cell
            x=u+cell*.5
            porch=j in (0,20,23,28) and i%3==1
            gallery=angled or (j in (0,20,23,28) and i%3==2) or j in (17,24,31)
            colour=orange if j in (17,20,31) else grey
            if not angled and not gallery and colour==orange:
                B(s.wall,x,.211,base+11.373,cell-.064,.194,9.234,orange)
                for t in range(9):
                    B(s.trim,u+(t+.5)*cell/9,.321,base+11.387,.018,.042,9.156,teak)
            if not angled and j!=26:
                B(s.wall,x,.119,base+pitch,cell*.722,.212,1.546,orange)
                for t in range(8):
                    B(s.trim,x,.238,base+pitch-.677+t*.192,cell*.729,.024,.012,teak)
            for f in range(2 if j==26 else 0,6):
                z=base+pitch*f
                active=(2<=f<=4 and gallery) or (f==5 and gallery and i%2==0)
                lo=z+(.124 if active or porch and f==0 else .728)
                hi=z+2.717
                w=cell*(.778 if active else .601)
                s.window(s.lights,B,x,.369,w,lo,hi,2,dark,lo+.646)
                if active:
                    depth=1.431 if not angled else 1.152
                    width=cell*.973
                    B(s.wall,x,depth*.5,z-.092,width,depth,.169,cedar)
                    B(s.rail,x,depth,z+.532,width,.031,.938,frost)
                    for t in (-1.,0.,1.):
                        B(s.trim,x+t*width*.5,depth,z+.539,.044,.046,1.139,dark)
                    for side in (-1.,1.):
                        B(s.rail,x+side*width*.5,depth*.59,z+.548,.028,depth*.773,.95,frost)
                        B(s.trim,x+side*width*.5,depth*.59,z+1.109,.048,depth*.784,.054,dark)
                    B(s.trim,x,depth,z+1.118,width,.059,.044,dark)
                    s.stats['balconies']+=1
                    if f==5:B(s.trim,x,.892,z+2.959,width+.338,1.909,.209,grey)
                if porch and f==0:
                    B(s.trim,x,.596,z+2.862,cell*.811,1.271,.197,grey)
                    g=s.grade(*P(x,1.49,0.).xy)
                    B(s.trim,u+.214,.944,g+.581,.053,1.975,1.128,dark)
                    B(s.rail,x,1.962,g+.568,cell-.429,.05,1.082,frost)
                    B(s.trim,x,1.962,g+1.114,cell-.429,.058,.042,dark)
    # Local u axis along south side of the long north wing, d into
    # the court. This also matches the directly overhead photograph.
    _,P,B,R=s.edge(*ECHO[0][0][0][:2])
    B(s.roof,37.186,-8.161,top+2.008,6.061,5.121,4.358,pearl)
    B(s.roof,37.186,-8.161,top+4.223,6.222,5.278,.165,drip)
    B(s.roof,45.713,14.987,top+.066,9.226,21.541,.133,pave)
    B(s.roof,45.713,15.474,top+.164,6.251,10.731,.078,grass)
    for x in (41.222,50.193):
        B(s.roof,x,14.987,top+.684,.709,21.55,1.247,grey)
        for i in range(35):
            s.plant.crown(P(x,4.829+i*.59,top+1.272),(.382,.518,.315),s.rng.choice(s.ivy),s.rng,1)
    for d in (4.411,25.648):B(s.roof,45.711,d,top+.718,9.313,.559,1.266,grey)
    for x in (43.527,47.614):
        for d in (5.937,9.194):B(s.roof,x,d,top+1.559,.168,.185,2.892,white)
    for i in range(16):B(s.roof,45.581,5.811+i*.243,top+3.061,4.431,.111,.15,white)
    B(s.decor,45.581,7.584,top+.87,3.921,.712,.118,scarlet)
    for d in (6.849,8.319):
        B(s.decor,45.581,d,top+.572,3.921,.391,.105,orange)
        for x in (44.19,46.917):B(s.decor,x,d,top+.357,.128,.339,.422,dark)
    for x in (44.19,46.917):B(s.decor,x,7.584,top+.514,.128,.509,.648,dark)
    for i in range(4):
        x=43.536+i*1.36
        B(s.decor,x,23.666,top+.564,.65,.628,.117,cyan)
        B(s.decor,x,23.987,top+.876,.65,.072,.693,cyan)
        for dx in (-.227,.227):B(s.decor,x+dx,23.719,top+.334,.071,.541,.389,cyan)
    court(s,P,B,R,grass,scarlet)
    s.view('EchoEntry',611.729,-2162.595,(602.54,-2166.591,79.751),19)
    s.view('EchoCourt',*P(2.796,33.942,0.).xy,P(23.351,3.439,83.531),24)
    return s.complete()


def court(s,P,B,R,grass,scarlet):
    white,pearl,mortar,umber,coal,cast,drip,cedar,teak,pave,band=s.finishes
    blue=[s.paint('Play surface '+str(i),rgb,.817,.005) for i,rgb in enumerate(
        ((.043,.31,.503),(.027,.224,.411),(.021,.153,.283),(.016,.098,.184)))]
    def grade(u,d):return s.grade(*P(u,d,0.).xy)
    def tiles(u,v,start,end,n,m,turf=False):
        w=(v-u)/n
        for i in range(n):
            for j in range(m):
                pts=[]
                for a,b in ((0,0),(1,0),(1,1),(0,1)):
                    x=u+w*(i+a)+(.0 if turf else .004*(1-2*a))
                    y=start+(end-start)*(j+b)/m+(.0 if turf else .004*(1-2*b))
                    pts.append(P(x,y,grade(x,y)+.023))
                mat=grass if turf else s.rng.choice((mortar,pave,pave,band))
                s.path.add(pts,[(0,2,1),(0,3,2)],mat)
    tiles(3.177,5.659,2.183,23.754,4,34)
    tiles(-2.173,15.317,23.754,41.763,27,28)
    tiles(-21.125,3.177,2.183,21.188,36,29)
    tiles(5.659,15.317,2.183,23.754,15,32,True)
    for i in range(12):
        end=25.438-i*.821
        tiles(15.317,end,2.183+i*1.795,2.183+(i+1)*1.795,6,3,True)
    # Blue play surfacing follows the irregular south edge of the
    # existing court. Flush concentric colours are an approximation
    # of the soft dips in the site photo.
    bowls=((-15.1,24.616,4.433,2.676),(-16.209,29.27,2.242,3.826),
           (-11.53,28.848,1.112,1.473),(-7.367,25.659,1.792,1.422),(-6.427,29.703,2.987,2.766))
    for i in range(44):
        for j in range(36):
            x=-18.385+.368*i
            y=21.292+.368*j
            if y>32.241-min(0.,x+9.)*.157+(x+9.)*.215:continue
            radius=min(((x-u)/a)**2+((y-v)/b)**2 for u,v,a,b in bowls)
            key=blue[3 if radius<.211 else 2 if radius<.468 else 1 if radius<1. else 0]
            pts=[P(x+a,y+b,grade(x+a,y+b)+.03) for a,b in ((0.,0.),(.368,0.),(.368,.368),(0.,.368))]
            s.path.add(pts,[(0,2,1),(0,3,2)],key)
    def canopy(x,d,w,h,skew):
        z=grade(x,d)+3.421
        for dx in (-w*.5,w*.5):
            for v in (-h*.5,h*.5):
                xx=x+dx+skew*v
                g=grade(xx,d+v)
                B(s.decor,xx,d+v,(g+z)*.5-.041,.186,.182,z-g+.121,white)
                s.proxy('Garden canopy post',P(xx,d+v,(g+z)*.5),(.199,.193,z-g),R)
        for v in (-.5,.5):
            B(s.decor,x+skew*h*v,d+h*v,z,w+.241,.187,.302,white)
        for i in range(26):
            v=h*(i/25-.5)
            B(s.decor,x+skew*v,d+v,z+.099,w+.312,.123,.166,white)
        for dx in (-w*.5,w*.5):
            s.trim.stem(P(x+dx-skew*h*.5,d-h*.5,z),P(x+dx+skew*h*.5,d+h*.5,z),.151,.151,white,5)
    canopy(-12.167,8.948,5.556,10.588,0.)
    canopy(9.471,30.951,5.631,7.294,-.339)
    for u,v,d in ((-1.05,1.673,9.571),(-2.083,1.744,15.679),(16.771,19.415,8.15),
                  (16.71,19.414,12.516),(14.412,16.417,30.602),(-20.445,-17.762,10.613)):
        s.hedge(P,B,R,u,v,d,1.342,.621,.367)
        z=grade((u+v)*.5,d)
        for i in range(4):B(s.decor,(u+v)*.5,d-.594-.109*i,z+.465,v-u,.093,.081,teak)
    for u,d in ((-7.775,7.082),(-7.671,12.726),(7.897,28.429),(9.921,32.532)):
        z=grade(u,d)
        s.decor.stem(P(u,d,z+.681),P(u,d,z+.752),.467,.467,scarlet,16)
        s.decor.stem(P(u,d,z-.046),P(u,d,z+.688),.056,.056,scarlet,8)
        for i in range(3):
            a=2*pi*i/3
            x,y=u+.724*cos(a),d+.724*sin(a)
            g=grade(x,y)
            B(s.decor,x,y,g+.426,.391,.371,.041,scarlet)
            B(s.decor,x,y+.173,g+.694,.386,.039,.548,scarlet)
            for dx in (-.15,.15):
                for dy in (-.145,.145):
                    B(s.decor,x+dx,y+dy,g+.206,.027,.031,.441,scarlet)
