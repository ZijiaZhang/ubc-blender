"""Service exits between the Old Auditorium and the Old Administration Building. Pending user testing."""
from math import pi, sin, cos, atan2, hypot

from NorthArts_Architecture import assembly, surfaces

from NorthArts_Detail import out, lettering, glass_canopy

MODULE = "AuditoriumReturn"
VIEWS = ("AuditoriumRear","OldAdminRear",)
UIDS = ("VBL10335","VBL10138",)
TAG = "OASW | "
SCANS = surfaces(TAG,1.019)


def build(scene):
    m=assembly(scene,TAG,MODULE,"444 | Memorial Road · rear stair and exits",
               "AUDI VBL10335 and OAB VBL10138. Door records, Mall_Admin and Mall_Auditorium, July 2019 Street View.",
               UIDS,SCANS,residential=False)
    block,face,g,light,portal=m.block,m.face,m.g,m.light,m.portal
    core,trim,roof,clad,site=m.core,m.trim,m.roof,m.cladding,m.terrace
    steel,pale,edge,cast=m.steel,m.pale,m.edge,m.cast

    chalk=m.paint("Ivory rail",(.634,.598,.492),.433,.263)
    rust=m.paint("Stained fixings",(.206,.121,.069),.616,.081)
    # Retain both sets of existing doors. Cover the weather side of
    # the six stage exits with independent pans and bracketed flashings.
    for x,y,a in ((-206.591,34.815,-pi/2),(-202.823,49.191,pi),
                  (-190.293,52.958,pi),(-189.993,26.824,0.),
                  (-179.923,31.093,0.),(-164.929,25.588,0.)):
        b=face(x,y,a)
        p=b.point(0.,.454,0.)
        z=g(p.x,p.y)+.036
        b(roof,0.,.737,z+2.802,1.943,1.199,.131,edge)
        b(trim,0.,.329,z+2.912,1.991,.164,.199,m.zinc)
        b(trim,0.,1.349,z+2.809,2.006,.097,.146,steel)
        for s in (-1.,1.):
            b(trim,s*.884,.788,z+2.713,.064,1.091,.077,m.iron)
            trim.stem(b.point(s*.884,.329,z+2.21),b.point(s*.884,1.18,z+2.709),.029,.029,m.iron,6)
            for k in range(2):
                b(trim,s*.884,.345,z+2.227+k*.422,.113,.062,.14,rust)
            b(trim,s*.913,.329,z+.209,.089,.047,.417,edge)
        b(trim,0.,.814,z+2.703,.506,.211,.067,m.iron)
        b(trim,0.,.825,z+2.66,.376,.163,.047,m.white)
        b(trim,.768,.373,z+1.188,.127,.087,.236,m.black)
        b(trim,.768,.428,z+1.243,.082,.031,.036,m.panel)
        for j in range(4):
            b(trim,0.,.489+j*.029,z+.043,1.249,.015,.015,m.zinc)
        b(site,0.,.641,z-.208,1.912,.911,.407,m.grit)

    # Shallow physical returns at the three existing door locations.
    # Keep the uninterrupted passage through x=-150.68.
    for y in (31.746,39.689,47.457):
        x=-149.096+(y-24.622)*.035/30.359
        z=g(x-.511,y)
        b=face(x,y,-pi/2)
        b(trim,0.,.679,z+2.972,1.931,.901,.113,steel)
        for s in (-1.,1.):
            b(trim,.799*s,.405,z+1.467,.091,.151,2.919,pale)
            m.rail.stem(b.point(s*.771,.539,z+.317),b.point(s*.771,.539,z+1.387),.026,.026,chalk,8)
            for h in (.331,1.382):
                b(trim,s*.771,.421,z+h,.07,.238,.072,steel)
        b(trim,-.631,.487,z+1.306,.101,.123,.245,m.iron)
        b(site,0.,.591,z-.104,1.756,.764,.274,edge)

    # The south return has an elevated landing above the low service leaf.
    # Leave headroom beneath it and keep the nearby planted strip 3548.
    lower=g(-144.573,21.779)+.027
    rise=(89.517-lower)/16
    half=lower+rise*8
    top=lower+rise*16
    for x,y,z,w,d in ((-141.071,22.833,half,1.422,2.932),
                      (-144.887,23.563,top,1.483,1.506)):
        block(site,x-w*.5,x+w*.5,y-d*.5,y+d*.5,z-.158,z,cast)
        for sx in (-1.,1.):
            for sy in (-1.,1.):
                xx=x+sx*(w*.5-.092)
                yy=y+sy*(d*.5-.125)
                block(core,xx-.061,xx+.061,yy-.064,yy+.064,g(xx,yy)-.185,z-.112,edge)
                block(trim,xx-.111,xx+.111,yy-.117,yy+.117,z-.279,z-.154,steel)
    def rail(p,q):
        x,y,z=p
        a,c,h=q
        for j in range(7):
            u=x+(a-x)*j/6
            v=y+(c-y)*j/6
            k=z+(h-z)*j/6
            m.rail.stem((u,v,k-.039),(u,v,k+.982),.019,.019,chalk,7)
            if j in (0,3,6):
                m.rail.stem((u,v,k-.08),(u,v,k+.043),.047,.047,steel,6)
        for r in (.223,.976):
            m.rail.stem((x,y,z+r),(a,c,h+r),.027,.027,chalk,8)
    for i,(x,y,s,z0) in enumerate(((-144.145,22.049,1.,lower),(-141.783,23.536,-1.,half))):
        for k in range(8):
            xx=x+(k+.5)*.295*s
            z=z0+rise*(k+1)
            block(site,xx-.148,xx+.149,y-.686,y+.686,z-.242,z,m.grit)
            block(trim,xx-.141*s-.018,xx-.141*s+.018,y-.672,y+.673,z-.018,z+.009,steel)
            for side in (-1.,1.):
                yy=y+.689*side
                block(trim,xx-.147,xx+.147,yy-.019,yy+.019,z-.184,z-.149,edge)
        for side in (-1.,1.):
            yy=y+.642*side
            q=(x+2.362*s,yy,z0+rise*8)
            rail((x,yy,z0),q)
            trim.stem((x,yy,z0-.196),(q[0],yy,q[2]-.196),.099,.099,cast,4)
    for side in (-1.,1.):
        y=22.835+1.416*side
        rail((-141.773,y,half),(-140.448,y,half))
    rail((-140.448,21.419,half),(-140.448,24.251,half))
    rail((-145.573,22.891,top),(-145.573,24.213,top))
    rail((-145.573,22.891,top),(-144.201,22.891,top))
    for x in (-148.174,-142.663,-139.602,-136.988,-131.744,-128.558,-121.964):
        y=(24.617 if x<-131 else 24.266)-.391
        for k in range(3):
            a=x+m.rng.uniform(-.302,.302)
            end=m.rng.uniform(91.4,97.841)
            h=87.966
            while h<end:
                v=a+m.rng.uniform(-.114,.129)
                trim.stem((a,y,h),(v,y,h+.311),.017,.014,m.warm,5)
                for j in range(7):
                    p=(a+m.rng.uniform(-.227,.227),y-.071,h+m.rng.uniform(0,.341))
                    size=m.rng.uniform(.079,.171)
                    m.plants.crown(p,(size,size*.712,size*1.194),m.rng.choice(m.foliage),m.rng,1)
                a=v
                h+=.311
    return m.publish(((VIEWS[0],-217.617,29.188,(-206.612,34.817,87.915),22.233),
                      (VIEWS[1],-145.209,11.011,(-142.681,23.717,90.409),19.992)))
