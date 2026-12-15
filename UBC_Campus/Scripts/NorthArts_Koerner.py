"""Walter C. Koerner Library, west reading windows and the two ends. Pending user testing."""
from math import pi, sin, cos, atan2, hypot

from NorthArts_Architecture import assembly, surfaces

from NorthArts_Detail import out, lettering, glass_canopy

MODULE = "KoernerReturn"
VIEWS = ("KoernerReturnSouth","KoernerReturnNorth",)
UIDS = ("VBL10154",)
TAG = "KLIBR | "
SCANS = surfaces(TAG,0.998)


def build(scene):
    m=assembly(scene,TAG,MODULE,"474 | Library · Koerner reading room returns",
               "VBL10154, Koerner_Glass, 7 secondary entrances. Terri Meyer Boake, University of Waterloo.",
               UIDS,SCANS,residential=False)
    block,face,g,light,portal=m.block,m.face,m.g,m.light,m.portal
    core,trim,roof,clad,site=m.core,m.trim,m.roof,m.cladding,m.terrace
    steel,pale,edge,cast=m.steel,m.pale,m.edge,m.cast

    verde=m.paint("Dark green glass",(.042,.121,.114),.167,.412)
    reflected=m.paint("Green reflection",(.063,.165,.186),.146,.479)
    seam=m.paint("Expansion joint",(.085,.09,.083),.668,.136)
    alloy=m.paint("Cap",(.318,.354,.356),.348,.564)
    metal=m.paint("Standing seam",(.189,.207,.201),.406,.487)
    yellow=m.paint("Pale ochre",(.594,.487,.265),.649,.011)
    citrus=m.paint("Lime lamp",(.713,.771,.306),.364,.079)
    marker=m.paint("Yellow bollard",(.789,.488,.014),.456,.098)
    ink=m.paint("UBC blue",(.014,.053,.123),.446,.271)
    plinth=87.9248
    ledge,upper,crown=plinth+20,plinth+23.3,plinth+29.2789

    def podium(b,w):
        b(clad,0.,.211,88.077,w+.132,.222,9.208,edge)
        n=max(1,round(w/2.283))
        for k in range(5):
            for j in range(n+k%2):
                a=max(j-.5*(k%2),0.)*w/n-.5*w
                c=min(j+1-.5*(k%2),n)*w/n-.5*w
                b(trim,(a+c)*.5,.297,88.146+.554*k,c-a-.016,.179,.534,m.grit)
        n=max(1,round(w/.794))
        for j in range(n):
            u=((j+.5)/n-.5)*w
            b(m.panes,u,.336,91.659,w/n-.081,.034,1.521,verde)
            b(trim,u-w/(2*n),.414,91.668,.107,.177,1.686,cast)
        b(trim,0.,.421,90.835,w+.111,.256,.106,pale)
        b(trim,0.,.461,92.508,w+.216,.335,.178,steel)
    def diamond(b,u,z,w,h):
        # Solid panels meet around each separate punched opening. The deep
        # sloping reveal catches the low afternoon light on the west wall.
        outer=[(u-w*.5,z-h*.5),(u+w*.5,z-h*.5),(u+w*.5,z+h*.5),(u-w*.5,z+h*.5)]
        cut=[(u,z-h*.286),(u+w*.397,z),(u,z+h*.286),(u-w*.397,z)]
        pts=[b.point(p,.445,t) for p,t in outer+cut]
        for i in range(4):
            j=(i+1)%4
            trim.add([pts[i],pts[j],pts[4+i]],[(0,1,2)],yellow)
            trim.add([pts[j],pts[4+j],pts[4+i]],[(0,1,2)],yellow)
        low=[b.point(u+(p-u)*.885,.237,z+(t-z)*.888) for p,t in cut]
        for i in range(4):
            j=(i+1)%4
            trim.add([pts[i+4],pts[j+4],low[j],low[i]],[(0,1,2,3)],cast)
            trim.stem(low[i],low[j],.046,.046,alloy,6)
        m.panes.add(low,[(0,1,2,3)],m.rng.choice([verde,m.glass[3],reflected]))
        trim.stem(low[0],low[2],.027,.027,metal,5)
        m.count["lights"]+=2
    def west(p,q,n,south):
        b,w=m.run(*p,*q)
        podium(b,w)
        pitch=(w-.038)/n
        b(clad,0.,.156,100.13,w+.05,.099,15.222,seam)
        for level in range(4):
            z=plinth+6.6125+3.825*level
            for j in range(n):
                u=(j-(n-1)*.5)*pitch
                diamond(b,u,z,pitch-.034,3.798)
            for dz in (-1.377,1.379):
                b(trim,0.,.459,z+dz,w,.041,.019,edge)
            b(trim,0.,.438,z-1.889,w+.029,.102,.082,steel)
        b(trim,0.,.32,ledge-.091,w+.24,.633,.234,m.zinc)
        t0,t1=(-46.966,-25.375) if south else (-7.657,11.934)
        cap=face(p[0]-.034,(t0+t1)*.5,-pi*.5)
        light(cap,0.,ledge+.044,t1-t0,3.054,round((t1-t0)/1.563),alloy,.184)
        cap(roof,0.,.242,upper-.169,t1-t0+.159,.917,.308,metal)
        for i in range(39):
            cap(trim,(i/38-.5)*(t1-t0),.227,upper+.034,.041,.904,.077,alloy)
    west((-140.403,14.31),(-140.403,-7.676),8,False)
    west((-140.491,-25.344),(-140.434,-52.504),10,True)

    # The central spine rises above the side parapets. High glazing is
    # continuous between its projecting vertical strips.
    for p,q in (((-144.145,-7.69),(-143.405,-20.391)),
                ((-144.238,-20.391),(-143.524,-25.329))):
        b,w=m.run(*p,*q)
        podium(b,w)
        b(clad,0.,.212,104.883,w+.137,.217,24.779,metal)
        n=round(w/.259)
        for j in range(n):
            b(trim,((j+.5)/n-.5)*w,.331,99.896,.042,.106,14.413,alloy)
        light(b,-w*.354,93.072,.482,13.441,1,steel,.419)
        for k in range(3):
            light(b,0.,107.244+k*3.122,w-.298,2.954,round(w/1.33),alloy,.398)
        b(trim,0.,.344,crown-.209,w+.326,.714,.398,steel)
    # North drum and south return. The entry front remains with Koerner_Glass.
    for p,q,n in (((-140.433,-52.497),(-121.342,-52.533),9),
                  ((-137.612,16.81),(-137.614,14.323),1),
                  ((-123.981,13.479),(-123.981,16.771),2),
                  ((-137.61,14.32),(-140.401,14.31),1)):
        b,w=m.run(*p,*q)
        podium(b,w)
        for k in range(3):
            light(b,0.,92.748+k*5.018,w-.218,4.771,n,alloy,.219)
            b(trim,0.,.24,92.673+k*5.018,w+.174,.479,.179,metal)
        b(trim,0.,.318,ledge-.106,w+.193,.756,.224,steel)
    # Fluted curved upper enclosure above the projecting north plinth.
    b=face(-130.802,16.806,pi)
    podium(b,13.719)
    def arc(a,z):
        return (-130.804+6.893*a,16.78+1.362*(1-a*a),z)
    for j in range(52):
        u,v=j/26-1,(j+1)/26-1
        pts=[arc(v,92.562),arc(u,92.562),arc(u,ledge-.124),arc(v,ledge-.124)]
        trim.add(pts,[(0,1,2,3)],metal)
        trim.stem(pts[0],pts[3],.032,.032,alloy,5)
        roof.add([pts[2],pts[3],(pts[3][0],16.514,ledge-.124),(pts[2][0],16.514,ledge-.124)],
                 [(0,3,2,1)],steel)
        for z in (92.631,97.644,102.844,ledge-.102):
            trim.stem(arc(u,z),arc(v,z),.047,.047,steel,7)
    # Ground exits retain their own elevations. Two close western records
    # 1366 and 1367 use adjacent leaves below the same hood.
    for x,y,a,w,n in ((-140.405,9.492,-pi*.5,2.557,2),(-140.412,.525,-pi*.5,1.133,1),
                      (-140.405,-7.422,-pi*.5,1.114,1),(-140.442,-43.211,-pi*.5,1.107,1),
                      (-130.598,-52.519,0.,1.15,1),(-122.856,13.48,pi,1.118,1)):
        b=out(face(x,y,a),.417)
        p=b.point(0.,.229,0.)
        z=g(p.x,p.y)+.073
        if y==.525:
            z+=1.163
            b(site,0.,.776,z-.124,1.934,1.666,.248,steel)
            for j in range(8):
                k=z-(j+1)*.145
                b(site,0.,1.758+j*.319,k-.063,1.821,.326,.126,edge)
                b(trim,0.,1.901+j*.319,k-.017,1.842,.066,.041,alloy)
            for s in (-1.,1.):
                m.guard(b.point(.877*s,.39,z),b.point(.877*s,1.617,z))
                m.guard(b.point(.877*s,1.617,z),b.point(.877*s,4.139,z-1.161))
                trim.stem(b.point(.878*s,1.63,z-.104),b.point(.878*s,4.176,z-1.326),.094,.094,steel,4)
                trim.stem(b.point(.878*s,1.524,z-1.467),b.point(.878*s,1.524,z-.093),.064,.064,steel,6)
            b(trim,.752,1.674,z+.739,.518,.081,.297,ink)
        if y==9.492:
            b(m.doors,0.,.138,z+1.329,w,.181,2.717,seam)
            for j in range(17):
                b(trim,0.,.294,z+.091+j*.147,w-.143,.103,.136,steel)
            portal(b,-1.996,z,1.028,1)
            for s in (-1.,1.):
                t=b.point(1.481*s,1.143,0)
                k=g(t.x,t.y)
                core.stem((t.x,t.y,k-.081),(t.x,t.y,k+.983),.096,.096,marker,12)
        else:
            portal(b,0.,z,w,n)
            if a==-pi*.5:
                b(m.doors,0.,.199,z+1.127,w-.158,.077,2.032,alloy)
                b(trim,0.,.267,z+2.646,.256,.109,.253,citrus)
        b(site,0.,.269,z-.214,w+.389,.828,.426,m.deck)
        b(roof,0.,.555,z+3.065,w+.61,1.392,.182,alloy)
        b(trim,w*.5+.187,.123,z+1.292,.138,.171,.27,steel)
    return m.publish(((VIEWS[0],-151.812,-64.016,(-137.031,-49.497,96.243),20.972),
                      (VIEWS[1],-155.439,12.011,(-140.394,5.928,94.591),18.361)))
