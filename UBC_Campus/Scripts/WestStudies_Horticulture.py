"""Horticulture. Continue the east fork and wrap the greenhouse beds."""
from math import ceil, cos, sin, pi
from mathutils import Vector
from WestStudies_Farm import Edge, SCANS, span
from WestStudies_GeographyWalk import drain, edging, guide


VIEWS = ('HorticultureBeds','HorticultureRamp')


def paved_curve(k,line,width,across=2,edge=True):
    # Shared station normals at each bend, mitred to avoid a triangle
    # of bare ground or overlapping coplanar stones on the inside curve.
    C = [Vector(p) for p in line]
    A = [(b-a).normalized() for a,b in zip(C,C[1:])]
    N = [Vector((v.y,-v.x)) for v in A]
    n = [N[0]] + [(a+b)/(1+a.dot(b)) for a,b in zip(N,N[1:])] + [N[-1]]
    for j,(a,b) in enumerate(zip(C,C[1:])):
        count = ceil((b-a).length/1.089)
        for r in range(count):
            def place(x,y):
                v = (r+y)/count
                point = a.lerp(b,v)+n[j].lerp(n[j+1],v)*(x*width/across-width/2)
                return k.point(point,.023)
            for i in range(across):
                k.base.add([place(i+t,u) for t,u in ((.009,.009),(.991,.009),(.991,.991),(.009,.991))],
                           [(0,1,2),(0,2,3)],k.lib[5])
                k.stats['paving'] += 1
        if edge:
            for off in (-width*.5,width*.5):
                edging(k,a+n[j]*off,b+n[j+1]*off,.06,.089)


def cluster(k,x,y,height):
    q = k.point((x,y))
    for i in range(5):
        a = i*2.39+x+y
        h = height*k.r.uniform(.6,1.12)
        apex = q+Vector((.162*cos(a),.162*sin(a),h))
        k.strip.stem(q,apex,.013,.006,k.tones[0],4)
        for j in range(3):
            t = a+j*2.519
            v = q.lerp(apex,.49+j*.163)
            d = Vector((.113*cos(t),.113*sin(t),.059))
            e = Vector((-d.y,d.x,.018))*.43
            k.foliage.add([v,v+d-e,v+d*1.862,v+d+e],
                          [(0,1,2,3),(3,2,1,0)],k.tones[(i+j)%4])
        k.foliage.crown(apex,(.073,.073,.052),k.lib[2][7 if i%2 else 4],k.r,1)


def build(scene):
    k = Edge(scene,'HorticultureGardens','Horticulture walks',
             'UBC VBL10362. Ramps 1025 and 1027, planting beds 1620, 1677, 1742, 11357.',
             ['VBL10362'])
    # The fork toward door 767 and the sunken walkway west of the lane
    # have already been built. Pave the upper branch behind them.
    paved_curve(k,[(-245.817,-575.251),(-244.705,-578.462),(-241.686,-585.674),(-238.344,-589.0),
                   (-234.002,-591.332),(-231.753,-592.008)],1.811)
    paved_curve(k,[(-229.966,-592.201),(-226.514,-592.199),(-222.083,-590.863),
                   (-220.13,-589.336),(-218.853,-587.757),(-217.281,-584.911)],1.763)
    k.tile((-230.884,-593.139),(-230.884,-591.254),1.754,3,3)
    drain(k,(-231.676,-592.771),(-230.109,-592.768))
    # South and west beds against the lower gable screens. The narrow
    # break in the south planting is aligned with entrance 187.
    for x,X,y in [(-273.221,-256.804,-637.458),(-252.185,-236.991,-637.449)]:
        edging(k,(x,y),(X,y),.137,.191)
        for j in range(round((X-x)*5.28)):
            q = k.r.uniform(x+.139,X-.185),k.r.uniform(y+.327,y+1.788)
            if j%8==3:
                cluster(k,*q,k.r.uniform(.383,.646))
            else:
                k.tuft(q,k.r.uniform(.178,.383),k.r.uniform(.242,.443))
    k.tile((-254.448,-637.484),(-254.454,-635.429),4.251,3,5)
    for x,a,b,width in [(-278.931,-629.347,-602.721,4.638),
                        (-234.252,-613.886,-593.128,1.293),
                        (-234.243,-633.148,-614.794,1.074)]:
        edging(k,(x,a),(x,b),.078,.112)
        for j in range(round((b-a)*4.367)):
            q = x+k.r.uniform(.286,width),k.r.uniform(a+.226,b-.225)
            k.tuft(q,k.r.uniform(.199,.326),k.r.uniform(.221,.588))
        for j in range(7):
            y = a+(.492+j)*(b-a)/7
            cluster(k,x+.419,y,k.r.uniform(.496,.799))
    for q in [(-239.94,-589.263),(-227.632,-590.758),(-256.961,-636.578)]:
        guide(k,q,.883)
    z = k.z((-270.137,-635.251))
    h = k.z((-238.012,-588.681))
    return k.publish([(VIEWS[0],-266.318,-639.251,(-270.137,-635.251,z+1.527),19.614),
                      (VIEWS[1],-243.627,-580.012,(-238.012,-588.681,h+1.549),22.338)])
