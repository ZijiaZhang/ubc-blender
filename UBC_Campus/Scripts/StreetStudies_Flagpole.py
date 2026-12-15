"""Flag Pole Plaza, Crescent Road and its hand-clipped UBC letter hedge."""
from math import atan2, cos, pi, sin
from mathutils import Vector, Matrix
from Maquette import Form
from Campus_Access import group
from StreetStudies_Stadium import RoadDetail, SCANS

MODULE = 'FlagpoleWalk'
VIEWS = ['FlagpoleRoad','FlagpoleCrossing']
CENTRE = (-79.352,237.425)

# Letter paths are traced in plan. The pole at (-79.749,240.309) is offset
# toward the outlook. Planting reads from the Main Mall side of the island.
U = [(-83.67,234.032),(-83.67,232.043),(-83.53,231.621),(-83.211,231.309),
     (-82.734,231.159),(-82.151,231.172),(-81.68,231.342),(-81.395,231.673),
     (-81.28,232.023),(-81.28,234.052)]
B1 = [(-80.247,231.214),(-80.247,234.046)]
B2 = [(-80.243,234.05),(-79.024,234.05),(-78.565,233.951),(-78.216,233.71),
      (-78.113,233.439),(-78.173,233.121),(-78.397,232.849),(-78.71,232.711),
      (-79.911,232.683)]
B3 = [(-78.719,232.711),(-78.401,232.568),(-78.114,232.36),(-77.981,232.074),
      (-78.015,231.724),(-78.236,231.439),(-78.633,231.252),(-79.118,231.197),
      (-80.234,231.203)]
C = [(-74.458,233.814),(-74.953,234.046),(-75.527,234.159),(-76.139,234.059),
     (-76.634,233.773),(-76.945,233.36),(-77.067,232.677),(-76.972,232.073),
     (-76.693,231.637),(-76.223,231.312),(-75.639,231.165),(-75.092,231.191),
     (-74.569,231.433)]


