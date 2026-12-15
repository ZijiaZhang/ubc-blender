"""Walter Gage Road, paved parking street and residence walk."""
from math import pi, sin, cos
from mathutils import Vector, Matrix
from Maquette import Form
from Campus_Access import group
from StreetStudies_Stadium import RoadDetail, SCANS

MODULE = 'GageRoad'
VIEWS = ['GageCrossing','GageDrive']

# Station and curb limits at the edges of parking pockets in hardscape 197.
# South and north bay groups use the same increasing Garden x order.
BAYS = ((335.34,356.46,137.76,142.97,8),(358.69,380.08,137.72,142.964,8),
        (389.9,414.41,137.85,144.503,9),(429.24,442.71,139.58,144.56,5),
        (453.88,463.35,139.75,144.715,4),(335.17,356.31,149.94,152.95,8),
        (358.75,379.98,150.06,154.8,8),(387.37,397.86,150.13,155.04,4),
        (422.73,436.41,151.82,156.6,5),(451.96,462.64,151.8,156.89,4),
        (465.11,478.31,151.74,156.92,5))


def build(scene):
    col = group(scene,'267 | Gage · Parking street',MODULE)
    col['reference'] = 'UBCV 197, 692, 6729, 710. Routes 108/2989, 3294/3996 and 7441/7447.'
    site = RoadDetail(scene,col,(379.,146.,86.),'Walter Gage | ',7447)
    z,use,rng,block,put = site.z,site.use,site.rng,site.block,site.put
    cast = use('Science | Pale aggregate',1.692)
    patch = use('Science | Patched concrete',1.597)
    grey = [use('Southern | Aggregate '+str(i),1.71) for i in range(5)]
    white = use('Southern | Ivory enamel')
    worn = use('West crossing | Worn lines')
    dark = use('Street | Graphite')
    iron = use('Science | Iron')
    metal = use('Science | Galvanized tube')
    black = use('Garden | Carbon')
    navy = use('Southern | Porcelain blue')
    amber = use('Agricultural | Ochre cap')
    blue = use('Agricultural | Tower blue')
    red = use('Agricultural | Utility red')
    opal = use('Southern | Opal globe')
    panels,brick,paint,curb,lids = Form(),Form(),Form(),Form(),Form()
    def axis(x):
        if x<397.8:
            return 146.473+.0019*(x-336.)
        return 146.59+min(1.,(x-397.8)/12.7)*1.437
    def surface(x0,x1,y0,y1,k,h=.009,form=None):
        f = panels if form is None else form
        xy = [(u,v+axis(u)) for u,v in ((x0,y0),(x1,y0),(x1,y1),(x0,y1))]
        f.add([(*p,z(*p)+h) for p in xy],[(0,1,2),(0,2,3)],k)
    for i in range(704):
        x = 328.82+i*.222
        cross = 244<=i<256
        if i%8==0:
            for j in range(4):
                a,b = x+.004+j*.444,x+.444+j*.444-.004
                if 244<=i+2*j<256:
                    continue
                for n in range(4):
                    surface(a,b,-1.571+n*.786,-.785+n*.786,cast)
        for s in (-1,1):
            if not cross:
                lo,hi = sorted((1.578*s,1.786*s))
                surface(x,x+.222,lo,hi,patch,.012)
            for j in range(11):
                a,b = sorted((s*(1.792+j*.112),s*(1.899+j*.112)))
                u = x+.111*(j%2)
                k = grey[4] if i%14<5 else rng.choice(grey[1:4])
                surface(u,u+.217,a,b,k,.013,brick)
        if cross:
            for j in range(32):
                y = -1.789+j*.112
                surface(x+.003,x+.22,y,y+.107,rng.choice(grey[2:]),.013,brick)
    for x in (342.13,366.744,381.05,390.19,409.21,439.15,464.99):
        y,h = axis(x),z(x,axis(x))
        lids.box((x,y,h+.013),(.371,.382,.027),iron)
        for i in range(8):
            a = Vector((x-.159+i*.044,y-.178,h+.036))
            b = Vector((x-.171,y+.154-i*.033,h+.036))
            lids.stem(a,b,.009,.009,metal,6)
    for x in (302.227,304.951,307.172):
        y = 147.998
        h = z(x,y)
        lids.stem((x,y,h-.027),(x,y,h+.018),.271,.271,iron,27)
        for i in range(-6,7):
            lids.box((x,y+.031*i,h+.019),(.47*(1.-(i/7)**2)**.5,.014,.008),metal)
    # Two western crossings are painted. The mid-block crossing is grey
    # pavers right through the concrete centre. East access remains open.
    for x,y,n,pitch in ((290.53,147.931,6,1.131),(311.891,147.699,6,1.117)):
        for j in range(n):
            p = Vector((x-.146*(j-2.5) if x>310 else x,y+(j-2.5)*pitch))
            for a,b in site.spans((p-Vector((1.148,0)),p+Vector((1.148,0))),.241):
                site.strip(paint,a,b,.289,-.291,rng.choice((white,white,worn)),.01)
    for x0,x1,y0,y1,n in BAYS:
        for j in range(n+1):
            x = x0+.063+j*(x1-x0-.126)/n
            for a,b in site.spans(((x,y0+.194),(x,y1-.191)),.544):
                k = blue if x0>465 and j>2 else worn
                site.strip(paint,a,b,.047,-.041,k,.016)
        y = y0 if y0<146. else y1
        for a,b in site.spans(((x0,y),(x1,y)),1.93):
            site.strip(curb,a,b,.087,-.087,patch,.079,.161,.008)
    for path in (((288.,144.46),(308.14,144.48),(310.68,144.25),(313.05,143.11),
                  (313.86,142.28),(314.63,141.1),(315.24,139.31),(315.29,115.03)),
                 ((323.054,136.14),(323.06,139.92),(323.44,140.89),(324.31,141.82),
                  (325.48,142.64),(327.08,143.13),(335.34,143.06)),
                 ((328.8,149.86),(312.08,151.11),(303.64,151.44),(288.,151.45))):
        for a,b in site.spans(path,1.537):
            low = min(abs(a.x-290.53),abs(a.x-312.),abs(a.y-142.))<1.476
            site.strip(curb,a,b,.083,-.084,cast,.017 if low else .071,.135,.008)
    for j in range(12):
        x = 322.76+j*.446
        for a,b in site.spans(((x,114.28),(x,134.991)),.697):
            site.strip(panels,a,b,.221,-.221,patch,.005)
    for i in range(9):
        y = 114.27+i*2.604
        for a,b in site.spans(((323.04,y),(328.286,y)),.414):
            site.strip(paint,a,b,.046,-.044,worn,.013)
    put('Slab joints and parking apron',panels)
    put('Paver shoulders and residence crossing',brick)
    put('Zebras and stall lines',paint)
    put('Pocket curbs',curb)
    put('Drain fan grates and iron lids',lids)

    posts,globes,signs,tower = Form(),Form(),Form(),Form()
    for x,y in ((299.61,152.177),(314.041,141.547),(329.098,151.026),(358.083,153.438),
                (380.921,151.493),(401.035,152.128),(421.283,153.217),(450.724,153.828),(481.064,152.321)):
        site.globe(posts,globes,x,y)
    post = next((ob for ob in scene.objects if ob.get('access_ref')==111),None)
    if post and not any(c.get('godot_module') for c in post.users_collection):
        col.objects.link(post)
    x,y = 385.866,142.064
    h = z(x,y)
    posts.stem((x,y,h-.076),(x,y,h+.86),.076,.076,dark,14)
    block('Residence bollard',(x,y,h+.43),(.161,.161,.862))
    x,y = 382.07,141.664
    h = z(x,y)
    for s in (-1,1):
        signs.box((x+s*1.147,y,h+.769),(.126,.143,1.743),metal)
        signs.box((x+s*1.147,y,h+.154),(.269,.287,.444),patch)
    signs.box((x,y,h+1.181),(2.186,.103,1.004),navy)
    site.letters('Walter H. Gage',(x,y+.057,h+1.413),1.681,pi,white)
    site.letters('Residence',(x+.313,y+.057,h+1.176),1.058,pi,white)
    block('Residence sign',(x,y,h+.827),(2.438,.191,1.723))
    for x,y,s in ((289.31,144.104,-1),(291.619,151.73,1),(310.912,144.001,-1),
                  (312.435,151.621,1),(386.076,142.416,-1),(386.463,150.544,1)):
        h = z(x,y)
        signs.stem((x,y,h-.06),(x,y,h+2.388),.032,.032,metal,11)
        signs.box((x,y,h+2.088),(.046,.542,.69),dark)
        for d in (-1,1):
            signs.box((x+d*.026,y,h+2.088),(.009,.516,.659),white)
            for a,b,c,e in ((-.133,-.216,.0,-.007),(.124,-.227,.0,-.007),(.0,-.007,.024,.139),
                            (.024,.139,-.142,.041),(.024,.139,.149,.036)):
                signs.stem((x+d*.041,y+a,h+2.088+b),(x+d*.041,y+c,h+2.088+e),.026,.026,black,8)
            signs.stem((x+d*.034,y+.021,h+2.299),(x+d*.056,y+.021,h+2.299),.047,.047,black,12)
        block('Crossing sign',(x,y,h+1.176),(.096,.094,2.401))
    x,y = 307.69,144.036
    h = z(x,y)
    for a,b,r,R,k in ((-.074,.046,.179,.178,cast),(.046,1.956,.166,.166,blue),
                      (1.956,2.173,.166,.164,navy),(2.173,2.385,.166,.166,blue),
                      (2.385,2.485,.159,.149,opal),(2.485,2.518,.148,.132,metal)):
        tower.stem((x,y,h+a),(x,y,h+b),r,R,k,24)
    tower.box((x,y+.149,h+1.112),(.243,.066,.352),metal)
    tower.stem((x,y+.181,h+1.05),(x,y+.207,h+1.05),.037,.037,red,11)
    tower.stem((x+.129,y,h+2.426),(x+.129,y,h+3.354),.019,.019,blue,10)
    for i in range(12):
        def arc(t):
            return x-.072+.201*cos(t*pi/12),y,h+3.354+.201*sin(t*pi/12)
        tower.stem(arc(i),arc(i+1),.019,.019,blue,9)
    tower.stem((x-.273,y,h+3.303),(x-.273,y,h+3.359),.118,.058,metal,17)
    block('Assistance tower',(x,y,h+1.259),(.362,.379,2.518))
    for x,y in ((324.987,141.381),(314.581,139.707)):
        h = z(x,y)
        signs.stem((x,y,h-.059),(x,y,h+1.877),.033,.031,metal,10)
        signs.box((x,y,h+1.878),(.581,.029,.581),amber,Matrix.Rotation(pi*.25,3,'Y'))
        for text,t,w in (('NO',1.965,.239),('EXIT',1.799,.368)):
            site.letters(text,(x,y+.021,h+t),w,pi,black)
        block('No exit',(x,y,h+.958),(.089,.089,1.917))
    put('Standards and access bollard',posts)
    put('Opal lenses',globes)
    put('Road and residence panels',signs)
    put('Blue assistance point',tower)
    return site.finish([
        ('GageCrossing',(380.922,141.831),(385.133,149.933),1.075,23.),
        ('GageDrive',(309.498,143.13),(323.456,146.774),1.238,26.)])
