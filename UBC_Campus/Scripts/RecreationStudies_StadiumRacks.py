"""STAD VBL10214. East plaza hoops on the fieldstone side of route 490."""
from math import pi, tau, cos, sin
from mathutils import Vector
from RecreationStudies_Additions import Addition
from RecreationStudies_Fabric import Form, Run, scan_table
from RecreationStudies_Stadium import xy


MODULE='StadiumRacks'
VIEWS=('StadiumCycles','StadiumApron')
SCANS=scan_table('Stadium cycles')


def finishes(s):
    s.zinc=[s.basic('Galvanised tube '+str(i),(.407*t,.421*t,.414*t),.39,.615)
            for i,t in enumerate((.908,1.,.974,.944,1.049))]
    s.shoe=s.basic('Cold rolled foot',(.186,.178,.156),.479,.591)
    s.steel=s.basic('Worn zinc',(.215,.221,.215),.507,.532)
    s.grey=s.basic('Granite grey sleeve',(.159,.161,.157),.458,.47)
    s.seal=s.basic('Foot isolation pad',(.029,.025,.021),.838)
    s.enamel=[s.basic('Frame enamel '+str(i),rgb,.276,.402) for i,rgb in enumerate((
        (.085,.144,.171),(.252,.051,.022),(.037,.037,.032),(.435,.462,.452),
        (.067,.124,.089),(.036,.059,.101)))]
    s.rubber=s.basic('Tyre casing',(.013,.011,.009),.831)
    s.trimline=s.basic('Tyre bead',(.061,.057,.049),.774)
    s.grip=s.basic('Rubber grips',(.025,.021,.017),.571)


def sweep(f,rings,k):
    n=len(rings[0])
    faces=[(a*n+j,a*n+(j+1)%n,(a+1)*n+(j+1)%n,(a+1)*n+j)
           for a in range(len(rings)-1) for j in range(n)]
    f.add([p for ring in rings for p in ring],faces,k)


def invert_u(s,w,u,base,tint):
    # Single constant-diameter swept pipe from one weld to the other.
    # Keep the outside of the bend continuous through the crown.
    r=.314
    height=max(base)+.537
    tube=s.loops
    def section(a,h):
        return [w.p(-(r+.026*sin(t))*cos(a),u+.026*cos(t),
                    h+(r+.026*sin(t))*sin(a)) for t in (tau*j/16 for j in range(16))]
    rings=[section(0,base[0]+.029)]
    rings.extend(section(pi*i/24,height) for i in range(25))
    rings.append(section(pi,base[1]+.029))
    sweep(tube,rings,tint)
    for d,z in zip((-r,r),base):
        for a,b,sa,sb,k in ((.028,.037,.046,.044,s.shoe),(.037,.045,.043,.032,s.steel),
                             (.045,.054,.032,.026,tint)):
            s.feet.stem(w.p(d,u,z+a),w.p(d,u,z+b),sa,sb,k,14)
    tube.stem(w.p(-.314,u,height-.222),w.p(.314,u,height-.222),.016,.016,s.al,12)
    # Sparse, short scrapes on the tubular profile at lock height.
    for i in range(s.rng.randint(2,5)):
        d=s.rng.choice((-r,r))
        a=s.rng.uniform(0,tau)
        z=height-s.rng.uniform(.032,.287)
        h=s.rng.uniform(.007,.034)
        p=[w.p(d+.0266*cos(t),u+.0266*sin(t),z+b) for t,b in
           ((a,0),(a+.18,.002),(a+.24,h),(a+.037,h*.64))]
        s.scuffs.add(p,[(0,1,2),(0,2,3)],s.steel)
    s.stats['hoops']+=1


def post(s,w,u):
    # Round dark grey stanchions terminating the cycle parking.
    h=s.ground(*w.p(0,u,0).xy)
    for a,b,r,t,k in ((-.029,.03,.136,.136,s.seal),(.03,.047,.132,.122,s.shoe),
                      (.047,.894,.107,.107,s.grey),(.894,.908,.108,.108,s.dark),
                      (.908,.93,.107,.096,s.grey),(.93,.941,.096,.023,s.steel)):
        s.feet.stem(w.p(0,u,h+a),w.p(0,u,h+b),r,t,k,20)
    s.solid('Grey post',w.p(0,u,h+.46),(.213,.213,.953),w.r)
    s.stats['posts']+=1


