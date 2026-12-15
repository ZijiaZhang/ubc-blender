"""Main Mall and University Boulevard at Martha Piper Plaza.

Measured UBC lawn corners, UBC Studios July 2019 and June 2022 street views.
The parent assembly retires only the old light assembly and four post boxes.
The Scarfe stair, its globe box and all the existing walkway surfaces stay.
"""
from math import sin, cos, pi, tau, sqrt
from mathutils import Vector, Matrix
from Maquette import Form
from Campus_Access import group
from StreetStudies_LibraryWalkway import Avenue, SCANS
import Garden_Materials as gm

MODULE = 'PiperCourt'
VIEWS = ['PiperCourtEast','PiperCourtWest']
# SW, NW, NE, SE. Mast on lawn, light on the finger reaching over the walk.
MASTS = [(-100.63,-293.429,1,False),(-100.604,-266.972,-1,True),
         (-57.712,-267.016,-1,False),(-58.272,-293.712,1,True)]

# A tiny single-stroke alphabet for the Musqueam names on these two signs.
# This avoids substituting missing IPA or combining marks in Blender's Bfont.
S = [(6,7),(5,8),(2,8),(1,7),(1,5.6),(2,4.7),(5.3,3.6),(6,2.6),(6,1),(5,0),(2,0),(1,1)]
E = [(1,4),(6,4),(6,6),(5,7.5),(4,8),(2.5,8),(1,6.5),(.7,4),(1,1.5),(2.5,0),(5,0),(6,1)]
PEN = {
    's':(7,[S]), 'š':(7,[S,[(1.2,11.7),(3.5,9.6),(5.8,11.7)]]),
    'x':(7,[[(.7,8),(6.2,0)],[(.7,0),(6.2,8)]]),
    'ʷ':(7,[[(.3,11.6),(1.6,7.5),(3.3,11.1),(5,7.5),(6.3,11.6)]]),
    'ʔ':(7,[[(.5,9),(1.5,10.9),(3.3,11.5),(5.5,11),(6.4,9),(6,7.4),(3.5,4),(3.5,0)]]),
    'e':(7,[E]), 'ə':(7,[[(7-x,8-z) for x,z in E]]),
    'θ':(8,[[(4+3.1*cos(tau*i/16),5.5+5.7*sin(tau*i/16)) for i in range(17)],[(1,5.7),(7,5.7)]]),
    't':(5,[[(2,11),(2,1),(3,0),(4.7,0)],[(.2,8),(4.5,8)]]),
    'y':(7,[[(.5,8),(3.6,.3)],[(6.5,8),(2.7,-2.3),(1.5,-3.2),(0,-3.2)]]),
    '̓':(0,[[(-3,12),(-3,11),(-4,9.4)]]),
    'm':(11,[[(.8,0),(.8,8)],[(.8,6.3),(2.4,8),(4.5,8),(5.5,6.4),(5.5,0)],
             [(5.5,6.4),(7,8),(9.3,8),(10.2,6.3),(10.2,0)]])
}


def inscription(site,point,angle,title,width):
    R = Matrix.Rotation(angle,3,'Z')
    size = width/sum(PEN[c][0]+.85 for c in title)
    u = -.5*width
    for c in title:
        advance,lines = PEN[c]
        for path in lines:
            for (x,z),(X,Z) in zip(path,path[1:]):
                v = Vector((X-x,Z-z)).normalized()
                def corner(t,h,s):
                    return point+R@Vector((u+(t-s*v.y*.618)*size,0.,(h-4+s*v.x*.618)*size))
                site.words.add([corner(x,z,-1),corner(X,Z,-1),corner(X,Z,1),corner(x,z,1)],
                               [(0,1,2,3)],site.white)
        u += (advance+.85)*size


def blades(site,base,side):
    f = site.metalwork
    for h in (2.443,2.688):
        f.stem(base+Vector((0,0,h-.032)),base+Vector((0,0,h+.032)),.103,.103,site.metal,18)
    # NW points west & north. SE points east & south.
    for a,length,en,mus in ((0 if side==1 else pi,1.293,'University Blvd','šxʷyəθəstəm'),
                            (-side*pi*.5,1.073,'Main Mall','šxʷʔey̓eʔ')):
        R = Matrix.Rotation(a,3,'Z')
        p = base+R@Vector((.115+length*.5,0,2.566))
        f.box(p,(length,.046,.378),site.iron,R)
        for dz in (-.107,.105):
            f.box(base+R@Vector((.12,0.,2.566+dz)),(.114,.061,.072),site.metal,R)
        for angle in (a,a+pi):
            D = Matrix.Rotation(angle,3,'Z')
            def local(x,y,h):
                return p+D@Vector((x,y,h))
            f.box(local(0,-.027,.093),(length-.009,.011,.174),site.navy,D)
            f.box(local(0,-.027,-.093),(length-.009,.011,.174),site.ochre,D)
            site.letters(en,local(.007,-.037,.096),length-.228,angle,site.white)
            inscription(site,local(.007,-.037,-.096),angle,mus,.614 if length>1.2 else .515)
            for u in (-1,1):
                for dz in (-.094,.094):
                    f.stem(local(u*(length*.5-.036),-.035,dz),local(u*(length*.5-.036),-.04,dz),
                           .008,.008,site.metal,7)


