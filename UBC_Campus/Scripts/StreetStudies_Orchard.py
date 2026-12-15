"""West Mall at Agronomy Road and the Orchard Commons cycle dock."""
from math import pi, cos, sin, tau
from mathutils import Matrix, Vector
from Campus_Access import group
from StreetStudies_Theatre import Crossing, SCANS

MODULE = 'OrchardWalk'
VIEWS = ['OrchardRoad','OrchardCrossing']


def cycle_symbol(site,x,y,d):
    def p(u,v):
        return (x+d*v,y-d*u)
    for u in (-.439,.439):
        for j in range(24):
            points = [p(u+.252*cos(t),.333*sin(t)) for t in (j*tau/24,(j+1)*tau/24)]
            site.strip(site.paint,*points,.033,-.032,site.worn,.01)
    for path in (((-.425,0.),(.067,.022),(-.133,.533),(-.425,0.)),
                 ((-.129,.521),(.351,.503),(.054,.018)),
                 ((.441,.021),(.259,.748),(.441,.748)),((-.258,.564),(-.066,.564)),
                 ((-.533,1.175),(0.,1.608),(.533,1.175)),
                 ((-.533,1.586),(0.,2.019),(.533,1.586))):
        for a,b in zip(path,path[1:]):
            site.strip(site.paint,p(*a),p(*b),.056,-.055,site.worn,.013)


def build(scene):
    col = group(scene,'407 | Orchard Commons · Agronomy Road',MODULE)
    col['reference'] = 'UBC 864–65, 878, 882, 897, 7396, 6904 and hardscape 769'
    site = Crossing(scene,col,(-251.,-812.,87.),'Orchard Road | ',897)
    site.setup()
    for a,b in (((-268.51,-780.52),(-268.09,-801.04)),((-268.09,-801.04),(-268.09,-808.83)),
                ((-268.15,-829.32),(-268.192,-842.01)),((-257.42,-819.201),(-189.21,-818.966))):
        site.line(a,b,.096,True)
    for y in (-811.714,-826.555):
        for d in (-1.393,1.393):
            site.line((-271.74,y+d),(-264.42,y+d+.046),.202,loss=.113)
    for x in (-262.993,-260.085):
        site.line((x,-815.127),(x,-823.759),.192,loss=.129)
    for a,b in (((-268.214,-809.318),(-271.685,-809.318)),((-268.131,-828.93),(-264.623,-828.93)),
                ((-259.096,-819.163),(-259.096,-815.686))):
        site.line(a,b,.409,loss=.04)
    for x,y,angle in ((-272.59,-808.73,pi),(-263.97,-829.395,0.),(-258.57,-814.248,pi/2)):
        site.stop(x,y,angle,True)
    for path in (((-271.91,-841.77),(-271.8,-829.14)),
                 ((-271.82,-824.34),(-271.82,-813.984)),
                 ((-271.84,-809.442),(-272.245,-783.19)),
                 ((-264.39,-780.64),(-264.188,-795.875),(-264.17,-806.81),(-263.94,-809.114)),
                 ((-264.471,-828.849),(-264.47,-841.92)),
                 ((-207.61,-822.693),(-257.968,-822.829)),
                 ((-257.83,-815.412),(-254.83,-815.74),(-196.76,-815.525))):
        site.kerb(path)
    for a,b in site.spans(((-219.79,-824.702),(-258.231,-824.771)),1.732):
        site.strip(site.paving,a,b,.818,-.812,site.cast,.008,gap=.009)
    for a,b in site.spans(((-273.624,-783.11),(-273.293,-809.19),(-273.297,-829.06)),1.722):
        site.strip(site.paving,a,b,1.292,-.912,site.cast,.008,gap=.009)
    for a,b in site.spans(((-260.32,-821.269),(-225.31,-821.213)),.822):
        site.strip(site.repairs,a,b,1.071,-.802,site.asphalt,.004)
        for s in (1.068,-.791):
            if site.rng.random()>.131:
                site.strip(site.repairs,a,b,s+.013,s-.013,site.tar,.007)
    for x,y,d in ((-249.17,-821.039,1),(-237.061,-817.114,-1)):
        cycle_symbol(site,x,y,d)
    for x,y in ((-273.96,-799.344),(-273.993,-810.252),(-247.28,-826.66),(-233.14,-826.71)):
        site.globe(site.metalwork,site.glass,x,y)
    # Back-to-back blue road blades on the north-east corner.
    x,y = -259.482,-813.774
    h = site.z(x,y)
    f = site.metalwork
    f.stem((x,y,h-.052),(x,y,h+3.261),.039,.034,site.metal,12)
    for a,word,w,d in ((0.,'Agronomy Rd',1.294,2.796),(pi/2,'West Mall',1.045,3.036)):
        R = Matrix.Rotation(a,3,'Z')
        p = Vector((x,y,h+d))+R@Vector((w*.54,0,0))
        f.box(p,(w,.041,.212),site.navy,R)
        for t in (0.,pi):
            site.letters(word,p+R@Vector((0,-.023*cos(t),0)),w*.842,a+t,site.white)
    site.block('Corner marker',(x,y,h+1.605),(.084,.084,3.249))
    # Angular red and black bike-share sockets along the paved edge of the bed.
    for i in range(23):
        x,y = -239.097+i*.672,-812.943
        h = site.z(x,y)
        f.box((x,y,h+.049),(.671,.431,.107),site.dark)
        R = Matrix.Rotation(-.305,3,'Y')
        p = Vector((x,y,h+.472))
        f.box(p,(.184,.291,.843),site.red,R)
        f.box(p+R@Vector((.093,0.,.047)),(.039,.309,.742),site.dark,R)
        f.box(p+R@Vector((.061,0.,.348)),(.239,.342,.121),site.iron,R)
        f.box(p+R@Vector((0.,-.161,.186)),(.109,.017,.074),site.white,R)
        if i%4==0:
            n = min(4,23-i)
            site.block('Station rack',(x+(n-1)*.336,y,h+.432),(n*.672,.37,.861))
    for x,y in ((-255.12,-815.943),(-251.085,-822.469)):
        h = site.z(x,y)
        f.box((x,y,h+.012),(.5,.293,.022),site.dark)
        for j in range(10):
            f.box((x+(j-4.5)*.047,y,h+.027),(.021,.261,.014),site.iron)
    site.finish_work()
    return site.finish([('OrchardRoad',(-222.389,-824.67),(-247.471,-814.23),1.371,25.3),
                        ('OrchardCrossing',(-272.935,-810.462),(-259.417,-815.031),1.63,23.8)])
