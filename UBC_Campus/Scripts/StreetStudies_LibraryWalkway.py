"""West Mall between Agricultural and Memorial, alongside Geography and the Annex."""
from math import pi, cos, sin
from mathutils import Vector, Matrix
from Campus_Access import group
from StreetStudies_Nobel import Avenue, hydrant, SCANS

MODULE = 'LibraryWalkwayWalk'
VIEWS = ['LibraryWalkwayRoad','LibraryWalkwayCrossing']


def luminaire(site,x,y,angle):
    p = Vector((x,y,site.z(x,y)))
    R = Matrix.Rotation(angle,3,'Z')
    def q(u,h):
        return p+R@Vector((u,0,h))
    f = site.metalwork
    for a,b,r,t in ((-.072,.108,.176,.16),(.108,.741,.124,.109),(.741,.81,.132,.129),
                    (.81,.892,.12,.068),(.892,5.298,.07,.048)):
        f.stem(q(0,a),q(0,b),r,t,site.dark,12)
    for j in range(7):
        arc = [q(.231*(1-cos(t)),5.298+.231*sin(t)) for t in (pi*j/14,pi*(j+1)/14)]
        f.stem(*arc,.048,.048,site.dark,10)
    f.box(q(.454,5.523),(.532,.218,.081),site.dark,R)
    f.box(q(.584,5.563),(.199,.187,.029),site.iron,R)
    site.glass.box(q(.488,5.47),(.41,.19,.033),site.opal,R)
    site.lamps.append([x,y])
    site.block('Lamp pole',q(0,2.707),(.179,.179,5.451))


def grate(site,x,y,a=0):
    M = Matrix.Rotation(a,3,'Z')
    c = Vector((x,y,site.z(x,y)+.016))
    f = site.metalwork
    f.box(c,(.269,.493,.019),site.tar,M)
    for j in range(10):
        u = (j-4.5)*.047
        f.stem(c+M@Vector((-.121,u-.015,.014)),c+M@Vector((.121,u+.012,.014)),.011,.011,site.iron,5)


def build(scene):
    col = group(scene,'487 | West Mall · Library approaches',MODULE)
    col['reference'] = 'Survey walk 850, driveway 540, roadway 769 and earlier Agricultural Road threshold.'
    site = Avenue(scene,col,(-263.,-32.,86.),'Library connector | ',850)
    site.orient(-263.,0.,0.)
    for y,Y in ((-86.269,-68.617),(-60.505,-10.919),(-4.602,38.43)):
        site.line((-263.213,y),(-263.336,Y),.093,True,.076)
    for y in (-64.624,-7.672):
        site.teeth((-261.589,y-2.295),(0,1),length=1.012)
        site.teeth((-264.889,y+2.295),(0,-1),length=1.012)
    for y,Y in ((-86.26,-66.59),(-62.48,-9.671),(-5.341,4.884),(23.261,36.974)):
        site.kerb(((-259.603,Y),(-259.637,y)))
        site.kerb(((-266.777,y),(-266.817,Y)))
    site.kerb(((-266.82,5.11),(-267.23,7.1),(-268.58,9.3),(-268.98,10.56),(-268.95,17.7),(-266.82,22.68)))
    site.kerb(((-259.617,23.145),(-259.64,5.09)))
    for a,b in site.spans(((-259.624,-86.314),(-259.612,36.951)),1.776):
        site.strip(site.paving,a,b,-.114,-1.874,site.cast,.009,gap=.009)
    # Border pavers are set perpendicular to the footway on each side of the
    # two breaks in the curb, facing the steps and the western walkway.
    for y in (-66.329,-62.755,-9.407,-5.631):
        for x,X in ((-270.364,-266.836),(-259.492,-257.791)):
            n = round((X-x)/.154)
            for j in range(n):
                a = x+(X-x)*j/n
                b = x+(X-x)*(j+1)/n
                site.strip(site.paving,(a,y),(b,y),.154,-.134,site.rng.choice(site.grey[:3]),.018,gap=.004)
    for x,y,a in ((-257.489,-70.562,pi),(-268.303,-58.012,0.),(-257.467,-36.349,pi),
                  (-269.471,-26.452,0.),(-257.251,11.913,pi),(-269.972,15.812,0.)):
        luminaire(site,x,y,a)
    for x,y in ((-259.881,-58.861),(-266.546,-58.613),(-259.932,-38.491),(-266.514,-10.316)):
        grate(site,x,y)
    for x,y in ((-264.583,-52.451),(-261.18,-28.741),(-263.74,-6.942)):
        site.lid(x,y,.294)
    hydrant(site,-257.462,-5.012)
    # Stagger the repaired trench and hand-sealed cracks near Geography.
    for a,b in site.spans(((-266.433,-62.214),(-259.9,-62.179)),.604):
        site.strip(site.repairs,a,b,.674,-.072,site.asphalt,.004)
    for x,y,n in ((-265.918,-81.219,44),(-262.233,-59.022,53),(-260.719,-42.361,34),
                  (-264.013,-31.497,29),(-265.148,16.921,41)):
        p = Vector((x,y))
        for j in range(n):
            q = p+Vector((site.rng.uniform(-.096,.096),site.rng.uniform(.18,.341)))
            q.x = x+.831*(q.x-x)
            if site.rng.random()>.05:
                site.strip(site.repairs,p,q,.016,-site.rng.uniform(.009,.021),site.tar,.006)
            p = q
    # Galvanized inverted-U bicycle stands on the grass margin west of the lane.
    for i in range(4):
        x,y = -269.131,-57.493+1.246*i
        h = site.z(x,y)
        f = site.metalwork
        for d in (-1,1):
            u = x+.341*d
            f.stem((u,y,h-.046),(u,y,h+.636),.024,.024,site.metal,10)
            f.stem((u,y,h+.003),(u,y,h+.041),.071,.069,site.iron,12)
            for j in range(5):
                pts = [(x+d*(.215+.126*cos(t)),y,h+.636+.126*sin(t)) for t in (j*pi/10,(j+1)*pi/10)]
                f.stem(*pts,.024,.024,site.metal,10)
        f.stem((x-.216,y,h+.762),(x+.216,y,h+.762),.024,.024,site.metal,10)
        site.block('Bike stand',(x,y,h+.387),(.701,.061,.772))
    site.finish_work()
    return site.finish([('LibraryWalkwayRoad',(-258.742,-43.69),(-263.64,-62.911),1.427,25.36),
                        ('LibraryWalkwayCrossing',(-258.826,-8.059),(-265.112,9.374),1.251,23.77)])
