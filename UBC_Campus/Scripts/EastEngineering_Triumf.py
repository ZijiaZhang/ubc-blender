"""TRIUMF House, 5835 Thunderbird Boulevard.

The guesthouse has opposite gabled elevations, an east entrance court,
a low porch at the bike path and a stepped planted perimeter.
"""
from math import atan2, ceil, cos, pi, sin, tau

from mathutils import Matrix, Vector

from EastEngineering_Facades import Exterior, Face, edge


MODULE = 'TriumfHouse'
UID = 'VBL10320'
VIEWS = ('TriumfFront','TriumfNorth')
CAST = 'Architecture/concrete_wall_007_base.jpg'
CEDAR = 'Architecture/fine_grained_wood_base.jpg'
SCANS = {
    'TRFH | Granite': (CAST,[1.287,1.314,1.363]),
    'TRFH | Granite shadow': (CAST,[.793,.752,.699]),
    'TRFH | Flagstone': (CAST,[1.198,1.249,1.311]),
    'TRFH | Dark shingles': (CAST,[.268,.312,.388]),
    'TRFH | Cedar grey': (CEDAR,[1.757,1.682,1.548]),
    'TRFH | Cedar shadow': (CEDAR,[1.331,1.287,1.212]),
    'TRFH | Covered porch': (CEDAR,[1.966,1.473,1.031]),
}
P = [
    (535.3882,-953.9537),(535.4072,-942.4263),(512.9690,-942.4416),(512.9711,-943.9642),
    (506.1179,-943.9648),(506.1215,-949.0419),(504.7473,-949.0402),(504.7447,-957.4655),
    (517.1779,-957.4791),(517.1765,-960.0607),(534.0902,-960.0884),(534.1004,-953.9519),
]


