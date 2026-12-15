"""Belkin loading corner and Lasserre western studios. Pending user testing."""
from math import pi, sin, cos, atan2, hypot

from NorthArts_Architecture import assembly, surfaces

from NorthArts_Detail import out, lettering, glass_canopy

MODULE = "BelkinReturn"
VIEWS = ("BelkinRear","LasserreRear",)
UIDS = ("VBL10315","VBL10042",)
TAG = "BKLW | "
SCANS = surfaces(TAG,0.984)


def build(scene):
    m=assembly(scene,TAG,MODULE,"434 | Fine arts · rear elevations",
               "VBL10315, VBL10042, E-Factor Belkin photo, 2019 Street View, gallery and studio door records.",
               UIDS,SCANS,residential=False)
    block,face,g,light,portal=m.block,m.face,m.g,m.light,m.portal
    core,trim,roof,clad,site=m.core,m.trim,m.roof,m.cladding,m.terrace
    steel,pale,edge,cast=m.steel,m.pale,m.edge,m.cast

    teal=m.paint("Glazed return",(.046,.203,.175),.244,.31)
    tile=m.paint("Kiln white",(.643,.663,.632),.468,.014)
    dark=m.paint("Sealant",(.039,.049,.045),.656,.057)
    marine=m.paint("Weathered blue",(.064,.136,.192),.359,.204)
    # The long gallery wall and exterior drains end at y=174.294 m.
    # Continue the white units and dark ribbon around the two short returns.
    for p,q in (((-130.077,194.05),(-130.88,174.294)),
                ((-121.39,194.05),(-130.077,194.05)),
                ((-114.589,195.209),(-121.399,195.201))):
        b,w=m.run(*p,*q)
        b(clad,0.,.173,90.338,w+.023,.149,16.91,edge)
        b(clad,0.,.208,86.997,w+.057,.173,2.689,cast)
        b(trim,0.,.219,88.321,w+.131,.28,.186,pale)
        cols=round(w/.251)
        for i in range(91):
            h=88.422+i*.086
            for j in range(cols+i%2):
                u=max(j-i%2*.5,0.)*w/cols-w*.5
                v=min(j+1-i%2*.5,cols)*w/cols-w*.5-.008
                trim.add([b.point(c,.297,z) for c,z in ((u,h),(v,h),(v,h+.079),(u,h+.079))],
                         [(0,1,2,3)],tile if m.rng.random()<.77 else pale)
        n=round(w/1.252)
        for i in range(n):
            u=(i-(n-1)*.5)*w/n
            b(m.panes,u,.251,97.392,w/n-.011,.104,2.187,teal if w<10 else marine)
            b(trim,u-w/(2*n),.304,97.412,.07,.109,2.268,m.zinc)
        for z in (96.302,98.518):
            b(trim,0.,.301,z,w+.161,.301,.163,steel)
        b(trim,0.,.216,98.779,w+.242,.515,.362,m.zinc)
    # Sheet-metal barrel over the recessed gallery entrance. The glazing,
    # existing revolving drum and the arrival canopy stay untouched.
    def curve(u,x):
        return (x,179.62+u*4.971,98.957+1.194*(1.-u*u))
    for j in range(24):
        a,b=(j/12.-1.),((j+1)/12.-1.)
        roof.add([curve(a,-130.242),curve(a,-120.163),curve(b,-120.163),curve(b,-130.242)],
                 [(0,1,2,3)],m.zinc)
        for x in (-130.241,-127.629,-125.114,-122.585,-120.162):
            roof.stem(curve(a,x),curve(b,x),.051,.051,steel,6)
        for x in (-130.242,-120.163):
            p,q=curve(a,x),curve(b,x)
            roof.add([p,q,(x,q[1],98.903),(x,p[1],98.903)],
                     [(0,1,2,3) if x<-126 else (0,3,2,1)],marine)
    # Map records 197 and 1327 form the double service bay in the low yard.
    x,y=-130.842,175.541
    b=out(face(x,y,-pi/2),.341)
    h=g(x-3.987,y)+.672
    b(m.doors,0.,.144,h+1.611,3.472,.257,3.413,m.iron)
    for i in range(17):
        b(m.doors,0.,.279,h+.101+.189*i,3.126,.118,.174,steel)
    for s in (-1.,1.):
        b(trim,s*1.671,.327,h+1.622,.159,.251,3.376,m.zinc)
        b(trim,s*1.417,2.023,h-.343,.159,.231,.576,m.black)
    b(site,0.,1.046,h-.592,4.652,2.152,1.184,cast)
    b(roof,0.,1.374,h+3.578,5.402,2.917,.215,steel)
    for j in range(7):
        b(trim,(j-3)*.861,1.428,h+3.392,.109,2.818,.202,m.iron)
    for s in (-1.,1.):
        m.rail.stem(b.point(2.48*s,.121,h+4.357),b.point(2.48*s,2.491,h+3.613),.041,.041,steel,7)
    end=g(x-3.907,y)+.022
    for j in range(4):
        z=h+(end-h)*(j+1)/4
        b(site,0.,2.301+.339*j,z-.621,4.65,.341,1.242,m.deck)
        b(trim,0.,2.435+.339*j,z,4.638,.063,.018,steel)
    for s in (-1.,1.):
        m.guard(b.point(s*2.183,.651,h),b.point(s*2.183,2.127,h))
        m.guard(b.point(s*2.183,2.129,h),b.point(s*2.183,3.567,end))
    for x,y,w in ((-130.335,188.13,2.124),(-130.866,156.24,1.127)):
        b=out(face(x,y,-pi/2),.392)
        h=g(x-.569,y)+.075
        portal(b,0.,h,w,1 if w<1.5 else 2)
        b(site,0.,.393,h-.303,w+.552,1.012,.606,m.grit)
        b(trim,0.,.408,h+3.057,w+.52,1.228,.164,steel)

    # The earlier studio mesh supplies east, north and south only.
    # Keep the same four sill and head datums and wrap the west face.
    b,w=m.run(-160.896,114.433,-160.862,92.196)
    pitch=w/6
    b(clad,0.,.174,94.894,w,.214,19.413,m.cream)
    b(clad,0.,.219,86.105,w+.022,.257,3.134,cast)
    b(trim,0.,.351,104.48,w+.436,.692,.481,pale)
    b(trim,0.,.367,104.737,w+.552,.747,.073,m.zinc)
    for j in range(7):
        t=(j-3)*pitch
        b(clad,t,.297,96.009,.379,.539,16.729,pale)
        for z in (91.18,95.55,99.92):
            b(trim,t,.573,z,.384,.023,.033,edge)
    for k,(bottom,top) in enumerate(((87.67,91.18),(91.18,95.55),(95.55,99.92),(99.92,104.29))):
        b(trim,0.,.371,top-.097,w+.379,.384,.209,pale)
        for j in range(6):
            u=(j-2.5)*pitch
            if not k and j>=2:
                continue
            b(clad,u,.316,(bottom+top)*.5,pitch-.341,.194,top-bottom-.229,m.cream)
            for i in range(21):
                b(trim,u+(i-10)*.153,.432,(bottom+top)*.5,.042,.093,top-bottom-.273,pale)
            h=top-bottom-1.456 if k else 2.554
            light(b,u,top-.279-h,1.291,h,2,steel,.542)
            b(trim,u,.729,top-.382-h,1.581,.295,.108,pale)
            if k and j<2:
                # Fine tendrils follow the windward jambs in the west photo.
                for s in (-1.,1.):
                    t=u+s*1.293
                    for i in range(13):
                        z=bottom+i*.331
                        p=b.point(t+.084*sin(i),.527,z)
                        q=b.point(t+.084*sin(i+1),.527,z+.331)
                        trim.stem(p,q,.018,.016,m.warm,5)
                        for _ in range(4):
                            v=t+m.rng.uniform(-.275,.275)
                            m.plants.crown(b.point(v,.554,z+m.rng.uniform(0.,.297)),
                                           (.193,.284,.172),m.rng.choice(m.foliage),m.rng,1)
    for y in (104.297,99.671,97.572,94.018):
        u=103.3145-y
        z=g(-161.44,y)+.066
        portal(out(b,.305),u,z,1.122,1)
        b(site,u,.491,z-.269,1.647,1.209,.536,m.deck)
    glass_canopy(m,out(b,.257),1.153,90.824,8.139,1.62,6)
    return m.publish(((VIEWS[0],-141.468,178.262,(-130.688,175.581,87.914),18.349),
                      (VIEWS[1],-174.177,107.302,(-160.952,102.374,94.873),17.991)))
