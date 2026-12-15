"""Northwest Marine Drive from the parking bay to the Liu Institute entry."""
from math import atan2, cos, pi, sin, tau
from mathutils import Matrix, Vector
from Campus_Access import group
from Maquette import Form
from StreetStudies_Stadium import RoadDetail, SCANS

MODULE = 'MarineDrive'
VIEWS = ['MarineCurb','MarineCrossing']
# Driveway gaps are intentional. 162 heads north to Norman MacKenzie House.
ROAD = ((-444.,179.505),(-425.31,200.04),(-410.05,214.63),(-400.69,223.97),
        (-391.32,231.87),(-382.94,238.36),(-360.37,255.13),(-352.49,260.37),
        (-341.41,267.15),(-332.8,271.89),(-327.48,275.35),(-323.04,277.93))
NORTH = (((-444.,188.31),(-441.39,191.37),(-432.1,200.94),(-432.14,206.25),
          (-407.67,228.85),(-402.13,228.64),(-389.09,238.551)),
         ((-376.93,247.795),(-353.56,264.2),(-332.07,277.97),(-324.568,282.313)))
SOUTH = (((-443.518,171.61),(-427.86,188.66),(-402.92,212.93),(-382.4,230.06)),
         ((-379.37,232.36),(-366.21,242.35),(-353.93,250.75)),
         ((-348.58,254.4),(-346.14,256.08),(-340.39,261.37),(-330.05,267.84),(-321.48,272.437)))


