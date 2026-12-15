"""Two arms of Iona Drive, west of Theology Mall and east to Carey Hall."""
from math import sin, cos, pi
from mathutils import Vector, Matrix
from Maquette import Form
from Campus_Access import group
from StreetStudies_Theology import Chancellor, SCANS

MODULE = 'IonaWalk'
VIEWS = ['IonaDrive','IonaCrossing']

# Running west on the south side and east on the north, so that the gutter
# comes out on the roadway side of each curb. Leave the drives and ramps open.
EDGES = (
    [(226.73,290.59),(227.79,291.55),(241.49,291.51),(243.37,290.68),(284.37,290.74)],
    [(293.12,290.75),(307.45,290.79)],
    [(310.77,290.83),(325.94,292.31),(329.16,292.88),(344.67,297.34),(352.31,298.44),
     (386.92,298.51)],
    [(237.13,283.57),(235.34,284.49),(206.37,284.55)],
    [(293.48,284.63),(251.16,284.56),(249.14,283.63),(237.19,283.56)],
    [(324.04,286.26),(310.95,284.77)],
    [(336.88,288.34),(332.93,287.46)],
    [(386.93,292.52),(368.43,292.39)],
    [(350.54,291.57),(348.06,291.23),
     (347.64,290.25),(347.93,288.93),(337.69,286.49),(337.21,288.36)],
    [(423.43,298.51),(452.61,298.28),(457.42,297.4),(477.54,292.19),
     (481.47,291.62),(482.22,291.91),(483.26,293.93),(494.68,293.94),(496.32,291.74),
     (496.99,291.3),(501.31,291.29),(502.56,291.68),(503.83,293.92),(515.24,293.8),
     (516.92,291.27),(560.98,291.23)],
    [(436.75,292.34),(423.44,292.4)],
    [(496.3,285.52),(481.92,285.61)],
    [(470.41,287.39),(469.48,285.3),(456.23,288.99)],
    [(560.,285.35),(505.98,285.48)],
)


