"""West Mall at Memorial Road, continuing downhill to Lower Mall."""
from math import pi, sin, cos, tau
from mathutils import Vector, Matrix
from Maquette import Form
from Campus_Access import group
from StreetStudies_Stadium import RoadDetail, SCANS

MODULE = 'WestEdge'
VIEWS = ['WestEdgeWalk','WestEdgeCrossing']


def build(scene):
    col = group(scene,'237 | West Mall · Memorial Road',MODULE)
    col['reference'] = 'UBCV hardscape 197,159,5121,649,654,1281. Routes 2147,2161,2162,2661,2663,2667,7233,7247.'
    site = RoadDetail(scene,col,(-299.,72.,81.),'Memorial walk | ',2663)
    z,use,rng,block,put = site.z,site.use,site.rng,site.block,site.put
    cast = use('Science | Pale aggregate',1.688)
    patch = use('Science | Patched concrete',1.634)
    metal = use('Science | Galvanized tube')
    dark = use('Street | Graphite')
    tar = use('Thunderbird | Bitumen')
    asphalt = use('Lower | Resurfaced',1.69)
    hedge = [use('Science | Bent grass '+str(i)) for i in range(5)]
    white = use('Southern | Ivory enamel')
    worn = use('West crossing | Worn lines')
    stripe = use('Bosque | Faded road stripe')
    red = use('Agricultural | Utility red')
    amber = use('Agricultural | Ochre cap')
    opal = use('Southern | Opal globe')
    navy = use('Southern | Porcelain blue')
    umber = use('West crossing | Lower blades')
    wood = use('Science | Silvered slat')
    iron = use('Science | Iron')
    paint,edge,ground,slabs,leaves = Form(),Form(),Form(),Form(),Form()
    for x,y,X,Y,w in ((-271.952,67.301,-271.946,75.967,.223),(-269.261,66.715,-269.251,76.793,.224),
                      (-259.437,67.935,-259.467,79.073,.195),(-257.018,68.676,-257.047,77.56,.192),
                      (-269.231,76.784,-259.76,76.779,.207),(-267.724,79.473,-259.856,79.483,.202),
                      (-266.856,81.366,-263.612,81.366,.436),(-263.492,62.217,-259.777,62.208,.44),
                      (-274.221,68.942,-274.221,72.403,.411)):
        for a,b in site.spans(((x,y),(X,Y)),.127):
            if rng.random()<.026:
                continue
            site.strip(paint,a,b,.5*w,-.5*w,rng.choice((white,worn,worn)),.008)
    for i in range(6):
        x = -266.375+i*1.232
        for j in range(5):
            for a,b in site.spans(((x+(j-2)*.122,63.341),(x+(j-2)*.122,66.23)),.157):
                if rng.random()>(.38 if j in (1,2) else .097):
                    site.strip(paint,a,b,.06,-.059,rng.choice((white,worn)),.009)
    for path in (((-263.54,81.477),(-263.539,103.75)),((-263.462,61.977),(-263.408,38.43)),
                 ((-274.21,72.422),(-302.035,72.445))):
        for a,b in site.spans(path,.297):
            site.strip(paint,a,b,.048,-rng.uniform(.025,.046),stripe,.006)
    for i in range(8):
        for a,b in site.spans(((-251.873+i*2.713,62.95),(-251.873+i*2.713,68.23)),.412):
            if site.hit(*a)[1] not in (5,6,17):
                site.strip(paint,a,b,.047,-.048,worn,.007)
    for x,y in ((-264.,60.891),(-266.646,80.486),(-259.312,67.708)):
        for i in range(8):
            a = (x+i*.422,y)
            site.strip(ground,a,(a[0]+.422,y),.92,-.046,asphalt,.003)
    for i in range(4):
        p = Vector((-305.75,69.426+i*1.523))
        for j in range(252):
            q = p+Vector((-.272,rng.uniform(-.137,.133)))
            if abs(p.y-(69.426+i*1.523))>.527:
                q.y = .881*q.y+.119*(69.426+i*1.523)
            if rng.random()>.117:
                site.strip(ground,p,q,.014,-.024,tar,.004)
                if rng.random()<.12:
                    site.strip(ground,q,q+Vector((.206,.519)),.012,-.009,tar,.004)
            p = q
    north = ((-381.1,74.89),(-353.95,74.87),(-351.17,75.98),(-271.08,76.05),
             (-269.44,76.98),(-268.16,78.38),(-267.37,80.13),(-267.14,81.75),(-267.15,98.))
    south = ((-266.796,38.75),(-266.75,60.36),(-266.99,62.19),(-268.33,65.3),
             (-269.43,66.59),(-270.86,67.55),(-272.3,68.35),(-273.8,68.72),(-331.35,68.81))
    for path in (north,south,((-346.39,68.7),(-351.29,68.7)),((-364.76,68.69),(-379.,68.69)),
                 ((-259.59,65.33),(-259.59,39.0)),((-259.88,98.),(-259.855,82.433))):
        for a,b in site.spans(path,1.47):
            x,y = (a+b)*.5
            ramp = -273.<x<-257. and (63.15<y<68.5 or 75.951<y<80.)
            site.strip(edge,a,b,.129,-.008,patch,.016 if ramp else .074,.112,.005)
            site.strip(edge,a,b,0.,-.239,cast,.005)
            if -348.<x<-273. and y>75:
                site.strip(slabs,a,b,1.706,.134,rng.choice((cast,cast,patch)),.008,0.,.009)
    # Retained north side consists of a board-marked wall, continuous
    # coping and a low clipped hedge, interrupted by the walk at x -305.
    for path in (((-349.669,78.281),(-307.391,78.288)),((-302.37,78.28),(-293.88,78.28))):
        for a,b in site.spans(path,1.542):
            p = (a+b)*.5
            if site.hit(*p)[1]==17:
                continue
            rise = .947+.112*cos(p.x*.249)
            site.strip(edge,a,b,.466,.206,patch,rise,rise+.104,.009)
            site.strip(edge,a,b,.483,.191,cast,rise+.067,.066,.007)
            block('Retaining wall',(*p,z(*p)+rise*.5),((b-a).length,.451,rise))
            for j in range(14):
                x = rng.uniform(a.x,b.x)
                y = rng.uniform(77.993,78.231)
                h = z(x,y)
                leaves.crown((x,y,h+.202),(.206,.181,.216),rng.choice(hedge[:3]),rng,1)
    put('West Mall paint',paint)
    put('Tar and deep repairs',ground)
    put('Cast edges',edge)
    put('North sidewalk',slabs)
    if leaves.f:
        put('Clipped hedge',leaves)

    metalwork,globes,posts,signs = Form(),Form(),Form(),Form()
    for x,y in ((-270.039,64.148),(-269.181,80.943),(-258.716,63.718),(-271.093,47.08)):
        site.globe(posts,globes,x,y)
    for x in (-371.38,-346.44,-323.83,-300.26,-279.26):
        y = 76.98 if x< -354 else 77.942
        h = z(x,y)
        posts.box((x,y,h+2.186),(.083,.083,4.489),dark)
        posts.box((x,y-.377,h+4.322),(.084,.779,.083),dark)
        posts.box((x,y-.767,h+4.319),(.293,.483,.109),dark)
        globes.box((x,y-.767,h+4.262),(.246,.431,.015),opal)
        block('Square lamp',(x,y,h+2.21),(.112,.112,4.431))
    for j in range(8):
        x,y = -273.301-j*.967,66.539
        h = z(x,y)
        for s in (-1,1):
            metalwork.stem((x+.341*s,y,h-.043),(x+.341*s,y,h+.531),.023,.023,metal,10)
        for i in range(13):
            def point(t):
                return x+.341*cos(pi*t/13),y,h+.531+.341*sin(pi*t/13)
            metalwork.stem(point(i),point(i+1),.023,.023,metal,10)
        block('Bicycle hoop',(x,y,h+.431),(.711,.071,.859))
    x,y = site.lamps[0]
    for word,w,a in (('Memorial Rd',1.284,0.),('West Mall',1.102,pi*.5)):
        R = Matrix.Rotation(a,3,'Z')
        p = Vector((x,y,z(x,y)+2.78))+R@Vector((w*.5+.074,0,0))
        signs.box(p,(w,.033,.176),navy,R)
        signs.box(p-Vector((0,0,.155)),(w,.031,.127),umber,R)
        for s in (-1,1):
            site.letters(word,p+R@Vector((0,s*.019,0)),w*.798,a+(pi if s>0 else 0),white)
    for x,y in ((-257.9,63.131),(-268.634,81.457),(-352.55,66.179)):
        h = z(x,y)
        metalwork.stem((x,y,h+.073),(x,y,h+.841),.204,.229,iron,18)
        metalwork.stem((x,y,h+.846),(x,y,h+.906),.274,.156,dark,18)
        for j in range(21):
            u,v = cos(j*tau/21)*.237,sin(j*tau/21)*.237
            metalwork.stem((x+u,y+v,h+.061),(x+u,y+v,h+.836),.017,.017,metal,7)
        block('Litter bin',(x,y,h+.428),(.464,.461,.871))
    x,y = -256.737,65.256
    h = z(x,y)
    signs.box((x,y,h+1.178),(.158,.731,2.382),navy)
    signs.box((x-.069,y,h+.896),(.041,.643,.907),cast)
    site.letters('WEST MALL',(x-.087,y,h+2.052),.517,-pi*.5,white)
    for a,b,w,d in ((-.219,.584,.086,.146),(-.073,.862,.102,.221),(.194,1.11,.161,.177),
                    (.161,.653,.184,.216),(-.114,1.17,.214,.128),(-.243,.845,.081,.227)):
        signs.box((x-.094,y+a,h+b),(.005,w,d),rng.choice(hedge[:3]))
    block('Map',(x,y,h+1.183),(.18,.731,2.371))
    x,y = -254.827,65.772
    h = z(x,y)
    for i in range(5):
        metalwork.box((x+(i-2)*.084,y,h+.443),(.074,1.718,.037),wood)
    for i in range(3):
        metalwork.box((x+.19+.014*i,y,h+.568+i*.094),(.044,1.716,.081),wood)
    for s in (-1,1):
        for q in (-1,1):
            metalwork.stem((x+.16*q,y+.671*s,h-.04),(x+.138*q,y+.671*s,h+.433),.024,.024,dark,10)
        metalwork.box((x,y+s*.674,h+.404),(.423,.043,.047),dark)
        metalwork.stem((x+.139,y+.671*s,h+.411),(x+.187,y+.671*s,h+.798),.024,.024,dark,10)
    block('Bench',(x,y,h+.321),(.47,1.713,.632))
    x,y = -257.131,59.727
    h = z(x,y)
    for a,b,r,R,k in ((-.074,.174,.116,.11,iron),(.174,.712,.107,.109,red),
                      (.712,.763,.141,.14,red),(.763,.851,.14,.073,amber),(.851,.886,.053,.053,amber)):
        metalwork.stem((x,y,h+a),(x,y,h+b),r,R,k,16)
    block('Hydrant',(x,y,h+.437),(.322,.248,.888))
    put('Slatted bench, litter bins and bicycle hoops',metalwork)
    put('Pole assemblies',posts)
    put('Light diffusers',globes)
    put('Paired blades and directory',signs)
    return site.finish([
        ('WestEdgeWalk',(-320.81,76.88),(-344.062,71.03),1.144,26.),
        ('WestEdgeCrossing',(-258.718,66.581),(-271.97,65.672),1.29,24.)])
