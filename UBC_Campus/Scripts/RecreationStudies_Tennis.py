"""UBC Tennis Centre, outdoor court and separate Tennis Bubble.

Both parts of VBL10090 belong to a single inventory object. All geometry is
above grade in the Garden frame. The two enclosed halls remain sealed.
"""
from math import ceil, cos, pi, sin
from mathutils import Vector
from RecreationStudies_Fabric import Form, Run, Site, scan_table

MODULE = 'TennisMall'
VIEWS = ('TennisWest','TennisCourt')
SCANS = scan_table('TENN')


def build(scene):
    s = Site(scene,'TENN','VBL10090',135,'Thunderbird · UBC Tennis Centre',MODULE,
             'UBCV VBL10090 and landscape_hard 967, SHAPE exterior 02 08 09 21, Permasteel exterior, UBC Rec 2')
    # Ring coordinates are taken from the multipart footprint. The ridge
    # datum is the inherited blockout maximum, the approaches use the TIN.
    A,B,C,D,E,F,G,H = [(233.395,-1171.088),(233.377,-1145.308),
                       (159.521,-1145.364),(159.489,-1102.814),
                       (233.431,-1102.758),(233.425,-1093.86),
                       (289.374,-1093.817),(289.432,-1171.045)]
    s.stats.update(standing_seams=0,weathering_strips=0,hoops=0,net_threads=0)
    iron = s.basic('Galvanized reveal',(.103,.123,.137),.396,.644)
    carbon = s.basic('Charcoal plinth',(.022,.021,.024),.449,.351)
    sky = s.basic('Channel glass',(.217,.264,.292),.227,.391)
    panel = s.basic('Aluminium siding',(.362,.389,.397),.391,.497)
    rust = [s.basic('Weathering steel '+str(i),(.291*v,.079*v,.032*v),.553,.193)
            for i,v in enumerate((.667,.819,.958,1.,1.083,1.263))]
    white,al,black = s.white,s.al,s.black
    soft, steel, panels, glazing, seam = (Form() for _ in range(5))
    # The UBC structure layer distinguishes the lower detached hall.
    top = 109.400
    s.stats.update(roof_peak_m=top,bubble_roof_peak_m=108.260)
    low = min(s.ground(*p) for p in (A,B,C,D,E,F,G,H))-1.124
    north_grade = s.ground(241.832,-1095.859)+.08
    south_grade = s.ground(235.984,-1154.462)+.081
    eave = min(top-3.068,north_grade+6.337)
    s.stats.update(entry_level_m=round(north_grade,3),rear_level_m=round(south_grade,3))

    def cover(a,b,c,d):
        """Shed panel spanning a long slope between the eave and ridge."""
        a,b,c,d = [Vector(v) for v in (a,b,c,d)]
        n = ceil((a-b).length/.579)
        if (b-a).cross(c-a).z<0.:
            a,b,c,d = b,a,d,c
        panels.add([a,b,d,c],[(0,1,2,3)],panel)
        for i in range(n+1):
            p,q = a.lerp(b,i/n),c.lerp(d,i/n)
            s.beam(p,q,.069,.099,iron,seam)
            s.stats['standing_seams'] += 1
        s.beam(a,b,.377,.329,iron,steel)
        s.beam(c,d,.283,.252,al,steel)

    def rib(w,h,start=low):
        s.wall(w,start,h,panel)
        n = ceil(w.length/.493)
        for i in range(n):
            u = i*w.length/n
            w.box(seam,.056,u,(h+start)/2,.069,.096,h-start,s.pearl)
            w.box(seam,.089,u,(h+start)/2,.041,.056,h-start,al)
        for j in range(1,ceil(w.length/9.8)):
            w.box(steel,.132,j*9.8,(h+start)/2,.209,.151,h-start,iron)
        w.box(steel,.061,w.length/2,h-.067,.288,w.length+.11,.207,iron)
        s.stats['standing_seams'] += n

    def gable(w,crest,left,right,bottom,translucent=None):
        """Asymmetric, diagonally cut weathering-steel cladding."""
        def height(t):
            if t<crest:
                return left+(top-left)*t/crest
            return top+(right-top)*(t-crest)/(w.length-crest)
        for u,v in ((0.,crest),(crest,w.length)):
            s.beam(w.p(.261,u,height(u)-.143),w.p(.261,v,height(v)-.143),.391,.367,iron,steel)
            n = ceil((v-u)/.167)
            for j in range(n):
                a,b = u+(v-u)*j/n,u+(v-u)*(j+1)/n
                za,zb = height(a)-.153,height(b)-.153
                l,r = bottom(a),bottom(b)
                k = s.rng.choice(rust)
                clear = translucent and translucent[0]<=a<=translucent[1]
                if clear:
                    k = sky
                panels.add([w.p(.121,a,l),w.p(.121,b,r),w.p(.121,b,zb),w.p(.121,a,za)],
                           [(0,1,2,3)],k)
                s.stats['weathering_strips'] += 1
                if j%6==0 or clear:
                    w.box(seam,.136,a,(l+za)/2,.037,.028,za-l,s.al if clear else iron)
                if j%2==0:
                    t = s.rng.uniform(.113,.731)
                    h = s.rng.uniform(.121,.221)
                    w.box(seam,.125,a+.039,l+t*(za-l),.008,.018,h,rust[1] if not clear else panel)
                for t in (.337,.677):
                    s.beam(w.p(.128,a,l+t*(za-l)),w.p(.128,b,r+t*(zb-r)),.011,.013,iron,seam)
            s.beam(w.p(.249,u,bottom(u)),w.p(.249,v,bottom(v)),.343,.291,iron,steel)
        for u in (0.,w.length):
            w.box(steel,.217,u,(height(u)+bottom(u))/2,.386,.344,height(u)-bottom(u),al)

    def vent(w,u,z,width,h):
        w.box(steel,.177,u,z,.174,width,h,black)
        n = ceil(h/.103)
        for i in range(n):
            w.box(steel,.304,u,z-h/2+(i+.5)*h/n,.179,width-.037,.048,iron)
        for side in (-1,1):
            w.box(steel,.314,u+side*width/2,z,.189,.095,h+.072,al)

    # The two halls meet at right angles. The larger north gable lifts
    # at its west end above the glass entrance, with the lobby behind.
    rn,rs = Run(G,F),Run(A,H)
    ridge_x = 268.713
    cover((*F,eave),(*A,eave),(ridge_x,F[1],top),(ridge_x,A[1],top))
    cover((*G,eave+.613),(*H,eave+.613),(ridge_x,G[1],top),(ridge_x,H[1],top))
    east = Run(H,G)
    rib(east,eave+.623)
    s.window(east,38.618,75.357,north_grade+.342,north_grade+3.859,19,
             (north_grade+2.669,),d=.252,tone=carbon)
    s.sign(east,56.834,north_grade+1.917,.387,30.627,'UBC TENNIS CENTRE',s.pearl)
    for i in range(8):
        x = 250.918+4.91*i
        s.trim.box((x,-1093.819,north_grade+2.191),(.028,.232,5.277),iron)
    extent = rn.length
    def corner_cut(u):
        return north_grade-.026+max(0.,u-extent+16.4)*.258
    s.wall(rn.interval(0,extent-14.073),low,eave+.647,carbon)
    s.shell.add([rn.p(.007,u,z) for u,z in (
        (0,eave+.441),(extent,eave-.141),(extent,corner_cut(extent)+.073),
        (G[0]-ridge_x,corner_cut(G[0]-ridge_x)+.073),(G[0]-ridge_x,top-.12))],
        [(0,3,4),(3,2,1),(3,1,4)],iron)
    gable(rn,G[0]-ridge_x,eave+.613,eave,corner_cut)
    vent(rn,39.742,north_grade+5.579,3.558,2.661)
    rear_wall = Run((233.373,-1154.462),(249.072,-1154.462))
    s.wall(rear_wall,low,eave,carbon)
    s.door(rear_wall,(235.984,-1154.462),south_grade,3)
    s.window(rear_wall,4.57,14.89,south_grade+.166,south_grade+3.912,7,(south_grade+2.53,))
    s.wall(rs.interval(15.699,rs.length),low,eave+.634,carbon)
    s.wall(Run((249.079,-1154.462),(249.079,-1171.084)),low,eave,carbon)
    gable(rs,ridge_x-A[0],eave,eave+.613,
          lambda u:south_grade+.11+max(0.,15.681-u)*.244,(39.497,54.847))
    # An overhang shelters the rear lobby. The western notch is open.
    s.shell.box((241.127,-1162.749,south_grade+4.145),(15.49,16.732,.222),panel)
    s.shell.box((241.127,-1162.749,(eave+south_grade+4.273)/2),
                (15.49,16.732,max(.146,eave-south_grade-4.273)),iron)
    s.strip((236.074,-1154.594,south_grade),(236.074,-1160.911,s.ground(236.074,-1160.911)+.037),
            4.517,seams=5)
    # Upper translucent channels at East Mall and the long side sign.
    wr = -1124.106
    cover((*C,eave),(*B,eave),(C[0],wr,top),(B[0],wr,top))
    cover((*D,eave),(*E,eave),(D[0],wr,top),(E[0],wr,top))
    rib(Run(C,B),eave)
    side = Run(D,C)
    s.wall(side,low,eave,carbon)
    gable(side,D[1]-wr,eave,eave,lambda u:north_grade+3.99-u*.046,(.731,19.937))
    vent(side,36.74,north_grade+4.683,2.029,1.448)
    s.window(side,3.46,5.109,north_grade+2.36,north_grade+3.161,1,d=.186,sill=False)
    for i in range(12):
        u = 1.752+3.207*i
        side.box(steel,.06,u,north_grade+1.139,.112,.025,3.084,iron)
    nw = Run(E,D)
    rib(nw,eave)
    sign = Run((233.296,-1101.977),(159.637,-1102.025))
    sign.box(s.trim,0,sign.length/2,north_grade+2.992,2.814,sign.length,.182,iron)
    sign.box(s.trim,.104,sign.length/2,north_grade+2.941,2.932,sign.length,.085,al)
    for i in range(13):
        u = .528+i*6.034
        h = s.ground(*sign.p(1.174,u,0).xy)
        sign.box(s.trim,1.174,u,(north_grade+3.021+h)/2,.135,.127,north_grade+3.187-h,iron)
        s.solid('Canopy post',sign.p(1.174,u,(north_grade+3.021+h)/2),
                (.143,.146,north_grade+3.187-h),sign.r)
    s.sign(nw,34.686,north_grade+1.583,.171,41.882,'UBC TENNIS CENTRE',carbon)
    # Three recessed principal leaves and a fixed sidelight on the north.
    main = Run((247.534,-1095.859),(233.423,-1095.859))
    s.wall(main,low,eave,carbon)
    s.door(main,(241.832,-1095.859),north_grade,3)
    s.window(main,.273,4.014,north_grade+.105,north_grade+2.407,3,sill=False)
    s.window(main,7.391,9.698,north_grade+.105,north_grade+2.407,2,sill=False)
    s.window(main,.293,9.716,north_grade+2.493,north_grade+4.145,7,(north_grade+3.275,),sill=False)
    s.sign(main,11.484,north_grade+2.957,.111,1.317,'6160',white)
    s.wall(Run((233.421,-1095.865),(233.421,-1102.761)),low,eave,iron)
    for i in range(25):
        u,v = 41.868+i*.571,41.868+(i+1)*.571
        z0,z1 = corner_cut(u)-.179,corner_cut(v)-.179
        first = rn.p(.102,u,z0)
        s.beam(first,rn.p(-2.032,u,z0),.033,.038,iron,seam)
        glazing.add([first,rn.p(.102,v,z1),rn.p(-2.032,v,z1),rn.p(-2.032,u,z0)],
                    [(0,1,2,3)],s.pearl)
    # Walk 473 and the photographed cycle stand bordering the entrance.
    for j in range(4):
        x = 235.271+2.141*j
        s.strip((x,-1090.165,s.ground(x,-1090.165)+.034),(x,-1095.907,north_grade),
                2.134,seams=4)
    for j in range(6):
        x = 246.491+j*.719
        y = -1090.905
        z = s.ground(x,y)
        for dy in (-.389,.389):
            s.line((x,y+dy,z-.088),(x,y+dy,z+.707),.028,iron)
        for i in range(8):
            a,b = i*pi/8,(i+1)*pi/8
            s.line((x,y+.389*cos(a),z+.707+.169*sin(a)),
                   (x,y+.389*cos(b),z+.707+.169*sin(b)),.028,iron)
        s.stats['hoops'] += 1
    s.solid('Cycle hoops',(248.355,-1090.905,s.ground(248.355,-1090.905)+.436),(3.77,.824,.871))
    # The second UBC building polygon covers the courts opposite Osborne.
    bubble(s,soft,panels,steel,seam)
    outside(s)
    s.put(steel,'Entrance soffits and louvres')
    s.put(seam,'Standing seams and panel joints')
    s.put(panels,'Sloping roofs and gable screens')
    s.put(glazing,'Entrance lining')
    s.put(soft,'Bubble skin')
    s.eye('TennisWest',136.447,-1106.252,(159.609,-1120.362,north_grade+5.619),22.8)
    s.eye('TennisCourt',230.261,-1086.734,(243.324,-1095.724,north_grade+3.44),19.6)
    return s.finish()


