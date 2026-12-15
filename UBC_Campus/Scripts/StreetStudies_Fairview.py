"""Fairview Avenue pedestrian end and Agronomy Road at Western Parkway."""
from math import pi, sin, cos
from mathutils import Matrix, Vector
from Maquette import Form
from Campus_Access import group
from StreetStudies_Theology import Chancellor, SCANS

MODULE = 'FairviewWalk'
VIEWS = ['FairviewDrive','FairviewCrossing']


def build(scene):
    col = group(scene,'317 | Fairview · Agronomy Road',MODULE)
    col['reference'] = 'Hardscape 197, pedestrian records 450 and 606. Route 1321 and adjoining crossings.'
    site = Chancellor(scene,col,(576.,-833.,96.),'Fairview | ',1321)
    site.setup()
    z,rng,use,put,block = site.z,site.rng,site.use,site.put,site.block
    worn = use('West crossing | Worn lines')
    asphalt = use('Lower | Resurfaced',1.728)
    dark = use('Thunderbird | Bitumen')
    navy = use('Southern | Porcelain blue')
    ochre = use('Agricultural | Ochre cap')
    bronze = use('Agricultural | Oxidised drain')
    paint,brick,lids = Form(),Form(),Form()
    for path in ([(559.,-814.54),(564.32,-814.57),(566.39,-814.32),(567.22,-814.05)],
                 [(569.97,-812.41),(571.51,-811.02),(572.51,-808.97),(572.87,-807.43),(572.82,-800.)],
                 [(580.12,-800.),(580.11,-809.31),(580.51,-810.63)],
                 [(583.42,-813.31),(584.65,-813.94),(589.17,-814.02)],
                 [(589.13,-821.36),(583.81,-821.37)],
                 [(566.52,-821.57),(559.12,-821.6)],
                 [(572.59,-821.56),(570.24,-821.56)],
                 [(573.44,-847.41),(573.44,-826.92)]):
        site.kerb(path,.102)
    # Three marked legs. The southern arm crosses a grooved concrete apron.
    for x,y,dy,n,step,length in ((568.17,-821.,0,7,1.009,2.19),
                                (582.53,-820.89,0,7,1.024,2.235),
                                (579.64,-810.46,1,7,1.06,2.394)):
        d,q = Vector((1-dy,dy)),Vector((-dy,1-dy))
        for j in range(n):
            m = Vector((x,y))+q*step*j
            for t in range(14):
                a = m+d*length*(t/14-.5)
                b = m+d*length*((t+1)/14-.5)
                k = worn if rng.random()<.34 else site.white
                l,r = rng.uniform(.24,.272),rng.uniform(.246,.269)
                site.strip(paint,a,b,l,-r,k,.009,gap=.002)
                if rng.random()<.56:
                    s = rng.uniform(-.212,.193)
                    site.strip(paint,a,b,s+rng.uniform(.011,.044),s,asphalt,.0115)
    for a,b in (((565.31,-821.22),(565.31,-818.12)),((585.06,-817.66),(585.06,-814.34)),
                ((573.15,-807.92),(576.34,-807.92)),((576.41,-826.66),(579.17,-826.66))):
        for p,q in site.spans([a,b],.548):
            site.strip(paint,p,q,.149,-.15,worn,.009,gap=.006)
    put('Three zebras and four hold lines',paint)

    for u,v,lo,hi,n in ((573.34,579.59,-824.669,-821.348,24),(564.72,569.98,-822.68,-821.55,8)):
        for j in range(n):
            y = lo+j*(hi-lo)/n
            for a,b in site.spans([(u,y),(v,y)],1.588):
                site.strip(brick,a,b,(hi-lo)/n-.005,.005,site.cast,.013,gap=.008)
    for i in range(40):
        u = 573.61+i*.142
        for j in range(-1,118):
            y = -861.51+(j+.5*(i%2))*.313
            a,b = max(-861.51,y),min(-824.71,y+.313)
            if b-a>.016:
                k = rng.choice(site.grey+[site.patch,site.patch])
                site.strip(brick,(u,a),(u,b),0.,-.136,k,rng.uniform(.008,.011),gap=.006)
    for x in (573.526,579.367):
        for a,b in site.spans([(x,-861.42),(x,-824.69)],1.809):
            site.strip(brick,a,b,.077,-.077,site.cast,.012,gap=.006)
    for u,v,lo,hi in ((579.47,581.249,-848.59,-829.74),(579.47,581.274,-861.38,-855.46),
                      (569.29,573.46,-826.76,-824.78),(567.928,569.39,-851.56,-826.84)):
        for a,b in site.spans([(u,lo),(u,hi)],1.562):
            site.strip(brick,a,b,0.,u-v,site.cast if rng.random()<.83 else site.patch,.009,gap=.008)
    put('Scored ramps and Fairview pavers',brick)

    for x,y in ((571.745,-821.39),(587.46,-821.19),(564.32,-814.76)):
        h = z(x,y)
        lids.box((x,y,h+.001),(.59,.263,.032),dark)
        for i in range(12):
            lids.box((x-.252+i*.046,y,h+.024),(.023,.259,.019),bronze)
        for s in (-1,1):
            lids.box((x,y+s*.125,h+.022),(.579,.026,.023),site.iron)
    for x,y in ((578.68,-822.519),(575.21,-811.989),(576.37,-855.448)):
        h = z(x,y)
        lids.stem((x,y,h-.045),(x,y,h+.021),.298,.298,site.iron,24)
        lids.stem((x,y,h+.021),(x,y,h+.024),.269,.269,dark,24)
        for j in range(-6,7):
            d = (.262**2-(j*.037)**2)**.5
            lids.box((x+j*.037,y,h+.026),(.018,d*2,.007),bronze)
    put('Drains and lids',lids)

    for x,y,A in ((566.17,-822.16,-pi*.5),(584.73,-813.46,pi*.5),
                  (572.26,-807.57,pi),(580.34,-823.81,0.)):
        h = z(x,y)
        M = Matrix.Rotation(A,3,'Z')
        p = Vector((x,y,h+2.194))
        site.metalwork.stem((x,y,h-.131),(x,y,h+2.49),.031,.029,site.metal,11)
        for d,r,k in ((.033,.363,site.metal),(.039,.349,site.white),(.045,.328,site.red)):
            site.metalwork.add([p+M@Vector((r*cos(j*pi/4+pi/8),-d,r*sin(j*pi/4+pi/8)))
                                for j in range(8)],[tuple(range(8))],k)
        site.letters('STOP',p+M@Vector((0,-.05,0)),.491,A,site.white)
        site.metalwork.box(p+M@Vector((0,-.036,-.49)),(.512,.024,.231),site.white,M)
        site.letters('4-WAY',p+M@Vector((0,-.053,-.49)),.423,A,site.dark)
        block('Stop and four way plate',(x,y,h+1.2),(.098,.098,2.413))
    for x,y in ((585.199,-813.58),(572.071,-801.36),(571.49,-853.94)):
        site.lantern(x,y)
    site.parking(572.504,-823.59,.142)
    x,y = 572.118,-827.54
    h = z(x,y)
    for k,X in ((site.metal,x-.341),(site.metal,x+.341)):
        site.metalwork.box((X,y,h+1.326),(.038,.177,2.721),k)
    site.metalwork.box((x,y,h+1.345),(.66,.134,2.692),navy)
    site.metalwork.box((x,y+.076,h+1.036),(.575,.016,1.053),site.cast)
    site.letters('UBC',(x,y+.073,h+2.45),.179,pi,site.white)
    site.letters('Fairview Crescent',(x,y+.074,h+2.148),.548,pi,site.white)
    block('Blue directory',(x,y,h+1.34),(.732,.179,2.714))
    # Survey bollard 99 marks the middle of the southern trio.
    for x in (575.073,577.926):
        y = -864.894
        h = z(x,y)
        site.metalwork.stem((x,y,h-.065),(x,y,h+.941),.114,.11,site.metal,15)
        site.metalwork.stem((x,y,h+.941),(x,y,h+.974),.11,.081,site.dark,15)
        site.metalwork.stem((x,y,h+.974),(x,y,h+1.003),.082,.043,site.metal,12)
        site.metalwork.stem((x,y,h+.785),(x,y,h+.816),.111,.111,ochre,15)
        block('Crescent gate post',(x,y,h+.487),(.227,.227,1.026))
    site.submit()
    return site.finish([
        ('FairviewDrive',(576.032,-835.464),(576.492,-858.31),1.029,26.),
        ('FairviewCrossing',(587.625,-816.009),(571.64,-819.34),1.325,24.5)])
