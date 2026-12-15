"""Hampton Place eastern loop, driveway crossings and Stratford marker."""
from math import pi, atan2, ceil
from mathutils import Matrix, Vector
from Maquette import Form
from Campus_Access import group
from StreetStudies_Theology import Chancellor, SCANS

MODULE = 'HamptonWalk'
VIEWS = ['HamptonCrossing','HamptonDrive']

# The two edge strings are oriented so that positive offsets sit inside the grass.
ISLAND = ((819.28,-1519.23),(821.25,-1517.33),(822.7,-1516.5),(846.59,-1506.19),
          (848.26,-1505.68),(851.74,-1505.64),(853.37,-1506.09),(856.31,-1507.86),
          (857.42,-1509.06),(858.72,-1512.04),(858.86,-1513.66),(858.14,-1516.68),
          (837.6,-1542.29),(836.67,-1543.3),(834.08,-1544.24),(829.58,-1544.07))
AXIS = ((812.91,-1516.81),(838.29,-1504.64),(843.9,-1502.17),(847.39,-1500.67),
        (849.92,-1500.24),(851.85,-1500.14),(854.17,-1500.31),(856.,-1501.),
        (858.79,-1502.87),(861.41,-1505.82),(863.12,-1508.35),(864.12,-1512.29),
        (864.24,-1514.12),(863.67,-1517.34),(862.32,-1520.78),(860.54,-1523.49),
        (848.34,-1538.33),(841.67,-1545.64),(835.34,-1550.98))


