"""Marine Drive Residence from Lower Mall to the sloping Commonsblock lawn."""
from math import pi, sin, cos, atan2, ceil
from mathutils import Matrix, Vector
from Maquette import Form
from Campus_Access import group
from StreetStudies_Stadium import RoadDetail, SCANS

MODULE = 'MarineWalk'
VIEWS = ['MarineApproach','MarineIntersection']


def build(scene):
    col = group(scene,'367 | Marine Drive · Commonsblock promenade',MODULE)
    col['reference'] = 'UBCV paths 428,451, parking 576. Routes 6440,6442,6444–6446,6448,6452.'
    site = RoadDetail(scene,col,(-434.,-476.,77.),'Marine walk | ',6440)
    z,use,put,rng,block = site.z,site.use,site.put,site.rng,site.block
    cast = use('Science | Pale aggregate',1.67)
    patch = use('Science | Patched concrete',1.597)
    grey = [use('Southern | Aggregate '+str(i),1.756) for i in range(5)]
    metal = use('Science | Galvanized tube')
    dark = use('Street | Graphite')
    white = use('Southern | Ivory enamel')
    opal = use('Southern | Opal globe')
    blue = use('Southern | Porcelain blue')
    sky = use('Agricultural | Tower blue')
    iron = use('Science | Iron')
    oxid = use('Agricultural | Oxidised drain')
    wood = use('Garden | Cedar',2.18)
    silver = use('Science | Silvered slat')
    setts,face,planks,stands,lens = Form(),Form(),Form(),Form(),Form()

    # A narrow rectangular running bond with metre-wide concrete bands under
    # the cross paths. The westward drift comes from the route centreline.
    for lo,hi,w,n in ((-486.14,-406.18,2.282,33),(-406.18,-399.09,1.611,23),
                      (-399.09,-385.61,1.361,19)):
        for j in range(n):
            off = (j/n*2.-1.)*w
            for i in range(-1,ceil((hi-lo)/.287)):
                u = lo+(i+j%2*.5)*.287
                x,X = max(lo,u),min(hi,u+.287)
                if X<=x+.011:
                    continue
                if any(a-.06<(x+X)*.5<b+.06 for a,b in ((-470.11,-466.43),(-443.,-440.77))):
                    continue
                y = -474.25+.00907*(x+406.18)+off
                k = rng.choice(grey[1:] if j%4 else grey)
                site.strip(setts,(x,y),(X,y+.00907*(X-x)),2*w/n-.002,.002,k,
                           rng.uniform(.009,.012),gap=.005)
    for a,b in ((-470.19,-466.351),(-443.092,-440.697)):
        for i in range(3):
            u,v = a+i*(b-a)/3,a+(i+1)*(b-a)/3
            for p,q in site.spans([(u,-476.96),(u,-471.97)],1.964):
                site.strip(face,p,q,0.,u-v+.007,cast,.015,gap=.007)
    for i in range(4):
        y = -477.812+i*1.531
        x = -406.588
        h = z(x,y)
        stands.box((x,y,h+.187),(.376,.359,.491),patch)
        stands.box((x,y,h+.436),(.347,.332,.043),iron)
        stands.box((x,y,h+.58),(.396,.373,.253),grey[i])
        block('Granite post',(x,y,h+.326),(.388,.374,.744))
    put('Promenade running bond',setts)

    # Stair and sloping return along the west edge of lawn 2582. Tie the
    # flight back to terrain at the top to keep the entrance slab unobstructed.
    stair,treads = Form(),Form()
    x0 = -479.296
    def level(y,j):
        base = z(x0,y)
        rise = max(.089,(z(x0-1.391,y)-base+.021)*.25)
        return base+rise*j+.01
    for i in range(17):
        a,b = -501.92+i*1.345,-501.92+(i+1)*1.345
        for j in range(4):
            x,X = x0-j*.348,x0-(j+1)*.348
            A,B = level(a,j+1),level(b,j+1)
            stair.add([(x,a,A),(x,b,B),(X,b,B),(X,a,A),(x,a,level(a,j)-.031),
                       (x,b,level(b,j)-.031)],[(0,1,2,3),(4,5,1,0)],cast if j%2 else patch)
            treads.add([(x-.004,a+.004,A+.004),(x-.004,b-.004,B+.004),
                        (x-.038,b-.004,B+.004),(x-.038,a+.004,A+.004)],[(0,1,2,3)],grey[3])
            if i in (2,8,14) and j in (0,2):
                p = Vector((x+.006,(a+b)*.5,(A+B)*.5-.055))
                stands.box(p,(.024,.192,.078),iron)
                lens.box(p+Vector((.015,0,0)),(.014,.154,.04),opal)
        for x,X,la,lb,ua,ub in ((x0-1.392,-482.03,level(a,4),level(b,4),
                                    level(a,4),level(b,4)),
                                   (-482.03,-485.16,level(a,4),level(b,4),
                                    z(-485.16,a)+.013,z(-485.16,b)+.013)):
            stair.add([(x,a,la),(x,b,lb),(X,b,ub),(X,a,ua)],[(0,1,2,3)],patch)
    for y,s in ((-501.92,-1),(-479.055,1)):
        h = level(y,4)
        for j in range(4):
            x = x0-(j+.5)*.348
            a = level(y,j+1)
            stair.box((x,y+s*.069,a-.446),(.347,.138,.89),cast)
        stair.box((-481.362,y+s*.069,h-.46),(1.348,.138,.92),patch)
        stair.add([(-482.03,y,h),(-485.16,y,z(-485.16,y)+.013),
                   (-485.16,y,z(-485.16,y)-.193),(-482.03,y,h-.94)],[(0,1,2,3),(3,2,1,0)],patch)
    put('West lawn stair and return',stair)['collider'] = 'mesh'
    put('Pale nosing lines',treads)

    for a,b in ((-480.09,-473.371),(-465.21,-460.433),(-457.55,-452.043),(-434.302,-429.11)):
        # Ground-following paired seat and back boards in weathered timber.
        y = -472.197
        h,H = z(a,y),z(b,y)
        slope = atan2(H-h,b-a)
        R = Matrix.Rotation(-slope,3,'Y')
        X,Y = (a+b)*.5,(h+H)*.5
        for i in range(4):
            planks.box((X,y-.213+i*.14,Y+.451),(b-a,.131,.059),
                       silver if i!=2 else wood,R)
        planks.box((X-.074,y+.314,Y+.839),(b-a-.515,.054,.173),silver,R)
        for i in range(4):
            t = .036+.308*i
            p = Vector((a+(b-a)*t,y,h+(H-h)*t))
            stands.box(p+Vector((0,0,.186)),(.087,.508,.472),oxid)
            if i in (0,2):
                stands.box(p+Vector((0,.289,.421)),(.092,.069,.879),dark)
            for j in range(4):
                q = p+Vector((0,-.213+.14*j,.479))
                stands.stem(q,q+Vector((0,0,.006)),.009,.008,metal,7)
        block('Timber seat',(X,y,Y+.271),(b-a,.624,.539))
    # Flush drainage joint at the top of the sloping lawn.
    for a,b in site.spans([(-479.092,-477.617),(-439.375,-477.309)],1.612):
        site.strip(face,a,b,.316,-.364,cast,.019,.059,.009)
        for j in range(4):
            site.strip(face,a,b,.248-.041*j,.24-.041*j,dark,.023,gap=.01)
    for x in (-470.023,-447.77):
        y = -477.733 if x<-460 else -477.536
        h = z(x,y)
        for j in range(8):
            planks.box((x,y-.221+j*.062,h+.079),(3.22,.056,.081),silver)
    put('Long slatted benches',planks,.005)
    put('Cross paths and slot drain',face)

    # Brickwork only within the mapped vehicle entrance. An open sidewalk
    # continues across Lower Mall access records 6050 and 6053.
    drive = Form()
    path = [(-385.6,-489.23),(-390.13,-489.09),(-393.58,-488.537),
            (-396.572,-487.218),(-399.31,-485.234),(-401.043,-482.61),
            (-401.634,-480.39),(-401.83,-476.028)]
    for a,b in site.spans(path,.315):
        for j in range(25):
            t = j*.147-1.83
            site.strip(drive,a,b,t+.141,t,rng.choice(grey),.011,gap=.005)
    for y in (-491.963,-491.202,-490.435,-489.669,-488.899,-488.131,-487.364,-486.598):
        for a,b in site.spans([(-385.41,y),(-382.746,y)],1.385):
            site.strip(drive,a,b,.37,-.374,cast,.012,gap=.008)
    put('Lower Mall brick drive',drive)
    for x,y in ((-405.07,-474.731),(-402.974,-478.097),(-399.454,-474.624)):
        h = z(x,y)
        stands.stem((x,y,h-.017),(x,y,h+.02),.265,.261,oxid,21)
        for i in range(-5,6):
            w = (.245**2-(i*.043)**2)**.5
            stands.box((x+i*.043,y,h+.022),(.015,w*2,.009),iron)
    x,y = -411.345,-476.868
    h = z(x,y)
    stands.box((x,y,h+1.291),(.155,.693,2.621),blue)
    stands.box((x,y,h+2.52),(.161,.698,.171),sky)
    stands.box((x+.084,y,h+1.039),(.018,.566,1.206),patch)
    for s in (-1,1):
        stands.box((x,y+s*.361,h+1.293),(.172,.038,2.67),metal)
    for word,H,w in (('UBC',2.516,.206),('Marine Drive',2.242,.509),('Residence',2.129,.415)):
        site.letters(word,(x+.092,y,h+H),w,pi*.5,white)
    block('Residence directory',(x,y,h+1.291),(.177,.765,2.621))
    for x,y in ((-407.151,-474.055),(-444.624,-472.13),(-471.009,-471.964)):
        h = z(x,y)
        stands.stem((x,y,h-.095),(x,y,h+.891),.073,.068,metal,12)
        lens.stem((x,y,h+.891),(x,y,h+.988),.065,.064,opal,12)
        stands.stem((x,y,h+.988),(x,y,h+1.064),.071,.046,metal,12)
        block('Path light',(x,y,h+.499),(.142,.142,1.084))
    put('Granite, iron and directory',stands)
    put('Recessed lights and path posts',lens)
    return site.finish([
        ('MarineApproach',(-458.084,-474.811),(-486.91,-475.076),1.761,25.),
        ('MarineIntersection',(-401.859,-474.083),(-416.866,-470.027),1.042,24.)])
