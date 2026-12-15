"""Buchanan C, D and E court elevations. Pending user testing."""
from math import pi, sin, cos, atan2, hypot

from NorthArts_Architecture import assembly, surfaces

from NorthArts_Detail import glass_canopy, lettering, out

MODULE = "BuchananCourt"
VIEWS = ("BuchananCourtNorth","BuchananCourtEast",)
UIDS = ("VBL10323",)
TAG = "BUCHC | "
SCANS = surfaces(TAG,0.993)


def build(scene):
    m=assembly(scene,TAG,MODULE,"424 | Buchanan · north courts",
               "UBC VSBL10028, 10029 and 10030, six entrances, HRDEM, Centre for Accessibility 2026.",
               UIDS,SCANS,residential=False)
    block,face,g,light,portal=m.block,m.face,m.g,m.light,m.portal
    core,trim,roof,clad,site=m.core,m.trim,m.roof,m.cladding,m.terrace
    steel,pale,edge,cast=m.steel,m.pale,m.edge,m.cast

    blue=m.paint("Slate blue",(.098,.146,.206),.463,.144)
    smoke=m.paint("Powder blue",(.152,.204,.252),.498,.201)
    aubergine=m.paint("Violet brown",(.139,.088,.093),.523,.189)
    # Existing Street_Backdrop has a 3.65 m pitch. Use its exact module
    # and finish only the space between rows of retained glass.
    def ribbon(p,q,tone=blue):
        b,w=m.run(*p,*q)
        n=max(1,round((w-.3)/3.1))
        pitch=(w-.3)/n
        for k in range(n+1):
            u=(k-n/2)*pitch
            b(clad,u,.159,93.069,.244,.125,14.768,pale)
        for k in range(n):
            u=(k-(n-1)/2)*pitch
            for level in range(3):
                z=89.31+3.65*level
                b(trim,u,.135,z,pitch-.173,.082,1.381,tone)
                for j in range(1,6):
                    b(trim,u+(j/6-.5)*(pitch-.182),.184,z,.023,.025,1.37,m.iron)
                b(trim,u,.176,z-.703,pitch-.173,.107,.065,steel)
                b(trim,u,.172,z+.709,pitch-.164,.117,.069,m.zinc)
                b(trim,u,.141,z+1.174,pitch-.226,.091,.064,steel)
                if m.rng.random()<.207:
                    # A bottom light pivots outwards from the transom.
                    pts=[b.point(u+a*pitch,.434 if dz==0 else .158,z+.777+dz)
                         for a,dz in ((-.422,0.),(-.026,0.),(-.026,.391),(-.422,.391))]
                    m.panes.add(pts,[(0,1,2,3)],m.glass[1])
                    for a,c in zip(pts,pts[1:]+pts[:1]):
                        trim.stem(a,c,.027,.027,steel,5)
        b(trim,0,.142,100.662,w+.104,.26,.275,pale)
        b(trim,0,.173,100.837,w+.143,.321,.076,steel)
        b(clad,0,.144,88.666,w+.072,.214,.503,pale)
        return b
    for p,q in (((18.26,198.41),(85.36,198.46)),((97.68,219.26),(18.28,219.13)),
                ((18.28,219.13),(18.26,198.41)),((97.72,198.33),(97.68,219.26)),
                ((82.55,190.99),(82.63,147.88)),((94.19,147.9),(94.11,190.92)),
                ((82.63,147.88),(94.19,147.90))):
        ribbon(p,q)
    for p,q in (((23.13,190.74),(23.02,129.58)),((34.54,129.57),(34.57,190.74)),
                ((34.57,190.74),(23.13,190.74))):
        ribbon(p,q,aubergine)
    # The gap between Blocks C and D has a raised one-level glazed
    # connector in the surface raster. Keep the paving open underneath.
    block(roof,26.101,30.878,190.738,198.451,88.604,88.975,pale)
    block(roof,26.071,30.916,190.736,198.451,91.968,92.133,edge)
    for s,x in ((-1.,26.164),(1.,30.821)):
        b=face(x,194.59,s*pi*.5)
        for j in range(5):
            u=(j-2)*1.533
            b(m.panes,u,0.,90.464,1.498,.108,2.992,m.glass[(j+2)%5])
            b(trim,u-.765,.084,90.464,.074,.143,3.134,m.zinc)
            b(trim,u,.073,89.853,1.55,.155,.064,steel)
            b(trim,u,.069,91.254,1.554,.151,.067,m.zinc)
            m.rail.stem(b.point(u-.737,.102,89.139),b.point(u-.737,.102,89.872),.026,.026,steel,7)
        b(trim,0,.218,89.857,7.701,.058,.066,m.zinc)
    for t in (191.278,197.804):
        for x in (26.312,30.641):
            h=g(x,t)
            block(core,x-.183,x+.183,t-.191,t+.191,h-.1,88.62,pale)
            block(clad,x-.202,x+.202,t-.213,t+.213,h+.026,h+.387,edge)
    # Secondary door at the centre of Block D leads down a narrow walk
    # between beds 4424 and 4429. Build two leaves, a reader and the blade.
    for x,y,a,letter in ((18.27,209.328,-pi/2,"D"),(56.611,198.436,0.,"D"),
                           (87.724,147.894,0.,"E"),(88.758,198.442,0.,"E"),
                           (23.06,152.519,-pi/2,"C"),(29.223,190.74,pi,"C")):
        b=out(face(x,y,a),.239)
        h=g(x,y)+.066
        b(clad,0.,.085,h+1.632,3.169,.164,3.301,m.black)
        for s in (-1.,1.):
            b(trim,s*1.597,.171,h+1.64,.186,.279,3.292,pale)
            b(m.panes,s*1.25,.192,h+1.471,.44,.082,2.846,m.glass[2])
        portal(out(b,.153),0.,h,1.978)
        b(site,0.,.234,h-.171,3.32,.777,.346,m.deck)
        b(trim,0.,.196,h+3.441,3.412,.278,.556,pale)
        lettering(trim,b,0.,.356,h+3.452,"BUCHANAN "+letter,.286,m.iron,1.142)
        if y not in (190.74,198.442):
            glass_canopy(m,b,0.,h+3.042,2.634,1.409)
        b(trim,-1.201,.331,h+1.14,.127,.145,.254,m.black)
        b(trim,-1.201,.412,h+1.19,.098,.036,.049,m.panel)
    for x,w in ((37.051,11.4),(50.46,8.438),(65.933,14.069)):
        m.plant(x,197.165,w,1.724,round(w*11),.488,1.276)

    # The north and east flights sit on the street side of the blocks,
    # away from the six court entrances. Use the outdoor grade at the toe.
    for x,y,a,n,width in ((56.49,219.194,pi,9,6.329),(97.696,207.273,pi/2,7,5.242)):
        b=face(x,y,a)
        run=n*.333
        p=b.point(0.,run+1.633,0)
        bottom=g(p.x,p.y)+.039
        top=bottom+.141*n
        b(site,0.,.789,top-.838,width,1.733,1.686,m.grit)
        b(roof,0.,.926,top+3.184,width+.594,2.382,.433,pale)
        b(trim,0.,2.123,top+3.361,width+.627,.13,.093,steel)
        for i in range(n):
            z=top-(i+1)*.141
            b(site,0.,1.658+(i+.5)*.333,z-.768,width,.334,1.536,edge)
            b(trim,0.,1.958+i*.333,z-.002,width-.07,.079,.019,m.zinc)
        b(trim,0.,.214,top+1.492,3.569,.242,3.038,m.iron)
        portal(out(b,.349),0.,top,2.279)
        for s in (-1.,1.):
            b(core,s*(width*.5-.281),1.561,top+1.512,.368,.374,3.085,pale)
            u=.214*s
            m.guard(b.point(u,.915,top),b.point(u,1.622,top))
            m.guard(b.point(u,1.628,top),b.point(u,run+1.683,bottom))
            b(site,s*(width*.5+.081),run*.5+1.079,top-.718,.269,run+2.294,1.681,cast)
        if a==pi:
            u=width*.5+1.147
            b(site,u,1.716,top-.807,1.652,3.457,1.779,cast)
            for j in range(19):
                p=b.point(u+m.rng.uniform(-.488,.488),m.rng.uniform(.411,3.219),top+.44)
                m.plants.crown(p,(.864,.791,.67),m.rng.choice(m.foliage),m.rng,1)
    return m.publish(((VIEWS[0],55.089,233.047,(56.861,219.161,89.019),18.878),
                      (VIEWS[1],50.47,182.137,(55.942,198.436,89.883),22.171)))
