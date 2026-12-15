"""East Mall and Agronomy Road by the Forest Sciences Centre."""
from math import pi, atan2
from mathutils import Vector, Matrix
from Campus_Access import group
from StreetStudies_LibraryWalkway import Avenue, luminaire, grate, SCANS

MODULE = 'AgronomyWalk'
VIEWS = ['AgronomyRoad','AgronomyCrossing']


def road_names(site,x,y,words):
    f = site.metalwork
    h = site.z(x,y)
    f.stem((x,y,h-.051),(x,y,h+3.198),.035,.031,site.metal,12)
    for i,name in enumerate(words):
        a = i*pi/2
        R = Matrix.Rotation(a,3,'Z')
        c = Vector((x,y,h+3.05-i*.248))+R@Vector((.713,0,0))
        f.box(c,(1.321,.053,.216),site.navy,R)
        for s in (-1,1):
            site.letters(name,c+R@Vector((0,.032*s,0)),1.065,a+(pi if s>0 else 0),site.white)
    site.block('Name blades',(x,y,h+1.566),(.079,.079,3.182))


def zebra(site,p,q,n,length,width):
    p,q = Vector(p),Vector(q)
    s = (q-p).normalized()
    d = Vector((-s.y,s.x))
    for i in range(n):
        c = p.lerp(q,(i+.5)/n)
        for j in range(5):
            offset = s*((j-2)*width/5.)
            for a,b in site.spans((c+offset-d*(length*.5),c+offset+d*(length*.5)),.216):
                if site.rng.random()<(.061 if j in (0,4) else .026):
                    continue
                k = site.rng.choice((site.worn,site.white,site.white))
                site.strip(site.paint,a,b,width/10,-width/10,k,.011)


def build(scene):
    col = group(scene,'507 | East Mall · Agronomy Road',MODULE)
    col['reference'] = 'UBC 907, 6188, 6197–99, 6328, 6330–31. Pedestrian 654, 666, 828, 832.'
    site = Avenue(scene,col,(114.,-819.,96.),'Agronomy east | ',6197)
    site.orient(118.6,-819.,0.)
    for x,y,X,Y,w in ((109.114,-814.531,121.471,-814.761,.18),(110.563,-811.917,120.711,-812.361,.182),
                      (108.599,-823.04,119.887,-823.544,.197),(109.892,-825.603,118.342,-825.956,.184),
                      (106.956,-823.047,107.236,-814.007,.19),(109.624,-824.276,109.937,-813.095,.194),
                      (111.992,-810.529,115.974,-810.693,.46),(114.712,-826.941,118.04,-827.151,.436),
                      (105.97,-822.47,106.14,-818.851,.43),(126.114,-818.474,126.062,-815.341,.451)):
        site.line((x,y),(X,Y),w,loss=.044)
    zebra(site,(133.692,-822.017),(133.713,-814.953),5,2.353,.637)
    for y in (-822.639,-814.312):
        for i in (-1,1):
            site.tactile(15.11+i*.753,819.+y)
    for x,y,a in ((111.294,-810.688,pi),(119.223,-826.82,0),
                  (105.611,-823.764,-pi/2),(125.869,-814.51,pi/2)):
        site.stop(x,y,a)
        R = Matrix.Rotation(a,3,'Z')
        p = Vector((x,y,site.z(x,y)+1.679))
        site.metalwork.box(p+R@Vector((0,-.034,0)),(.397,.023,.148),site.white,R)
        site.letters('4-WAY',p+R@Vector((0,-.052,0)),.306,a,site.dark)
    for path in (((-36.8,4.045),(-15.49,4.05),(-11.864,4.781)),
                 ((-12.574,-3.29),(-14.52,-3.11),(-36.991,-3.104)),
                 ((-7.919,-10.88),(-8.26,-8.30),(-8.775,-7.13)),
                 ((-.321,-8.39),(-.412,-28.8)),((-8.814,-28.7),(-7.819,-11.202)),
                 ((-5.875,8.088),(-5.09,13.94),(-4.338,24.718)),
                 ((2.573,23.292),(1.36,10.25),(1.903,8.177)),
                 ((4.771,4.646),(6.826,4.159),(13.37,4.052)),
                 ((16.927,4.011),(21.281,4.03),(22.2,4.38),(24.29,6.13),(25.92,6.70)),
                 ((13.239,-3.023),(6.78,-3.01),(5.04,-3.26),(4.287,-3.608)),
                 ((27.737,-5.477),(22.27,-5.49),(20.35,-4.72),(18.58,-3.3),(17.63,-3.04))):
        site.curb(*path)
    road_names(site,106.47,-813.049,('Agronomy Rd','East Mall'))
    for x,y in ((106.975,-824.07),(120.118,-829.82),(133.117,-806.801)):
        site.globe(site.metalwork,site.glass,x,y)
    for x,y,a in ((99.766,-812.992,-pi/2),(122.321,-807.235,pi),(112.716,-799.851,0.)):
        luminaire(site,x,y,a)
    for x,y in ((119.723,-807.94),(110.89,-808.126),(110.888,-832.16)):
        grate(site,x,y)
    for x,y in ((112.489,-817.64),(115.981,-822.651),(107.59,-818.871)):
        site.lid(x,y,.274)
    for x,y,X,Y in ((93.872,-814.962,103.096,-814.876),(126.734,-815.011,132.24,-814.982)):
        for a,b in site.spans(((x,y),(X,Y)),1.74):
            site.strip(site.paving,a,b,1.994,.153,site.cast,.009,gap=.008)
    # Dark narrow crack sealing across an otherwise pale road surface.
    for x,y,n in ((107.81,-815.391,28),(113.716,-825.346,32),(110.121,-819.322,21)):
        p = Vector((x,y))
        for j in range(n):
            q = p+Vector((.294,site.rng.uniform(-.134,.134)))
            q.y = y+.879*(q.y-y)
            site.strip(site.repairs,p,q,.013,-.011,site.tar,.004)
            p = q
    site.finish_work()
    return site.finish([('AgronomyRoad',(121.415,-805.721),(114.544,-822.23),1.34,24.97),
                        ('AgronomyCrossing',(140.541,-825.662),(127.18,-816.371),1.29,23.7)])