def build(scene):
    col = group(scene,'337 | Hampton Place · Eastern loop',MODULE)
    col['reference'] = 'Routes 2631, 2336–2339, 1919/3395 and 4025/2099/4026.'
    site = Chancellor(scene,col,(849.,-1514.,96.),'Hampton | ',2631)
    site.setup()
    z,put,rng,use,block = site.z,site.put,site.rng,site.use,site.block
    yellow = use('Bosque | Faded road stripe')
    amber = use('Agricultural | Ochre cap')
    olive = use('Thunderbird | Vine shadow')
    green = use('Thunderbird | Vine sunlight')
    rose = use('Village Lane | Rose')
    bronze = use('Agricultural | Oxidised drain')
    paint,garden = Form(),Form()
    site.kerb(ISLAND[::-1])
    site.kerb([(815.69,-1507.74),(841.33,-1496.44),(843.61,-1495.92)])
    site.kerb([(861.2,-1497.81),(863.04,-1499.34),(865.62,-1501.97),
               (867.48,-1504.88),(868.45,-1507.11)])
    site.kerb([(865.69,-1524.57),(862.71,-1528.35)])
    for a,b in site.spans(ISLAND,1.64):
        site.strip(garden,a,b,-.745,-1.074,olive,.291,.339,.003)
        for j in range(11):
            p = a.lerp(b,(j+.5)/11)
            d = (b-a).normalized()
            p += Vector((-d.y,d.x))*rng.uniform(-1.037,-.771)
            garden.crown((*p,z(*p)+.298),(.096,.086,.061),
                         rng.choice((green,olive,olive)),rng,1)
        v = (a+b)*.5
        d = (b-a).normalized()
        v += Vector((-d.y,d.x))*(-.909)
        block('Box border',(*v,z(*v)+.127),((b-a).length,.306,.347),atan2(d.y,d.x))

    # Continuous centreline built from bisecting normals to avoid open corners.
    pts = [Vector(AXIS[0])]
    for a,b in site.spans(AXIS,.75):
        pts.append(b)
    ribbon = []
    for i,p in enumerate(pts):
        d = (pts[min(i+1,len(pts)-1)]-pts[max(0,i-1)]).normalized()
        n = Vector((-d.y,d.x))
        ribbon.append([p+n*.054,p-n*.054])
    for (a,b),(c,d) in zip(ribbon,ribbon[1:]):
        paint.add([(*v,z(*v)+.008) for v in (b,d,c,a)],[(0,1,2,3)],yellow)
    for path in (((837.73,-1498.32),(833.03,-1502.83),(832.27,-1500.76)),
                 ((844.47,-1506.821),(838.24,-1507.189),(838.99,-1509.166)),
                 ((857.59,-1516.955),(855.38,-1523.19),(853.736,-1521.91)),
                 ((861.69,-1498.567),(862.89,-1501.39),(865.06,-1501.732))):
        for a,b in site.spans(path,.561):
            site.strip(paint,a,b,.041,-.041,site.white,.007,gap=.001)
    for path in (((846.23,-1492.09),(852.83,-1493.58),(860.42,-1495.29)),
                 ((870.69,-1507.9),(870.85,-1512.91),(870.58,-1516.92),
                  (869.77,-1520.52),(868.23,-1524.06),(865.32,-1527.93)),
                 ((849.62,-1547.4),(853.41,-1542.92),(855.31,-1540.67))):
        for a,b in site.spans(path,.152):
            site.strip(site.paving,a,b,.756,-.756,site.cast,.011,gap=.008)
    put('Line and parking tapers',paint)
    put('Low box hedge',garden)

    # Stone frontage follows the landscaped return of planting area 1686.
    wall,urns = Form(),Form()
    for A,B,n in (((860.588,-1487.34),(860.543,-1492.266),3),
                  ((860.543,-1492.266),(861.706,-1494.351),3),
                  ((861.706,-1494.351),(864.71,-1496.448),5),
                  ((864.71,-1496.448),(866.096,-1496.471),5)):
        a,b = Vector(A),Vector(B)
        d = (b-a).normalized()
        angle = atan2(d.y,d.x)
        M = Matrix.Rotation(angle,3,'Z')
        length = (b-a).length
        for j in range(n):
            start = 0.
            while start<length-.001:
                end = min(length,start+rng.uniform(.352,.683))
                if length-end<.213:
                    end = length
                p = a+d*((end+start)*.5)
                wall.box((*p,z(*p)+.237*j+.07),(end-start-.009,.352,.225),rng.choice(site.grey),M)
                start = end
        count = ceil(length/.937)
        for i in range(count):
            p = a.lerp(b,(i+.5)/count)
            G = z(*p)+n*.237
            wall.box((*p,G),(length/count-.008,.447,.098),site.patch,M)
            block('Garden wall',(*p,G-n*.118),(length/count,.397,n*.237),angle)
        if n==5 and length>3.1:
            p = a.lerp(b,.498)
            P = Vector((*p,z(*p)+.738))
            wall.box(P+M@Vector((0,-.194,0)),(2.366,.041,.581),bronze,M)
            for word,t,w in (('THE STRATFORD',.067,2.014),('5657',-.141,.522)):
                site.letters(word,P+M@Vector((0,-.219,t)),w,angle,site.cast)
    for x,y in ((860.572,-1492.155),(861.682,-1494.326)):
        h = z(x,y)
        for i in range(5):
            wall.box((x,y,h+.234*i+.061),(.536,.539,.226),rng.choice(site.grey))
        wall.box((x,y,h+1.174),(.681,.639,.103),site.patch)
        urns.stem((x,y,h+1.229),(x,y,h+1.58),.106,.184,site.patch,13)
        urns.stem((x,y,h+1.558),(x,y,h+1.617),.207,.208,site.patch,13)
        for i in range(41):
            X,Y = x+rng.uniform(-.197,.196),y+rng.uniform(-.164,.172)
            H = h+1.704-((X-x)**2+(Y-y)**2)*2.193
            urns.crown((X,Y,H),(.078,.065,.057),rng.choice((green,olive,rose,amber)),rng,1)
    put('Stratford granite and nameplate',wall,.004)
    put('Paired terracotta bowls',urns)

    x,y = 865.688,-1496.978
    h = z(x,y)
    for lo,hi,r,R,k in ((-.064,.135,.16,.138,site.iron),(.135,.714,.137,.118,site.red),
                        (.714,.796,.159,.158,site.red),(.796,.934,.152,.071,amber),
                        (.934,.98,.059,.056,amber)):
        site.metalwork.stem((x,y,h+lo),(x,y,h+hi),r,R,k,15)
    for s in (-1,1):
        site.metalwork.stem((x,y+.095*s,h+.56),(x,y+.231*s,h+.56),.071,.061,site.red,11)
    block('Hydrant',(x,y,h+.46),(.334,.465,.978))
    for x,y in ((831.587,-1500.493),(864.61,-1499.938),(856.824,-1536.505),
                (826.366,-1543.273)):
        site.lantern(x,y)
    for x,y,t in ((833.149,-1499.56,.39),(840.761,-1509.195,-2.617),
                  (864.066,-1499.344,-.756),(857.219,-1519.44,2.447)):
        site.parking(x,y,t)
    site.submit()
    return site.finish([
        ('HamptonCrossing',(853.296,-1495.107),(864.226,-1495.58),1.149,25.),
        ('HamptonDrive',(845.846,-1541.739),(858.661,-1523.316),1.14,26.)])