def build(scene):
    e = Exterior(scene,'TRIUMF House',MODULE,UID,'TRFH',
                 'UBC VBL10320, NRCan 1 m surface model and 2023 TRIUMF House photographs',SCANS)
    granite,washed,paving,roof,cedar,darkwood,porch = e.scans
    casing = e.paint('Porcelain paint',(.821,.802,.743),.435,.118)
    silver = e.paint('Silver cedar',(.419,.443,.45),.568,.062)
    honey = e.paint('Cream lap siding',(.608,.55,.466),.64,.054)
    grey = e.paint('Grey shingle',(.391,.414,.434),.657,.063)
    soot = e.paint('Gutter',(.112,.119,.128),.444,.433)
    steel = e.paint('Patinated metal',(.073,.061,.058),.314,.512)
    joint = e.paint('Dark brown joint',(.165,.137,.108),.611,.021)
    bronze = e.paint('Shopfront',(.136,.082,.047),.393,.353)
    ivory = e.paint('Drawn blinds',(.697,.691,.587),.702,.044)
    green = e.paint('Bottle green',(.021,.082,.047),.784,.014)
    lightgreen = e.paint('Leaf tips',(.077,.157,.051),.781,.032)
    timber = e.paint('Bark',(.088,.058,.042),.831,.019)
    course = e.form('Weatherboards and staggered shingles')
    frames = e.form('Painted wood casing')
    eaves = e.form('Raked fascia and shingle courses')
    gables = e.form('Gabled roof shells')
    verandah = e.form('Porch and front supports',True)
    trees = e.form('Layered beds and porch trees')
    wall = e.form('Stone walls',True)
    detail = e.form('Paver and metal details')
    rng = e.rng
    z0 = 96.34
    ridge = 111.382
    sill = 107.47

    def siding(f,a,b,lo,hi,tint,shake=False,d=.043):
        n = ceil((hi-lo)/.162)
        step = (hi-lo)/n
        for j in range(n):
            z = lo+step*(j+.5)
            mat = tint
            if shake and rng.random()<.13:
                mat = silver
            f.put(course,(a+b)/2,d,z,b-a-.005,.107,step-.009,mat)
            if shake:
                count = ceil((b-a)/.391)
                for i in range(count):
                    x = a+(i+.276+.426*(j%2))*(b-a)/count
                    f.put(course,x,d+.058,z,.007,.011,step-.007,joint)
        for x in (a+.054,b-.054):
            f.put(frames,x,d+.073,(hi+lo)/2,.113,.109,hi-lo+.066,casing)
    def sash(f,u,z,w,h,n=2):
        a,b = u-w/2,u+w/2
        e.window(f,a,b,z,z+h,n,1,.196,casing)
        for s in (-1,1):
            f.put(frames,u+s*(w/2+.067),.214,z+h/2,.144,.128,h+.333,casing)
        f.put(frames,u,.243,z+h+.086,w+.287,.14,.183,casing)
        f.put(frames,u,.264,z-.081,w+.362,.227,.138,casing)
        f.put(frames,u,.277,z+.357*h,w,.106,.068,casing)
        for j in range(n):
            if rng.random()<.487:
                t = rng.uniform(.137,.931)
                x = a+w*(j+.5)/n
                f.put(frames,x,.221,z+h-t/2-.059,w/n-.079,.024,t,ivory)
                for i in range(ceil(t/.06)):
                    f.put(frames,x,.235,z+h-.082-i*.06,w/n-.081,.009,.011,washed)
    def roofplane(a,b,c,d,n):
        # From the eave toward the ridge, separate small shadow lips
        # catch daylight across a stepped asphalt roof.
        a,b,c,d = map(Vector,(a,b,c,d))
        normal = (b-a).cross(d-a)
        gables.add((a,b,c,d),[(0,1,2,3) if normal.z>0 else (3,2,1,0)],roof)
        for j in range(n):
            x,y = a.lerp(d,j/n),b.lerp(c,j/n)
            e.span(eaves,x,y,.033,.022,soot)
        e.span(eaves,a,b,.118,.139,casing)
        e.span(eaves,c,d,.139,.091,roof)
    def gable(xa,xb,y,half,base,peak):
        for sign in (-1,1):
            roofplane((xa-.317,y+sign*(half+.303),base-.197),
                      (xb+.317,y+sign*(half+.303),base-.197),
                      (xb+.317,y,peak),(xa-.317,y,peak),37)
            p = (xa-.279,y+sign*(half+.339),base-.221)
            q = (xb+.279,y+sign*(half+.339),base-.221)
            e.span(eaves,p,q,.109,.134,soot)
        for x,s in ((xa,-1),(xb,1)):
            f = Face(x,y,s*pi/2)
            gables.add((f.point(-half,0.,base-.033),f.point(half,0.,base-.033),
                        f.point(.0,.0,peak)),[(0,1,2)],grey if s>0 else honey)
            for j in range(1,ceil((peak-base)/.162)):
                h = base+j*.162
                w = half*(peak-h)/(peak-base)
                f.put(eaves,0.,.023,h,2*w,.049,.014,joint)
            for sign in (-1,1):
                e.span(eaves,f.point(sign*(half+.313),.329,base-.237),f.point(0.,.329,peak),
                       .168,.201,casing)
                e.span(eaves,f.point(sign*(half+.313),.212,base-.188),f.point(0.,.212,peak-.047),
                       .329,.111,porch)
    # The longer survey extent at the front is the covered approach.
    # Keep the central guesthouse block in line with door marker 114.
    e.prism([P[0],P[1],P[2],P[3],P[4],P[5],(506.114,-953.946)],95.901,sill,silver)
    e.prism([P[6],P[7],P[8],(517.175,-949.032)],95.967,106.972,honey)
    e.prism([P[8],P[9],P[10],P[11],(517.17,-953.928)],95.781,100.126,darkwood)
    gable(506.118,534.383,-948.187,5.767,sill,ridge)
    gable(504.743,517.171,-953.259,4.215,106.974,110.921)
    gable(529.311,535.413,-946.786,3.793,107.032,111.214)
    # Pitched southern return over a lower row of rooms.
    roofplane((517.042,-960.359,100.172),(534.318,-960.359,100.172),
              (534.318,-953.833,103.849),(517.042,-953.833,103.849),39)
    for x,y,w in ((514.793,-955.47,4.354),(531.428,-954.937,4.236)):
        gables.box((x,y,104.466),(w,3.936,5.896),honey)
        for sign in (-1,1):
            roofplane((x+sign*(w/2+.311),y-2.347,107.12),
                      (x+sign*(w/2+.311),y+2.138,107.12),
                      (x,y+2.138,110.678),(x,y-2.347,110.678),25)
        f = Face(x,y-1.979,0.)
        siding(f,-w/2,w/2,101.507,107.36,honey)
        gables.add([(x-w/2,y-1.978,107.356),(x+w/2,y-1.978,107.356),(x,y-1.978,110.689)],
                   [(0,1,2)],honey)
        for j in range(2):
            sash(f,0.,102.39+j*2.659,1.733,1.511,2)
    # Gable windows face the entrance. The three banks of four lights
    # sit one above the next, with a small vent under the peak.
    east = Face(535.405,-948.536,pi/2)
    siding(east,-5.408,6.08,96.293,sill,grey,True)
    siding(east,1.039,5.58,99.417,107.148,grey,True,.128)
    for i in range(3):
        sash(east,1.79,99.904+i*2.733,2.849,1.607,4)
    e.grille(east,1.74,108.446,.691,1.063,13,.174)
    for j in range(2):
        sash(east,-3.461,99.936+j*2.737,1.198,.744,2)
    for h in (99.317,101.938,105.031):
        east.put(frames,.27,.166,h,11.537,.161,.111,casing)
    f = Face(504.739,-953.241,-pi/2)
    siding(f,-4.202,4.202,96.429,106.972,honey)
    for j in range(3):
        sash(f,1.381,99.773+j*2.537,.764,1.718,1)
        if j!=1:
            sash(f,-1.977,99.784+j*2.537,1.541,1.564)
    # Main residential sides and returns use shallow clapboard relief.
    for i,n,lo,hi in ((1,6,96.444,sill),(3,2,96.477,107.347),
                      (7,3,96.353,106.929),(9,5,96.374,100.106),
                      (10,2,96.336,100.089)):
        f,L = edge(P,i)
        siding(f,.0,L,lo,hi,honey)
        for k in range(n):
            for j in range(1 if i in (9,10) else 4):
                if j==3 and i==7 and k==2:
                    continue
                sash(f,(k+.5)*L/n,lo+.778+j*2.686,1.516 if k%3 else 1.77,1.496,2)
    for x,y in ((508.337,-946.143),(532.51,-948.694)):
        gables.box((x,y,110.756),(.789,.641,1.88),darkwood)
        eaves.box((x,y,111.764),(.921,.784,.137),soot)
        for dx in (-.189,.189):
            eaves.stem((x+dx,y,111.721),(x+dx,y,112.069),.109,.122,soot,10)
            eaves.stem((x+dx,y,112.01),(x+dx,y,112.106),.158,.158,e.zinc,10)

    # Broad porch, white paired posts, stone planters and a double
    # glass door facing route 2391. Back porch adjoins the west path.
    f,h = e.door(114,535.57,-948.54,pi/2,2,bronze,True,.893)
    for s in (-1,1):
        a,b = sorted((s*1.027,s*1.636))
        e.window(f,a,b,h+.252,h+2.434,1,1,.113,casing,True)
        f.put(frames,s*2.371,.218,h+2.037,.151,.177,.383,e.opal)
        sash(east,s*3.191,h+.593,1.693,1.763,2)
    for x0,x1,y0,y1,z in ((535.334,538.189,-957.062,-942.022,99.139),
                          (502.216,504.831,-957.599,-950.079,99.006)):
        high = x0 if x0>520 else x1
        low = x1 if x0>520 else x0
        length = y1-y0
        roofplane((low,y0,z),(low,y1,z),(high,y1,z+.632),(high,y0,z+.632),17)
        eaves.box(((x0+x1)/2,(y0+y1)/2,z-.047),(x1-x0,length,.112),porch)
        eaves.box((low,(y0+y1)/2,z-.02),(.156,length,.213),casing)
        eaves.box((low,(y0+y1)/2,z+.089),(.222,length,.077),soot)
        for y in ((-956.563,-953.943,-950.332,-946.614,-942.643) if x0>520 else (-956.99,-954.433,-950.64)):
            x = low+(.221 if x0<520 else -.221)
            t = e.ground(x,y)
            for s in (-1,1):
                verandah.box((x,y+s*.127,(t+z)/2),(.134,.139,z-t),casing)
            verandah.box((x,y,t+.19),(.231,.482,.383),granite)
            verandah.box((x,y,z-.206),(.288,.502,.218),casing)
            detail.box(((x+high)/2,y,z-.128),(.243,.254,.042),e.opal)
    e.pavement(535.713,539.237,-950.238,-946.871,paving,.537)
    e.pavement(539.239,542.747,-952.939,-946.377,paving,.528)
    e.pavement(494.639,504.534,-952.663,-951.088,paving,.77)
    for y,x0,x1 in ((-946.499,536.237,539.037),(-950.533,536.284,539.039),
                    (-945.916,539.131,541.367),(-953.323,539.157,541.493),
                    (-952.823,500.462,503.943)):
        h = e.ground((x0+x1)/2,y)
        wall.box(((x0+x1)/2,y,h+.161),(x1-x0,.348,.477),washed)
        wall.box(((x0+x1)/2,y,h+.453),(x1-x0+.116,.433,.113),granite)
        for j in range(4):
            for i in range(ceil((x1-x0)/.293)):
                detail.box((x0+i*.293,y+(1 if y<-949 else -1)*.181,h+.064+.089*j),
                           (.269,.037,.076),granite if rng.random()<.54 else washed)
    # The freestanding marker is a rough granite slab with a shoulder
    # at one side. Build the pinwheel cutout as six original vanes.
    marker = Face(541.872,-954.93,pi/2-.359)
    z = e.ground(541.872,-954.93)
    pts = [(-.526,-.091),(.54,-.091),(.54,.831),(.479,1.31),(.389,1.353),
           (.277,1.319),(.178,1.704),(.116,1.836),(-.389,1.852),(-.501,1.71)]
    wall.add([marker.point(x,d,z+h) for d in (.128,-.128) for x,h in pts],
             [tuple(range(10)),tuple(reversed(range(10,20)))]+[
             (i,i+10,(i+1)%10+10,(i+1)%10) for i in range(10)],granite)
    for i in range(6):
        a = tau*i/6
        vertices = []
        for sign in (-1,1):
            for j in range(9):
                t = (j if sign==-1 else 8-j)/8
                r = .014+.143*t
                theta = a+.592*t+sign*.322*sin(pi*t)
                vertices.append(marker.point(-.05+r*cos(theta),.149,z+1.536+r*sin(theta)))
        detail.add(vertices,[(j,j+1,16-j,17-j) for j in range(8)],steel)
    for text,d,w in (('TRIUMF',1.133,.792),('HOUSE',.872,.706),('5835',.588,.472),('Thunderbird Blvd.',.411,.834)):
        e.letters(marker,text,0.,.151,z+d,w,steel)
    # Small broadleaf trees, low evergreen beds and ornamental grass.
    for x,y in ((538.661,-945.512),(538.634,-952.067),(501.43,-949.191)):
        h = e.ground(x,y)
        p = Vector((x,y,h))
        q = p+Vector((.047,-.039,2.039))
        trees.stem(p,q,.093,.064,timber,9)
        for j in range(10):
            R = Matrix.Rotation(2.399*j,3,'Z')
            a = q+R@Vector((rng.uniform(.712,1.149),.0,rng.uniform(.387,2.582)))
            trees.stem(q,a,.037,.011,timber,6)
            trees.crown(a,(.701,.617,.751),green if j%2 else lightgreen,rng,1)
            for k in range(7):
                b = a+R@Vector((.317,.127*(k-3),.16*(k%3)))
                trees.crown(b,(.278,.277,.238),green if k%2 else lightgreen,rng,0)
    for x0,x1,y0,y1,n in ((535.863,541.412,-945.579,-942.875,35),(536.028,538.981,-956.716,-950.98,51),
                           (504.033,530.677,-962.978,-961.443,54),(500.374,503.882,-950.941,-946.843,34)):
        for j in range(n):
            x,y = rng.uniform(x0,x1),rng.uniform(y0,y1)
            z = e.ground(x,y)
            p = Vector((x,y,z+rng.uniform(.283,.868)))
            trees.crown(p,(.464,.433,.417),green,rng,1)
            for k in range(18):
                R = Matrix.Rotation(2.399*k+j,3,'Z')
                a = p+R@Vector((.369,.0,k*.036-.292))
                b = a+R@Vector((.182,.037,.108))
                w = R@Vector((.0,.079,.012))
                trees.add((a,(a+b)*.5-w,b,(a+b)*.5+w),[(0,1,2),(0,2,3)],lightgreen if k>12 else green)
    return e.finish((
        (VIEWS[0],546.356,-949.177,(535.226,-948.527,101.141),16.49),
        (VIEWS[1],501.146,-936.598,(511.349,-943.883,101.601),19.715)))