def rails(s,w,count):
    # Two shallow feet under each rack follow the pavement separately.
    offset=.282
    du=(w.length-2*offset)/(count-1)
    centres=[offset+j*du for j in range(count)]
    feet=[]
    for d in (-.314,.314):
        def level(u):
            return s.ground(*w.p(d,u,0).xy)+.002
        feet.append([level(u) for u in centres])
        for u in (.078,centres[count//2]-.146,w.length-.078):
            z=level(u)
            for a,b,r,k,n in ((.029,.034,.024,s.steel,12),(.034,.049,.015,s.rail,6),
                              (.049,.052,.008,s.al,10)):
                s.feet.stem(w.p(d,u,z+a),w.p(d,u,z+b),r,r,k,n)
            s.stats['anchors']+=1
        cuts=[.003,*centres,w.length-.003]
        for a,b in zip(cuts,cuts[1:]):
            for dx,dz,width,h,k in ((0,.004,.117,.027,s.shoe),(0,.022,.108,.016,s.al),
                                    (.048,.029,.011,.009,s.zinc[2]),
                                    (-.048,.029,.011,.009,s.zinc[2])):
                def profile(u):
                    z=level(u)
                    return [w.p(d+dx+side*width*.5,u,z+dz+top*h*.5)
                            for side,top in ((-1,-1),(-1,1),(1,1),(1,-1))]
                sweep(s.feet,[profile(a),profile(b)],k)
    for i,u in enumerate(centres):
        base=[f[i] for f in feet]
        invert_u(s,w,u,base,s.rng.choice(s.zinc))
        # The contact blocks the thin upright, leaving gaps between hoops.
        s.solid('Loop',w.p(0,u,min(base)+.431),(.682,.059,.878+abs(base[0]-base[1])),w.r)
    return centres


def bicycle(s,w,u,finish,reverse=False,low=False):
    # A slight lean towards the adjacent hoop. Front and rear hubs read
    # the terrain separately so both tyres meet the surface on the bend.
    f=s.cycles
    side=-1 if reverse else 1
    tyre=.023 if low else .018
    radius=.327+tyre
    half=.515
    u+=.162
    def ground(d):
        return s.ground(*w.p(d*side,u,0.).xy)
    a,b=ground(-half),ground(half)
    def p(d,z,c=0):
        return w.p(d*side,u+c*side-.085*z,
                   (a+b)*.5+(b-a)*d/(2*half)+z)
    def rod(start,end,r,k,n=8):
        f.stem(p(*start),p(*end),r,r,k,n)
    color=s.enamel[finish]
    for x in (-half,half):
        # Polygon rings carry the inner aluminium rim and black tyre.
        for r0,width,mat in ((.327,tyre,s.rubber),(.303,.012,s.al),(.312,.006,s.trimline)):
            rings=[]
            for i in range(33):
                ang=tau*i/32
                rings.append([p(x+(r0+width*cos(t))*cos(ang),
                                radius+(r0+width*cos(t))*sin(ang),width*sin(t))
                              for t in (tau*j/8 for j in range(8))])
            sweep(f,rings,mat)
        rod((x,radius,-.064),(x,radius,.064),.022,s.steel,12)
        for i in range(20):
            t=tau*i/20
            h=.044 if i%2 else -.044
            rod((x+.013*cos(t+1),radius+.013*sin(t+1),h),
                (x+.298*cos(t),radius+.298*sin(t)),.0018,s.rail,4)
    bottom=(-.091,.304)
    seat=(-.213,.734 if low else .803)
    fork=(.388,.713)
    head=(.361,.84)
    saddle=(-.242,.931 if low else 1.003)
    rod(bottom,seat,.019,color)
    rod(bottom,fork,.024,color,10)
    rod(fork,head,.023,color,10)
    rod((-.135,.452) if low else seat,head,.014 if low else .017,color)
    for c in (-.054,.054):
        rear=(-half,radius,c)
        rod(rear,seat,.01,color)
        rod(rear,bottom,.011,color)
        rod(fork,(.452,.51,c),.015,s.dark)
        rod((.452,.51,c),(half,radius,c),.012,s.dark)
        rod(rear,(-half,radius,c*1.44),.009,s.rail)
    rod(head,(.328,.959),.015,s.al)
    rod((.328,.956),(.431,.968),.014,s.rail)
    rod((.431,.968,-.159),(.431,.968,.159),.012,s.rail)
    for c in (-1,1):
        rod((.431,.968,.146*c),(.38,.998,.293*c),.013,s.steel)
        rod((.412,.977,.202*c),(.38,.998,.303*c),.019,s.grip,10)
        rod((.416,.98,.171*c),(.475,.947,.237*c),.005,s.al)
    rod(seat,saddle,.014,s.rail)
    # A tapered saddle with rounded shoulders and narrow nose.
    rings=[]
    for dx,r,h,z in ((-.101,.036,.008,.039),(-.081,.076,.026,.034),
                     (-.025,.071,.027,.028),(.052,.032,.019,.025),(.139,.014,.012,.028)):
        rings.append([p(saddle[0]+dx,saddle[1]+z+h*sin(t),r*cos(t))
                      for t in (tau*j/12 for j in range(12))])
    sweep(f,rings,s.grip)
    f.add(rings[0],[tuple(reversed(range(12)))],s.grip)
    f.add(rings[-1],[tuple(range(12))],s.grip)
    rod((-.091,.304,-.067),(-.091,.304,.067),.021,s.dark)
    rod((-.091,.304,.045),(-.091,.304,.057),.094,s.dark,20)
    for k in (-1,1):
        crank=(-.091+.087*k,.304+.138*k,.074*k)
        rod((-.091,.304,.057*k),crank,.013,s.rail)
        rod(crank,(crank[0],crank[1],.162*k),.012,s.dark)
        f.box(p(crank[0],crank[1],.127*k),(.069,.089,.023),s.grip,w.r)
        rod((-.091,.304+.088*k,.052),(-half,radius+.025*k,.058),.004,s.steel,6)
    # Narrow cable loop around the seat stay and nearest parked stand.
    cable=[(-.31,.525,-side*.149),(-.364,.541,-side*.131),(-.363,.595,side*.039),
           (-.258,.619,side*.044),(-.241,.586,-side*.107),(-.31,.525,-side*.149)]
    for c,d in zip(cable,cable[1:]):
        rod(c,d,.008,s.grip,6)
    s.solid('Parked cycle',p(0,.476),(1.754,.187,1.022),w.r)
    s.stats['bicycles']+=1


def marker(s):
    # Along the narrow strip east of path 490 and west of bed 631.
    w=Run((-59.072,-1515.024),(-59.846,-1514.077))
    u=w.length/2
    z=s.ground(*w.p(0,u,0).xy)
    amber=s.basic('Orange parking strip',(.754,.241,.023),.516)
    s.feet.stem(w.p(0,u,z-.085),w.p(0,u,z+2.493),.031,.031,s.al,12)
    for a,b,r,k in ((-.014,.016,.103,s.shoe),(.016,.029,.082,s.steel),
                    (.029,.057,.042,s.rail)):
        s.feet.stem(w.p(0,u,z+a),w.p(0,u,z+b),r,r,k,12)
    for h in (1.923,2.146,2.413):
        w.box(s.feet,.022,u,z+h,.046,.287,.041,s.steel)
        s.feet.stem(w.p(0,u,z+h-.014),w.p(0,u,z+h+.014),.041,.041,s.rail,12)
    for a,b in ((1.778,2.028),(2.044,2.502)):
        w.box(s.feet,.052,u,z+(a+b)/2,.021,.402,b-a,s.rail)
        w.box(s.feet,.064,u,z+(a+b)/2,.006,.387,b-a-.012,s.white)
        for sign in (-1,1):
            for h in (a+.02,b-.02):
                s.feet.stem(w.p(.061,u+sign*.167,z+h),w.p(.074,u+sign*.167,z+h),
                            .008,.008,s.rail,8)
    w.box(s.feet,.069,u,z+2.414,.006,.368,.139,s.blue)
    w.box(s.feet,.069,u,z+1.908,.006,.364,.195,amber)
    for h,width,body,k in ((2.42,.317,'RESERVED',s.white),(2.235,.283,'24 Hours',s.dark),
                           (1.95,.303,'Pick Up / Drop Off',s.dark),
                           (1.859,.327,'15 Minutes Maximum',s.dark)):
        s.sign(w,u,z+h,.076,width,body,k)
    w.box(s.feet,.074,u,z+2.129,.006,.196,.014,s.dark)
    s.feet.add([w.p(.079,u+x,z+h) for x,h in ((.087,2.096),(.134,2.129),(.087,2.162))],
               [(0,1,2)],s.dark)
    s.solid('Parking post',w.p(0,u,z+1.223),(.068,.068,2.508),w.r)


def build(scene):
    s=Addition(scene,'Stadium cycles','VBL10214',637,'Thunderbird Stadium · Upper plaza racks',
               MODULE,'STAD, path 490 and hardscape 358. August 2024 north arrival and UNA front.',
               (-61.914,-1519.736,87.228))
    s.stats.update(hoops=0,posts=0,bicycles=0,anchors=0,parking_signs=1)
    s.loops,s.feet,s.scuffs,s.cycles=(Form() for _ in range(4))
    finishes(s)
    # Chords follow the same registered crescent as StadiumMall. The door
    # and existing zebra are farther south near -1545.7 m.
    runs=(Run(xy(34.575,.122),xy(34.575,.186)),
          Run(xy(34.64,.199),xy(34.64,.263)))
    south,north=runs
    post(s,south,-.672)
    post(s,south,south.length+.898)
    post(s,north,north.length+.658)
    for i,w in enumerate(runs):
        stations=rails(s,w,10)
        for j,paint in (((4,2),(8,3)) if i==0 else ((4,0),(5,4),(8,1))):
            bicycle(s,w,stations[j],paint,reverse=paint%2==0,low=paint in (1,4))
    marker(s)
    s.put(s.loops,'Bent silver hoops and ties')
    s.put(s.feet,'Rail anchors, posts and sign fittings')
    s.put(s.scuffs,'Rubbed pipe finish')
    s.put(s.cycles,'Parked bicycles')
    s.eye('StadiumCycles',-58.282,-1531.316,(-60.997,-1525.358,s.ground(-60.997,-1525.358)+.736),25.597)
    s.eye('StadiumApron',-61.325,-1510.623,(-62.654,-1517.873,s.ground(-62.654,-1517.873)+.861),24.459)
    return s.finish()

