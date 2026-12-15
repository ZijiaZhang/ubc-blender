"""Western Agronomy at Stores Road and West Mall."""
from math import pi, atan2
from mathutils import Vector, Matrix
from Campus_Access import group
from StreetStudies_LibraryWalkway import Avenue, luminaire, grate, hydrant, SCANS

MODULE = 'StoresWalk'
VIEWS = ['StoresRoad','StoresCrossing']


def build(scene):
    col = group(scene,'497 | West Mall · Stores and Agronomy',MODULE)
    col['reference'] = 'UBC hardscape 769 with routes 2460, 2470–74, 2488 and 4771'
    site = Avenue(scene,col,(-286.,-692.,86.),'Stores crossing | ',2474)
    site.orient(-286.,-686.,0.)
    site.curb((-33.4,-2.49),(-14.26,-2.5),(-12.09,-2.15),(-10.13,-1.37),(-8.35,-.23))
    site.curb((-5.831,2.53),(-4.38,6.25),(-4.13,8.24),(-4.2,32.4))
    site.curb((3.52,31.97),(3.48,8.63),(3.65,5.618))
    site.curb((3.75,1.246),(4.383,-11.414))
    site.curb((4.91,-16.116),(6.52,-26.59),(9.29,-39))
    site.curb((1.17,-39),(-1.41,-24.98),(-3.21,-17.96),(-3.87,-16.39))
    site.curb((-8.79,-12.029),(-10.866,-11.362),(-12.22,-11.18),(-19.99,-11.22),
              (-21.75,-12.14),(-23.75,-14.11),(-25.18,-14.53),(-34.17,-14.51))
    xy = site.xy
    for x,y,X,Y,w in ((-7.62,-12.24,-7.551,.697,.187),(-4.929,-12.548,-4.833,2.851,.186),
                      (-5.46,-12.498,4.309,-12.285,.195),(-3.778,-15.344,4.604,-15.023,.188),
                      (-8.614,-10.956,-8.614,-6.81,.423),(.562,-16.248,4.498,-16.048,.431),
                      (-4.294,1.058,-.348,1.211,.436)):
        site.line(xy(x,y),xy(X,Y),w,loss=.046)
    for path in (((-.281,1.2),(-.348,10.891),(-.366,32.302)),((-30.839,-6.764),(-8.714,-6.702)),
                 ((.561,-16.296),(1.491,-24.837),(3.218,-33.178),(5.443,-42.699))):
        for a,b in zip(path,path[1:]):
            site.line(xy(*a),xy(*b),.101,True)
    for x,y,a in ((-8.467,-13.318,-pi/2),(5.286,-16.384,0.),(-5.258,1.728,pi)):
        site.stop(*xy(x,y),a,True)
    for x,y,a in ((5.742,5.315,pi),(-12.148,-1.416,-pi/2),(-3.958,-25.784,0.),(8.516,-29.979,pi)):
        luminaire(site,*xy(x,y),a)
    for x,y in ((-9.984,1.686),(-5.724,-24.123)):
        hydrant(site,x,y)
    for x,y in ((-1.697,-11.744),(-2.091,-7.763),(-11.871,-8.984)):
        site.lid(*xy(x,y),.296)
    for x,y,a in ((-13.788,-2.702,pi/2),(-4.927,4.813,0.),(-19.791,-10.931,pi/2)):
        grate(site,*xy(x,y),a)
    for path,w in ((((-31.871,-2.521),(-14.26,-2.5),(-12.09,-2.15),(-10.13,-1.37)),2.316),
                   (((-4.13,8.24),(-4.166,26.371)),2.526),
                   (((3.519,26.323),(3.484,8.565)),2.065),
                   (((-12.757,-11.181),(-19.72,-11.201)),2.046)):
        for a,b in site.spans([xy(*u) for u in path],1.726):
            site.strip(site.paving,a,b,w,.134,site.rng.choice((site.cast,site.cast,site.patch)),.008,gap=.009)
    # Double horizontal pipe guard along the north sidewalk of Agronomy.
    f = site.metalwork
    prev = None
    rail = ((-11.724,.36),(-14.234,.017),(-32.694,-.049))
    for a,b in site.spans([xy(*u) for u in rail],1.833):
        a0 = Vector((*a,site.z(*a)))
        b0 = Vector((*b,site.z(*b)))
        for p in ([a0,b0] if prev is None else [b0]):
            f.stem(p-Vector((0,0,.086)),p+Vector((0,0,1.025)),.022,.022,site.metal,10)
            f.stem(p,p+Vector((0,0,.066)),.046,.042,site.iron,10)
        for h in (.404,1.025):
            rise = Vector((0,0,h))
            f.stem(a0+rise,b0+rise,.024,.024,site.metal,10)
        d = b-a
        site.block('Pipe guard',(a0+b0)*.5+Vector((0,0,.501)),(d.length,.054,1.036),atan2(d.y,d.x))
        prev = b
    p = site.xyz(-10.191,-13.815)
    f.stem(p-Vector((0,0,.098)),p+Vector((0,0,3.081)),.034,.031,site.metal,12)
    for a,t,h in ((0.,'Agronomy Rd',2.715),(pi/2,'West Mall',2.951)):
        R = Matrix.Rotation(a,3,'Z')
        c = p+R@Vector((.654,0,h))
        f.box(c,(1.214,.051,.201),site.navy,R)
        for j in (-1,1):
            site.letters(t,c+R@Vector((0,j*.03,0)),.965,a+(pi if j>0 else 0),site.white)
    site.block('Name blades',p+Vector((0,0,1.497)),(.083,.083,3.081))
    site.finish_work()
    return site.finish([('StoresRoad',(-291.243,-673.38),(-288.719,-699.432),1.118,26.48),
                        ('StoresCrossing',(-301.761,-687.388),(-285.61,-694.191),1.473,24.19)])
