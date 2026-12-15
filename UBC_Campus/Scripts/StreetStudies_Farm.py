"""Ross Drive farm entrance, Scholars Greenway crossing and market approach."""
from math import pi, sin, cos, atan2
from mathutils import Matrix, Vector
from Maquette import Form
from Campus_Access import group
from StreetStudies_Stadium import RoadDetail, SCANS

MODULE = 'FarmWalk'
VIEWS = ['FarmDrive','FarmGate']


def build(scene):
    col = group(scene,'327 | UBC Farm · Market approach',MODULE)
    col['reference'] = 'Routes 7316,1224,1225,473,2696,2689,2618. Drive 766. Paths 742,750.'
    site = RoadDetail(scene,col,(205.,-2159.,79.),'Market approach | ',7316)
    z,use,put,rng,block = site.z,site.use,site.put,site.rng,site.block
    cast = use('Science | Pale aggregate',1.684)
    patch = use('Science | Patched concrete',1.616)
    grey = [use('Southern | Aggregate '+str(i),1.76) for i in range(5)]
    clay = use('Southern | Fire clay')
    wood = use('Garden | Cedar',2.18)
    silver = use('Science | Silvered slat')
    dark = use('Street | Graphite')
    metal = use('Science | Galvanized tube')
    light = use('Southern | Opal globe')
    white = use('Southern | Ivory enamel')
    worn = use('West crossing | Worn lines')
    amber = use('Agricultural | Ochre cap')
    navy = use('Southern | Porcelain blue')
    red = use('Agricultural | Utility red')
    green = use('Thunderbird | Vine sunlight')
    olive = use('Thunderbird | Vine shadow')
    # Rotation from survey origin at route 7316 and the western Ross sidewalk.
    theta = atan2(.57,.822)
    R = Matrix.Rotation(theta,3,'Z')
    def xy(u,v):
        return Vector((229.49,-2146.36))+(R@Vector((u,v,0))).xy
    def pos(u,v,t=0.):
        p = xy(u,v)
        return Vector((*p,z(*p)+t))

    pavement,kerbs,fixture,lum,rail = Form(),Form(),Form(),Form(),Form()
    for path in (((-40.,3.76),(-.77,3.53),(.82,3.89),(2.51,4.91),(4.78,7.91),(4.81,15.7)),
                 ((4.68,-13.48),(4.69,-7.44),(3.3,-4.77),(1.58,-3.4),(-.78,-2.74),(-42.,-2.61)),
                 ((11.93,15.51),(11.87,-.77),(12.3,-1.36),(13.85,-1.3),(13.77,-12.56)),
                 ((11.98,28.04),(11.96,23.23)),((4.94,23.79),(4.95,28.91))):
        for a,b in site.spans([xy(*p) for p in path],1.608):
            h = .024 if abs((a-xy(0,0)).dot(xy(1,0)-xy(0,0)))<1.35 else .106
            site.strip(kerbs,a,b,.079,-.079,cast,h,h+.058,.007)
            site.strip(pavement,a,b,-.083,-.287,patch,.007,gap=.007)
    for a,b in site.spans([xy(0,-12.99),xy(0,17.19)],1.734):
        site.strip(pavement,a,b,.827,-.764,cast,.012,gap=.007)
    for a,b in site.spans([xy(-2.29,-2.269),xy(-2.29,.214)],1.264):
        site.strip(pavement,a,b,.149,-.149,worn,.01,gap=.002)
    for j in range(4):
        v = -1.911+j*1.506
        for a,b in site.spans([xy(-48.673,v),xy(-46.265,v)],.658):
            site.strip(pavement,a,b,.294,-.302,white if rng.random()<.77 else worn,.009)
    path = [(-46.917,3.96),(-46.91,10.76),(-22.031,10.978),(-18.76,13.271),
            (-14.969,17.631),(-11.56,19.82),(4.66,19.82)]
    for a,b in site.spans([xy(*p) for p in path],1.868):
        site.strip(pavement,a,b,1.034,-1.064,rng.choice((cast,cast,patch)),.011,gap=.009)
    for j in range(24):
        v = 17.22+j*.196
        for i in range(-1,22):
            u = 4.898+(i+.5*(j%2))*.322
            a,b = max(4.898,u),min(11.889,u+.322)
            if b>a+.023:
                k = clay if i in (0,20) or j in (0,23) else rng.choice(grey+[clay])
                site.strip(pavement,xy(a,v),xy(b,v),.19,.002,k,.011,gap=.005)
    put('Concrete aprons, zebra and Greenway inlay',pavement)
    put('Street returns and drainage lips',kerbs,.005)

    # Cedar fence along the north edge of the drive, with buried concrete pads.
    for (a,b),n in [
        (((-36.03,5.626),(-5.043,5.539)),14),
        (((-5.043,5.539),(-5.08,11.661)),3),
    ]:
        for j in range(n+1):
            if j==0 and n==3:
                continue
            u = a[0]+(b[0]-a[0])*j/n
            v = a[1]+(b[1]-a[1])*j/n
            p = pos(u,v)
            rail.box(p+Vector((0,0,.033)),(.283,.282,.158),patch,R)
            rail.box(p+Vector((0,0,.629)),(.144,.143,1.112),wood,R)
            rail.box(p+Vector((0,0,.17)),(.151,.15,.115),metal,R)
            if j:
                q = pos(u-(b[0]-a[0])/n,v-(b[1]-a[1])/n)
                axis = p-q
                t = atan2(axis.y,axis.x)
                M = Matrix.Rotation(t,3,'Z')@Matrix.Rotation(-atan2(axis.z,axis.xy.length),3,'Y')
                for k in range(3):
                    m = (p+q)*.5+Vector((0,0,.261+.364*k))
                    rail.box(m,(axis.length-.113,.063,.153),wood if rng.random()<.74 else silver,M)
                    for s in (-1,1):
                        r = m+M@Vector((s*(axis.length*.5-.096),-.028,0))
                        rail.stem(r,r+M@Vector((0,-.018,0)),.013,.012,dark,7)
                block('Timber fence',(p+q)*.5+Vector((0,0,.574)),(axis.xy.length,.146,1.167),t)
    for u,v,s in ((2.596,15.64,1),(13.53,22.297,-1),(-51.231,-6.947,1)):
        h = 6.021 if u>0 else 4.727
        p = pos(u,v)
        site.lamps.append(list(p.xy))
        fixture.stem(p-Vector((0,0,.163)),p+Vector((0,0,.194)),.189,.14,dark,14)
        top = p+Vector((0,0,h))
        fixture.stem(p,top,.097,.052,dark,14)
        tip = top+R@Vector((s*.782,0,-.043))
        fixture.stem(top-Vector((0,0,.078)),tip,.04,.033,dark,11)
        fixture.stem(tip-Vector((0,0,.12)),tip+Vector((0,0,.02)),.208,.089,dark,16)
        lum.stem(tip-Vector((0,0,.143)),tip-Vector((0,0,.12)),.169,.207,light,14)
        block('Drive lamp',p+Vector((0,0,h*.5)),(.193,.193,h))
    for u,v in ((4.36,17.816),(4.36,21.451),(12.361,17.67),(12.361,21.36)):
        p = pos(u,v)
        for a,b,k in ((-.06,.117,dark),(.117,.602,metal),(.602,.71,amber),(.71,.954,metal),(.954,.998,dark)):
            fixture.stem(p+Vector((0,0,a)),p+Vector((0,0,b)),.102,.102,k,13)
        block('Greenway marker',p+Vector((0,0,.489)),(.206,.206,1.021))
    put('Three rail cedar fence',rail,.004)
    put('Frosted bowls',lum)

    # Farm wayfinding, with the street face turned to Ross Drive.
    angle = theta+pi*.5
    N = Matrix.Rotation(angle,3,'Z')
    p = pos(-2.81,7.08,.986)
    fixture.box(p,(1.958,.126,.923),navy,N)
    for s in (-1,1):
        fixture.box(p+N@Vector((.998*s,0,-.258)),(.074,.169,1.551),metal,N)
    for word,w,x,t in (('UBC Farm',1.094,-.304,.191),('Centre for Sustainable Food Systems',1.764,0,-.102),
                       ('3461 Ross Drive',.783,-.448,-.296)):
        site.letters(word,p+N@Vector((x,-.069,t)),w,angle,white)
    block('Farm marker',p-Vector((0,0,.283)),(2.066,.17,1.47),angle)
    p = pos(-2.76,-3.331,2.139)
    Nstop = Matrix.Rotation(angle+pi,3,'Z')
    fixture.stem(p-Vector((0,0,2.231)),p+Vector((0,0,.301)),.032,.031,metal,11)
    for d,r,k in ((.037,.368,metal),(.043,.352,white),(.049,.331,red)):
        fixture.add([p+Nstop@Vector((r*cos(i*pi/4+pi/8),-d,r*sin(i*pi/4+pi/8))) for i in range(8)],
                    [tuple(range(8))],k)
    site.letters('STOP',p+Nstop@Vector((0,-.057,0)),.517,angle+pi,white)
    block('Stop plate',p-Vector((0,0,1.028)),(.088,.09,2.28))
    p = pos(-68.139,-3.533,1.143)
    for d in (-.741,.741):
        fixture.box(p+N@Vector((d,0,-.099)),(.12,.132,2.172),wood,N)
    fixture.box(p,(1.429,.104,1.548),wood,N)
    fixture.box(p+N@Vector((0,-.065,.019)),(1.338,.024,1.398),cast,N)
    site.letters('UBC FARM',p+N@Vector((0,-.084,.595)),.842,angle,olive)
    for i in range(4):
        for j in range(4):
            fixture.box(p+N@Vector((-.464+i*.305,-.086,.331-j*.266)),(.276,.013,.221),
                        rng.choice((green,navy,olive,worn,white,patch)),N)
    for s in (-1,1):
        fixture.box(p+N@Vector((0,.249*s,.905)),(1.917,.543,.053),
                    olive,N@Matrix.Rotation(-s*.37,3,'X'))
    block('Market kiosk',p-Vector((0,0,.086)),(1.571,.217,2.145),angle)
    put('Drive fixtures, directory and field kiosk',fixture)
    return site.finish([
        ('FarmDrive',xy(6.133,2.771),xy(-5.,7.749),1.041,25.),
        ('FarmGate',xy(-59.527,.208),xy(-68.31,-2.258),1.087,27.)])
