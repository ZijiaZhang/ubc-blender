"""Allard Hall service bay and west canopy details. Pending user testing."""
from math import pi, sin, cos, atan2, hypot

from NorthArts_Architecture import assembly, surfaces

from NorthArts_Detail import out, lettering, glass_canopy

MODULE = "AllardReturn"
VIEWS = ("LawReturnEast","LawReturnWest",)
UIDS = ("VBL10104",)
TAG = "ALRDX | "
SCANS = surfaces(TAG,1.013)


def build(scene):
    m=assembly(scene,TAG,MODULE,"494 | East Mall · Law loading and arrival bays",
               "ALRD VBL10104. East service bay Street View May 2022, UBC Properties Trust photographs, hardscape 178.",
               UIDS,SCANS,residential=False)
    block,face,g,light,portal=m.block,m.face,m.g,m.light,m.portal
    core,trim,roof,clad,site=m.core,m.trim,m.roof,m.cladding,m.terrace
    steel,pale,edge,cast=m.steel,m.pale,m.edge,m.cast

    rust=m.paint("Sienna grain",(.252,.089,.033),.514,.003)
    end=m.paint("Dry end",(.449,.212,.109),.621,.041)
    pale_steel=m.paint("Satin zinc",(.458,.506,.512),.329,.58)
    rub=m.paint("Pressed rubber",(.026,.027,.029),.672,.036)
    # Register to the roller tracks and horizontal cedar bands in the
    # AllardHall module. The service yard drops towards the street.
    z=g(196.334,245.377)
    b=face(195.428,245.377,pi/2)
    for j in range(28):
        h=z+.071+j*.138
        for u,w in ((-4.757,1.701),(-2.115,.711),(4.361,2.435)):
            t=u+m.rng.uniform(-.294,.286)*w
            b(trim,t,.118,h,.019,.019,.122,rust)
            b(trim,t+.029,.119,h,.023,.017,.119,end)
            for d in (-.062,.068):
                trim.stem(b.point(t+d,.113,h),b.point(t+d,.134,h),.008,.008,steel,6)
            b(trim,u,.122,h+.024,w-.051,.009,.009,m.rng.choice((end,rust)))
    for side in (-1.,1.):
        t=.65+side*2.123
        for j in range(7):
            h=z+.14+j*.516
            b(trim,t,.373,h,.118,.054,.183,pale_steel)
            trim.stem(b.point(t,.379,h),b.point(t,.428,h),.021,.021,steel,6)
        for j in range(9):
            b(trim,t+.139*side,.664,z+.098+j*.089,.219,.043,.039,rub)
        b(trim,t,.381,z+3.623,.204,.312,.185,m.iron)
    b(trim,.65,.307,z+.047,4.109,.147,.083,rub)
    for u in (-1.408,-.263,1.544,2.711):
        b(trim,u,.315,z+1.697,.029,.038,3.151,pale_steel)
        for j in range(16):
            b(trim,u,.339,z+.091+j*.204,.051,.023,.044,steel)
    # A separate dark grille behind the existing horizontal vent strips.
    for j in range(13):
        b(trim,-3.798+j*.097,.158,z+1.614,.026,.088,2.672,m.black)
    for s in (-1.,1.):
        b(trim,-3.219+s*.684,.218,z+1.639,.079,.137,2.792,m.iron)
    # Follow the two existing cast walls and short protective posts. The
    # vehicle approach and the space between the posts remain open.
    for x in (196.09,198.384):
        h=g(x,250.18)+1.821
        block(trim,x-.124,x+.124,249.203,251.227,h-.015,h+.08,pale)
        for j in range(3):
            block(trim,x-.108,x+.109,249.246,251.184,h-.187-.578*j,h-.165-.578*j,edge)
        for y in (249.494,250.418,250.945):
            for j in range(3):
                trim.stem((x+.098,y,h-.298-.55*j),(x+.111,y,h-.298-.55*j),.021,.021,edge,9)
    for y in (243.493,248.509):
        x=196.677
        h=g(x,y)
        for low,hi,r,k in ((.013,.067,.155,m.iron),(.689,.741,.082,pale),(.911,.947,.079,pale_steel)):
            trim.stem((x,y,h+low),(x,y,h+hi),r,r,k,12)
        for j in range(4):
            xx=x+.116*cos(j*pi/2)
            yy=y+.116*sin(j*pi/2)
            trim.stem((xx,yy,h+.062),(xx,yy,h+.094),.019,.019,pale_steel,6)
    # Drain grate across the apron, aligned at each end to the TIN.
    for j in range(19):
        y=243.29+j*.296
        h=g(197.393,y)
        block(trim,197.284,197.509,y-.146,y+.146,h-.011,h+.028,m.iron)
        for k in range(6):
            u=y+(k-2.5)*.047
            block(trim,197.295,197.498,u-.009,u+.008,h+.026,h+.039,pale_steel)
    # Articulated soffit battens and bottom hardware at all three portals.
    for x,y,a in ((131.367,243.426,-pi/2),(156.258,224.372,0.),(196.257,240.293,pi/2)):
        b=face(x,y,a)
        h=g(x,y)+.038
        for j in range(38):
            t=(j-18.5)*.148
            if min(abs(t-i*1.121) for i in range(-2,3))<.128:
                continue
            b(trim,t,.884,h+3.819,.019,1.929,.041,rust)
        for s in (-1.,1.):
            b(trim,s*2.816,.851,h+3.927,.083,2.169,.179,pale_steel)
            b(trim,s*.511,.201,h+.141,.918,.045,.041,pale_steel)
            for k in (.232,1.139,2.062):
                trim.stem(b.point(s*.978,.231,h+k),b.point(s*.978,.231,h+k+.107),.021,.021,steel,9)
        b(trim,1.778,.239,h+1.111,.148,.126,.248,m.iron)
        b(trim,1.778,.307,h+1.17,.107,.033,.039,m.panel)
        for k in range(8):
            b(trim,0.,.344+k*.041,h+.015,2.293,.018,.019,steel)
        b(site,0.,.471,h-.138,2.337,.408,.276,m.grit)
    return m.publish(((VIEWS[0],207.883,247.212,(195.577,244.097,z+2.343),20.031),
                      (VIEWS[1],120.784,238.475,(131.368,243.461,87.163),21.784)))
