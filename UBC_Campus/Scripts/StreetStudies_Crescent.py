"""Chan Centre forecourt, crossings and the east curve of Crescent Road."""
from math import atan2, cos, pi, sin
from mathutils import Matrix, Vector
import numpy as np
from Campus_Access import group
from Maquette import Form
from StreetStudies_Stadium import RoadDetail, SCANS

MODULE = 'CrescentRoad'
VIEWS = ['CrescentCurve','CrescentCrossing']

# Hardscape 197 where road meets 696 and 692. Both boundaries run west to east.
NORTH = ((-50.55,244.22),(29.597,244.313),(31.602,244.376),(34.785,244.663),
         (38.072,245.065),(45.694,246.695),(53.147,247.961),(56.914,248.079),
         (61.174,247.926),(65.282,247.483),(69.087,246.81),(76.091,245.195),
         (79.076,244.753),(82.079,244.486),(84.891,244.397),(99.,244.371))
SOUTH = ((-50.55,236.638),(29.609,236.998),(34.207,237.157),(37.637,237.513),
         (40.879,238.041),(47.961,239.614),(51.707,240.156),(55.488,240.417),
         (59.147,240.409),(62.236,240.198),(65.307,239.799),(68.213,239.246),
         (74.586,237.761),(80.568,236.966),(84.872,236.782),(99.,236.661))
FAR = ((-50.55,251.98),(-46.469,249.49),(-43.761,248.803),(-40.397,248.422),
       (-36.187,248.509),(-31.101,248.839),(-26.46,249.801),(-22.201,251.049),
       (-19.826,251.996),(68.368,251.996),(72.678,250.909),(75.041,250.732),
       (79.619,250.147),(84.182,249.737),(99.,249.747))
TREES = ((-44.1,246.47),(-34.73,246.06),(-27.01,245.92),(-18.93,246.19),(2.8,246.33),
         (11.49,246.05),(20.36,245.98),(28.42,246.34),(75.74,246.4),(83.89,245.66),(92.42,245.77))