def outside(s):
    """Outdoor west court. The white rectangle is UBC hardscape 967."""
    play = s.basic('Acrylic blue',(.021,.129,.283),.834)
    runout = s.basic('Acrylic apron',(.031,.165,.319),.792)
    net = s.basic('Net thread',(.008,.016,.022),.683)
    surf,marks,posts = Form(),Form(),Form()
    left,right,south,north = 145.843,156.793,-1145.976,-1122.173
    x,y = (left+right)/2,(south+north)/2
    def p(x,y,h=0.):
        return x,y,s.ground(x,y)+.036+h
    def tape(a,b):
        n = ceil((Vector(b)-Vector(a)).length/.573)
        for i in range(n):
            u = Vector(a).lerp(Vector(b),i/n)
            v = Vector(a).lerp(Vector(b),(i+1)/n)
            s.beam(p(*u,.006),p(*v,.006),.052,.014,s.white,marks)
    xs = (143.211,left,right,159.307)
    ys = (-1152.74,south,north,-1116.051)
    for i,(lo,hi) in enumerate(zip(xs,xs[1:])):
        for j,(a,b) in enumerate(zip(ys,ys[1:])):
            m,n = ceil((hi-lo)/.47),ceil((b-a)/.47)
            for k in range(m):
                u,v = lo+(hi-lo)*k/m,lo+(hi-lo)*(k+1)/m
                for t in range(n):
                    r,q = a+(b-a)*t/n,a+(b-a)*(t+1)/n
                    surf.add([p(u,r),p(v,r),p(v,q),p(u,q)],[(0,1,2),(0,2,3)],play if i==j==1 else runout)
    for q in (left,left+1.373,right-1.373,right):
        tape((q,south),(q,north))
    for h in (south,north):
        tape((left,h),(right,h))
    for h in (y-6.397,y+6.397):
        tape((left+1.373,h),(right-1.373,h))
    tape((x,y-6.397),(x,y+6.397))
    for q in (left-.828,right+.828):
        posts.stem(p(q,y,-.061),p(q,y,1.129),.052,.044,net,12)
    for i in range(151):
        q = x+(i-75)*.084
        h = .914+.155*((q-x)/6.3)**2
        posts.box(p(q,y,h/2),(.005,.007,h),net)
        if i:
            s.beam(prev,p(q,y,h),.031,.054,s.white,posts)
        prev = p(q,y,h)
        s.stats['net_threads'] += 1
    for i in range(13):
        posts.box(p(x,y,.045+.067*i),(12.642,.008,.006),net)
    s.solid('Practice net',p(x,y,.512),(12.662,.117,1.059))
    for a,b in (((143.214,-1116.034),(143.214,-1152.696)),
                ((143.214,-1152.696),(159.322,-1152.696)),
                ((159.322,-1116.034),(145.241,-1116.034))):
        w = Run(a,b)
        n = ceil(w.length/3.074)
        for j in range(n+1):
            u = w.length*j/n
            g = s.ground(*w.p(0,u,0).xy)
            w.box(posts,0,u,g+1.914,.078,.078,3.884,net)
            if j:
                mid = u-w.length/n/2
                for k in range(21):
                    w.box(posts,.036,mid,g+.123+k*.181,.009,w.length/n,.01,net)
                for k in range(19):
                    w.box(posts,.036,u-(k+.5)*w.length/n/19,g+1.955,.009,.009,3.743,net)
                s.solid('Court fence',w.p(0,mid,g+1.914),(.098,w.length/n,3.884),w.r)
    s.put(surf,'Outdoor court surface')
    s.put(marks,'Court markings')
    s.put(posts,'Fence and net')


