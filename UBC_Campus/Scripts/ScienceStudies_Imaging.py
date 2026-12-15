"""Public-facing exterior of the Institute for Advanced Medical Isotopes.

Use the recent built elevations rather than early concept renderings.
The mass, facade, finish and surrounding paving are the whole study.
"""
from math import pi, sin, cos, atan2
from mathutils import Vector
from Maquette import Form
from Mall_Earth import SCANS as ESB_SCANS
from ScienceStudies_Biomedical import Exterior
from ScienceStudies_Fuel import Axis
from ScienceStudies_Ocean import Face

MODULE='ImagingMall'
UID='VBL10425'
VIEWS=('ImagingFront','ImagingWest')
TINTS={'White precast':(1.897,1.901,1.861),'Edge':(1.468,1.455,1.429),
       'Walk':(1.141,1.114,1.098),'Splash':(.691,.716,.748)}
SCANS={**ESB_SCANS,**{'TRF29 | '+k:('Architecture/concrete_wall_007_base.jpg',list(v))
                     for k,v in TINTS.items()}}
RING=((536.099,-2868.760),(531.124,-2883.696),(529.616,-2883.201),(528.501,-2886.385),
      (530.135,-2886.922),(529.247,-2889.624),(561.864,-2900.334),(561.471,-2901.529),
      (564.551,-2902.540),(568.989,-2889.237),(566.726,-2888.494),(568.047,-2884.472),
      (543.643,-2876.528),(545.211,-2871.752))


class Facade:
    def __init__(self,e):
        self.e=e
        self.silver=e.paint('Brushed aluminium',(.443,.471,.501),.454,.578)
        self.pale=e.paint('Pale metal',(.579,.607,.654),.398,.366)
        self.iron=e.paint('Dark trim',(.048,.059,.071),.287,.619)
        self.ash=e.paint('Ash grey',(.178,.187,.213),.574,.259)
        self.glass=[e.use('Street | Reflected daylight '+str(i)) for i in range(5)]
        self.zinc=e.use('Garden | Pewter')
        self.gap=e.use('IBLC | Shadow')

    def panels(self,f,w,u,b,lo,hi,n,m,k):
        dx=b/n
        dz=(hi-lo)/m
        for j in range(n):
            for i in range(m):
                w.box(f,u+dx*(j+.5-n/2),.068,lo+(i+.5)*dz,dx-.019,.174,dz-.018,k)

    def ribbed(self,f,w,u,b,lo,hi,k):
        n=max(1,round(b/.177))
        w.box(f,u,.021,(hi+lo)/2,b,.136,hi-lo,k)
        for i in range(n):
            w.box(f,u+(i+.5-n/2)*b/n,.117,(hi+lo)/2,.043,.101,hi-lo-.015,k)

    def ribbon(self,f,w,u,b,z,h,n,shade=False,frame=None):
        k=frame or self.iron
        w.box(f,u,.163,z,b,.267,h,self.gap)
        dx=b/n
        for j in range(n):
            x=u+dx*(j+.5-n/2)
            w.box(f,x,.308,z,dx-.062,.077,h-.119,self.e.rng.choice(self.glass))
            w.box(f,x-dx/2,.363,z,.051,.116,h,k)
            self.e.stats['windows']+=1
        for s in (-1,1):
            w.box(f,u,.331,z+s*(h/2-.029),b,.128,.074,k)
        w.box(f,u,.357,z-h*.5-.067,b+.092,.222,.072,self.zinc)
        if shade:
            for j in range(n+1):
                w.box(f,u+(j-n/2)*dx,.742,z+.238,.039,.849,.117,self.silver)
            w.box(f,u,1.15,z+.238,b+.174,.121,.074,self.pale)
            w.box(f,u,.811,z+.231,b,.076,.042,self.silver)


