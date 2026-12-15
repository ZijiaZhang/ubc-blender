"""Geography. The walks to both west portals and the inner court."""
from math import ceil
import bpy
import Garden_Materials as gm
from WestStudies_Farm import Edge, SCANS, span


VIEWS = ('GeographySteps','GeographyWalk')


def opal():
    key = 'West walks | Warm diffusing glass'
    m = bpy.data.materials.get(key)
    if m is None:
        m,b = gm.basic(key,(.745,.695,.554),.239,.109,key)
        b.inputs['Emission Color'].default_value = (.979,.728,.437,1)
        b.inputs['Emission Strength'].default_value = 1.82
    gm.materials[key],gm.meters[key] = m,1.
    return key


def guide(k,q,h=.822):
    x,y = q
    z = k.z(q)
    body,trim = k.lib[11],k.lib[9]
    for f,a,b,r,R,m in [(k.solid,-.086,h-.158,.082,.078,body),
                         (k.strip,.003,.031,.123,.103,trim),
                         (k.fittings,h-.163,h-.135,.087,.087,trim),
                         (k.glass,h-.136,h-.046,.076,.079,opal()),
                         (k.fittings,h-.047,h-.017,.091,.093,body),
                         (k.fittings,h-.017,h,.093,.039,body)]:
        f.stem((x,y,z+a),(x,y,z+b),r,R,m,12)
    k.stats['guides'] = k.stats.get('guides',0)+1


def edging(k,a,b,height=.102,depth=.137,spacing=.913):
    w = span(a,b)
    n = ceil(w.span/spacing)
    for j in range(n):
        u,U = (j+.5)*w.span/n,w.span/n
        H = k.z(w.p(0,u,0).xy)+height
        w.box(k.strip,0,u,H-(height+.189)/2,depth,U-.009,height+.152,k.lib[4])
        w.box(k.fittings,0,u,H-.011,depth+.016,U-.014,.027,k.lib[0][2])


def drain(k,a,b):
    w = span(a,b)
    n = ceil(w.span/.294)
    for j in range(n):
        u,U = (j+.5)*w.span/n,w.span/n
        h = k.z(w.p(0,u,0).xy)+.031
        w.box(k.strip,0,u,h-.014,.175,U-.009,.033,k.lib[10])
        for d in (-.081,.081):
            w.box(k.fittings,d,u,h+.013,.021,U-.007,.029,k.lib[9])
        for i in range(4):
            w.box(k.fittings,0,u+(i-1.5)*U/4,h+.008,.154,.019,.035,k.lib[11])


def build(scene):
    k = Edge(scene,'GeographyWalkMall','Geography walks',
             'UBC routes 6828, 6829 and 2670, 2676, 3143, 3218, 3279. Beds 11548, 2650, 2674.',
             ['VBL10411'])
    # Stop at the lower risers of the four existing flights.
    for a,b in [((-258.132,-31.406),(-249.093,-31.344)),
                ((-258.024,-65.017),(-249.123,-64.928)),
                ((-223.757,-31.141),(-212.783,-31.066)),
                ((-223.133,-64.661),(-212.463,-64.665))]:
        k.tile(a,b,2.822,9,3)
        w = span(a,b)
        u = w.span-.511 if a[0]<-240 else .484
        drain(k,w.p(-1.282,u,0).xy,w.p(1.282,u,0).xy)
    for a,b,n in [((-213.506,-32.492),(-213.410,-38.933),6),
                  ((-213.410,-38.941),(-213.278,-56.227),15),
                  ((-213.278,-56.238),(-213.204,-63.245),6)]:
        k.tile(a,b,1.471,n,2)
    # Open a break in the narrow historic planting strip at door 1117.
    k.tile((-248.796,-49.138),(-246.651,-49.122),1.414,3,2)
    for y,Y in [(-62.683,-49.849),(-48.371,-32.949)]:
        edging(k,(-247.864,y),(-247.871,Y),.071,.084)
        for j in range(round((Y-y)*4.4)):
            q = k.r.uniform(-247.581,-246.804),k.r.uniform(y+.174,Y-.174)
            if abs(q[1]+61.335)<.674:
                continue
            k.tuft(q,k.r.uniform(.184,.391),k.r.uniform(.184,.572))
    for x,y,Y in [(-214.193,-62.643,-51.766),(-214.298,-43.568,-32.83)]:
        edging(k,(x,y),(x,Y),.114)
        for j in range(67):
            k.tuft((x-k.r.uniform(.342,2.478),k.r.uniform(y+.261,Y-.263)),
                   k.r.uniform(.18,.431),k.r.uniform(.311,.636))
    for q in [(-214.719,-52.027),(-214.846,-43.989),(-248.386,-33.191),(-248.426,-62.507)]:
        guide(k,q)
    return k.publish([(VIEWS[0],-255.764,-30.882,(-246.831,-31.443,85.189),22.777),
                      (VIEWS[1],-211.237,-64.651,(-217.783,-54.318,85.333),23.436)])
