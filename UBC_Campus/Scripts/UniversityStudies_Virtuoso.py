"""Virtuoso · red balcony frames and Ross Drive arrival. Production pending testing."""
from UniversityStudies_House import House,SCANS
from UniversityStudies_HousingGIS import VIRT


def build(scene):
    from Maquette import Form
    s=House(scene,'Virtuoso','428 | Ross Drive · Virtuoso','VirtuosoMall','VBL10345',
            'UBC VIRT, 55, 4295, naturally:wood, BC Condos, R2697374')
    white,pearl,mortar,umber,coal,cast,drip,cedar,teak,pave,band=s.finishes
    red=s.paint('Cardinal lacquer',(.518,.019,.047),.394,.128)
    black=s.paint('Graphite guard',(.016,.019,.024),.336,.371)
    cream=s.paint('Buttercream panel',(.715,.653,.535),.696,.02)
    clay=[s.paint('Manganese brick '+str(i),rgb,.734,.023) for i,rgb in enumerate(
        ((.097,.083,.085),(.123,.109,.123),(.082,.069,.069)))]
    water=s.paint('Courtyard water',(.034,.061,.053),.122,.219)
    floor=75.994
    pitch=3.078
    top=floor+6*pitch
    s.volume('Ross Drive courtyard',VIRT[0],66.252,top,cream)
    # The large red frames span balconies at floors 2–5. The cedar
    # slab soffits and horizontal rails continue on unframed balconies.
    def balcony(P,B,u,v,z):
        c=(u+v)*.5
        w=v-u
        d=1.517
        B(s.wall,c,d*.5,z-.127,w,d,.249,cedar)
        B(s.trim,c,d,z-.041,w,.081,.073,black)
        for side in (-1.,1.):
            B(s.rail,c+w*.5*side,.817,z+.546,.017,1.316,.964,s.clear)
            B(s.trim,c+w*.5*side,.817,z+1.062,.036,1.379,.046,black)
        count=max(2,round(w/1.412))
        for k in range(count):
            B(s.rail,u+(k+.5)*w/count,d,z+.564,w/count-.021,.018,.938,s.clear)
        for k in range(count+1):
            B(s.trim,u+k*w/count,d,z+.529,.038,.049,1.128,black)
        for t in (.096,.205,.316,1.076):
            B(s.trim,c,d+.008,z+t,w,.043,.038,black)
        s.stats['balconies']+=1
    for r,j,L,P,B,R in s.fronts(VIRT[0]):
        c=L*.5
        B(s.roof,c,.315,top-.111,L+.154,1.476,.209,cedar)
        B(s.roof,c,1.039,top+.014,L+.167,.113,.137,coal)
        if L<.368:continue
        B(s.wall,c,.016,71.853,L,.058,8.167,cast)
        if L<2.728:continue
        n=max(1,round(L/4.398))
        if j==5:n=4
        span=L/n
        for k in range(n):
            u=k*span
            c=u+span*.5
            portal=j==5 and k==2
            cardinal=(j,k) in ((1,0),(5,n-1),(6,0),(6,n-2),(9,n-1),(10,0),(14,n-1),(25,n-1))
            dark=not cardinal and ((k+j)%4 in (1,2) or j==5)
            rail=cardinal or ((k+j)%4==0 and span>3.)
            B(s.wall,c,.047,floor+7.491,span,.129,15.601,clay[1] if dark else cream)
            if dark:
                if j in (5,6) and k<5:
                    s.brick(s.wall,P,u,u+span,.119,floor-.11,floor+15.281,clay)
                elif n==1:s.courses(P,span,.119,floor,floor+15.317,131,.011,cast)
            B(s.trim,c,.212,top-.344,.154,1.749,.223,teak)
            z=s.grade(*P(c,.361,0.).xy)
            if z<72.584:
                s.window(s.lights,B,c,.129,span*.604,max(72.12,z+.487),74.942,3,pearl)
            for f in range(6):
                low=floor+f*pitch
                active=rail and 0<f<5
                w=span*(.764 if active else .574)
                if f==0 and portal:
                    s.doors(P,B,L-5.421,3.14,black,floor)
                    s.lettering(s.decor,'3581',P(L-5.421,.274,floor+2.378),R,.616,pearl)
                    continue
                if f==0 and j==5 and k==3:continue
                lo=low+(.132 if active else .526)
                hi=low+2.588
                s.window(s.lights,B,c,.214,w,lo,hi,3 if w>2.944 else 2,
                         white if not dark else s.al,lo+.614)
                B(s.trim,c,.127,low+.039,span-.01,.053,.023,band if not dark else drip)
                if active:balcony(P,B,u+.146,u+span-.146,low)
            if cardinal:
                for side in (-1.,1.):
                    B(s.wall,c+side*(span*.5-.122),.941,floor+9.199,.318,1.512,12.895,red)
                for z in (floor+3.069,floor+15.127):
                    B(s.wall,c,.962,z,span+.064,1.554,.509,red)
            if L>14. and not portal:
                s.guard((s.trim,s.rail),P,B,u+.058,u+span-.058,.535,top+.013)
    # Broad flat cedar canopy carried on grouped timber and brick
    # posts. Pull the ground surface level across the local terrain dip.
    L,P,B,R=s.edge(VIRT[0][0][0][5],VIRT[0][0][0][6])
    x=L-5.421
    B(s.decor,x+1.951,.968,79.123,10.632,5.86,.611,s.grey)
    B(s.decor,x+1.951,.968,78.809,10.451,5.673,.106,cedar)
    for i in range(46):B(s.trim,x-3.183+i*.227,.968,78.743,.012,5.611,.025,teak)
    for u in (x-2.287,x+2.284,x+5.113):
        z=s.grade(*P(u,1.932,0.).xy)
        if u<x+4.:
            B(s.wall,u,1.932,(z+78.821)*.5,.593,.587,78.821-z,clay[0])
            s.brick(s.wall,P,u-.297,u+.297,2.232,z,78.795,clay)
        else:
            for a,b in ((-.16,0.),(.16,0.),(0.,.278)):
                B(s.wall,u+a,1.932+b,(z+78.822)*.5,.241,.24,78.822-z,cedar)
        B(s.decor,u,1.932,floor-.026,.692,.712,.19,pearl)
        s.proxy('Portal pier',P(u,1.932,(z+78.821)*.5),(.604,.585,78.821-z),R)
    terrace=Form()
    B(terrace,x,1.511,floor-1.163,3.768,3.196,2.334,pave)
    s.put('Entrance landing',terrace,True)
    B(s.decor,x-5.25,1.407,floor-.834,6.699,2.637,1.66,drip)
    B(s.decor,x-5.25,1.407,floor+.006,6.661,2.582,.042,water)
    for a,b,w in ((391.59,-2279.06,11.524),(382.012,-2307.162,9.976),(394.888,-2334.136,13.868)):
        s.roof.box((a,b,top+1.112),(w,5.937,2.227),pearl,R)
        s.roof.box((a,b,top+2.28),(w+.693,6.559,.174),cast,R)
    # Freestanding timber trellis and paired planter seat at the
    # inner bend. Keep the carried grade local to the bench.
    _,P,B,R=s.edge((401.123,-2304.541),(410.719,-2307.229))
    z=s.grade(*P(0.,0.,0.).xy)
    for u in (-2.836,0.,2.836):
        B(s.decor,u,0.,z+1.572,.224,.281,3.482,cedar)
        B(s.decor,u,0.,z+.006,.433,.457,.527,white)
        s.proxy('Trellis post',P(u,0.,z+1.556),(.251,.268,3.314),R)
    for i in range(9):B(s.decor,0.,-.418+.164*i,z+3.229,6.559,.049,.122,black)
    for side in (-1.,1.):
        for i in range(6):B(s.decor,side*1.416,.136+i*.079,z+.47,2.577,.068,.09,teak)
    s.hedge(P,B,R,-3.401,3.401,-.866,1.091,.688,.354)
    s.view('VirtuosoEntry',374.637,-2261.873,(384.741,-2268.471,80.914),20)
    s.view('VirtuosoCourt',409.745,-2309.133,(390.51,-2292.717,81.214),25)
    return s.complete()
