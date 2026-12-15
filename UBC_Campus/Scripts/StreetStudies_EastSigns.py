"""Applied Science Lane blade and Engineering Design Centre loading approach.
Geometry in Garden metres. See Documentation/Research/StreetStudies_EastSigns.md.
"""
from math import cos, sin, pi, tau
from mathutils import Vector, Matrix
from Campus_Access import group
from Maquette import Form
from StreetStudies_LibraryWalkway import Avenue, SCANS
import Garden_Materials as gm

MODULE = 'EastSigns'
VIEWS = ['EastLaneBlade','DesignLoading']
MAST = (112.704,-574.382)
POST = (66.629,-693.088)
HATCH = (66.664,-694.584)


def lane(s):
    # August 2024, 2275 and 2282 East Mall. The cast base sits on the
    # narrow dark soldier course at the lawn, south of tree 2195.
    x,y = MAST
    h = s.z(x,y)
    f = Form()
    def q(u,v,w):
        return Vector((x+u,y+v,h+w))
    for a,b,r,t,k in ((-.115,.047,.261,.246,s.cast),(.047,.071,.231,.231,s.iron),
                      (.071,.147,.231,.134,s.dark),(.147,.196,.132,.127,s.dark),
                      (.196,.217,.144,.144,s.iron),(.217,.915,.122,.115,s.dark),
                      (.915,.934,.127,.127,s.iron),(.934,.958,.119,.121,s.dark),
                      (.958,.978,.131,.131,s.iron),(.978,1.065,.119,.069,s.dark),
                      (1.065,5.244,.069,.046,s.dark)):
        f.stem(q(0,0,a),q(0,0,b),r,t,k,20)
    # Recessed vertical service cover. The upper bend is obscured by
    # foliage, using the adjacent East Mall streetlight section.
    f.box(q(0,-.114,.591),(.074,.012,.258),s.iron)
    for a in (.49,.692):
        f.stem(q(0,-.118,a),q(0,-.126,a),.007,.007,s.metal,6)
    for j in range(8):
        a,b = [q(.235*(1-cos(t)),0,5.244+.235*sin(t)) for t in (pi*j/16,pi*(j+1)/16)]
        f.stem(a,b,.046,.046,s.dark,12)
    f.box(q(.458,0,5.473),(.539,.218,.086),s.dark)
    f.box(q(.549,0,5.521),(.265,.188,.024),s.iron)
    s.glass.box(q(.491,0,5.416),(.408,.186,.032),s.opal)
    s.lamps.append([x,y])
    s.block('Lane standard',q(0,0,2.671),(.214,.214,5.342))

    # Double band fixing. The display reads 'Applied Science' (singular),
    # with 'Lane' on the smaller line to its right. The local GIS road
    # name uses the plural. Preserve the actual public-facing wording.
    for dz in (-.061,.061):
        p = 2.916+dz
        f.stem(q(0,0,p-.018),q(0,0,p+.018),.073,.073,s.metal,18)
        f.box(q(.095,0,p),(.075,.059,.033),s.metal)
        f.stem(q(.113,-.035,p),q(.113,.035,p),.009,.009,s.iron,6)
    centre = q(.745,0,2.916)
    f.box(centre,(1.259,.027,.201),s.metal)
    for side in (-1,1):
        a = 0. if side<0 else pi
        D = Matrix.Rotation(a,3,'Z')
        def at(u,v,w):
            return centre+D@Vector((u,v,w))
        f.box(at(0,-.016,0),(1.254,.008,.195),s.enamel,D)
        s.letters('Applied Science',at(-.027,-.024,0),.856,a,s.white)
        s.letters('Lane',at(.521,-.024,.043),.154,a,s.white)
        # White crest silhouette. No guessed block number or tiny text.
        pts = [at(-.528+u,-.024,v) for u,v in
               ((-.047,.062),(-.041,-.027),(-.025,-.047),(0,-.06),
                (.025,-.047),(.041,-.027),(.047,.062))]
        f.add(pts,[tuple(range(7))],s.white)
        f.box(at(-.528,-.026,.032),(.078,.006,.036),s.enamel,D)
        s.letters('UBC',at(-.528,-.032,.032),.064,a,s.white)
        for dx in (-.604,.602):
            f.stem(at(dx,-.018,0),at(dx,-.026,0),.006,.006,s.iron,6)
    s.put('Applied Science Lane and band clamps',f)


