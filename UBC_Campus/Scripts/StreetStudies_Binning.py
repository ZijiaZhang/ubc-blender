"""Gray Avenue and Binning Road, with the forest edge trail."""
from math import pi
from mathutils import Vector
from Campus_Access import group
from StreetStudies_Nobel import Avenue, hydrant, SCANS

MODULE = 'BinningWalk'
VIEWS = ['BinningRoad','BinningCrossing']


def build(scene):
    col = group(scene,'457 | Gray Avenue · Binning Road trail',MODULE)
    col['reference'] = 'Crossings 2706, 2710, 3192, 3393, 3691 and 4736. UBC hardscape 653, 769, 778.'
    site = Avenue(scene,col,(769.10,-2201.30,75.),'Binning walk | ',3192)
    site.orient(769.10,-2201.30,-.309)
    xy,xyz = site.xy,site.xyz
    # Isolated coloured crossing bands. The junction itself remains asphalt.
    for x,y,X,Y in ((-2.554,11.06,3.421,13.774),(-2.361,-12.536,3.437,-9.815),
                    (-12.423,-1.84,-9.71,3.821)):
        site.units(x,y,X,Y,'inset',.135)
        if X-x>Y-y:
            site.slab(x,y-.166,X,y,site.cast)
            site.slab(x,Y,X,Y+.166,site.cast)
        else:
            site.slab(x-.166,y,x,Y,site.cast)
            site.slab(X,y,X+.166,Y,site.cast)
    site.curb((-24.387,3.619),(-13.11,3.892))
    site.curb((-9.122,4.053),(-6.05,4.71),(-4.29,6.13),(-2.84,8.84),(-2.6,10.49))
    site.curb((-2.561,14.349),(-2.48,29.23),(-3.21,29.88),(-4.35,30.15),(-4.43,36.11))
    site.curb((5.368,32.71),(5.43,24.76),(3.77,24.41),(3.55,23.77),(3.536,14.85))
    site.curb((3.52,10.481),(3.489,-8.931))
    site.curb((3.489,-13.779),(4.78,-28.79),(5.19,-29.21),(6.78,-29.33),(6.76,-35.712))
    site.curb((-4.29,-34.973),(-4.18,-29.24),(-3.2,-29.24),(-2.45,-28.59),(-2.42,-13.138))
    site.curb((-2.481,-8.729),(-2.86,-6.31),(-4.72,-3.45),(-6.62,-2.31),(-9.12,-1.841))
    site.curb((-13.186,-1.911),(-24.18,-2.28),(-24.73,-2.76),(-25.08,-4.09))
    for x,y in ((-12.511,4.013),(3.61,11.123),(3.57,-12.363)):
        site.slab(x,y,x+2.718,y+1.203,site.cast,.015)
        for j in range(18):
            u = x+.084+j*.15
            site.slab(u,y+.054,u+.014,y+1.149,site.patch,.02)
    for x,y,X,Y in ((-8.122,14.46,-6.413,29.72),(-28.39,7.322,-13.9,8.651)):
        n = 9
        for i in range(n):
            a,b = i/n,(i+1)/n
            if X-x<Y-y:
                site.slab(x,y+(Y-y)*a,X,y+(Y-y)*b-.008,site.cast)
            else:
                site.slab(x+(X-x)*a,y,x+(X-x)*b-.008,Y,site.cast)
    # Existing TIN carries the forest trail. Add edge wear and short side spurs.
    for a,b in site.spans([xy(8.84,-29.68),xy(7.751,-19.22),xy(8.016,-10.95),
                           xy(9.077,10.531),xy(10.343,17.781),xy(14.122,25.328)],.612):
        site.strip(site.repairs,a,b,site.rng.uniform(.77,.88),.712,site.asphalt,.006)
    for x,y,a in ((-8.747,5.648,-pi/2),(6.88,14.511,pi),(6.884,-15.315,pi)):
        site.lamp(x,y,a)
    site.stop(*xy(-9.691,-2.812),site.a-pi/2)
    site.parking(*xy(4.292,22.821),site.a+pi)
    hydrant(site,-5.812,15.34)
    for x,y in ((1.17,1.353),(2.048,2.441),(-1.331,-15.376)):
        site.lid(*xy(x,y),.263)
    for x,y,r in ((-7.771,5.589,.556),(-6.771,5.594,.298),(-4.871,6.623,.502),(-4.337,-4.731,.393)):
        site.repairs.crown(xyz(x,y,r*.166),(r,r*.819,r*.688),site.patch,site.rng,1)
        site.block('Boulder',xyz(x,y,r*.318),(r*1.492,r*1.125,r*.672),site.a)
    for x,y,X,Y in ((-4.1,-35.14,-2.731,-29.531),(3.932,24.995,5.231,31.119)):
        site.units(x,y,X,Y,pitch=.143)
    # The timber-mounted wayfinding panel west of the trail is a simple pale
    # graphic surface with blue cap. No invented map or fine print.
    wood = site.use('Garden | Cedar',2.182)
    f = site.metalwork
    p = xyz(5.618,15.711)
    for i in (-1,1):
        q = xyz(5.618,15.711+i*.479)
        f.box(q+Vector((0,0,.958)),(.095,.097,2.119),wood,site.R)
        f.stem(q+Vector((0,0,1.14)),xyz(6.871,15.711+i*.479),.043,.044,wood,5)
    for t,k,h in ((1.409,site.white,.934),(1.958,site.navy,.161)):
        f.box(p+Vector((0,0,t)),(.077,1.035,h),k,site.R)
    site.block('Trail sign',p+Vector((0,0,.951)),(.13,1.065,2.06),site.a)
    site.put('Brick crossing bands and laybys',site.tile)
    site.finish_work()
    return site.finish([('BinningCrossing',tuple(xy(-16.62,8.141)),tuple(xy(-1.81,.723)),1.337,24.3),
                        ('BinningRoad',tuple(xy(8.71,9.86)),tuple(xy(-1.46,13.12)),1.019,23.78)])