def bubble(s,skin,panels,steel,seam):
    """Detached block beside Osborne. The north and south gables follow
    the court enclosure. Entrance faces the short east-west access walk."""
    nw,sw,se,ne = (143.924,-1007.434),(143.892,-1074.247),(178.731,-1074.201),(178.643,-1007.304)
    low = min(s.ground(*p) for p in (nw,sw,se,ne))-1.287
    g = s.ground(179.214,-1015.70)+.062
    peak,foot = 108.260,98.515
    silver = s.basic('Pale court membrane',(.528,.562,.567),.737,.013)
    chalk = s.basic('Taped join',(.331,.389,.422),.594,.091)
    blue = s.basic('Blue base',(.064,.173,.232),.813,.077)
    walls = [Run(a,b) for a,b in ((nw,sw),(sw,se),(se,ne),(ne,nw))]
    for i,w in enumerate(walls):
        s.wall(w,low,foot,blue if i%2 else silver)
        w.box(steel,.041,w.length/2,95.116,.193,w.length,.868,s.stone)
        w.box(steel,.041,w.length/2,95.977,.124,w.length,.863,blue)
        for j in range(ceil(w.length/2.775)):
            w.box(seam,.067,j*2.775,(low+foot)/2,.098,.072,foot-low,chalk)
    ns = 24
    # Cross sections meet along the long court axis. Keep each fold as a
    # narrow physical seam so it remains visible at the north lawn.
    def profile(v,t):
        angle = t*pi
        a,b = Vector(nw).lerp(Vector(sw),v),Vector(ne).lerp(Vector(se),v)
        return Vector((*a.lerp(b,.5-.5*cos(angle)),foot+(peak-foot)*sin(angle)))
    for j in range(ns+1):
        v = j/ns
        row = [profile(v,i/40) for i in range(41)]
        for i in range(40):
            a,b = row[i],row[i+1]
            s.beam(a,b,.047,.038,chalk,seam)
            if j:
                skin.add((prev[i],prev[i+1],b,a),[(0,3,2,1)],silver)
            if j in (0,ns):
                p,q = Vector((a.x,a.y,foot)),Vector((b.x,b.y,foot))
                face = (0,1,2,3) if j else (3,2,1,0)
                if i==0:
                    face = (0,1,2) if j else (2,1,0)
                elif i==39:
                    face = (0,1,3) if j else (3,1,0)
                skin.add((p,q,b,a),[face],blue)
                if i%2 and a.z>foot+.15:
                    s.beam(p,a,.049,.076,chalk,seam)
        prev = row
    end = walls[1]
    end.box(panels,.146,17.446,106.517,.278,2.983,1.121,s.pearl)
    end.box(steel,.746,15.329,96.388,1.554,4.207,2.154,s.al)
    end.box(steel,1.546,15.329,96.423,.116,3.944,1.823,s.dark)
    for i in range(17):
        end.box(steel,1.623,15.329,95.621+i*.102,.179,3.927,.047,s.pearl)
    end.box(steel,.612,19.476,96.006,1.374,2.731,1.695,blue)
    s.solid('Ventilation housing',end.p(.773,16.931,96.189),(1.612,7.709,2.362),end.r)
    entry = Run((179.211,-1017.477),(179.211,-1013.874))
    s.wall(entry,95.116,g+2.781,s.dark)
    s.door(entry,(179.211,-1015.7),g,2)
    for y in (-1017.471,-1013.884):
        panels.box((178.899,y,g+1.362),(.661,.111,2.841),s.al)
    steel.box((179.105,-1015.704,g+2.768),(1.421,3.827,.172),s.dark)
    s.strip((179.249,-1015.7,g),(185.664,-1015.7,s.ground(185.664,-1015.7)+.029),2.317,seams=5)