def build(scene):
    e=Exterior(scene,'TRF29',UID,'287 | South campus · IAMI exterior',MODULE)
    e.col['sources']='UBC Vancouver survey, UBC Campus Planning, AME Group and TRIUMF public architectural photos'
    p,high=e.survey(RING)
    ax=Axis(e,p[5],p[5],p[6])
    bright,panel,walk,stain=[e.scan(k,v) for k,v in TINTS.items()]
    f=Facade(e)
    slate=e.use('Garden | Slate')
    alu=e.use('Garden | Aluminium')
    broom=e.use('Earth | Broom finish',3.33)
    white=e.use('IBLC | Porcelain')
    roof=e.paint('Roof membrane',(.461,.469,.477),.694,.016)
    dark=e.paint('Grey steel',(.131,.142,.164),.518,.381)
    shell,trim,front=Form(),Form(),Form()
    # The lower L-shaped extension ends below the two tall white end
    # panels. The southwest corner projects slightly beyond the band.
    z=high-1.036
    e.body(shell,p,55.262,61.827,f.ash,roof,walk)
    upper=p[1:12]+[ax.xy(-.043,16.938)]
    e.body(shell,upper,61.814,z,f.ash,roof,panel)
    e.body(shell,p[1:5],61.813,high,bright,roof,panel)
    e.body(shell,[p[6],p[7],p[8],p[9],ax.xy(34.325,12.777)],61.818,high-.211,bright,roof,panel)
    e.asset('Tall wing and low return',shell,solid=True)
    for pts,h in [(upper,z),(p[1:5],high),([p[12],p[13],p[0],ax.xy(0,16.933)],61.827)]:
        for a,b in zip(pts,pts[1:]+pts[:1]):
            w=Face(a,b)
            w.box(trim,w.length/2,.051,h,w.length+.117,.311,.148,f.silver)
            w.box(trim,w.length/2,.029,h-.242,w.length+.131,.232,.287,bright)
    e.asset('White coping and projecting edges',trim)
    w=Face(p[5],p[6])
    # Full-width dark ribbons over the irregularly spaced punched lights.
    f.ribbed(front,w,w.length/2,w.length,57.629,65.419,f.ash)
    f.panels(front,w,w.length/2,w.length,65.411,z-.118,24,8,dark)
    f.panels(front,w,1.138,2.267,58.252,z-.078,2,9,bright)
    b=(z-65.623)/2
    for i in range(2):
        u=18.239
        mid=65.731+b*(.5+i)
        w.box(front,u,.276,mid,31.827,.408,b-.011,f.ash)
        # Keep the curtain ahead of the backing panels.
        g=Face(tuple(w.pt(0,.432,0).xy),tuple(w.pt(w.length,.432,0).xy))
        f.ribbon(front,g,u,31.602,mid,2.193,23,True)
    for u in (12.03,14.24,16.67,19.38,21.19,23.58,25.84,28.041,30.432,32.18):
        f.ribbon(front,w,u,1.082,63.775,1.322,1)
    f.ribbon(front,w,6.166,7.841,61.927,2.911,7,False,f.silver)
    for u in (15.337,31.014):
        w.box(front,u,.211,59.201,2.893,.151,3.001,f.iron)
        for s in (-1,1):
            w.box(front,u+s*.717,.318,59.239,1.397,.073,2.819,slate)
            w.box(front,u+s*.166,.386,59.082,.041,.056,.372,alu)
    e.asset('Projecting ribbons and horizontal shades',front)
    for i,j in [(1,2),(2,3),(3,4),(4,5),(6,7),(7,8),(8,9),(9,10),(10,11),(11,12),(13,0)]:
        w=Face(p[i],p[j])
        g=Form()
        H=61.831 if i==13 else z-.219
        colour=bright if i in (1,2,3,6,7,8,9) else f.pale
        f.panels(g,w,w.length/2,w.length,57.855,H,
                 max(1,round(w.length/1.515)),max(1,round((H-57.855)/1.719)),colour)
        if i==2:
            for k in range(4):
                f.ribbon(g,w,w.length/2,.978,59.47+k*3.946,1.239,1)
        if i==11:
            f.ribbon(g,w,w.length*.421,w.length*.737,59.934,3.163,14)
            w.box(g,w.length*.347,.249,z-3.722,w.length*.581,.259,2.431,slate)
            for k in range(12):
                w.box(g,w.length*.347,.423,z-4.823+.194*k,w.length*.557,.083,.086,f.ash)
        e.asset('Return '+str(i),g)
    rear=Face(ax.xy(9.591,16.934),ax.xy(-.053,16.932))
    g=Form()
    f.panels(g,rear,rear.length*.5,rear.length,61.833,z-.14,6,7,f.pale)
    for h in (z-3.338,z-4.916):
        f.ribbon(g,rear,3.417,5.926,h,.541,5)
    ax.box(g,-.059,11.412,68.571,.221,10.471,13.452,f.pale)
    ax.box(g,-.046,14.106,59.914,.261,15.894,3.924,f.ash)
    ax.box(g,9.512,19.479,59.912,.172,4.839,3.872,f.ash)
    e.asset('High north end and low annex',g)

    court,planting=Form(),Form()
    # Narrow joints, an exposed concrete toe, gravel and lower planting
    # along the visible boundaries. No public entrance point on this ring.
    for x0,x1,y0,y1,n,m in [(0,34.23,-4.026,-.116,19,3),(-4.174,-.358,6.69,21.874,3,11),
                              (9.716,35.155,17.155,20.135,17,2)]:
        for i in range(n):
            for j in range(m):
                a=x0+(x1-x0)*i/n+.009
                b=x0+(x1-x0)*(i+1)/n-.009
                c=y0+(y1-y0)*j/m+.009
                d=y0+(y1-y0)*(j+1)/m-.009
                pts=[ax.v(x,y,ax.ground(x,y)+.019) for x,y in ((a,c),(b,c),(b,d),(a,d))]
                court.add(pts,[(0,1,2),(0,2,3)],e.rng.choice([broom,broom,walk,panel]))
                e.stats['pavers']+=1
    leaves=[e.paint('Groundcover '+str(i),v,.74,.021) for i,v in enumerate(
            [(.027,.063,.026),(.069,.126,.043),(.117,.146,.031),(.164,.129,.059)])]
    for j in range(103):
        x=e.rng.uniform(11.148,34.571)
        y=e.rng.uniform(20.282,21.538)
        z=ax.ground(x,y)
        planting.crown(ax.v(x,y,z+.039),(.27,.251,.117),e.rng.choice(leaves),e.rng,0)
        for k in range(14):
            a=e.rng.random()*2*pi
            t=e.rng.uniform(.063,.226)
            h=e.rng.uniform(.168,.339)
            planting.add([ax.v(x-.024,y,z),ax.v(x+.024,y,z),
                          ax.v(x+cos(a)*t,y+sin(a)*t,z+h)],[(0,1,2)],e.rng.choice(leaves))
    e.asset('Apron joints',court)
    e.asset('Low green edge',planting)
    return e.finish([ax.view('ImagingFront',16.261,-21.901,20.306,.037,65.114,19.523),
                     ax.view('ImagingWest',-11.447,24.662,1.416,14.817,65.416,16.837)],
                    parapet_m=round(high,3))
