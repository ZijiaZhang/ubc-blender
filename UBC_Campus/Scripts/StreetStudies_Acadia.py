"""Acadia Road at Fairview Place and Crooked Branch Road."""
from math import cos, sin, pi, tau, sqrt
from mathutils import Matrix, Vector
from Maquette import Form
from Campus_Access import group
from StreetStudies_Stadium import RoadDetail, SCANS

MODULE = 'AcadiaRoad'
VIEWS = ['AcadiaCrossing','AcadiaDrive']


def build(scene):
    col = group(scene,'207 | Acadia · Fairview Place',MODULE)
    col['reference'] = 'UBCV hardscape 197,574,577. Route 7601, 4995–4996, 4880, 1900, 1910.'
    site = RoadDetail(scene,col,(934.,-1018.,101.),'Acadia Road | ',7601)
    z,use,block,put,rng = site.z,site.use,site.block,site.put,site.rng
    grey = [use('Southern | Aggregate '+str(i),1.737) for i in range(5)]
    cast = use('Science | Pale aggregate',1.71)
    metal = use('Science | Galvanized tube')
    black = use('Garden | Carbon')
    iron = use('Science | Iron')
    rust = use('Agricultural | Oxidised drain')
    red = use('Agricultural | Utility red')
    yellow = use('Bosque | Faded road stripe')
    white = use('Southern | Ivory enamel')
    worn = use('West crossing | Worn lines')
    grass = [use('Science | Bent grass '+str(i)) for i in range(5)]
    dirt = use('Science | Packed earth')
    X,Y = 935.614,-1018.824
    island,garden,service = Form(),Form(),Form()

    # Concrete outer collar, low segmented paver apron and cast planter lip.
    def polar(a,r,h):
        x,y = X+r*cos(a),Y+r*sin(a)
        return x,y,z(x,y)+h
    def annulus(f,r,R,h,H,n,k,joint=.0,stagger=.0):
        for j in range(n):
            a = (j+stagger)*tau/n+joint*.5/r
            b = (j+stagger+1)*tau/n-joint*.5/r
            pts = (polar(a,r,h),polar(a,R,H),polar(b,R,H),polar(b,r,h))
            f.add(pts,[(0,1,2),(0,2,3)],rng.choice(k))
    annulus(island,2.698,2.909,.064,.013,64,[cast],.004)
    for j in range(6):
        r = 1.612+.181*j
        annulus(island,r+.003,r+.177,.104-j*.0066,.097-j*.0066,
                36+j*4,grey[2:],.006,.5*(j%2))
    annulus(island,1.328,1.61,.104,.104,40,[cast],.004)
    annulus(island,1.324,1.344,.248,.103,52,[grey[1]])
    annulus(island,1.169,1.324,.253,.248,52,[cast],.003)
    annulus(island,1.165,1.169,.212,.253,52,[grey[1]])
    for j in range(70):
        island.add([(X,Y,z(X,Y)+.217),polar(tau*j/70,1.166,.214),
                    polar(tau*(j+1)/70,1.166,.214)],[(0,1,2)],dirt)
    for i in range(650):
        a,r = rng.uniform(0,tau),1.127*sqrt(rng.random())
        x,y,h = polar(a,r,.207)
        if (x-X+.259)**2+(y-Y+.472)**2<.118:
            continue
        o = Vector((x,y,h))
        for j in range(4):
            t = rng.uniform(0,tau)
            v = Vector((cos(t)*.129,sin(t)*.129,rng.uniform(.046,.238)))
            q = Vector((-v.y,v.x,.011))*.192
            garden.add([o,o+v*.58-q,o+v,o+v*.54+q],[(0,1,2),(0,2,3)],rng.choice(grass))
    for x,y,lift,r in ((X-.259,Y-.472,.232,.326),(X-1.703,Y+.457,.13,.277),
                       (929.731,-995.839,.013,.306)):
        h = z(x,y)+lift
        service.stem((x,y,h-.071),(x,y,h),r,r,iron,32)
        service.stem((x,y,h),(x,y,h+.005),r*.933,r*.924,rust,32)
        for j in range(-7,8):
            w = 1.8*sqrt(r*r-(r*j/8)**2)
            service.box((x,y+r*j/8,h+.008),(w,.011,.007),iron)
    block('Island core',(X,Y,z(X,Y)+.147),(1.923,1.923,.322))
    put('Apron and planted curb',island)
    put('Traffic island planting',garden)
    put('Circular iron covers',service)

    curb,road,slabs = Form(),Form(),Form()
    edges = (((900.,-992.74),(921.13,-992.8),(922.49,-992.64),(925.72,-991.73),
              (927.93,-990.16),(929.,-989.04),(929.91,-987.65),(930.34,-986.38),(930.34,-975.14)),
             ((929.075,-1055.),(929.05,-1034.79),(930.41,-1033.16),(930.72,-1032.44),
              (930.77,-1026.66),(930.6,-1025.34),(928.8,-1020.47),(928.63,-1018.22),
              (928.8,-1017.22),(930.6,-1011.46),(930.83,-1009.01),(930.71,-1007.73),
              (930.24,-1005.66),(929.37,-1004.16),(928.57,-1003.1),(927.08,-1001.7),
              (923.27,-999.59),(921.04,-999.22),(914.55,-999.22),(914.55,-1001.75),(900.,-1001.72)),
             ((939.858,-972.),(939.89,-1007.1),(940.31,-1009.03),(940.88,-1010.52),
              (941.57,-1011.62),(943.32,-1013.65)),
             ((943.26,-1024.42),(940.39,-1029.64),(940.15,-1031.7),(940.09,-1055.)))
    for path in edges:
        for a,b in site.spans(path,1.05):
            m = (a+b)*.5
            low = abs(m.y+1030.481)<1.67 or (abs(m.x-927.229)<1.59 and m.y>-1006)
            site.strip(curb,a,b,.156,-.003,cast,.018 if low else .072,.111,.006)
            site.strip(curb,a,b,0.,-.214,grey[1],.007)
    for path in (((900.,-1002.876),(925.6,-1002.79),(927.33,-1003.804),(928.88,-1005.993),
                  (929.593,-1009.),(929.389,-1011.47),(927.799,-1017.28),(927.958,-1055.)),
                 ((927.604,-975.226),(927.575,-988.567))):
        for a,b in site.spans(path,1.559):
            site.strip(slabs,a,b,.774,-.774,rng.choice((cast,cast,grey[1])),.009,0.,.011)
    for x,y,n,angle in ((927.1,-996.404,9,0.),(935.21,-1030.455,7,pi*.5),
                        (944.278,-1018.748,7,0.)):
        u,v = Vector((cos(angle),sin(angle))),Vector((-sin(angle),cos(angle)))
        for i in range(n):
            m = Vector((x,y))+v*(i-(n-1)*.5)*(1.243 if n==7 else 1.052)
            for side in (-1,1):
                p = m+v*side*.153
                for j in range(7):
                    a = p+u*(j*.384-1.344)
                    site.strip(road,a,a+u*.384,.149,-.149,white if rng.random()<.72 else worn,.009)
    for path,k,w in ((((924.326,-999.37),(924.326,-996.193)),white,.414),
                     (((934.35,-1054.95),(934.351,-1032.721)),yellow,.098),
                     (((934.351,-1010.028),(934.35,-1002.77)),yellow,.097),
                     (((934.291,-988.355),(934.208,-974.376)),yellow,.097)):
        for a,b in site.spans(path,.382):
            site.strip(road,a,b,w*.5,-w*.5,k,.009)
    for i in range(11):
        a = (i-5)*.392
        if abs(a)>1.61:
            continue
        for j in range(5):
            t = a+(j-2.5)*.046
            p,q = polar(t,7.828,.009),polar(t+.046,7.828,.009)
            site.strip(road,p[:2],q[:2],.04,-.04,worn,.009)
    put('Gutter and curb',curb)
    put('Fairview walk',slabs)
    put('Three zebra crossings and approach lines',road)

    signs = Form()
    def plate(x,y,angle,height,kind):
        h = z(x,y)
        R = Matrix.Rotation(angle,3,'Z')
        p = Vector((x,y,h+height))
        def pt(a,b,d=.021):
            return p+R@Vector((a,-d,b))
        def stroke(points,r):
            for a,b in zip(points,points[1:]):
                signs.stem(pt(*a),pt(*b),r,r,black,8)
        signs.stem((x,y,h-.036),pt(0.,.134,-.034),.031,.028,metal,11)
        block('Marker',(x,y,h+height*.5),(.089,.089,height))
        if kind=='yield':
            for d,w,k in ((.0,.438,metal),(.007,.409,red),(.011,.274,white)):
                signs.add([pt(-w,w*.62,d),pt(0.,-w*1.12,d),pt(w,w*.62,d)],[(0,1,2)],k)
            signs.box(pt(0.,-.67,.004),(.872,.023,.279),white,R)
            site.letters('YIELD TO TRAFFIC',pt(0.,-.611,.019),.739,angle,black)
            site.letters('IN ROUNDABOUT',pt(0.,-.741,.019),.702,angle,black)
            return
        signs.box(p,(.628,.022,.739),metal,R)
        signs.box(pt(0.,0.,.013),(.59,.004,.703),white,R)
        if kind=='walking':
            for a in ((-.16,-.259,0.,-.026),(.142,-.263,0.,-.026),(0.,-.026,.021,.143),
                      (-.159,.007,.021,.143),(.021,.143,.158,.037)):
                stroke((a[:2],a[2:]),.029)
            signs.stem(pt(.021,.223),pt(.021,.223,.051),.049,.049,black,13)
            signs.box(pt(0.,-.293),(.433,.013,.023),black,R)
        elif kind=='keep':
            stroke(((.021,-.308),(.022,-.17),(.146,.0),(.146,.285)),.033)
            stroke(((.057,.162),(.146,.285),(.246,.162)),.029)
            signs.add([pt(-.209,.226),pt(-.209,.019),pt(-.131,-.077),
                       pt(-.061,.019),pt(-.061,.226)],[(0,1,2,3,4)],black)
        elif kind=='stop':
            for i,k,w in ((0,white,.377),(1,red,.347)):
                signs.add([pt(w*cos(j*pi/4+pi/8),w*sin(j*pi/4+pi/8),.021+i*.004) for j in range(8)],
                          [tuple(range(8))],k)
            site.letters('STOP',pt(0,0,.031),.553,angle,white)
        else:
            for word,dy,w in (('MAXIMUM',.229,.483),('30',-.006,.411),('km/h',-.247,.245)):
                site.letters(word,pt(0.,dy,.018),w,angle,black)
    for a in (0.,pi*.5,-pi*.5):
        plate(X+.97*cos(a),Y+.97*sin(a),a+pi*.5,1.309,'keep')
    for x,y,a in ((930.434,-1028.554,0.),(940.53,-1032.207,0.),
                  (945.907,-1014.739,pi*.5),(946.02,-1022.704,pi*.5)):
        plate(x,y,a,2.214,'walking')
    plate(927.872,-1005.882,pi,2.49,'yield')
    plate(926.566,-1008.897,pi,1.878,'speed')
    plate(923.266,-1000.173,-pi*.5,2.211,'stop')
    put('Traffic island arrows and approach signs',signs)
    return site.finish([
        ('AcadiaCrossing',(925.653,-1002.704),(927.134,-989.251),1.28,23.),
        ('AcadiaDrive',(931.648,-1035.227),(935.624,-1018.923),1.01,26.3)])
