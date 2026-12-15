"""East Mall south of Hospital Lane, Applied Sciences to Engineering Lane."""
from math import pi
from mathutils import Vector, Matrix
from Campus_Access import group
from StreetStudies_Agronomy import zebra
from StreetStudies_Orchard import cycle_symbol
from StreetStudies_LibraryWalkway import Avenue, luminaire, grate, SCANS

MODULE = 'EastSpineWalk'
VIEWS = ['EastSpineRoad','EastSpineCrossing']


def marker(site,x,y,angle,white=False):
    h = site.z(x,y)
    yellow = site.use('Agricultural | Ochre cap')
    f = site.metalwork
    for a,b,r,k in ((-.051,.058,.119,site.iron),(.058,.559,.098,site.dark),
                    (.559,.786,.099,site.white if white else yellow),(.786,.825,.105,site.dark),
                    (.825,.852,.081,site.iron)):
        f.stem((x,y,h+a),(x,y,h+b),r,r,k,18)
    if not white:
        R = Matrix.Rotation(angle,3,'Z')
        p = Vector((x,y,h+.667))
        def at(u,v):
            return p+R@Vector((u,-.101,v))
        for a,b in (((0,.039),(.006,-.026)),((0,.028),(-.039,-.006)),((0,.024),(.035,.006)),
                     ((.006,-.02),(-.037,-.083)),((.006,-.02),(.036,-.079))):
            f.stem(at(*a),at(*b),.009,.009,site.dark,6)
        f.stem(at(0,.055),at(0,.079),.013,.012,site.dark,7)
    site.block('Crossing marker',(x,y,h+.409),(.195,.195,.828))


def build(scene):
    col = group(scene,'527 | East Mall · Engineering Lane',MODULE)
    col['reference'] = 'UBC 1782, 4223, 4219–20, 2907, 2387, 1517, 1950, 1548–49.'
    site = Avenue(scene,col,(120.,-669.,96.),'East Mall south | ',1549)
    site.orient(0.,0.,0.)
    for x,y,X,Y in ((117.011,-562.248,117.023,-576.639),(117.089,-597.611,117.029,-651.352),
                    (117.066,-656.993,117.091,-671.839),(117.074,-677.393,117.09,-695.162),
                    (117.068,-700.93,117.041,-712.254),(117.051,-717.312,116.705,-752.99)):
        site.kerb(((x,y),(X,Y)))
    for path in (((123.712,-576.873),(123.704,-562.289)),((123.741,-592.223),(123.718,-582.06)),
                 ((123.747,-651.817),(123.729,-597.416)),
                 ((129.277,-661.311),(131.431,-662.084),(145.44,-662.091)),
                 ((145.34,-668.959),(129.86,-668.972)),
                 ((124.073,-711.982),(124.082,-676.818)),
                 ((123.608,-752.872),(124.049,-734.22),(124.061,-717.12))):
        site.kerb(path)
    for y,Y in ((-576.375,-562.31),(-650.477,-580.89),(-671.066,-657.205),
                (-712.814,-677.095),(-751.973,-716.439)):
        site.line((120.157,y),(120.127,Y),.103,True,loss=.039)
    for y in (-579.498,-594.719):
        for t in (y-1.261,y+1.261):
            site.line((117.175,t),(123.647,t),.146,loss=.273)
        site.tactile(116.487,y,pi/2)
        site.tactile(124.298,y,pi/2)
        site.lid(119.923,y-2.496,.26)
    for x,y,d,white in ((116.606,-577.873,pi,False),(116.573,-581.32,0.,False),
                        (124.376,-577.841,pi,False),(124.391,-582.101,0.,True),
                        (116.542,-596.425,0.,False),(124.381,-596.489,0.,False),
                        (116.589,-603.381,pi,True),(124.658,-652.691,pi,False),
                        (116.736,-675.833,0.,False),(116.506,-712.803,pi,False),
                        (116.531,-716.728,0.,False),(124.691,-712.576,pi,False),
                        (124.639,-716.743,0.,False)):
        marker(site,x,y,d,white)
    site.stop(116.422,-651.358,pi,True)
    site.stop(124.883,-676.816,0.,True)
    site.stop(130.061,-661.439,pi/2,True)
    site.teeth((118.643,-652.801),(0,-1),width=.48,length=.841)
    site.line((117.242,-651.414),(120.22,-651.414),.271)
    site.line((120.193,-676.672),(124.04,-676.672),.298)
    site.line((129.74,-662.373),(129.74,-665.686),.336)
    for y in (-654.213,-674.41):
        for t in (y-1.322,y+1.322):
            site.line((117.299,t),(123.732,t),.157,loss=.086)
    for x in (126.746,129.163):
        site.line((x,-660.114),(x,-669.548),.143,loss=.139)
    zebra(site,(117.11,-714.817),(123.991,-714.756),5,2.752,.619)
    for x,y,s in ((118.269,-570.663,-1),(122.452,-643.212,1)):
        n = len(site.paint.v)
        cycle_symbol(site,x,y,s)
        for i in range(n,len(site.paint.v)):
            a,b,h = site.paint.v[i]
            u,v = x-(b-y),y+(a-x)
            site.paint.v[i] = (u,v,site.z(u,v)+.012)
    for x,y in ((115.843,-564.313),(113.643,-642.997),(116.018,-716.337),
                (126.024,-687.497),(125.847,-735.712)):
        site.globe(site.metalwork,site.glass,x,y)
    for x,y,a in ((124.709,-599.42,pi),(115.238,-610.021,0.),(125.354,-625.733,pi),
                  (112.319,-654.964,0.),(124.991,-691.708,pi)):
        luminaire(site,x,y,a)
    for y in (-584.989,-620.778,-651.652,-712.201):
        grate(site,117.297,y)
    for a,b in site.spans(((123.702,-563.13),(123.711,-574.694)),1.864):
        site.strip(site.paving,a,b,2.732,.126,site.cast,.01,gap=.009)
    for a,b in site.spans(((123.776,-598.732),(123.778,-643.601)),1.591):
        site.strip(site.paving,a,b,2.211,.127,site.rng.choice((site.patch,site.cast)),.011,gap=.009)
    site.finish_work()
    return site.finish([('EastSpineRoad',(125.882,-601.021),(117.429,-579.784),1.229,25.49),
                        ('EastSpineCrossing',(114.322,-718.718),(123.089,-711.528),1.411,24.1)])
