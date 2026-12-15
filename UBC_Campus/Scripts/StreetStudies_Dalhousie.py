"""Dalhousie Road in the Endowment Lands. Adapt to the local surveyed route widths."""
from math import pi, cos, sin
from mathutils import Vector, Matrix
from Maquette import Form
from Campus_Access import group
from StreetStudies_Theatre import Crossing, SCANS

MODULE = 'DalhousieWalk'
VIEWS = ['DalhousieRoad','DalhousieCrossing']


def build(scene):
    col = group(scene,'447 | Dalhousie Road · Allison Road',MODULE)
    col['reference'] = 'Routes 4637, 5000, 4586, 1370, 2069, 3722, 3466 and Allison crosswalks. No UBC curb polygon.'
    site = Crossing(scene,col,(651.,-534.,90.),'Dalhousie | ',4637)
    site.setup()
    surface,walk = Form(),Form()
    # The UBC hardscape stops at the jurisdiction line. Straight pavement
    # limits are interpolated from the two walk lines and the corner views.
    # Western end is open toward Western Parkway, with no return across it.
    section = ((582.62,-539.247,-528.839),(586.36,-539.239,-528.82),
               (590.17,-539.21,-528.79),(677.36,-539.161,-528.56),
               (679.477,-538.619,-529.134),(681.82,-537.918,-530.264),
               (683.51,-537.517,-530.412),(687.44,-537.493,-530.446),
               (689.95,-538.114,-529.844),(691.38,-539.61,-528.408),
               (699.12,-539.702,-528.426),(700.78,-538.312,-530.189),
               (702.25,-537.561,-530.778),(705.37,-537.416,-530.892),
               (708.32,-537.889,-530.214),(712.81,-539.13,-529.11),
               (720.27,-539.136,-529.14))
    for (x,l,r),(X,L,R) in zip(section,section[1:]):
        n = max(1,round((X-x)/.823))
        def point(t,u):
            a = l+(L-l)*t
            b = r+(R-r)*t
            p = (x+(X-x)*t,a+(b-a)*u)
            return (*p,site.z(*p)+.012)
        for j in range(n):
            a,b = j/n,(j+1)/n
            for i in range(13):
                s,t = i/13,(i+1)/13
                surface.add([point(a,s),point(b,s),point(b,t),point(a,t)],[(0,1,2,3)],site.asphalt)
    for y,Y in ((-555.,-539.71),(-528.399,-512.36)):
        for a,b in site.spans(((695.11,y),(695.04,Y)),.831):
            for i in range(9):
                site.strip(surface,a,b,3.677-i*.818,3.677-(i+1)*.818,site.asphalt,.012)
    for path in ([(x,r) for x,l,r in section[0:8]],
                 [(x,l) for x,l,r in section[7::-1]],
                 [(x,r) for x,l,r in section[13:]],
                 [(x,l) for x,l,r in section[:12:-1]],
                 [(691.43,-553.9),(691.417,-542.64)],[(698.749,-542.67),(698.77,-553.9)],
                 [(691.411,-526.764),(691.37,-512.43)],[(698.759,-512.43),(698.753,-526.657)]):
        site.kerb(path,.101)
        for a,b in site.spans(path,1.662):
            site.strip(walk,a,b,-.076,-.347,site.patch,.017,gap=.009)
    for path in (((582.621,-540.714),(688.947,-540.574)),
                 ((582.749,-524.398),(634.01,-523.998),(682.514,-524.08),(689.21,-528.491)),
                 ((682.52,-524.201),(682.51,-512.085)),
                 ((701.88,-540.64),(704.14,-542.57),(720.19,-542.631))):
        for a,b in site.spans(path,1.707):
            site.strip(walk,a,b,.746,-.746,site.rng.choice((site.cast,site.cast,site.patch)),.016,gap=.01)
    # Open all four legs to pedestrian crossings. Painted lines sit above
    # the added local paving instead of using the base TIN paint height.
    for x,y,d in ((689.28,-534.305,0),(701.824,-534.263,0),(695.074,-528.354,1),(695.071,-540.613,1)):
        along,across = Vector((1-d,d)),Vector((-d,1-d))
        p = Vector((x,y))
        for j in range(7):
            c = p+(j-3)*across*1.002
            for a,b in site.spans((c-along*1.098,c+along*1.098),.191):
                if site.rng.random()>.022:
                    site.strip(site.paint,a,b,.246,-.248,site.rng.choice((site.white,site.white,site.worn)),.023)
    for a,b in (((687.135,-537.249),(687.135,-534.2)),((703.893,-534.193),(703.893,-530.793)),
                ((695.021,-542.837),(698.498,-542.837)),((691.51,-526.247),(694.995,-526.247))):
        site.strip(site.paint,a,b,.201,-.201,site.white,.023)
    for x,y,a in ((687.143,-537.911,-pi/2),(702.883,-530.242,pi/2),
                  (690.856,-526.856,pi),(699.316,-541.974,0)):
        site.stop(x,y,a)
        h = site.z(x,y)
        R = Matrix.Rotation(a,3,'Z')
        p = Vector((x,y,h+1.68))
        site.metalwork.box(p+R@Vector((0,-.037,0)),(.405,.021,.167),site.white,R)
        site.letters('4-WAY',p+R@Vector((0,-.051,0)),.347,a,site.dark)
    site.lantern(684.372,-529.811)
    site.lantern(611.612,-527.397)
    site.lantern(701.431,-538.486)
    for i in range(8):
        x = 585.047+i*12.417
        for y,d in ((-528.50+i*.035,-1),(-539.684+i*.014,1)):
            h = site.z(x,y)
            f = site.metalwork
            f.stem((x,y,h-.05),(x,y,h+.891),.032,.03,site.white,8)
            f.stem((x,y,h+.879),(x,y,h+1.129),.081,.096,site.dark,10)
            f.stem((x,y,h+1.129),(x,y,h+1.197),.096,.039,site.iron,10)
            f.box((x,y+d*.089,h+1.071),(.091,.023,.068),site.metal)
            f.box((x,y+d*.106,h+1.056),(.063,.01,.008),site.dark)
            site.block('Parking meter',(x,y,h+.588),(.108,.095,1.176))
    site.put('Endowment Lands asphalt',surface)
    site.put('Slab walks and gutters',walk)
    site.finish_work()
    return site.finish([('DalhousieRoad',(593.41,-524.322),(633.07,-532.74),1.42,30.6),
                        ('DalhousieCrossing',(678.274,-540.687),(695.064,-534.171),1.27,24.0)])
