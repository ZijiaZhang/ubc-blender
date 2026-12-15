"""Chan Centre, ticket terrace and stage loading doors. Pending user testing."""
from math import pi, sin, cos, atan2, hypot

from NorthArts_Architecture import assembly, surfaces

from NorthArts_Detail import out, lettering, glass_canopy

MODULE = "ChanReturn"
VIEWS = ("ChanTerrace","ChanLoading",)
UIDS = ("VBL10282",)
TAG = "CHAND | "
SCANS = surfaces(TAG,1.014)


def build(scene):
    m=assembly(scene,TAG,MODULE,"504 | Crescent Road · ticket terrace and rear dock",
               "CHAN VBL10282. Existing hall ring and Street View. Drainage trench at UBC apron 177.",
               UIDS,SCANS,residential=False)
    block,face,g,light,portal=m.block,m.face,m.g,m.light,m.portal
    core,trim,roof,clad,site=m.core,m.trim,m.roof,m.cladding,m.terrace
    steel,pale,edge,cast=m.steel,m.pale,m.edge,m.cast

    from NorthArts_Chan import RING
    zinc=m.paint("Spun silver",(.481,.496,.484),.341,.637)
    gum=m.paint("Rubber buffer",(.026,.032,.034),.754,.061)
    moss=m.paint("Moss stain",(.122,.134,.083),.77,.01)
    dark=m.paint("Charcoal steel",(.063,.075,.081),.373,.59)
    # The eastern wall follows the long first chord. Back-project the
    # centre of LandscapeStudies_Crescent's trench onto that plane.
    wall,w=m.run(*RING[0],*RING[1])
    x0,y0=RING[0]
    x1,y1=RING[1]
    u=((67.3925-x0)*(x1-x0)+(305.5265-y0)*(y1-y0))/w-w*.5
    p=wall.point(u,1.371,0.)
    h=g(p.x,p.y)+.063
    p0,h0=p,h
    wall(clad,u,.106,h+2.812,6.584,.337,5.812,cast)
    wall(m.doors,u,.319,h+2.325,4.912,.221,4.688,dark)
    for j in range(37):
        wall(m.doors,u,.477,h+.066+j*.122,4.616,.126,.114,steel)
        wall(trim,u,.544,h+.031+j*.122,4.589,.014,.019,edge)
    wall(m.doors,u,.549,h+.158,4.729,.259,.193,gum)
    wall(trim,u,.51,h+4.606,5.062,.546,.296,zinc)
    for s in (-1.,1.):
        t=u+2.419*s
        wall(trim,t,.501,h+2.291,.139,.299,4.603,zinc)
        wall(trim,t+s*.164,.618,h+.47,.212,.427,.936,gum)
        wall(trim,t,.541,h+4.659,.249,.523,.39,steel)
        for j in range(10):
            z=h+.169+j*.456
            trim.stem(wall.point(t,.638,z),wall.point(t,.692,z),.031,.031,dark,6)
        wall(trim,t+s*.164,.836,h+.829,.142,.057,.051,edge)
        wall(trim,t+s*.164,.836,h+.107,.142,.057,.051,edge)
        wall(trim,t+s*.343,.317,h+3.269,.238,.229,.397,m.iron)
        wall(trim,t+s*.343,.446,h+3.268,.164,.083,.331,m.white)
    wall(roof,u,1.129,h+5.102,6.591,2.467,.197,steel)
    for t in (-2.858,-1.442,0.,1.442,2.858):
        wall(trim,u+t,1.267,h+4.942,.118,2.218,.131,dark)
    wall(site,u,.958,h-.291,5.196,1.518,.582,m.grit)
    for j in range(5):
        wall(trim,u,1.462+j*.056,h+.011,5.144,.023,.018,steel)
    # The adjacent door centres and the original service apron remain.
    for x,y,a in ((64.813,301.927,1.923),(75.588,285.962,pi*.5),(55.778,317.232,2.828)):
        b=face(x,y,a)
        t=b.point(0.,.36,0.)
        z=g(t.x,t.y)+.034
        b(trim,-.781,.187,z+1.092,.115,.181,.31,m.iron)
        b(trim,-.781,.283,z+1.156,.087,.027,.076,zinc)
        b(trim,0.,.171,z+2.907,1.672,.479,.105,steel)
        b(site,0.,.447,z-.213,1.672,.591,.411,m.deck)
        for j in range(5):
            b(trim,0.,.4+j*.043,z+.031,1.448,.024,.029,zinc)

    # Brushed pivot shoes, closer arms and the landing below the rotunda.
    x,y=-16.632,266.2534
    z=g(x-.36,y)+.034
    b=face(x,y,-pi/2)
    for j in range(3):
        t=(j-1)*3.419/3
        b(trim,t,.235,z+.128,1.019,.061,.176,zinc)
        b(trim,t-.464,.244,z+2.196,.126,.107,.144,steel)
        trim.stem(b.point(t,.261,z+2.119),b.point(t+.231,.316,z+2.291),.016,.016,steel,7)
        for k in range(7):
            b(trim,t,.376+k*.039,z+.019,1.11,.021,.018,zinc)
        for k in range(4):
            b(trim,t+(k-1.5)*.208,.197,z+1.356,.061,.019,.064,m.panel)
    for s in (-1.,1.):
        b(trim,s*3.921,.184,z+1.151,.182,.146,.232,dark)
        b(trim,s*3.921,.263,z+1.171,.114,.049,.134,m.panel)
    for j in range(4):
        for k in range(10):
            u=(k-4.5)*.739
            d=.988+j*.594
            p=b.point(u,d,0.)
            h=g(p.x,p.y)+.023
            b(trim,u,d,h-.066,.729,.583,.132,m.deck if k%4 else m.grit)
    # Drain openings in the exposed fronts of the retained western treads.
    for y0,y1,n in ((254.345,256.871,9),(257.23,260.977,8)):
        for i in range(n):
            y=y0+i*(y1-y0)/n
            for x in (-35.367,-28.604):
                h=g(x,y)
                block(trim,x-.063,x+.062,y-.031,y+.057,h-.072,h-.017,dark)
                block(trim,x-.073,x+.076,y-.055,y-.019,h-.086,h-.072,moss)
    return m.publish(((VIEWS[0],-26.732,269.386,(-16.635,266.253,z+1.973),20.124),
                      (VIEWS[1],78.964,307.739,(p0.x,p0.y,h0+2.29),20.796)))