def mast(site,x,y,side,signed):
    z = site.z(x,y)
    def q(t,h,u=0.):
        return Vector((x+u,y+t*side,z+h))
    f = site.metalwork
    f.stem(q(0,-.136),q(0,.066),.195,.195,site.cast,22)
    f.box(q(0,.082),(.241,.241,.032),site.iron)
    for dx in (-.095,.095):
        for dy in (-.095,.095):
            f.stem(q(dx,.094,dy),q(dx,.118,dy),.014,.014,site.metal,6)
    for a,b,r,R in ((.092,.161,.111,.103),(.161,5.909,.095,.057),(5.909,5.951,.063,.061)):
        f.stem(q(0,a),q(0,b),r,R,site.dark,20)
    for h in (3.114,4.537,5.122):
        f.stem(q(0,h-.037),q(0,h+.037),.094,.094,site.iron,20)
        v = 1.203 if h>5. else .918
        f.stem(q(0,h),q(v,h),.037 if h>5. else .019,.037 if h>5. else .019,site.dark,10)
    # Shallow projecting saucer with opal underlens, overlapping cast rings.
    for a,b,r,R,k in ((5.048,5.12,.251,.301,site.opal),(5.119,5.148,.326,.326,site.dark),
                      (5.148,5.255,.326,.126,site.iron),(5.255,5.278,.117,.115,site.dark),
                      (5.278,5.305,.039,.038,site.metal)):
        (site.glass if k==site.opal else f).stem(q(1.25,a),q(1.25,b),r,R,k,24)
    # The cloth bows between sleeves, without top and bottom vertices floating
    # off the arms. Use dark and sky-blue variants seen in the 2022 sequence.
    def flag(u,v):
        return q(.139+.732*u,3.12+1.411*v,.032*sin(pi*v)*sin(6.8*u+1.1*v))
    for j in range(14):
        k = site.navy if not signed else site.sky[min(4,j//3)]
        for i in range(8):
            p = [flag(a/8,b/14) for a,b in ((i,j),(i+1,j),(i+1,j+1),(i,j+1))]
            site.cloth.add([t+Vector((d,0,0)) for d in (-.002,.002) for t in p],
                           [(3,2,1,0),(4,5,6,7)],k)
    for sign in (-1,1):
        a = sign*pi*.5
        M = Matrix.Rotation(a,3,'Z')
        panel = q(.505,3.824,sign*.044)
        f.box(panel,(.338,.01,.184),site.navy,M)
        site.letters('UBC',panel+Vector((sign*.012,0,0)),.254,a,site.white)
    # Layers of temporary posters with steel fixing bands. Omit their text.
    for j in range(7):
        h = .534+j*.156
        t = site.rng.uniform(-pi,pi)
        r = .098+j*.0015
        k = site.rng.choice((site.cast,site.white,site.patch,site.white,site.amber))
        pts = [q(side*r*sin(t+u*.19),h+v,r*cos(t+u*.19)) for u in range(21) for v in (0.,.221)]
        f.add(pts,[(i,i+2,i+3,i+1) for i in range(0,40,2)],k)
    for h in (.659,1.283):
        f.stem(q(0,h),q(0,h+.021),.111,.111,site.metal,18)
    if signed:
        blades(site,q(0,0),side)
    site.block('Grass corner mast',q(0,2.616),(.201,.201,5.238))
    site.lamps.append([x,y])

def sorting(site,x,y,a):
    f = site.metalwork
    R = Matrix.Rotation(a,3,'Z')
    h = site.z(x,y)
    def q(u,v,z):
        return Vector((x,y,h))+R@Vector((u,v,z))
    for i,key in enumerate((site.green,site.metal,site.dark)):
        u = (i-1)*.603
        f.box(q(u,0,.481),(.563,.532,.893),site.tar,R)
        f.box(q(u,0,.946),(.601,.622,.029),site.iron,R)
        for d in (-1,1):
            f.box(q(u+d*.19,0,.018),(.073,.43,.076),site.iron,R)
            for j in range(9):
                t = u+(j-4)*.0643
                f.box(q(t,d*.28,.377),(.049,.031,.689),site.dark,R)
            f.box(q(u,d*.291,.817),(.574,.021,.213),key,R)
            f.box(q(u,d*.294,.575),(.396,.021,.119),key,R)
            for t in (-.179,.179):
                f.stem(q(u+t,d*.307,.575),q(u+t,d*.312,.575),.007,.007,site.iron,6)
            if i==1:
                f.stem(q(u,d*.302,.817),q(u,d*.309,.817),.079,.079,site.tar,20)
            else:
                f.box(q(u,d*.305,.817),(.287,.013,.113),site.tar,R)
            for j in range(8):
                f.box(q(u+d*.276,(j-3.5)*.067,.48),(.032,.051,.888),site.dark,R)
    site.block('Waste station',q(0,0,.47),(1.805,.607,.942),a)


def directory(site):
    f = site.metalwork
    x,y = -63.623,-262.385
    p = site.xyz(x,y)
    def at(u,v,h):
        return p+Vector((u,v,h))
    f.box(at(0,0,1.203),(.661,.125,2.368),site.navy)
    f.box(at(0,0,.066),(.706,.21,.18),site.metal)
    for d in (-1,1):
        f.box(at(.327*d,0,1.209),(.018,.151,2.372),site.metal)
        f.box(at(0,.064*d,2.327),(.632,.018,.116),site.sky[1])
        f.box(at(0,.066*d,1.043),(.532,.013,.712),site.cast)
        f.box(at(0,.066*d,1.444),(.525,.015,.022),site.white)
        site.letters('UBC',at(-.211,.079*d,2.327),.125,pi if d>0 else 0.,site.white)
        # Diagrammatic campus green and blocks only, no unverified directory text.
        for j in range(2):
            u = -.196+j*.376
            f.box(at(u,.075*d,1.043),(.086,.01,.644),site.green)
            for i in range(5):
                w = site.rng.uniform(.062,.11)
                f.box(at(u*.46,.075*d,.779+.127*i),(w,.009,.081),site.grey[i%4+1])
    site.block('North directory',at(0,0,1.187),(.665,.153,2.398))


def blue_phone(site):
    x,y = -53.6,-293.748
    h = site.z(x,y)
    f = site.metalwork
    blue = site.sky[3]
    for a,b,r,k in ((-.077,.085,.224,site.cast),(.085,.155,.185,site.dark),
                    (.155,2.41,.155,blue),(2.41,2.471,.167,site.dark),
                    (2.471,2.613,.151,site.sky[0]),(2.613,2.667,.163,blue)):
        f.stem((x,y,h+a),(x,y,h+b),r,r,k,20)
    f.box((x,y+.135,h+1.228),(.19,.068,.356),site.metal)
    f.stem((x,y+.17,h+1.157),(x,y+.181,h+1.157),.029,.028,site.red,15)
    for i in range(5):
        f.box((x,y+.171,h+1.281+i*.018),(.115,.006,.006),site.iron)
    site.block('Blue call post',(x,y,h+1.314),(.331,.336,2.66))


def build(scene):
    col = group(scene,'629 | Martha Piper Plaza · University Boulevard corners',MODULE)
    col['reference'] = 'UBC lawns 2378, 2429, 2430, 2470. UBC Studios June 2022, July 2019.'
    site = Avenue(scene,col,(-78.92,-280.195,91.8),'Piper court | ',2470)
    site.orient(0,0,0)
    def basic(name,c):
        k = site.prefix+name
        gm.basic(k,c,.612,.029,k)
        return k
    site.cloth = Form()
    site.sky = [basic('Sky '+str(i),c) for i,c in enumerate(
                ((.154,.592,.794),(.069,.361,.602),(.023,.195,.432),(.014,.081,.289),(.01,.031,.117)))]
    site.ochre = basic('Orange enamel',(.569,.102,.023))
    site.green = basic('Green enamel',(.012,.257,.136))
    for station in MASTS:
        mast(site,*station)

    # Exact v019 globe, formerly in the same mesh as the four plaza lamps.
    # Keep the original Scarfe globe collider at this same location.
    x,y = -111.08,-305.015
    z = site.z(x,y)
    for a,b,r,R in ((-.119,.145,.125,.125),(.145,.321,.125,.089),
                    (.315,3.565,.08,.057),(3.56,3.691,.061,.164)):
        site.metalwork.stem((x,y,z+a),(x,y,z+b),r,R,site.dark,18)
    for i in range(13):
        a,b = pi*(i+1)/15,pi*(i+2)/15
        site.glass.stem((x,y,z+3.919-.316*cos(a)),(x,y,z+3.919-.316*cos(b)),
                        .316*sin(a),.316*sin(b),site.opal,20)
    site.lamps.append([x,y])
    sorting(site,-101.244,-263.382,0.)
    sorting(site,-60.421,-293.863,-pi*.5)
    directory(site)
    blue_phone(site)
    site.lid(-60.962,-279.316,.347)
    site.lid(-102.093,-282.382,.602)
    for x,y,r in ((-102.21,-280.392,.134),(-102.181,-279.996,.127),(-102.157,-279.671,.084),
                  (-58.752,-283.576,.144),(-58.553,-286.361,.073),(-72.968,-260.857,.105)):
        h = site.z(x,y)
        site.repairs.stem((x,y,h-.087),(x,y,h+.027),r,r,site.iron,16)
        site.repairs.stem((x,y,h+.026),(x,y,h+.035),r*.78,r*.78,site.metal,16)
    site.put('Banner sleeves',site.cloth)
    site.finish_work()
    return site.finish([('PiperCourtEast',(-66.367,-291.482),(-58.272,-293.712),2.104,22.6),
                        ('PiperCourtWest',(-92.996,-278.344),(-100.604,-266.972),2.151,27.1)])
