"""Three inlaid brick crossings at Wesbrook Mall and Ross Drive."""
from math import atan2, sin, cos, pi
from mathutils import Matrix, Vector
from Maquette import Form
from Campus_Access import group
from StreetStudies_Stadium import RoadDetail, SCANS

MODULE = 'RossDrive'
VIEWS = ['RossCrossing','RossApproach']


def build(scene):
    col = group(scene,'277 | Ross Drive · Wesbrook Mall',MODULE)
    col['reference'] = 'UBCV 197,289,298,309. Route pairs 1921/3407, 3409/3410,3579/3580.'
    site = RoadDetail(scene,col,(480.,-2283.,75.),'Ross Drive | ',6698)
    use,z,block,put,rng = site.use,site.z,site.block,site.put,site.rng
    grey = [use('Southern | Aggregate '+str(i),1.756) for i in range(5)]
    buff = [use('Commons | Buff '+str(i),1.743) for i in range(4)]
    cast = use('Science | Pale aggregate',1.692)
    patch = use('Science | Patched concrete',1.583)
    clay = use('Thunderbird | Russet brick')
    salmon = use('Thunderbird | Fired salmon')
    tar = use('Thunderbird | Bitumen')
    asphalt = use('Lower | Resurfaced',1.685)
    white = use('Southern | Ivory enamel')
    worn = use('West crossing | Worn lines')
    graphite = use('Street | Graphite')
    iron = use('Science | Iron')
    metal = use('Science | Galvanized tube')
    bronze = use('Agricultural | Oxidised drain')
    red = use('Agricultural | Utility red')
    amber = use('Agricultural | Ochre cap')
    opal = use('Southern | Opal globe')
    navy = use('Southern | Porcelain blue')
    bricks,edge,lids,marks = Form(),Form(),Form(),Form()
    # Local u follows the pedestrian axis. The outer soldier course
    # runs continuously, with pairs of stretcher bricks turned at 90°.
    for start,end,n in (((477.65,-2272.20),(486.29,-2273.37),1),
                        ((470.99,-2283.716),(471.98,-2276.46),2),
                        ((475.262,-2292.387),(483.443,-2293.561),-1)):
        a,b = Vector(start),Vector(end)
        d = (b-a).normalized()
        v = Vector((-d.y,d.x))
        L = (b-a).length
        def pt(u,t):
            return a+d*u+v*t
        def unit(u,U,t,T,k,H=.016):
            xy = (pt(u,t),pt(U,t),pt(U,T),pt(u,T))
            bricks.add([(*p,z(*p)+H) for p in xy],[(0,1,2),(0,2,3)],k)
        pitch = L/36
        for i in range(36):
            for j in range(12):
                u = i*pitch
                t = j*.221-1.326
                palette = grey[3:] if i%6 in (0,5) or j in (0,11) else buff[1:]
                for q in range(2):
                    if (i+j)%2:
                        unit(u+.002,u+pitch-.002,t+.002+q*.11,t+.108+q*.11,rng.choice(palette))
                    else:
                        unit(u+.002+q*pitch/2,u+(q+1)*pitch/2-.002,t+.002,t+.219,rng.choice(palette))
        for side in (-1,1):
            for p,q in site.spans((pt(0,side*1.437),pt(L,side*1.437)),1.526):
                site.strip(edge,p,q,.105,-.105,cast,.014,0.,.006)
            lip = -.829 if side<0 else L+.154
            for i in range(4):
                for j in range(13):
                    u,t = lip+i*.167,(j-6.5)*.151
                    unit(u,u+.16,t,t+.144,rng.choice((clay,clay,salmon)),.018)
            for j in range(6):
                t = -.975-j*.066
                site.strip(edge,pt(lip,t),pt(lip+.639,t),.007,-.007,grey[4],.014)
        for p,q in site.spans((pt(.34 if n!=1 else L*.51,(1 if n>0 else -1)*2.127),pt(L*.461 if n!=1 else L-.31,(1 if n>0 else -1)*2.127)),.366):
            site.strip(marks,p,q,.226,-.219,worn if rng.random()<.18 else white,.009)
    curves = (((431.92,-2263.32),(445.01,-2267.14),(445.05,-2269.1),(470.79,-2276.39),
               (472.32,-2276.39),(474.41,-2275.66),(475.38,-2275.06),(476.28,-2274.26),
               (477.06,-2273.26),(477.58,-2272.21),(478.15,-2269.66),(479.32,-2260.)),
              ((472.63,-2294.3),(474.85,-2294.73),(475.4,-2290.58),(475.36,-2289.25),
               (475.01,-2287.71),(474.35,-2286.32),(473.26,-2285.07),(471.93,-2284.15),
               (469.73,-2283.2),(457.04,-2279.89),(456.36,-2280.09),(455.76,-2281.52),(437.02,-2276.)),
              ((488.28,-2260.37),(483.21,-2295.7),(483.58,-2296.26),(485.18,-2296.77)))
    for path in curves:
        for a,b in site.spans(path,.876):
            p = (a+b)*.5
            dip = abs(p.y+2272.64)<2.027 or abs(p.y+2292.84)<2.273 or abs(p.x-471.6)<1.626
            site.strip(edge,a,b,.151,-.025,cast,.019 if dip else .066,.121,.006)
            site.strip(edge,a,b,-.026,-.227,patch,.009 if not dip else .004)
    # Plain block shoulders at the parallel parking bays on the north leg.
    for path in (((477.58,-2258.72),(484.54,-2200.74)),((490.21,-2260.02),(497.16,-2202.37))):
        s = -1 if path[0][0]<480 else 1
        for a,b in site.spans(path,1.37):
            site.strip(edge,a,b,.075,-.075,patch,.062,.13,.008)
            for i in range(8):
                u,U = sorted((s*(.091+i*.222),s*(.309+i*.222)))
                for p,q in site.spans((a,b),.163):
                    site.strip(bricks,p,q,U,u,rng.choice(grey[1:4]),.009,0.,.004)
    put('Cast edges and warning grooves',edge)
    put('Clay warnings and patterned crossings',bricks)
    put('Three stop bars',marks)

    for x,y,w,d in ((479.441,-2285.077,1.463,1.886),(479.688,-2277.274,8.063,1.741),
                    (468.579,-2279.447,1.373,6.981)):
        for j in range(9):
            Y = y+d*(j-4)/9
            for a,b in site.spans(((x-w/2,Y),(x+w/2,Y)),.465):
                if site.hit(*a)[1]==13:
                    site.strip(lids,a,b,d/18,-d/18,asphalt,.004)
    for x,y,r in ((472.606,-2287.884,.318),(471.935,-2289.232,.119),(479.201,-2284.826,.086),
                  (479.495,-2285.248,.082),(479.194,-2285.7,.078),(485.812,-2284.513,.277),
                  (478.507,-2276.917,.271)):
        h = z(x,y)
        lids.stem((x,y,h-.041),(x,y,h+.012),r,r,iron,28)
        lids.stem((x,y,h+.011),(x,y,h+.017),r*.93,r*.93,bronze,27)
        for i in range(-6,7):
            w = 1.84*r*(1.-(i/7)**2)**.5
            lids.box((x,y+i*r/7,h+.021),(w,.009,.007),iron)
    poles,plates = Form(),Form()
    for x,y,a in ((473.201,-2295.024,-.139),(475.252,-2271.366,2.997),
                  (487.479,-2274.79,2.999),(484.151,-2294.653,-.139)):
        h = z(x,y)
        for low,high,r,R in ((-.086,.077,.188,.181),(.077,.218,.153,.109),(.218,6.41,.087,.055)):
            poles.stem((x,y,h+low),(x,y,h+high),r,R,graphite,17)
        M = Matrix.Rotation(a,3,'Z')
        for t,w in ((6.374,.931),(3.876,-.674)):
            p = Vector((x,y,h+t))
            q = p+M@Vector((w,0,0))
            poles.stem(p,q,.034,.031,graphite,11)
            poles.stem(q-Vector((0,0,.103)),q+Vector((0,0,.035)),.244,.083,graphite,16)
            poles.stem(q-Vector((0,0,.126)),q-Vector((0,0,.103)),.21,.242,opal,15)
        if x<480:
            for word,A,w in (('Ross Drive',-.278,1.323),('Wesbrook Mall',1.433,1.518)):
                A += pi if y>-2280 else 0.
                N = Matrix.Rotation(A,3,'Z')
                p = Vector((x,y,h+2.896))+N@Vector((w*.5+.079,0,0))
                plates.box(p,(w,.038,.223),navy,N)
                for s in (-1,1):
                    site.letters(word,p+N@Vector((0,s*.024,0)),w*.863,A+(pi if s>0 else 0.),white)
        block('Road lamp',(x,y,h+3.209),(.184,.184,6.429))
    for x,y,a in ((469.016,-2283.447,-1.842),(478.479,-2268.674,3.004),(483.903,-2295.648,-.138)):
        h = z(x,y)
        M = Matrix.Rotation(a,3,'Z')
        p = Vector((x,y,h+2.04))
        poles.stem((x,y,h-.061),(x,y,h+2.271),.035,.033,metal,10)
        for d,w,k in ((.031,.379,metal),(.036,.369,white),(.041,.346,red)):
            plates.add([p+M@Vector((w*cos(j*pi/4+pi/8),-d,w*sin(j*pi/4+pi/8))) for j in range(8)],
                       [tuple(range(8))],k)
        site.letters('STOP',p+M@Vector((0,-.046,0)),.539,a,white)
        plates.box(p+Vector((0,0,-.451)),(.481,.037,.171),white,M)
        site.letters('4-WAY',p+M@Vector((0,-.024,-.451)),.396,a,tar)
        block('Stop plate',(x,y,h+1.11),(.098,.098,2.29))
    x,y = 476.391,-2265.866
    h = z(x,y)
    for lo,hi,r,R,k in ((-.06,.157,.134,.114,iron),(.157,.786,.117,.114,red),
                        (.786,.856,.15,.15,red),(.856,.966,.147,.069,amber),(.966,1.015,.051,.051,amber)):
        poles.stem((x,y,h+lo),(x,y,h+hi),r,R,k,16)
    for s in (-1,1):
        poles.stem((x+.094*s,y,h+.641),(x+.229*s,y,h+.641),.069,.069,red,11)
    block('Hydrant',(x,y,h+.489),(.457,.298,1.023))
    put('Patchwork and ironwork',lids)
    put('Twin light standards and hydrant',poles)
    put('Traffic signs and street names',plates)
    return site.finish([
        ('RossCrossing',(472.407,-2289.895),(475.826,-2271.334),1.045,24.),
        ('RossApproach',(474.171,-2263.887),(480.533,-2289.912),1.368,27.)])
