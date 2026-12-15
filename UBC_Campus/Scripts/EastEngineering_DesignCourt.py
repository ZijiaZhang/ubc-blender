"""EDC lawn and the open CEME court. See the UBC Campus + Community Planning
annotated courtyard plan and the matching six ground photographs."""
from math import ceil, cos, pi, sin, tau

from mathutils import Vector
from EastEngineering_Facades import Exterior, Face
from EastEngineering_Streetside import Streetside


MODULE = 'DesignCourt'
VIEWS = ('CourtLights','EngineeringGreen')
UID = 'VBL10329'
CAST = 'Architecture/concrete_wall_007_base.jpg'
SCANS = {
    'EDCY | Pale wash': (CAST,[1.312,1.272,1.196]),
    'EDCY | Dark wash': (CAST,[.924,.92,.905]),
    'EDCY | Efflorescence': (CAST,[1.443,1.386,1.288]),
    'EDCY | Rain run': (CAST,[.811,.796,.768]),
    'EDCY | Footway': (CAST,[1.147,1.133,1.157]),
    'EDCY | Aggregate': (CAST,[.639,.614,.571]),
}


def build(scene):
    e = Exterior(scene,'Engineering Design courtyard',MODULE,UID,'EDCY',
                 'UBC VBL10064 and VBL10329, lawn 1986, walk 569, 2024 EDCC site photographs',SCANS)
    e.stats['other_uids'] = ['VBL10064']
    pale,cloud,salt,wash,paving,rock = e.scans
    s = Streetside(e)
    rng = e.rng
    curb = e.form('Seat walls and landings',True)
    joints = e.form('Vertical wash and panel edges')
    seats = e.form('Sawn stone')
    cord = e.form('Suspended lights')
    bulbs = e.form('Pendant diffusers')
    petals = e.form('Daisy clusters in lawn 1986')
    milk = e.paint('Ivory petals',(.788,.749,.596),.776,.011)
    sun = e.paint('Flower centres',(.754,.428,.048),.727,.019)
    grass = e.paint('Mown stems',(.112,.197,.057),.767,.012)
    # The wires span the opposite walls of CEME. Individual clamps
    # and pendants follow the cable sag rather than a common elevation.
    e.stats['pendants'] = 0
    for j,y in enumerate((-642.303,-645.394,-648.438,-651.501,-654.566,-657.616,-660.695)):
        a = Vector((51.122,y,98.916))
        b = Vector((80.843,y+.077,98.963))
        sag = .439+.042*sin(j)
        for p,side in ((a,-1),(b,1)):
            cord.box(p+Vector((side*.247,0.,0.)),(.35,.225,.237),e.steel)
            cord.stem(p+Vector((side*.184,0.,0.)),p,.039,.032,e.alloy,9)
            for k in (-1,1):
                cord.stem(p+Vector((side*.254,k*.084,.073)),
                          p+Vector((side*.036,k*.018,.018)),.018,.014,e.alloy,7)
        def cable(t):
            return a.lerp(b,t)-Vector((0.,0.,4*sag*t*(1-t)))
        for i in range(32):
            cord.stem(cable(i/32),cable((i+1)/32),.009,.009,e.steel,6)
        for k in range(8):
            p = cable((k+.5)/8)
            cord.stem(p,p-Vector((0.,0.,.062)),.033,.042,e.steel,9)
            bulbs.stem(p-Vector((0.,0.,.054)),p-Vector((0.,0.,.215)),.036,.036,e.opal,10)
            cord.stem(p-Vector((0.,0.,.208)),p-Vector((0.,0.,.219)),.037,.038,e.alloy,9)
            e.stats['pendants'] += 1
    # All strips stop at the survey lawn edges. Slight, irregular
    # stains sit behind the wall caps and at their expansion joints.
    def bench(x,y,L,w,height,turn=0.,base=None):
        f = Face(x,y,turn)
        z = e.ground(x,y) if base is None else base
        f.put(curb,0.,0.,z+height/2-.128,L,w,height+.254,cloud)
        f.put(joints,0.,0.,z+height-.013,L+.003,w+.009,.031,pale)
        for side in (-1,1):
            d = side*(w/2+.005)
            for i in range(ceil(L/.19)):
                x0 = rng.uniform(-L*.494,L*.494)
                h = rng.uniform(.061,.437)*min(1.,height/.463)
                f.put(joints,x0,d,z+height-.023-h*.5,rng.uniform(.008,.049),.014,h,
                      rng.choice((wash,wash,cloud,pale)))
            for k in range(1,ceil(L/1.416)):
                f.put(joints,L*(k/ceil(L/1.416)-.5),d,z+height/2,.019,.019,height,wash)
        return z+height

    bench(56.283,-656.672,8.832,.513,.48,pi/2)
    bench(56.414,-649.43,1.924,.432,.891,pi/2)
    bench(75.071,-653.394,6.89,.648,.463,pi/2)
    bench(69.128,-662.836,6.357,.72,.454,base=94.923)
    bench(69.136,-662.097,6.381,.76,.316,base=94.607)
    for f in (Face(65.949,-662.835,-pi/2),Face(72.306,-662.835,pi/2)):
        f.put(s.small,0.,.017,95.229,.296,.063,.109,s.pewter)
        f.put(s.small,0.,.057,95.218,.237,.023,.069,e.opal)
    for x in (67.598,70.813):
        s.small.box((x,-662.461,95.079),(.094,.034,.153),s.pewter)
        s.small.box((x,-662.443,95.092),(.082,.009,.079),e.alloy)
    for x0,x1,y0,y1 in ((56.043,58.862,-650.512,-639.682),
                         (56.043,60.704,-661.601,-650.519),
                         (56.043,58.981,-667.942,-661.609),
                         (58.869,72.239,-640.539,-638.794),
                         (72.669,74.619,-667.525,-641.016),
                         (66.001,72.581,-664.608,-663.227)):
        e.pavement(x0,x1,y0,y1,paving,1.581)
    # Low steel rail on the lawn side of the east walk. This is a wheel
    # stop, not an adult handrail. The open end faces the stairs.
    for i in range(14):
        t = i/13
        x,y = 72.66-.221*t,-661.372+13.428*t
        z = e.ground(x,y)
        s.metal.stem((x,y,z-.021),(x,y,z+.146),.021,.021,e.steel,8)
        tip = (x,y,z+.146)
        if i:
            s.metal.stem(last,tip,.028,.028,s.pewter,10)
        last = tip
    # The TIN already rises about a quarter metre from the grass to
    # the Design Centre. Blend the three risers to that apron, keeping
    # the flat west route to the existing bicycle shelter open.
    stair = e.form('Lawn steps and flush tactile strips')
    support = e.form('Continuous approach to the lawn',True)
    x0,x1 = 60.772,65.91
    y0 = -661.64
    run = .496
    for i in range(3):
        z = 94.613+.103*(i+1)
        y = y0-(i+.5)*run
        stair.box(((x0+x1)/2,y,z-.104),(x1-x0,run,.208),pale)
        for j in range(4):
            stair.box(((x0+x1)/2,y+run*.5-.048-j*.025,z+.003),
                      (x1-x0-.054,.013,.009),rock)
    def bridge(xa,xb,ya,yb,z0,z1):
        support.add([(xa,ya,z0),(xa,yb,z1),(xb,yb,z1),(xb,ya,z0)],[(0,1,2,3)],paving)
    # Use an even inclined support just below the visible treads.
    bridge(x0,x1,y0+.007,y0-3*run,94.619,94.918)
    bridge(x0,x1,y0-3*run,-663.619,94.918,94.919)
    bridge(x0,x1,-663.619,-666.974,94.919,94.864)
    bridge(x0,x1,-666.974,-667.945,94.864,94.858)
    for j in range(15):
        stair.box(((x0+x1)/2,-663.178-j*.024,94.926),(x1-x0,.012,.012),wash)
    # Transition flush to the west side walk.
    for i in range(6):
        ya = -661.64-i*1.051
        yb = ya-1.051
        def rise(y):
            return min(94.917,94.619+(-661.64-y)*.201,94.917+(y+663.619)*.016)
        support.add([(58.988,y,e.ground(58.988,y)+.022) for y in (ya,yb)]
                    +[(x0,y,rise(y)) for y in (yb,ya)],[(0,1,2,3)],paving)
    # Saw-cut boulders at the edge opposite the EDC. Irregular sides
    # and a single flat top distinguish them from the cast walls.
    for x,y,theta in ((67.421,-639.367,.215),(69.657,-639.704,-.25),
                      (72.712,-639.533,.14),(73.689,-641.674,1.208),
                      (73.703,-644.032,1.442)):
        f = Face(x,y,theta)
        z = e.ground(x,y)
        h = z+rng.uniform(.356,.464)
        ring = [(-.791,-.338),(-.881,.137),(-.638,.423),(.337,.476),(.751,.334),
                (.795,-.207),(.492,-.467),(-.137,-.432)]
        vertices = [f.point(u*rng.uniform(.913,1.045),v*rng.uniform(.917,1.116),t)
                    for t in (z-.074,h) for u,v in ring]
        seats.add(vertices,[(i,(i+1)%8,8+(i+1)%8,i+8) for i in range(8)],rock)
        seats.add(vertices[8:],[(0,1,2,3,4,5,6,7)],cloud)
        seats.stem(f.point(.322,.066,h),f.point(.322,.066,h+.004),.046,.046,e.black,9)
        e.box('Sawn block',f.point(0.,0.,(z+h)/2),(1.539,.773,h-z),f.R)
    # Small clusters of white flowers in the photographed green.
    for k in range(53):
        x,y = rng.uniform(61.42,71.428),rng.uniform(-660.832,-641.284)
        for j in range(12):
            u = x+rng.uniform(-.354,.354)
            v = y+rng.uniform(-.312,.313)
            z = e.ground(u,v)
            r = rng.uniform(.015,.024)
            p = Vector((u,v,z+rng.uniform(.061,.149)))
            w = Vector((.005,.004,0.))
            q = Vector((u-.027,v+.026,z-.012))
            petals.add((q-w,q+w,p+w,p-w),[(0,1,2,3)],grass)
            ring = [p+Vector((r*cos(i*pi/5),r*sin(i*pi/5),.014*(i%2))) for i in range(10)]
            petals.add([p]+ring,[(0,i+1,1+(i+1)%10) for i in range(10)],milk)
            petals.add([p+(vtx-p)*.278+Vector((0.,0.,.003)) for vtx in ring[::2]],
                       [(0,1,2,3,4)],sun)
    return e.finish((
        (VIEWS[0],57.813,-663.366,(67.334,-649.151,97.015),18.544),
        (VIEWS[1],66.437,-643.039,(67.031,-663.112,96.317),23.861)))
