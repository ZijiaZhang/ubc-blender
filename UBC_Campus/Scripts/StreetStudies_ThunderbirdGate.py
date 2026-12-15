"""Totem Park, the Thunderbird Boulevard turnaround and courtside walk."""
from math import pi
from mathutils import Matrix, Vector
from Campus_Access import group
from Maquette import Form
from StreetStudies_LibraryWalkway import Avenue, hydrant, SCANS
from StreetStudies_Nobel import crossing_sign

MODULE = 'ThunderbirdGateWalk'
VIEWS = ['ThunderbirdGateRoad','ThunderbirdGateCrossing']


def build(scene):
    col = group(scene,'567 | Thunderbird Boulevard · Totem Park turnaround',MODULE)
    col['reference'] = 'UBC 596, 1783, 3336, 3509, 5164 and pedestrian surfaces 449, 625 and 803.'
    site = Avenue(scene,col,(-375.,-957.,84.),'Thunderbird court | ',3509)
    site.orient(-375.,-957.,0.)
    # The turn runs counterclockwise. Interrupt each curb twice where
    # the same pedestrian route crosses the two unequal carriageways.
    for path in (
        ((32.54,-18.44),(26.24,-22.46),(16.14,-24.56)),
        ((12.42,-25.32),(2.65,-27.35),(-.01,-28.26),(-3.49,-28.85),(-6.23,-28.95),
         (-11.87,-27.23),(-16.45,-23.45),(-17.46,-22.03),(-18.18,-20.48),(-18.7,-17.73),
         (-18.7,-7.26),(-16.15,-3.12),(-13.81,-.46),(-11.37,1.15),(-6.85,2.73),(12.43,2.76)),
        ((16.,2.76),(17.07,2.76),(19.81,1.83),(23.42,-.32),(26.59,-3.55),(28.42,-6.1),
         (30.01,-7.66),(31.69,-8.66),(33.53,-9.28),(39.,-9.49)),
        ((12.46,-5.63),(-3.87,-5.62),(-5.88,-6.55),(-8.,-8.9),(-9.16,-11.93),
         (-9.6,-14.29),(-9.23,-16.26),(-7.62,-18.6),(-4.88,-20.25),(-1.95,-21.19),
         (1.73,-21.38),(12.45,-19.073)),
        ((16.04,-18.302),(22.32,-16.95),(23.41,-16.27),(24.01,-15.27),(23.81,-12.4),
         (23.16,-10.89),(20.61,-7.69),(16.24,-5.63),(16.04,-5.63))):
        site.curb(*path)

    # Skewed table panels tie into the sloping edges at the southern cut.
    for v,u,slope in ((-5.61,2.73,0.),(-24.91,-18.693,.212)):
        for j in range(6):
            y = v+(u-v)*j/6
            for i in range(4):
                x = 12.634+i*.817
                a = site.xy(x,y+slope*(x-14.27))
                b = site.xy(x,y+slope*(x-14.27)+(u-v)/6)
                site.strip(site.paving,a,b,-.003,-.814,site.cast if i in (0,3) else site.patch,
                           .014,gap=.009)
        for end,d in ((v,-1),(u,1)):
            y = end+.317*d
            for j in range(2):
                x = 12.79+j*1.48
                site.strip(site.paving,site.xy(x,y+slope*(x-14.27)),
                           site.xy(x+1.47,y+slope*(x+1.47-14.27)),.25,-.25,site.white,.018)
                for i in range(20):
                    for n in range(6):
                        q = x+.057+.071*i
                        r = y+slope*(q-14.27)+.073*(n-2.5)
                        site.metalwork.stem(site.xyz(q,r,.017),site.xyz(q,r,.026),.016,.011,site.cast,6)
    site.teeth(site.xy(16.297,-1.442),(-1.,0.),3,.784,1.221,2.198)
    site.teeth(site.xy(12.16,-22.284),(1.,.21),3,.673,1.172,1.887)
    for x,y,a,d in ((16.39,3.24,pi/2,1),(16.46,-6.195,pi/2,-1),
                    (11.75,-18.61,-pi/2,-1),(11.853,-25.995,-pi/2,1)):
        crossing_sign(site,x,y,a,d)
    for x,y in ((26.19,-2.317),(-3.37,3.453),(-17.85,-23.753),(1.193,-20.601),(28.415,-21.942)):
        site.globe(site.metalwork,site.glass,*site.xy(x,y))
    hydrant(site,18.487,-25.032)
    bench = Form()
    wood = site.use('Garden | Cedar',2.182)
    # Stagger the three benches to follow the southern verge. Tops are
    # level along their long axes and legs run down individually to grade.
    for x,y,a in ((6.796,-30.49,.117),(10.826,-29.849,.176),(17.687,-28.253,.205)):
        R = Matrix.Rotation(a,3,'Z')
        p = site.xyz(x,y)
        for i in range(6):
            bench.box(p+R@Vector((0,.094*(i-2.5),.434)),(2.74,.084,.069),wood,R)
        for s in (-.916,.916):
            q = p+R@Vector((s,0,.379))
            bench.box(q,(.071,.558,.055),site.iron,R)
            for d in (-.178,.178):
                end = q+R@Vector((0,d,0))
                foot = Vector((end.x,end.y,site.z(end.x,end.y)-.074))
                bench.stem(foot,end,.033,.033,site.dark,8)
        site.block('Court bench',p+Vector((0,0,.22)),(2.745,.564,.469),a)
    site.put('Courtside cedar seats',bench)
    site.finish_work()
    return site.finish([('ThunderbirdGateRoad',(-352.833,-961.076),(-368.231,-957.728),1.138,23.485),
                        ('ThunderbirdGateCrossing',(-365.835,-984.511),(-358.512,-979.415),1.174,23.478)])
