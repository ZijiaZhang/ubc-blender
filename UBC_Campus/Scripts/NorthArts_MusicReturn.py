"""Roy Barnett Recital Hall side entrances and Memorial Road steps. Pending user testing."""
from math import pi, sin, cos, atan2, hypot

from NorthArts_Architecture import assembly, surfaces

from NorthArts_Detail import out, lettering, glass_canopy

MODULE = "MusicSteps"
VIEWS = ("MusicStepsSouth","MusicSidePortal",)
UIDS = ("VBL10101",)
TAG = "MUSCX | "
SCANS = surfaces(TAG,1.014)


def build(scene):
    m=assembly(scene,TAG,MODULE,"564 | Memorial Road · recital hall arrivals",
               "MUSC VBL10101. Entrance 707, 1314 through 1319, MusicMall terrace. July 2019 UBC Studios.",
               UIDS,SCANS,residential=False)
    block,face,g,light,portal=m.block,m.face,m.g,m.light,m.portal
    core,trim,roof,clad,site=m.core,m.trim,m.roof,m.cladding,m.terrace
    steel,pale,edge,cast=m.steel,m.pale,m.edge,m.cast

    from NorthArts_Music import W,E,S,N,PORTAL
    blue=m.paint("Dark enamel",(.037,.059,.091),.451,.285)
    bronze=m.paint("Bronze pull",(.294,.168,.074),.293,.57)
    black=m.paint("Dark grit",(.073,.077,.072),.827,.042)
    # Sit the hardware in front of the retained west and east stair
    # doors. Match each sill to its independently sampled wall height.
    for x,y,a in ((W,101.475,-pi/2),(E,99.479,pi/2),
                  *((x,N,pi) for x in (-182.415,-184.805,-195.264,-200.8))):
        b=face(x,y,a)
        p=b.point(0.,.081,0.)
        h=g(p.x,p.y)
        for k in range(4):
            b(trim,0.,.214+k*.059,h+.038,1.271,.019,.018,steel)
        b(trim,0.,.173,h+.14,.978,.036,.159,steel)
        b(trim,0.,.159,h+.246,.926,.098,.023,m.zinc)
        b(trim,.431,.189,h+.971,.066,.052,.276,bronze)
        b(trim,.638,.174,h+1.244,.146,.062,.264,blue)
        b(trim,.638,.213,h+1.27,.089,.024,.049,m.panel)
        b(trim,0.,.167,h+2.272,1.307,.413,.083,edge)
        for s in (-1.,1.):
            b(trim,s*.198,.188,h+1.584,.037,.042,.801,m.iron)
            b(trim,0.,.188,h+1.584+s*.381,.434,.046,.043,m.iron)
        for k in range(3):
            trim.stem(b.point(-.492,.164,h+.198+k*.835),b.point(-.492,.164,h+.337+k*.835),.018,.018,steel,8)
        b(site,0.,.389,h-.156,1.404,.774,.359,m.grit)
    # Reveal around the two bronze pulls. The blue recital sign and
    # building number remain on the original lintel.
    b=face(PORTAL,S+.813,0.)
    for s in (-1.,1.):
        b(trim,s*.451,.343,85.963,.791,.075,.099,m.zinc)
        b(trim,s*.397,.348,87.877,.261,.058,.062,steel)
        trim.stem(b.point(s*.397,.376,87.886),b.point(s*.627,.443,87.974),.019,.019,m.zinc,9)
        for v in (.228,1.026,1.798):
            trim.stem(b.point(s*.862,.333,85.854+v),b.point(s*.862,.333,85.993+v),.022,.022,bronze,8)
    for j in range(7):
        b(trim,0.,.414+j*.052,85.886,1.981,.022,.032,steel)

    # Segment the nose strips at the same frost joints as the 24 earlier
    # treads. Their heights follow the high edge of each 479 mm run.
    for j in range(24):
        x=-208.966+j*.47925
        for i in range(4):
            a=79.092+i*.8115
            c=a+.81
            z=g(x+.47725,a)+.018
            h=g(x+.47725,c)+.018
            trim.add([(x+.081,a+.021,z+.004),(x+.122,a+.021,z+.004),
                      (x+.122,c-.021,h+.004),(x+.081,c-.021,h+.004)],[(0,1,2,3)],black)
            for t in (.098,.694):
                k=z+(h-z)*t/.81
                trim.stem((x+.05,a+t,k-.005),(x+.05,a+t,k+.012),.009,.009,m.zinc,7)
    for y in (79.039,82.386):
        for j in range(11):
            x=-208.96+j*1.1484
            h=g(x,y)
            m.rail.stem((x,y,h+.061),(x,y,h+.102),.069,.069,steel,9)
            for sign in (-1.,1.):
                u=x+sign*.048
                trim.stem((u,y,h+.097),(u,y,h+.117),.011,.011,m.zinc,6)
            if j in (0,10):
                s=1 if j else -1
                m.rail.stem((x,y,h+.893),(x+.245*s,y,h+.893),.032,.032,m.zinc,9)
                for k in range(8):
                    a=k*pi/8
                    t=(k+1)*pi/8
                    m.rail.stem((x+s*(.245+.111*sin(a)),y,h+.781+.111*cos(a)),
                                (x+s*(.245+.111*sin(t)),y,h+.781+.111*cos(t)),.031,.031,m.zinc,9)
                m.rail.stem((x+.245*s,y,h+.67),(x,y,h+.67),.031,.031,m.zinc,9)
    # Galvanized rain lip and boxed light fittings to the covered route,
    # without crossing into the adjacent Lasserre scheme.
    for x in (-175.991,-172.124):
        block(trim,x-.035,x+.028,89.607,109.21,88.576,88.737,steel)
        for i in range(5):
            y=90.188+i*4.487
            block(trim,x-.04,x+.031,y-.11,y+.11,88.556,88.755,m.zinc)
    for i in range(7):
        y=90.207+i*2.824
        block(trim,-174.631,-173.491,y-.097,y+.096,88.461,88.521,steel)
        block(trim,-174.522,-173.602,y-.071,y+.069,88.437,88.465,m.white)
    return m.publish(((VIEWS[0],-205.507,74.182,(-201.715,81.071,85.843),21.617),
                      (VIEWS[1],-176.196,94.738,(E,99.479,87.186),19.814)))
