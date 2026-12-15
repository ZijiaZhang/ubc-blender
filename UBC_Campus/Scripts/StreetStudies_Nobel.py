"""Gray Avenue at Ross Drive and the edge of Nobel Park."""
from math import pi
from mathutils import Vector, Matrix
from Campus_Access import group
from StreetStudies_Wordsworth import Avenue, SCANS

MODULE = 'NobelWalk'
VIEWS = ['NobelRoad','NobelCrossing']


def crossing_sign(site,x,y,a,mirror=1):
    # Die-cut pedestrian silhouette and double rule on a folded white panel.
    p = site.xyz(x,y,2.108)
    R = Matrix.Rotation(site.a+a,3,'Z')
    def q(u,v,t):
        return p+R@Vector((u*mirror,v,t))
    f = site.metalwork
    f.stem(q(0,0,-2.169),q(0,0,.25),.024,.023,site.metal,10)
    for k,y0,u,v in ((site.metal,-.023,.574,.705),(site.white,-.035,.561,.691),
                     (site.dark,-.044,.525,.653),(site.white,-.052,.509,.637)):
        f.box(q(0,y0,0),(u,.009,v),k,R)
    f.stem(q(-.067,-.057,.206),q(-.067,-.063,.206),.052,.052,site.dark,16)
    for path,w in ((((0,.087),(.012,-.047)),.053),
                   (((-.02,.11),(-.104,.049),(-.138,-.037)),.024),
                   (((.026,.088),(.092,.028),(.168,-.008)),.02),
                   (((-.018,-.031),(-.045,-.136),(-.13,-.238)),.028),
                   (((.016,-.049),(.083,-.137),(.115,-.244)),.029)):
        for u,v in zip(path,path[1:]):
            f.stem(q(u[0],-.065,u[1]),q(v[0],-.065,v[1]),w,w,site.dark,8)
    site.block('Pedestrian marker',site.xyz(x,y,1.15),(.068,.068,2.309))


def hydrant(site,x,y):
    f = site.metalwork
    p = site.xyz(x,y)
    for a,b,r,R,k in ((-.072,.104,.14,.136,site.red),(.104,.658,.118,.111,site.red),
                      (.658,.713,.144,.144,site.amber),(.713,.823,.135,.084,site.amber),
                      (.823,.872,.047,.047,site.amber)):
        f.stem(p+Vector((0,0,a)),p+Vector((0,0,b)),r,R,k,14)
    for a,b in ((-.204,-.094),(.094,.204)):
        f.stem(p+site.R@Vector((a,0,.471)),p+site.R@Vector((b,0,.471)),.07,.076,site.red,10)
    site.block('Standpipe',site.xyz(x,y,.41),(.317,.249,.861),site.a)


def build(scene):
    col = group(scene,'427 | Nobel Park · Gray Avenue',MODULE)
    col['reference'] = 'UBC Gray 4572,5131 and Ross 4571,5132. Crossings 1223,2726,5125,5133,5145,5146.'
    site = Avenue(scene,col,(274.64,-2196.81,77.),'Nobel walk | ',5145)
    site.orient(274.64,-2196.81,.60)
    site.units(-3.918,-5.891,5.419,6.174,pitch=.166)
    for y,x in ((-8.382,3.717),(6.411,3.418)):
        site.units(-3.922,y,x,y+2.243,'inset',.147)
        for t in (y-.213,y+2.243):
            site.slab(-3.925,t,x,t+.201,site.cast)
        for x0 in (-5.021,x+.437):
            site.slab(x0-.362,y+.276,x0+.362,y+1.968,site.white)
            for j in range(8):
                site.slab(x0-.314,y+.347+j*.201,x0+.314,y+.376+j*.201,site.cast,.017)
    site.units(5.66,-4.391,7.991,4.453,'inset')
    for x in (5.45,8.001):
        site.slab(x,-4.43,x+.201,4.55,site.cast)
    site.curb((-3.992,-18.918),(-3.99,-8.861))
    site.curb((-3.99,-5.47),(-3.992,5.8))
    site.curb((-3.994,9.093),(-3.994,36.16))
    site.curb((3.165,-9.621),(2.91,-15.56),(5.12,-15.63),(5.14,-21.07),(5.53,-25.48))
    site.curb((3.065,34.352),(3.,10.269))
    site.curb((8.709,3.69),(10.08,3.33),(26.1,3.08),(26.8,3.75),(26.79,4.89))
    site.curb((31.43,-3.332),(9.84,-2.604),(8.742,-3.014))
    site.units(3.37,-21.083,5.016,-15.727,'grey',.138)
    site.slab(2.939,-21.115,3.364,-15.731,site.cast)
    for x,y,a,m in ((-4.558,9.413,pi,1),(3.732,9.785,pi,-1),
                     (-4.62,-9.525,0.,1),(3.883,-9.638,0.,-1)):
        crossing_sign(site,x,y,a,m)
    for x,y,d,names in ((4.728,11.739,pi,('Ross Drive','Gray Ave')),
                        (-6.587,11.522,0.,()),(3.984,-13.53,pi,()),(23.23,4.363,-pi/2,())):
        site.lamp(x,y,d,names)
    hydrant(site,4.882,15.117)
    for x,y in ((-2.166,-15.615),(-1.204,.927),(-2.11,-.191),(19.063,.89)):
        site.lid(*site.xy(x,y),.284)
    for x,y in ((-3.733,15.009),(2.787,14.532),(2.739,-14.612)):
        site.metalwork.box(site.xyz(x,y,.011),(.272,.567,.02),site.dark,site.R)
        for j in range(11):
            site.metalwork.box(site.xyz(x,y+.051*(j-5),.026),(.263,.016,.015),site.iron,site.R)
    # Low boundary boulders sit between the footpath and the road gutter.
    for x,y,w in ((-5.119,5.352,.331),(-5.66,3.764,.44),(-5.901,-1.192,.473),
                  (-5.901,-4.291,.324),(-5.89,-4.911,.315)):
        site.repairs.crown(site.xyz(x,y,w*.222),(w,w*.84,w*.804),site.patch,site.rng,1)
        site.block('Edge boulder',site.xyz(x,y,w*.393),(w*1.31,w*1.12,w*.78),site.a)
    for i in range(19):
        y = -12.15+i*1.778
        if y<5.4 and y>-.3:
            continue
        site.slab(-9.427,y,-7.863,y+1.769,site.rng.choice((site.cast,site.patch)))
    site.put('Unit pavement and parking inset',site.tile)
    site.finish_work()
    return site.finish([('NobelCrossing',tuple(site.xy(-8.392,12.191)),tuple(site.xy(2.1,1.141)),1.132,24.1),
                        ('NobelRoad',tuple(site.xy(7.341,-16.02)),tuple(site.xy(-2.1,6.74)),1.395,25.62)])