def reserved(s):
    # Oblique face toward the loading apron. Shaped aluminium backing,
    # two rear clamps and a replaceable gold field on navy enamel.
    x,y = POST
    h = s.z(x,y)
    a = -.116
    R = Matrix.Rotation(a,3,'Z')
    p = Vector((x,y,h))
    def at(u,v,w):
        return p+R@Vector((u,v,w))
    m = Form()
    m.stem(at(0,0,-.131),at(0,0,2.091),.031,.03,s.metal,12)
    m.stem(at(0,0,.019),at(0,0,.057),.048,.048,s.iron,12)
    for z in (1.721,2.021):
        m.stem(at(0,0,z-.014),at(0,0,z+.014),.038,.038,s.iron,12)
        m.box(at(0,-.033,z),(.207,.021,.028),s.metal,R)
    def panel(w,d,b,y,k):
        points = []
        for i,(u,v) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))):
            for j in range(4):
                t = i*pi/2+j*pi/6
                points.append(at((w/2-b)*u+b*cos(t),y,1.871+(d/2-b)*v+b*sin(t)))
        m.add(points,[tuple(range(len(points)))],k)
    m.box(at(0,-.046,1.871),(.306,.009,.477),s.metal,R)
    panel(.317,.487,.021,-.052,s.white)
    panel(.301,.471,.016,-.054,s.enamel)
    m.box(at(0,-.055,1.826),(.299,.004,.203),s.gold,R)
    for text,z,width in (('RESERVED',2.056,.265),('24 HOURS',1.976,.231),
                         ('LOADING',1.892,.229),('ZONE',1.831,.131)):
        s.letters(text,at(0,-.061,z),width,a,s.white)
    for u in (-.131,.131):
        for z in (1.721,2.021):
            m.stem(at(u,-.053,z),at(u,-.062,z),.006,.005,s.metal,6)
    s.put('Reserved loading zone',m)
    s.block('Loading sign post',at(0,0,1.048),(.073,.073,2.105))

def hatch(s):
    # The southern end of bed 11973 meets the apron on 569. Confine the
    # whole insert to hardscape north of roadway 119 and south of the
    # planting. Each chequer follows the same height grid as its leaf.
    x,y = HATCH
    metal = Form()
    def at(u,v,w):
        return Vector((x+u,y+v,s.z(x+u,y+v)+w))
    def panel(a,b,c,d,h,k,n,m):
        pts = [at(a+(b-a)*i/n,c+(d-c)*j/m,h) for j in range(m+1) for i in range(n+1)]
        for j in range(m):
            for i in range(n):
                t = j*(n+1)+i
                metal.add([pts[t],pts[t+1],pts[t+n+2],pts[t+n+1]],[(0,1,2),(0,2,3)],k)
    panel(-.548,.548,-.429,.429,.016,s.cast,12,10)
    panel(-.495,.495,-.385,.385,.019,s.tar,12,10)
    for sign in (-1,1):
        x0 = -.483 if sign<0 else .005
        x1 = x0+.478
        cols,rows = 14,22
        grid = [[at(x0+(x1-x0)*i/cols,-.372+.744*j/rows,.024)
                 for i in range(cols+1)] for j in range(rows+1)]
        for i in range(cols):
            for j in range(rows):
                a,b,c,d = grid[j][i],grid[j][i+1],grid[j+1][i+1],grid[j+1][i]
                metal.add([a,b,c,d],[(0,1,2),(0,2,3)],s.oxide if sign<0 else s.rust)
                if i in (0,13) or j in (0,21) or ((i<3 if sign>0 else i>10) and j in (3,4,5,16,17,18)):
                    continue
                # Low diamond-shaped ribs with burnished tips. Alternate
                # the long diagonal to resolve the stamped chequer pattern.
                u = (b-a)*.5
                v = (d-a)*.5
                t = 1. if (i+j)%2 else -1.
                axis = (u+t*v)*.577
                cross = (v-t*u)*.167
                centre = (a+b+c+d)*.25
                metal.add([centre+axis,centre+cross,centre-axis,centre-cross,
                           centre+Vector((0,0,.0027))],
                          [(0,1,4),(1,2,4),(2,3,4),(3,0,4)],s.rubbed)
        for q in (-1,1):
            u,v = sign*.079,q*.214
            panel(u-.011,u+.011,v-.053,v+.053,.026,s.tar,1,3)
            metal.stem(at(u,v-.045,.028),at(u,v+.045,.028),.005,.005,s.iron,7)
            for i in (-1,1):
                metal.stem(at(u,v+i*.049,.024),at(u,v+i*.049,.029),.008,.008,s.tar,9)
            u,v = sign*.457,q*.302
            metal.stem(at(u,v,.022),at(u,v,.029),.012,.011,s.iron,8)
            metal.stem(at(u,v,.028),at(u,v,.031),.005,.005,s.tar,6)
        for v in (-.314,.315):
            metal.stem(at(sign*.479,v-.039,.025),at(sign*.479,v+.039,.025),
                       .009,.009,s.oxide,9)
    s.put('Engineering Road split chequer plate',metal)


def build(scene):
    col = group(scene,'639 | East Mall · Lane and Design Centre approaches',MODULE)
    col['reference'] = 'Routes 1573, 3237, 6499, 7224. Beds 2177, 11973. EDC VBL10064.'
    site = Avenue(scene,col,(91.,-636.,95.),'East signs | ',11973)
    site.orient(0.,0.,0.)
    def coat(title,rgb,r,m):
        name = site.prefix+title
        gm.basic(name,rgb,r,m,name)
        return name
    site.enamel = coat('Blue enamel',(.014,.042,.176),.317,.135)
    site.gold = coat('Faded ochre',(.444,.214,.069),.467,.103)
    site.oxide = coat('Oxide',(.141,.072,.054),.726,.282)
    site.rust = coat('Iron red',(.186,.085,.049),.661,.298)
    site.rubbed = coat('Rubbed chequers',(.211,.138,.109),.498,.571)
    lane(site)
    reserved(site)
    hatch(site)
    site.put('Lamp lens',site.glass)
    return site.finish([('EastLaneBlade',(120.371,-595.182),MAST,2.689,42.7),
                        ('DesignLoading',(63.452,-697.214),(67.162,-692.873),1.163,21.9)])
