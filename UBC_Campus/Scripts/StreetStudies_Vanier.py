"""Lower Mall from Agricultural Road to the University Boulevard stop."""
from math import pi, cos, sin
from mathutils import Vector, Matrix
from Maquette import Form
from Campus_Access import group
from StreetStudies_Stadium import RoadDetail, SCANS

MODULE = 'VanierWalk'
VIEWS = ['VanierCrossing','VanierDrive']


def build(scene):
    col = group(scene,'257 | Lower Mall · Vanier walk',MODULE)
    col['reference'] = 'UBCV 197,151,145,147,575,649. Route crossings 3569/6054 and 6048/6518.'
    site = RoadDetail(scene,col,(-379.,-224.,81.),'Vanier edge | ',6518)
    z,use,put,block,rng = site.z,site.use,site.put,site.block,site.rng
    cast = use('Science | Pale aggregate',1.753)
    patch = use('Science | Patched concrete',1.651)
    grey = [use('Southern | Aggregate '+str(i),1.741) for i in range(5)]
    dark = use('Street | Graphite')
    black = use('Garden | Carbon')
    iron = use('Science | Iron')
    metal = use('Science | Galvanized tube')
    yellow = use('West crossing | Crossing sign')
    red = use('Agricultural | Utility red')
    amber = use('Agricultural | Ochre cap')
    blue = use('Agricultural | Tower blue')
    opal = use('Southern | Opal globe')
    stripe = use('Bosque | Faded road stripe')
    brick = use('Thunderbird | Russet brick')
    tar = use('Thunderbird | Bitumen')
    white = use('Southern | Ivory enamel')
    worn = use('West crossing | Worn lines')
    navy = use('Southern | Porcelain blue')
    marks,pads,curb,plates,repair = Form(),Form(),Form(),Form(),Form()
    left = ((-382.17,-122.37),(-381.97,-223.38))
    mid = ((-381.93,-232.04),(-381.86,-280.74),(-382.26,-282.89),(-382.95,-284.61),
           (-384.79,-286.79),(-386.43,-287.72),(-388.61,-288.06),(-402.31,-288.063))
    low = ((-402.51,-296.51),(-387.22,-296.48),(-386.1,-296.78),(-385.06,-297.29),
           (-384.16,-298.19),(-383.52,-299.09),(-383.08,-300.25),(-382.81,-302.36),(-382.839,-313.))
    right = ((-375.16,-287.62),(-375.18,-239.49),(-373.43,-239.46),(-373.43,-213.96),
             (-375.28,-213.96),(-375.25,-204.03))
    for path in (left,mid,low,right,((-375.23,-199.1),(-375.06,-141.51)),
                 ((-375.02,-137.99),(-374.973,-122.37)),((-375.017,-313.),(-375.07,-293.86))):
        for a,b in site.spans(path,1.348):
            x,y = (a+b)*.5
            dip = min(abs(y+163.07),abs(y+262.618),abs(y+286.89),abs(y+298.3))<1.524 or abs(x+385.78)<1.385
            site.strip(curb,a,b,.0,-.161,patch,.012 if dip else .061,.122,.006)
            site.strip(curb,a,b,.194,0.,cast,.006)
    for path in (((-378.612,-124.315),(-378.565,-160.108)),
                 ((-378.54,-166.302),(-378.59,-197.518),(-378.681,-227.567),(-378.88,-260.647)),
                 ((-378.878,-264.592),(-378.896,-282.018)),((-378.9,-301.124),(-378.881,-313.))):
        for a,b in site.spans(path,.254):
            site.strip(marks,a,b,.046,-rng.uniform(.029,.054),stripe,.009)
    for x0,y0,x1,y1,w in ((-383.245,-285.638,-375.39,-285.648,.193),
                          (-384.267,-288.157,-375.103,-288.172,.183),
                          (-384.267,-296.94,-375.128,-296.881,.194),
                          (-383.098,-299.512,-375.27,-299.487,.199),
                          (-384.267,-296.94,-384.267,-288.162,.185),
                          (-387.264,-296.412,-387.264,-288.149,.194),
                          (-389.061,-296.228,-389.061,-292.103,.431),
                          (-378.913,-300.909,-375.31,-300.9,.439),
                          (-381.889,-282.237,-378.896,-282.246,.428)):
        for a,b in site.spans(((x0,y0),(x1,y1)),.191):
            site.strip(marks,a,b,w*.5,-w*.5,white if rng.random()>.134 else worn,.011)
    for x,y in ((-382.811,-289.461),(-380.845,-289.782),(-380.509,-260.903)):
        h = z(x,y)
        plates.stem((x,y,h-.042),(x,y,h+.009),.259,.259,iron,24)
        for j in range(-6,7):
            w = .47*(1-(j/7)**2)**.5
            plates.box((x,y+.032*j,h+.013),(w,.013,.009),metal)
    for y in (-151.83,-176.193,-186.98,-194.281,-248.709):
        p = Vector((-381.739,y))
        for j in range(25):
            q = p+Vector((.251,rng.uniform(-.074,.074)))
            site.strip(repair,p,q,.013,-.017,tar,.004)
            p = q
    # Pale raised crossing at the north path. White teeth are applied
    # to asphalt at the second path. The 2024 middle driveway stays clear.
    for j in range(8):
        y = -165.119+j*.51
        for i in range(10):
            x = -382.081+i*.699
            site.strip(pads,(x,y),(x+.699,y),.504,.0,cast if i%4 else grey[0],.021,0.,.004)
    for x in (-382.812,-375.022):
        for i in range(10):
            for j in range(56):
                u,v = x+i*.068,-165.111+j*.072
                pads.stem((u,v,z(u,v)+.001),(u,v,z(u,v)+.017),.017,.013,brick,7)
    for y in (-163.07,-262.621):
        for s in (-1,1):
            for n in (0,1):
                x = (-379.579 if s>0 else -377.612)-1.308*s*n
                a = y+s*2.121
                for i in range(11):
                    b = a+i*.143*s
                    r = .361-.031*i
                    p = ((x-r,b),(x+r,b),(x+r-.031,b+.143*s),(x-r+.031,b+.143*s))
                    if rng.random()>.039:
                        marks.add([(*u,z(*u)+.011) for u in p],[(0,1,2,3) if s>0 else (3,2,1,0)],worn)
    put('Curb and gutter',curb)
    put('Solid yellow and stop approaches',marks)
    put('Concrete table and tactile edges',pads)
    put('Iron lids',plates)
    put('Road crack seals',repair)

    poles,glass,signs,rocks = Form(),Form(),Form(),Form()
    for x,y in ((-386.219,-154.351),(-372.377,-178.211),(-386.152,-181.75),
                (-385.883,-216.518),(-371.225,-252.171),(-386.235,-268.299),
                (-374.862,-296.859),(-386.108,-299.641)):
        site.globe(poles,glass,x,y)
    for x in (-382.53,-374.653):
        for y in (-165.246,-160.798):
            h = z(x,y)
            for a,b,r,k in ((-.066,.595,.079,dark),(.595,.827,.083,yellow),(.827,.861,.081,dark)):
                poles.stem((x,y,h+a),(x,y,h+b),r,r,k,16)
            for s in (-1,1):
                for x0,z0,x1,z1 in ((-.05,.635,0.,.706),(.049,.639,0.,.706),
                                    (.0,.706,.01,.761),(.01,.761,.059,.715),(.01,.761,-.049,.719)):
                    poles.stem((x+x0,y+s*.086,h+z0),(x+x1,y+s*.086,h+z1),.009,.009,black,6)
                poles.stem((x+.01,y+s*.084,h+.789),(x+.01,y+s*.091,h+.789),.016,.016,black,9)
            block('Pedestrian marker',(x,y,h+.431),(.168,.168,.862))
    for x,y in ((-385.352,-180.05),(-387.987,-271.844)):
        h = z(x,y)
        for a,b,r,R,k in ((-.06,.188,.114,.116,iron),(.188,.733,.113,.113,red),
                          (.733,.785,.144,.145,red),(.785,.871,.138,.068,amber),(.871,.911,.047,.047,amber)):
            poles.stem((x,y,h+a),(x,y,h+b),r,R,k,17)
        for s in (-1,1):
            poles.stem((x+.085*s,y,h+.609),(x+.218*s,y,h+.609),.071,.074,red,12)
        block('Hydrant',(x,y,h+.453),(.438,.283,.923))
    for x,y,w,d,h in ((-383.72,-222.401,.949,.723,.642),(-385.038,-222.695,.639,.611,.435),
                      (-383.046,-232.514,.754,.658,.483),(-389.497,-286.23,.676,.461,.288)):
        H = z(x,y)
        rocks.crown((x,y,H+.039),(w,d,h),rng.choice(grey[1:]),rng,3)
        block('Boulder',(x,y,H+.2*h),(1.562*w,1.545*d,1.234*h))
    # Octagons and the roadside directory stay outside painted bars.
    for x,y,angle in ((-382.973,-284.095,pi),(-374.622,-299.041,0.),(-388.32,-297.882,-pi*.5)):
        h = z(x,y)
        R = Matrix.Rotation(angle,3,'Z')
        p = Vector((x,y,h+2.182))
        signs.stem((x,y,h-.088),(x,y,h+2.436),.036,.033,metal,10)
        for d,w,k in ((.031,.379,metal),(.036,.368,white),(.041,.346,red)):
            signs.add([p+R@Vector((w*cos(j*pi/4+pi/8),-d,w*sin(j*pi/4+pi/8))) for j in range(8)],
                      [tuple(range(8))],k)
        site.letters('STOP',p+R@Vector((0,-.046,0)),.545,angle,white)
        block('Stop sign',(x,y,h+1.21),(.091,.091,2.432))
    x,y = -385.198,-283.963
    h = z(x,y)
    signs.box((x,y,h+1.163),(.171,.728,2.333),navy)
    signs.box((x+.086,y,h+1.011),(.019,.654,.927),cast)
    signs.box((x,y,h+2.294),(.179,.738,.101),blue)
    site.letters('LOWER MALL',(x+.09,y,h+2.024),.548,pi*.5,white)
    for i in range(4):
        for j in range(5):
            if j==2:
                continue
            signs.box((x+.098,y-.24+j*.119,h+.673+i*.192),(.009,rng.uniform(.069,.105),.148),grey[3])
    block('Directory',(x,y,h+1.163),(.177,.733,2.326))
    x,y = -385.114,-300.518
    h = z(x,y)
    for a,b,r,R,k in ((-.062,.051,.181,.175,cast),(.051,1.951,.166,.166,blue),
                      (1.951,2.145,.166,.165,navy),(2.145,2.383,.164,.166,blue),
                      (2.383,2.485,.156,.149,opal),(2.485,2.527,.149,.133,metal)):
        poles.stem((x,y,h+a),(x,y,h+b),r,R,k,24)
    poles.box((x+.152,y,h+1.067),(.056,.211,.346),metal)
    poles.stem((x+.179,y,h+1.008),(x+.194,y,h+1.008),.035,.035,red,12)
    poles.stem((x-.129,y,h+2.451),(x-.129,y,h+3.361),.018,.018,blue,10)
    for i in range(12):
        def arc(t):
            return x+.071-.2*cos(t*pi/12),y,h+3.361+.2*sin(t*pi/12)
        poles.stem(arc(i),arc(i+1),.018,.018,blue,9)
    poles.stem((x+.271,y,h+3.307),(x+.271,y,h+3.361),.111,.071,metal,18)
    block('Assistance tower',(x,y,h+1.261),(.353,.356,2.522))
    put('Street standards, help point and hydrants',poles)
    put('Opal glass',glass)
    put('Stop plates and directory',signs)
    put('Driveway stones',rocks)
    return site.finish([
        ('VanierCrossing',(-386.689,-166.302),(-375.018,-162.843),.936,25.),
        ('VanierDrive',(-386.292,-276.791),(-383.516,-299.16),1.673,23.7)])