def build(scene):
    col = group(scene,'247 | Marine · Liu Institute',MODULE)
    col['reference'] = 'UBCV hardscape 197, 749, 1281, 662, 161–162. Route records 956,6149,6234.'
    site = RoadDetail(scene,col,(-384.,237.,79.),'Marine edge | ',6149)
    z,use,rng,block,put = site.z,site.use,site.rng,site.block,site.put
    cast = use('Science | Pale aggregate',1.736)
    patch = use('Science | Patched concrete',1.645)
    slate = use('Southern | Aggregate 3',1.74)
    metal = use('Science | Galvanized tube')
    dark = use('Street | Graphite')
    tar = use('Thunderbird | Bitumen')
    asphalt = use('Lower | Resurfaced',1.69)
    wood = use('Garden | Cedar',2.02)
    white = use('Southern | Ivory enamel')
    worn = use('West crossing | Worn lines')
    stripe = use('Bosque | Faded road stripe')
    red = use('Agricultural | Utility red')
    amber = use('Agricultural | Ochre cap')
    opal = use('Southern | Opal globe')
    navy = use('Southern | Porcelain blue')
    iron = use('Science | Iron')
    marks,curb,walk,seals,grates = Form(),Form(),Form(),Form(),Form()
    for i,(a,b) in enumerate(site.spans(ROAD,.361)):
        n = Vector((a.y-b.y,b.x-a.x)).normalized()
        for s in (-1,1):
            d = s*.111
            if rng.random()>.012:
                site.strip(marks,a,b,d+.049,d-rng.uniform(.038,.047),stripe if i%7 else amber,.007)
            if i%39==5:
                p = a+n*(d+s*.177)
                h = z(*p)
                grates.box((*p,h+.009),(.088,.097,.026),iron)
                grates.box((*p,h+.026),(.051,.079,.014),amber)
        site.strip(seals,a,b,-3.161,-3.19,tar,.005)
        if -445.<a.x<-400.:
            site.strip(seals,a,b,5.12,3.62,asphalt,.003)
    for path in NORTH+SOUTH:
        s = 1 if path in NORTH else -1
        for a,b in site.spans(path,1.467):
            site.strip(curb,a,b,.149 if s>0 else 0.,0. if s>0 else -.149,
                       cast if s<0 else patch,.078,.13,.007)
            site.strip(curb,a,b,0. if s>0 else .214,-.214 if s>0 else 0.,slate,.005)
            for j in range(4):
                left = .152+.287*j
                p = (a+b)*.5+Vector((a.y-b.y,b.x-a.x)).normalized()*(s*(left+.146))
                if site.hit(*p)[1]==17:
                    site.strip(walk,a,b,left+.287 if s>0 else -left,left if s>0 else -left-.287,
                               cast if s<0 else patch,.009,0.,.009)
    for x,y in ((-407.939,228.229),(-433.113,199.502),(-380.518,232.151)):
        h = z(x,y)
        M = Matrix.Rotation(.78,3,'Z')
        grates.box((x,y,h+.012),(.762,.284,.025),iron,M)
        for i in range(15):
            grates.box(Vector((x,y,h+.029))+M@Vector((i*.048-.336,0,0)),(.019,.277,.011),metal,M)

    # Shared-lane stencil. A pair of open chevrons sits above a cycle
    # rather than a separate cycle-lane divider. Paint follows the crown.
    def stencil(x,y,angle):
        M = Matrix.Rotation(angle,2)
        def pt(u,v):
            return Vector((x,y))+M@Vector((u,v))
        def line(seq,w=.051):
            for a,b in zip(seq,seq[1:]):
                site.strip(marks,pt(*a),pt(*b),w*.5,-w*.5,worn,.009)
        for v in (1.07,1.48):
            line(((-.592,v-.229),(0,v+.169),(.592,v-.229)),.103)
        for v in (-.52,.46):
            ring = [(.252*sin(j*tau/22),v+.299*cos(j*tau/22)) for j in range(23)]
            line(ring,.047)
        line(((0,-.52),(-.18,-.204),(.137,-.021),(0,-.52)))
        line(((-.18,-.204),(-.079,.281),(.137,-.021)))
        line(((0,.46),(-.126,.243),(-.366,.337)))
        line(((-.298,-.237),(-.114,-.237)))
    stencil(-397.564,221.836,-.868)
    stencil(-415.098,214.564,2.318)
    put('Shared lane and paired centre markings',marks)
    put('Thin pavement repairs',seals)
    put('Curb and channel',curb)
    if walk.f:
        put('North and south walk panels',walk)
    put('Reflectors and storm inlets',grates)

    poles,globes,signs,wire = Form(),Form(),Form(),Form()
    for x,y in ((-426.52,187.524),(-403.173,210.287),(-381.283,228.469),
                (-360.66,244.148),(-347.091,253.545),(-327.512,267.209)):
        site.globe(poles,globes,x,y)
    for i in (0,3,4):
        x,y = site.lamps[i]
        M = Matrix.Rotation(.715,3,'Z')
        p = Vector((x,y,z(x,y)+2.772))
        for h in (-.756,.756):
            signs.box(p+M@Vector((0,.373,h)),(.033,.794,.026),iron,M)
        signs.box(p+M@Vector((0,.394,0)),(.024,.587,1.462),navy if i==3 else slate,M)
        for s in (-1,1):
            site.letters('UBC',p+M@Vector((s*.019,.394,-.314)),.407,.715+s*pi*.5,white)
    # Tall timber standards on the forest side. Span sag varies with the
    # measured spacing of the reconstructed poles.
    last = None
    for x,y in ((-444.26,191.014),(-425.61,215.682),(-403.06,231.327),
                (-373.145,254.029),(-347.304,271.163),(-323.334,285.558)):
        h = z(x,y)
        p = Vector((x,y,h+8.715))
        poles.stem((x,y,h-.19),p,.166,.107,wood,14)
        block('Wooden pole',(x,y,h+4.314),(.277,.277,8.713))
        B = Vector((.648,-.762,0))
        a,b = p+Vector((0,0,-1.378)),p+B*2.028+Vector((0,0,-.924))
        poles.stem(a,b,.044,.033,metal,10)
        poles.stem(a-Vector((0,0,.512)),a.lerp(b,.693),.029,.023,metal,9)
        poles.box(b,(.342,.521,.121),metal,Matrix.Rotation(.701,3,'Z'))
        globes.box(b-Vector((0,0,.076)),(.285,.407,.038),opal,Matrix.Rotation(.701,3,'Z'))
        if last is not None:
            for dz,r in ((-.17,.009),(-2.32,.016)):
                def span(j):
                    t = j/20.
                    return last.lerp(p,t)+Vector((0,0,dz-.0034*(p-last).length_squared*t*(1.-t)))
                for j in range(20):
                    wire.stem(span(j),span(j+1),r,r,tar,5)
        last = p
    x,y = -378.255,250.114
    h = z(x,y)
    M = Matrix.Rotation(.629,3,'Z')
    p = Vector((x,y,h+.578))
    signs.box(p,(2.804,.176,.549),navy,M)
    signs.box(p+M@Vector((.111,-.091,-.041)),(3.091,.058,.279),navy,M)
    for s in (-1,1):
        a = p+M@Vector((s*1.098,0.,-.421))
        signs.box(a,(.098,.096,.471),iron,M)
    for title,t,w in (('Norman MacKenzie House',.014,2.185),('6565 N.W. Marine Drive',-.116,2.018)):
        site.letters(title,p+M@Vector((0,-.128,t)),w,.629,white)
    block('House sign',(x,y,h+.413),(2.812,.241,.838),.629)
    x,y = -357.811,245.706
    h = z(x,y)
    M = Matrix.Rotation(.603,3,'Z')
    p = Vector((x,y,h+.716))
    signs.box(p,(1.773,.087,.632),navy,M)
    for s in (-1,1):
        signs.box(p+M@Vector((s*.951,0,-.192)),(.064,.073,1.141),metal,M)
    site.letters('Liu Institute',p+M@Vector((0,.052,.137)),1.013,.603+pi,white)
    block('Institute sign',(x,y,h+.539),(1.971,.111,1.121),.603)
    x,y = -393.72,218.257
    h = z(x,y)
    for a,b,r,R,k in ((-.06,.163,.115,.11,iron),(.163,.716,.11,.111,red),
                      (.716,.781,.142,.141,red),(.781,.875,.14,.071,amber),(.875,.916,.054,.054,amber)):
        poles.stem((x,y,h+a),(x,y,h+b),r,R,k,16)
    block('Hydrant',(x,y,h+.452),(.287,.284,.926))
    put('Pedestrian and timber poles',poles)
    put('Cable spans',wire)
    put('Glass diffusers',globes)
    put('Driveway signs and banners',signs)
    return site.finish([
        ('MarineCurb',(-424.551,190.956),(-397.575,221.817),1.283,24.),
        ('MarineCrossing',(-373.238,236.014),(-378.251,250.113),1.13,26.1)])