def build(scene):
    col = group(scene,'387 | Flag Pole Plaza · Crescent Road',MODULE)
    col['reference'] = 'UBC hardscape 197, 523, 600, lawn 4211, centre pad 502. Preserve v007 pole.'
    site = RoadDetail(scene,col,(-79.,237.,87.),'Flagpole | ',2411)
    z,use,rng,block,put = site.z,site.use,site.rng,site.block,site.put
    grey = [use('Southern | Aggregate '+str(i),1.774) for i in range(5)]
    patch = use('Science | Patched concrete',1.632)
    cast = use('Science | Pale aggregate',1.619)
    olive = use('Thunderbird | Vine shadow')
    green = use('Thunderbird | Vine sunlight')
    brass = use('Agricultural | Oxidised drain')
    metal = use('Science | Galvanized tube')
    iron = use('Science | Iron')
    dark = use('Street | Graphite')
    opal = use('Southern | Opal globe')
    curb,sets,poles,lens,bench = Form(),Form(),Form(),Form(),Form()

    hedge,foliage = Form(),Form()
    for idx,path in enumerate((U,B1,B2,B3,C)):
        pts = [Vector(path[0])]
        for a,b in site.spans(path,.137):
            pts.append(b)
        prev = None
        for i,p in enumerate(pts):
            d = (pts[min(i+1,len(pts)-1)]-pts[max(0,i-1)]).normalized()
            n = Vector((-d.y,d.x))
            h = z(*p)
            damaged = idx==3 and i>len(pts)*.23
            w = (.17 if damaged else .277)+rng.uniform(-.013,.012)
            top = (.238 if damaged else .383)+rng.uniform(-.014,.013)
            profile = [(-.89,-.049),(-1.,top-.084),(-.85,top-.017),
                       (-.63,top),(.67,top),(.912,top-.024),(1.,top-.09),(.887,-.049)]
            rim = [(*(p+n*(w*t)),h+H) for t,H in profile]
            if prev is not None:
                hedge.add(prev+rim,[(j,8+j,9+j,j+1) for j in range(7)],olive)
            else:
                hedge.add(rim,[tuple(range(8))],olive)
            if i==len(pts)-1:
                hedge.add(rim,[tuple(reversed(range(8)))],olive)
            prev = rim
            for j in range(14):
                t = rng.uniform(-1.,1.) if j<9 else (-1. if j%2 else 1.)
                point = p+n*(w*t)+d*rng.uniform(-.068,.068)
                H = top+rng.uniform(-.032,.009) if j<9 else rng.uniform(.053,top-.045)
                k = rng.choice((green,green,olive,olive,brass) if damaged else (green,olive,green))
                foliage.crown((*point,h+H),(.046,.053,.044),k,rng,1)
        for a,b in site.spans(path,.643):
            p = (a+b)*.5
            block('Clipped boxwood',(*p,z(*p)+.17),((b-a).length,.48,.369),
                  atan2(b.y-a.y,b.x-a.x))
    put('Island UBC boxwood',hedge)
    put('Boxwood leaf clusters',foliage)

    c = Vector(CENTRE)
    for j in range(80):
        a,b = j*pi/40,(j+1)*pi/40
        p,q = c+Vector((10.094*cos(a),10.123*sin(a))),c+Vector((10.094*cos(b),10.123*sin(b)))
        site.strip(curb,p,q,.083,-.082,rng.choice([cast,patch,patch]),.121,.187,.004)
        site.strip(curb,p,q,-.086,-.324,patch,.017,.056,.004)
        if j%10==0:
            d = (p-c).normalized()
            x,y = c+d*9.433
            h = z(x,y)
            site.strip(curb,p-d*.97,p-d*.098,.186,-.186,cast,.018,.073)
            for lo,hi,u,v,k in ((-.081,.04,.133,.118,dark),(.04,.591,.117,.117,dark),
                                (.591,.671,.112,.113,opal),(.671,.841,.117,.115,dark),
                                (.841,.866,.116,.074,dark)):
                f = lens if k==opal else poles
                f.stem((x,y,h+lo),(x,y,h+hi),u,v,k,15)
            block('Island bollard', (x,y,h+.422),(.236,.236,.892))
        if j in (3,24,41,58,74):
            p = c+(p-c)*1.036
            M = Matrix.Rotation(a,3,'Z')
            h = z(*p)+.022
            poles.box((*p,h),(.254,.438,.029),dark,M)
            for i in range(10):
                poles.box(Vector((*p,h+.018))+M@Vector((0,.042*i-.189,0)),(.248,.017,.017),brass,M)
    put('Island curb and light pads',curb,.004)

    # A two-colour herringbone field with pale square bands. Keep the Chan
    # study east of x=-50.55 and the Main Mall work south of y=213.45.
    pitch = .168
    for i in range(-1,339):
        for j in range(-1,297):
            k = (i+j)%4
            if k%2:
                continue
            i0,i1 = max(0,i),min(i+(2 if k==0 else 1),339)
            j0,j1 = max(0,j),min(j+(2 if k==2 else 1),297)
            if i0>=i1 or j0>=j1:
                continue
            x = -107.523+(i0+i1)*pitch*.5
            y = 213.482+(j0+j1)*pitch*.5
            r = ((x-c.x)**2+(y-c.y)**2)**.5
            if r<10.411 or x<-97.98 and y>231.5:
                continue
            if x>-55.52 and y<236.52 or x>-50.579:
                continue
            if site.hit(x,y)[1] not in (13,17):
                continue
            # The pale bands are aligned to the plaza, including the roundabout.
            rim = abs(r-15.393)<.177 and y>234.55
            band = min((i-7)%16,(j-9)%16)<2
            tile = rng.choice([cast,patch,patch] if band or rim else [grey[0],grey[2],grey[3],grey[4]])
            u,v = (i1-i0)*pitch*.5,(j1-j0)*pitch*.5
            site.strip(sets,(x-u,y-v),(x+u,y-v),2*v-.002,.002,tile,
                       .011+rng.uniform(-.001,.001),gap=.004)
    put('Square grid unit paving',sets)
    for x,y in ((-94.376,254.681),(-63.27,254.781),(-98.858,222.387),(-60.863,223.126)):
        site.globe(poles,lens,x,y)
    for x,y,angle in ((-92.366,256.109,pi*.5),(-92.376,258.75,pi*.5),
                      (-86.647,260.19,pi),(-82.876,260.19,pi),(-76.12,260.19,pi),
                      (-72.27,260.19,pi),(-66.88,256.22,-pi*.5),(-66.88,258.82,-pi*.5)):
        h = z(x,y)
        M = Matrix.Rotation(angle,3,'Z')
        p = Vector((x,y,h))
        for s in (-1,1):
            chain = [(s*.771,-.191,-.051),(s*.771,-.226,.227),(s*.771,-.238,.561),
                     (s*.771,-.18,.648),(s*.771,.166,.636),(s*.771,.218,.48),(s*.771,.181,-.051)]
            for a,b in zip(chain,chain[1:]):
                bench.stem(p+M@Vector(a),p+M@Vector(b),.022,.022,iron,8)
            bench.stem(p+M@Vector((s*.768,.216,.38)),p+M@Vector((s*.768,.306,.91)),.025,.025,iron,8)
        for j in range(11):
            bench.box(p+M@Vector((0,-.208+j*.042,.455)),(1.838,.036,.034),metal,M)
            bench.box(p+M@Vector((0,.26+j*.006,.516+j*.035)),(1.838,.034,.028),metal,M)
        block('Steel bench',(x,y,h+.411),(1.835,.56,.823),angle)
    put('Metal seats on the north terrace',bench)
    put('Island lights and plaza standards',poles)
    put('Diffuser rings and globes',lens)
    return site.finish([
        ('FlagpoleRoad',(-67.127,246.131),(-84.391,232.634),1.286,24.),
        ('FlagpoleCrossing',(-79.135,225.734),(-79.608,238.619),1.003,24.5)])