def build(scene):
    col = group(scene,'197 | Crescent Road · Chan Centre walk',MODULE)
    col['reference'] = 'Hardscape 197,692,696. Routes 5383/3179, 3218/1214. Tree wells follow campus_trees.'
    site = RoadDetail(scene,col,(23.,242.,86.),'Chan walk | ',3179)
    use,z,rng,put,block = site.use,site.z,site.rng,site.put,site.block
    grey = [use('Southern | Aggregate '+str(i),1.76+.037*i) for i in range(5)]
    cast = use('Science | Pale aggregate',1.71)
    patch = use('Science | Patched concrete',1.56)
    iron = use('Science | Iron')
    zinc = use('Science | Galvanized tube')
    graphite = use('Street | Graphite')
    earth = use('Science | Packed earth')
    carbon = use('Garden | Carbon')
    gravel = use('Garden | Grit',1.687)
    rust = use('Agricultural | Oxidised drain')
    white = use('Southern | Ivory enamel')
    worn = use('West crossing | Worn lines')
    yellow = use('Agricultural | Ochre cap')
    stripe = use('Bosque | Faded road stripe')
    blue = use('Agricultural | Tower blue')
    navy = use('Southern | Porcelain blue')
    red = use('Agricultural | Utility red')
    opal = use('Southern | Opal globe')
    tar = use('Thunderbird | Bitumen')

    def interp(path):
        xs,ys = zip(*path)
        return lambda x: float(np.interp(x,xs,ys))
    north,south,far = [interp(path) for path in (NORTH,SOUTH,FAR)]
    def centre(x):
        return (south(x)+north(x))*.5
    def dip(x):
        return max(.0,min(1.,(abs(x-15.204)-1.62)/1.196,(abs(x-64.712)-1.79)/1.129))
    curb,mark,channel,grates = Form(),Form(),Form(),Form()
    for edge,s in ((NORTH,1),(SOUTH,-1)):
        for a,b in site.spans(edge,.797):
            x = (a.x+b.x)*.5
            site.strip(channel,a,b,.0 if s>0 else .321,-.321 if s>0 else .0,patch,.006)
            site.strip(curb,a,b,.143 if s>0 else 0.,.0 if s>0 else -.143,
                       grey[1],.012+.061*dip(x),.124,.005)
    for x in (-38.8,-12.88,7.926,41.985,58.8,81.03,95.506):
        y = south(x)+.192
        h = z(x,y)
        a = atan2(south(x+.25)-south(x-.25),.5)
        M = Matrix.Rotation(a,3,'Z')
        p = Vector((x,y,h+.007))
        grates.box(p,(.568,.311,.02),iron,M)
        for j in range(-6,7):
            for k in (-1,1):
                A = p+M@Vector((j*.041,.0,.012))
                B = p+M@Vector((j*.041+.036,k*.149,.012))
                grates.stem(A,B,.009,.009,rust,6)

    # White bars follow the two actual crossing lines. Broad loss through
    # the middle exposes the pavement beneath remaining wisps of paint.
    for n,(lo,hi) in enumerate((((15.22,235.37),(15.20,246.71)),((64.20,239.16),(65.22,249.28)))):
        v = (Vector(hi)-Vector(lo)).normalized()
        u = Vector((v.y,-v.x))
        y = south(lo[0])+.729
        o = Vector(lo)+v*((y-lo[1])/v.y)
        for j in range(6):
            p = o+v*(1.165*j)
            for row in range(10):
                r = (row-4.5)*.056
                gap = .125+.13*cos(.88*j+row*.32)+(.217 if n==0 else .0)
                for i in range(37):
                    t = (i-18)*.078
                    if (abs(t+.114*sin(1.753*j)) < gap and rng.random()<.81) or rng.random()<.023:
                        continue
                    a = p+u*(t-.039)+v*r
                    site.strip(mark,a,a+u*.078,.028,-.028 if row else rng.uniform(-.028,.014),
                               white if rng.random()<.599 else worn,.009)
    for lo,hi in ((-50.55,13.473),(16.997,62.717),(66.652,98.914)):
        a = Vector((lo,centre(lo)))
        while a.x<hi-.001:
            x = min(hi,a.x+rng.uniform(.103,.263))
            b = Vector((x,centre(x)))
            if a.x>24. or rng.random()>.16:
                r = rng.uniform(.008,.047) if a.x<24. else rng.uniform(.038,.051)
                site.strip(mark,a,b,r,-.04,yellow if a.x>24 and rng.random()<.717 else stripe,.007)
            a = b
    for path in (((89.3,237.217),(89.371,240.93),(90.169,241.061),(90.323,244.1)),
                 ((94.5,237.1),(94.462,238.941),(92.041,239.15),(91.837,243.959)),
                 ((-21.563,237.099),(-21.634,241.04),(-22.107,241.304),(-22.056,243.886))):
        for a,b in site.spans(path,.397):
            site.strip(mark,a,b,.012,-.017,tar,.004)
    put('Gutters',channel)
    put('Curb returns',curb)
    put('Cast iron grates',grates)
    put('Worn white bars and yellow centre',mark)

    slabs,edge,blocks,basins = Form(),Form(),Form(),Form()
    for a,b in site.spans(SOUTH,1.547):
        n = Vector((b.y-a.y,a.x-b.x)).normalized()
        site.strip(slabs,a,b,-.154,-1.813,rng.choice((cast,cast,patch)),.008,0.,.009)
        for j in range(6):
            p,q = a.lerp(b,j/6),a.lerp(b,(j+1)/6)
            site.strip(edge,p,q,-1.818,-1.96,rng.choice(grey[2:]),.01,.039,.007)
    for x,y in TREES:
        for i in range(5):
            a,b = (x-.524,y-.418+i*.209),(x+.524,y-.418+i*.209)
            site.strip(basins,a,b,.1045,-.1045,earth,.012)
        for i in range(46):
            a = rng.uniform(0.,pi*2)
            r = rng.uniform(.218,.517)
            q,t = x+r*cos(a),y+r*sin(a)
            basins.crown((q,t,z(q,t)+.014),(.025,.047,.011),rng.choice((rust,earth,gravel)),rng,1)
    # The western tree row has a dark diagonal bond. Work in 45-degree
    # coordinates and clip the whole field to the hardscape and tree wells.
    count = 0
    def paving(shape,k):
        nonlocal count
        if any(abs(u-X)<.541 and abs(v-Y)<.541 for u,v in shape for X,Y in TREES):
            return
        if site.hit(*shape[0])[1]!=17:
            return
        points = [(u,v,z(u,v)+.011) for u,v in shape]
        blocks.add(points,[(0,1,2),(0,2,3)],k)
        count += 1
    for i in range(425):
        for j in range(-31,32):
            x = -50.538+.197*i
            y = 248.023+.197*j
            if (i+j)%2 or not (244.701<y<251.802 and x<30.271):
                continue
            shape = ((x,y-.193),(x+.193,y),(x,y+.193),(x-.193,y))
            if any(v<north(u)+.148 or v>far(u)-.028 for u,v in shape):
                continue
            paving(shape,rng.choice(grey[2:]))
    # At the bend the paving broadens into larger paired panels with
    # two light border rows. Match the longitudinal seams on the curve.
    for i in range(211):
        x0,x1 = 30.431+i*.324+.003,30.431+(i+1)*.324-.003
        for j in range(14):
            def tile_point(u,v):
                a,b = north(u)+.152,far(u)-.093
                return u,a+(b-a)*v/14
            shape = (tile_point(x0,j+.012),tile_point(x1,j+.012),
                     tile_point(x1,j+.988),tile_point(x0,j+.988))
            k = grey[0] if i%10 in (0,1) or j%8 in (0,1) else rng.choice(grey[1:4])
            paving(shape,k)
    put('Walk panels',slabs)
    put('Grass edge',edge)
    put('Tree squares',basins)
    put('Grey brick forecourt',blocks)

    poles,lenses,metal,rails = Form(),Form(),Form(),Form()
    for x,s in ((-40.494,1),(-22.936,1),(-4.28,1),(15.737,1),(34.622,1),(57.924,1),
                (79.371,1),(95.983,1),(-34.42,-1),(-10.618,-1),(7.45,-1),
                (30.215,-1),(52.712,-1),(70.165,-1),(87.528,-1)):
        y = north(x)+1.248 if s>0 else south(x)-1.88
        site.globe(poles,lenses,x,y)
    # Staggered posts on the forecourt allow the lobby crowd to pass.
    posts = []
    for row,x0,stop,step in ((0,-12.237,60.4,4.163),(1,-12.91,36.93,3.561)):
        x = x0
        while x<stop:
            y = north(x)+(2.42 if not row else 5.49)
            if (abs(x-15.2)>1.572 and y<far(x)-.39 and
                    all((x-u)**2+(y-v)**2>.842 for u,v in TREES) and
                    all((x-u)**2+(y-v)**2>.536 for u,v in site.lamps)):
                h = z(x,y)
                metal.stem((x,y,h-.035),(x,y,h+.912),.078,.078,graphite,15)
                metal.stem((x,y,h+.912),(x,y,h+.938),.081,.076,iron,15)
                metal.stem((x,y,h+.938),(x,y,h+.944),.076,.069,zinc,15)
                block('Forecourt post',(x,y,h+.471),(.156,.156,.942))
                posts.append((x,y))
            x += step
    # Black rail along the planted cut at the western end.
    last = None
    for i in range(11):
        x = -46.303+2.049*i
        y = far(x)-.118
        h = z(x,y)
        rails.stem((x,y,h-.089),(x,y,h+1.068),.033,.034,graphite,12)
        if last is not None:
            a,b = Vector(last),Vector((x,y,h))
            for dz,r in ((.236,.017),(.474,.017),(.749,.017),(1.078,.041)):
                lift = Vector((0,0,dz))
                rails.stem(a+lift,b+lift,r,r,graphite,12)
            d = b-a
            block('Rail',tuple((a+b)*.5+Vector((0,0,.528))),(d.xy.length,.079,1.056),atan2(d.y,d.x))
        last = (x,y,h)
    # Paired landscape banners. The print changes with the programme.
    for x,y in (site.lamps[0],site.lamps[2]):
        h = z(x,y)
        for dz in (1.979,3.446):
            rails.stem((x,y+.01,h+dz),(x,y+.857,h+dz),.018,.018,zinc,8)
        for j in range(12):
            p = x+.027*sin(.57*j)
            q = x+.027*sin(.57*(j+1))
            a,b = h+1.986+.12*j,h+1.986+.12*(j+1)
            k = white if j<3 else navy if j<10 else red
            rails.add([(p,y+.144,a),(p,y+.811,a),(q,y+.811,b),(q,y+.144,b)],
                      [(0,1,2,3),(3,2,1,0)],k)
    put('Street standards',poles)
    put('Glass globes',lenses)
    put('Lobby bollards',metal)
    put('Verge guard and banner arms',rails)

    point = Form()
    x,y = 69.357,236.173
    h = z(x,y)
    for a,b,r,R,k in ((-.069,.058,.19,.186,cast),(.058,1.945,.171,.169,blue),
                      (1.945,2.16,.17,.17,navy),(2.16,2.381,.169,.168,blue),
                      (2.381,2.465,.158,.154,opal),(2.465,2.516,.155,.139,blue)):
        point.stem((x,y,h+a),(x,y,h+b),r,R,k,26)
    point.box((x-.154,y,h+.992),(.058,.237,.336),zinc)
    point.box((x-.161,y,h+1.349),(.058,.224,.202),navy)
    site.letters('22',(x-.195,y,h+1.349),.161,-pi*.5,white)
    point.stem((x-.182,y,h+.934),(x-.198,y,h+.934),.038,.034,red,14)
    for i in range(-2,3):
        for j in range(4):
            u,t = y+i*.022,h+1.017+j*.024
            point.stem((x-.182,u,t),(x-.185,u,t),.006,.006,carbon,7)
    point.stem((x+.122,y,h+2.399),(x+.122,y,h+3.282),.021,.021,blue,9)
    for i in range(12):
        def arc(t):
            return x-.081+.203*cos(t*pi/12),y,h+3.282+.203*sin(t*pi/12)
        point.stem(arc(i),arc(i+1),.021,.021,blue,9)
    point.stem((x-.284,y,h+3.232),(x-.284,y,h+3.283),.124,.051,zinc,16)
    point.stem((x-.284,y,h+3.211),(x-.284,y,h+3.232),.086,.124,opal,16)
    block('Assistance',(x,y,h+1.258),(.381,.348,2.516))
    x,y = 11.226,234.163
    h = z(x,y)
    for a,b,r,R,k in ((-.072,.19,.098,.091,iron),(.19,.719,.111,.112,red),
                      (.719,.763,.139,.141,red),(.763,.855,.134,.075,yellow),(.855,.899,.04,.04,yellow)):
        point.stem((x,y,h+a),(x,y,h+b),r,R,k,17)
    for s in (-1,1):
        point.stem((x+s*.071,y,h+.616),(x+s*.218,y,h+.616),.066,.071,red,12)
    block('Hydrant',(x,y,h+.455),(.436,.282,.91))
    put('Tower 22 and lawn hydrant',point)
    stats = site.finish([
        ('CrescentCurve',(94.118,235.86),(61.281,243.327),1.179,27.),
        ('CrescentCrossing',(17.151,235.988),(10.394,248.574),1.489,22.8)])
    stats.update(forecourt_units=count,post_count=len(posts))
    return stats
