"""Lower Mall residential frontage and the outer West Parkade clearance truss."""
from math import pi, sin, cos, atan2
from mathutils import Matrix, Vector
from Maquette import Form
from Campus_Access import group
from StreetStudies_Theology import Chancellor, SCANS

MODULE = 'LowerMallWalk'
VIEWS = ['LowerMallRoad','LowerMallCrossing']


def build(scene):
    col = group(scene,'377 | Lower Mall · West Parkade approach',MODULE)
    col['reference'] = 'Road 197, driveway 131, apron 573, paths 854 and 542. Routes 2827/3461/3231.'
    site = Chancellor(scene,col,(-381.,-368.,80.),'Lower Mall | ',2827)
    site.setup()
    use,z,put,block,rng = site.use,site.z,site.put,site.block,site.rng
    yellow = use('Bosque | Faded road stripe')
    ochre = use('Agricultural | Ochre cap')
    worn = use('West crossing | Worn lines')
    navy = use('Southern | Porcelain blue')
    blue = use('Agricultural | Tower blue')
    green = use('Thunderbird | Vine shadow')
    iron = use('Agricultural | Oxidised drain')
    tar = use('Thunderbird | Bitumen')
    paint,work,lids = Form(),Form(),Form()
    for path in (((-382.69,-404.59),(-382.841,-315.076)),
                 ((-382.624,-449.03),(-382.661,-418.59)),
                 ((-374.999,-314.88),(-374.962,-341.94),(-373.48,-344.54),
                  (-372.46,-345.73),(-371.04,-346.69),(-369.63,-347.1),(-362.43,-347.1)),
                 ((-364.63,-368.26),(-365.53,-366.689),(-366.88,-365.44),(-369.46,-364.56),
                  (-371.41,-364.64),(-372.4,-365.05),(-373.42,-365.87),(-374.94,-368.4),
                  (-374.74,-449.122))):
        site.kerb(path,.109)
    for a,b in site.spans([(-378.941,-315.19),(-378.88,-338.497)],1.614):
        site.strip(paint,a,b,.046,-.046,yellow,.008,gap=.007)
    for y in (-340.19,-342.26,-344.33,-346.4,-348.47,-350.54,-352.61):
        site.strip(paint,(-378.888,y),(-378.89,y+.934),.046,-.046,yellow,.009)
    for lo,hi in ((-404.47,-315.336),(-448.113,-418.667)):
        for a,b in site.spans([(-385.484,lo),(-385.58,hi)],1.834):
            for j in range(2):
                k = site.patch if rng.random()<.168 else site.cast
                site.strip(site.paving,a,b,-j*1.302,-(j+1)*1.302+.006,k,.011,gap=.009)
    site.herringbone(-396.62,-415.101,-385.621,-408.912,77,44)
    for a,b in site.spans([(-385.54,-416.485),(-385.55,-407.797)],1.668):
        site.strip(site.paving,a,b,0.,-2.667,site.cast,.013,gap=.009)
    for x,y in ((-378.19,-332.77),(-380.53,-332.671),(-390.26,-412.294),(-379.141,-391.08)):
        h = z(x,y)
        lids.stem((x,y,h-.03),(x,y,h+.018),.296,.296,iron,22)
        lids.stem((x,y,h+.018),(x,y,h+.02),.249,.249,tar,22)
        for i in range(-6,7):
            d = (.241**2-(i*.036)**2)**.5
            lids.box((x+i*.036,y,h+.023),(.014,2*d,.013),site.iron)
    for y in (-331.871,-372.749,-399.103,-432.961):
        x = -382.49
        h = z(x,y)
        lids.box((x,y,h+.007),(.224,.576,.015),tar)
        for i in range(11):
            lids.box((x,y-.254+i*.051,h+.021),(.207,.027,.017),iron)
    put('Drains and inspection lids',lids)

    # This north–south gantry stands at the street, west of the Parkade
    # module's east–west overhead steel at the garage itself.
    x = -371.274
    a,b = -365.573,-353.473
    h = max(z(x,a),z(x,b))+3.828
    for y in (a,b):
        g = z(x,y)
        work.box((x,y,(h+g)*.5),(.637,.519,h-g+.098),site.patch)
        work.box((x,y,h-.058),(.714,.571,.12),site.metal)
        block('Clearance column',(x,y,(h+g)*.5),(.64,.54,h-g))
    for s in (-1,1):
        X = x+s*.256
        for t in (0.,1.105):
            work.box((X,(a+b)*.5,h+t),(.104,b-a+.423,.112),navy)
        for j in range(11):
            Y = a+(b-a)*j/10
            work.box((X,Y,h+.554),(.076,.072,1.093),blue)
            work.box((x,Y,h+1.063),(.566,.078,.079),navy)
            if j<10:
                angle = atan2(1.104,(b-a)/10)*(1 if j%2==0 else -1)
                work.box((X,Y+(b-a)/20,h+.552),(.067,1.624,.085),blue,
                         Matrix.Rotation(angle,3,'X'))
    for y in (-355.978,-359.211,-362.431):
        top = z(x,y)+2.361
        for s in (-1,1):
            work.stem((x,y+s*1.078,top),(x,y+s*1.078,h-.027),.01,.01,site.metal,7)
        work.box((x,y,top-.161),(.093,3.022,.322),site.dark)
        work.box((x,y,top),(.102,3.04,.027),site.metal)
        site.letters('Clearance  6\' 8" (2.03m)',(x-.055,y,top-.161),1.968,-pi*.5,site.white)
        for s in (-1,1):
            Y = y+s*1.298
            work.stem((x-.049,Y,top-.161),(x-.057,Y,top-.161),.117,.117,site.white,17)
            work.stem((x-.058,Y,top-.161),(x-.062,Y,top-.161),.107,.107,green,17)
            work.box((x-.069,Y,top-.161),(.009,.021,.156),site.white)
        block('Height bar',(x,y,top-.16),(.112,3.044,.335))

    for y in (-355.977,-359.219,-362.438):
        pts = [(-374.064,y-.203),(-372.784,y-.203),(-372.785,y-.529),
               (-371.898,y),(-372.785,y+.529),(-372.784,y+.203),(-374.064,y+.203)]
        paint.add([(*p,z(*p)+.009) for p in pts],[(0,1,5,6),(2,3,4)],site.white)
    for start,mid,end in ((-357.59,-357.89,-360.25),(-360.847,-361.09,-363.842),
                          (-364.114,-364.31,-366.76)):
        k = worn if start<-363 else ochre
        for a,b in site.spans([(-374.65,start),(-369.05,start),(-366.761,mid),
                               (-365.16,(mid+end)*.5),(-363.973,end)],.937):
            site.strip(paint,a,b,.056,-.056,k,.008,gap=.003)
    for i in range(4):
        u = -368.536+i*1.239
        v = -354.138
        site.strip(paint,(u,v),(u+.585,v+1.31),.142,-.142,ochre,.008)
    for x0,x1 in ((-372.847,-368.61),(-362.789,-360.028)):
        for a,b in site.spans([(x0,-353.439),(x1,-353.439)],1.207):
            site.strip(site.curbs,a,b,.685,-.682,site.patch,.118,.194,.009)
            for t in (-.59,.59):
                site.strip(site.curbs,a,b,t+.092,t-.092,ochre,.135,.197,.007)
        block('Gate island',((x0+x1)*.5,-353.439,z(x0,-353.439)+.061),(x1-x0,1.35,.134))
    for x,y in ((-374.446,-341.108),(-385.317,-333.573),(-385.267,-362.193),
                (-374.046,-392.568),(-385.281,-424.313)):
        site.lantern(x,y)
    x,y = -373.125,-345.121
    h = z(x,y)
    p = Vector((x,y,h+2.137))
    site.metalwork.stem((x,y,h-.077),(x,y,h+2.378),.029,.027,site.metal,11)
    for d,r,k in ((.028,.348,site.metal),(.034,.337,site.white),(.04,.318,site.red)):
        paint.add([(x+d,y+r*cos(i*pi/4+pi/8),p.z+r*sin(i*pi/4+pi/8)) for i in range(8)],
                  [tuple(range(8))],k)
    site.letters('STOP',p+Vector((.046,0,0)),.452,pi*.5,site.white)
    block('Stop post',(x,y,h+1.169),(.092,.091,2.378))
    put('Outer truss and suspended bars',work,.004)
    put('Lower Mall centreline and approach arrows',paint)
    site.submit()
    return site.finish([
        ('LowerMallRoad',(-380.129,-332.959),(-374.42,-355.42),1.863,25.),
        ('LowerMallCrossing',(-382.931,-360.13),(-368.18,-357.452),1.987,23.)])