def build(scene):
    col = group(scene,'297 | Iona Drive · St Andrew’s to Carey',MODULE)
    col['reference'] = 'Iona Drive, survey 197. Crosswalks 3080/3560 and 3248/3249.'
    site = Chancellor(scene,col,(382.,289.,86.),'Iona | ',3560)
    site.setup()
    z,put,use = site.z,site.put,site.use
    navy = use('Southern | Porcelain blue')
    tar = use('Thunderbird | Bitumen')
    asphalt = use('Lower | Resurfaced',1.685)
    ochre = use('Agricultural | Ochre cap')
    for path in EDGES:
        site.kerb(path,.094)
    site.herringbone(307.69,284.65,310.54,290.79,21,46)
    for x in (307.628,310.608):
        for a,b in site.spans([(x,284.69),(x,290.78)],1.36):
            site.strip(site.paving,a,b,.053,-.053,site.cast,.013,gap=.008)
    for u,v,y0,y1 in ((294.61,304.52,282.61,284.51),(285.28,291.94,290.81,293.49),
                      (496.53,505.73,284.87,285.46)):
        for j in range(16):
            y = y0+(j+.5)*(y1-y0)/16
            for a,b in site.spans([(u,y),(v,y)],1.948):
                site.strip(site.paving,a,b,(y1-y0)/32-.003,-(y1-y0)/32+.003,
                           site.patch if j in (0,15) else site.cast,.009,gap=.005)

    wear = Form()
    for x,y in ((264.7,287.6),(349.78,294.92)):
        for i in range(11):
            u = x-1.65+i*.30
            for j in range(5):
                v = y-2.68+j*1.072
                pts = [(u,v,i),(u+.30,v,i+1),(u+.30,v+1.072,i+1),(u,v+1.072,i)]
                wear.add([(X,Y,z(X,Y)+.016+.046*sin(k*pi/11)) for X,Y,k in pts],
                         [(0,1,2,3)],asphalt)
        for s in (-1,1):
            for offset in (.85,1.84):
                pts = ((x+1.47*s,y+s*(offset-.316)),(x+1.47*s,y+s*(offset+.316)),(x+.52*s,y+s*offset))
                wear.add([(*p,z(*p)+(.073 if i==2 else .031)) for i,p in enumerate(pts)],
                         [(0,1,2)],site.white)

    for x,y,l in ((218.55,286.8,9.1),(274.31,288.05,7.2),(317.8,288.37,8.7),
                  (427.12,295.24,6.41),(483.04,288.57,8.26),(515.32,287.32,7.73)):
        p = Vector((x,y))
        for i in range(23):
            q = p+Vector((l/23,site.rng.uniform(-.176,.176)))
            site.strip(wear,p,q,.009,-.008,tar,.005)
            if site.rng.random()<.26:
                site.strip(wear,p,p+Vector((.252,-.28)),.005,-.005,tar,.005)
            p = q
    for x,y,r in ((289.08,288.32,.253),(299.43,286.76,.085),(300.14,286.84,.092),
                  (322.03,291.7,.318),(463.85,292.88,.26),(534.72,292.47,.292)):
        h = z(x,y)
        wear.stem((x,y,h-.029),(x,y,h+.008),r,r,site.iron,24)
        wear.stem((x,y,h+.008),(x,y,h+.012),r*.86,r*.86,site.dark if r>.15 else ochre,21)
        for i in range(-5,6):
            L = r*(.68-(i/7)**2)**.5
            wear.box((x,y+r*i/7,h+.014),(L*2,.009,.005),site.iron)
    put('Tables, covers and asphalt repair',wear)

    for x,y in ((235.75,291.95),(269.97,284.05),(293.46,291.33),(314.82,284.13),
                (340.65,296.72),(371.31,299.29),(447.49,299.32),(480.89,292.12),
                (497.33,291.88),(516.88,284.93),(547.62,291.87)):
        site.lantern(x,y)
    for x,y,a in ((209.86,291.05,.107),(282.14,291.22,.05),(317.98,291.84,-.22),
                  (375.46,291.92,3.02),(484.66,294.31,.154),(501.21,292.02,-.045),
                  (554.77,284.95,3.18)):
        site.parking(x,y,a)
    street = Form()
    for x,y in ((479.16,292.57),(519.86,292.51)):
        h = z(x,y)
        for d in (-.843,.843):
            X = x+d
            chain = [(X,y-.474,h+.08),(X,y+.216,h+.08),(X,y+.356,h+.145),
                     (X,y+.4,h+.29),(X,y+.351,h+.419),(X,y+.085,h+.834)]
            for a,b in zip(chain,chain[1:]):
                street.stem(a,b,.046,.046,site.dark,9)
            for dy in (-.406,.199):
                street.stem((X,y+dy,h-.055),(X,y+dy,h+.049),.074,.061,site.iron,9)
        street.stem((x-.871,y+.085,h+.835),(x+.871,y+.085,h+.835),.05,.05,site.dark,11)
        for i in range(5):
            X = x-.735+i*.309
            chain = [(X,y+.085,h+.831),(X+.024,y+.336,h+.273),
                     (X+.099,y+.337,h+.23),(X+.185,y+.085,h+.831)]
            for a,b in zip(chain,chain[1:]):
                street.stem(a,b,.015,.015,site.iron,7)
        site.block('Cycle stand',(x,y,h+.413),(1.804,.754,.87))

    x,y = 292.57,282.51
    h = z(x,y)
    M = Matrix.Rotation(pi-.085,3,'Z')
    P = Vector((x,y,h+.462))
    street.box(P,(.866,.061,.566),navy,M)
    for d in (-.46,.46):
        street.box(P+M@Vector((d,0,-.127)),(.064,.088,.902),site.metal,M)
    for word,off,w in (("ST. ANDREW'S",.172,.68),('HALL',.073,.32),('6040 Iona',-.068,.584),('Drive',-.188,.334)):
        site.letters(word,P+M@Vector((0,-.038,off)),w,pi-.085,site.white)
    site.block('St Andrew’s marker',(x,y,h+.366),(.984,.103,.79),pi-.085)
    put('Address and cycle rails',street)
    site.submit()
    return site.finish([
        ('IonaDrive',(498.77,294.778),(519.17,283.71),1.32,25.),
        ('IonaCrossing',(306.65,282.575),(292.58,283.29),1.121,25.)])
