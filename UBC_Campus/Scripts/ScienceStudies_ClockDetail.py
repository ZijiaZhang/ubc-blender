"""Ladner, VBL10376. Independent exterior fittings in Garden metres.

Keep clock meshes and the four existing colour strips live. No new
timepiece, light, legend, door opening, plinth or walking surface.
"""
from math import pi, tau, cos, sin, sqrt
from mathutils import Matrix, Vector
from Maquette import Form
from Real_CLCK import DATUM, H
from Mall_Science import SCANS
from ScienceStudies_Biomedical import Exterior

MODULE='ClockDetail'
UID='VBL10376'
VIEWS=('ClockBaseClose','ClockElevation')
CENTRE=31.306
RIM=1.117


def build(scene):
    e=Exterior(scene,'CLCK',UID,'608 | Library Garden · Ladner details',MODULE)
    e.code='LCT'
    e.col['sources']='UBC Vancouver VBL10376, UBC Medicine 2023, July 2019 and August 2021 Google Street View'
    root=Vector((0,0,DATUM))
    pale=e.use('Science | Pale aggregate',1.744)
    patch=e.use('Science | Patched concrete',1.107)
    raw=e.use('Garden | Cast',2.964)
    rail=e.use('Garden | Pewter')
    alu=e.use('Garden | Aluminium')
    black=e.paint('Rubber gasket',(.029,.025,.022),.899,.019)
    shade=e.paint('Dark grey return',(.064,.057,.049),.814,.064)
    putty=e.paint('Ivory enamel',(.591,.566,.501),.505,.296)
    grey=e.paint('Zinc oxide',(.322,.323,.293),.583,.369)
    plate=e.paint('Dull brass',(.368,.246,.098),.489,.593)
    lime=e.paint('Lime flecks',(.471,.435,.369),.898,.021)
    stain=e.paint('Oxidized aggregate',(.158,.138,.108),.859,.027)
    dry=e.paint('Dry aggregate',(.312,.284,.257),.776,.031)
    rng=e.rng

    for side,label in enumerate(('East','North','West','South')):
        turn=Matrix.Rotation(side*pi/2,3,'Z')
        diagonal=turn@Matrix.Rotation(pi/4,3,'Z')
        def pos(x,u,h):
            return root+turn@Vector((x,u,h))
        def box(f,x,u,h,d,w,b,m):
            f.box(pos(x,u,h),(d,w,b),m,turn)
        def corner(f,d,u,h,width,depth,height,m):
            f.box(root+diagonal@Vector((d,u,h)),(depth,width,height),m,diagonal)
        def circle(d,r,a):
            return pos(d,r*cos(a),CENTRE+r*sin(a))

        # Thin concentric steps in the unoccupied annulus between the
        # carbon backing and the inner shoulder of the existing recess.
        surround=Form()
        for d0,r0,d1,r1,m in (
                (2.052,1.079,2.067,1.082,black),
                (2.067,1.082,2.069,1.089,rail),
                (2.069,1.089,2.048,1.104,shade),
                (2.048,1.104,2.05,RIM,grey)):
            for k in range(128):
                a,b=tau*k/128,tau*(k+1)/128
                surround.add([circle(d0,r0,a),circle(d1,r1,a),
                              circle(d1,r1,b),circle(d0,r0,b)],[(0,1,2,3)],m)
        # Vertical shutter returns and narrow dark groove on the external
        # arrises, carried down as far as the open corner of the bell deck.
        for s in (-1,1):
            box(surround,2.198,s*2.172,31.302,.009,.037,3.706,shade)
            box(surround,2.206,s*2.144,31.305,.021,.019,3.715,patch)
            box(surround,2.198,s*2.064,33.101,.011,.214,.016,stain)
        box(surround,2.212,0,33.354,.038,4.371,.026,grey)
        e.asset(label+' · inset seal and shutter returns',surround)

        # Individual lower sills between the five projecting fins. Leave
        # each slot open to the sky beyond the original metalwork.
        deck=Form()
        for j in range(4):
            u=(j-1.5)*.743
            sill=[pos(x,u+v,h) for x,v,h in (
                (1.565,-.218,26.053),(2.041,-.218,25.997),
                (2.041,.218,25.997),(1.565,.218,26.053))]
            deck.add(sill+[q-Vector((0,0,.066)) for q in sill],
                     [(0,1,2,3),(4,7,6,5),(0,4,5,1),(1,5,6,2),
                      (2,6,7,3),(3,7,4,0)],patch)
            box(deck,2.032,u,25.934,.021,.418,.013,shade)
            box(deck,1.891,u,29.089,.272,.419,.058,shade)
        for j in range(5):
            u=(j-2)*.743
            for s in (-1,1):
                box(deck,2.013,u+.148*s,27.563,.027,.024,3.079,raw)
                box(deck,1.776,u+.157*s,26.181,.297,.012,.031,stain)
        # Narrow double returns visible in the large corner openings of
        # the high UBC photograph. Keep a clear path through the slots.
        for s in (-1,1):
            corner(deck,2.326,s*.211,27.539,.023,.049,3.067,alu)
        for z in (26.251,27.095,28.263,29.017):
            corner(deck,2.326,0,z,.449,.031,.031,rail)
        corner(deck,2.416,0,26.023,.557,.399,.099,pale)
        corner(deck,2.493,0,25.907,.523,.156,.077,shade)
        e.asset(label+' · splayed sills and exposed gallery edges',deck)

        # 55 fixed panes per corner in Real_CLCK, with bar centres on a
        # 410 mm pitch. Stay beyond their 445 mm clear width. The two
        # sides embrace the old cross rails without adding a light source.
        jambs=Form()
        d=sqrt(2)*1.822
        for s in (-1,1):
            corner(jambs,d-.012,s*.241,11.463,.035,.091,22.561,putty)
            corner(jambs,d+.034,s*.253,11.463,.019,.021,22.561,alu)
            corner(jambs,d-.073,s*.223,11.463,.032,.068,22.561,black)
            for j in range(14):
                h=.203+1.64*j
                corner(jambs,d+.049,s*.242,h+.017,.031,.012,.019,grey)
        for h in (.194,22.756):
            corner(jambs,d,0,h,.529,.129,.041,putty)
        # Deep return behind the separate dark upper corner bars.
        corner(jambs,2.347,0,24.211,.371,.051,2.838,shade)
        corner(jambs,2.407,0,25.627,.444,.149,.078,black)
        corner(jambs,2.389,0,24.338,.345,.024,1.831,grey)
        for j in range(3):
            corner(jambs,2.399,0,22.893+.178*j,.356,.036,.139,shade)
        e.asset(label+' · glazing jambs',jambs)

        # Aggregate chips and leached mineral edges sit only on the
        # exposed cast surfaces, out of the dial, marker and hand sweep.
        # Small irregular islands retain existing weather masks in between.
        def fleck(f,x,u,h,w,b,m):
            vs=[]
            for i in range(7):
                a=i*tau/7
                q=rng.uniform(.637,1.039)
                vs.append(pos(x,u+w*q*cos(a),h+b*q*sin(a)))
            f.add(vs+[pos(x+.0021,u,h)],[(i,(i+1)%7,7) for i in range(7)],m)
        mineral=Form()
        for band in range(13):
            center=-1.873+band*.312+rng.uniform(-.068,.068)
            floor=29.511+.103*sin(3.9*center+side)
            for j in range(21):
                u=center+rng.uniform(-.144,.144)
                h=max(29.431,floor+rng.triangular(-.126,.299,0))
                k=rng.choice((lime,dry,dry,pale,patch))
                t=rng.uniform(.008,.041)
                fleck(mineral,2.199+rng.uniform(0,.003),u,h,t,t*rng.uniform(.41,.94),k)
            for j in range(5):
                u=center+rng.uniform(-.117,.117)
                b=rng.uniform(.034,.168)
                fleck(mineral,2.201,u,33.137-b,rng.uniform(.008,.028),b,stain)
        for i in range(45):
            u=rng.uniform(-.208,.208)
            h=CENTRE-1.165-rng.uniform(.007,.322)
            fleck(mineral,2.201,u,h,.013,.042,rng.choice((dry,stain,lime)))
        e.asset(label+' · leached cornice and dial runoff',mineral)

        foot=Form()
        # Exposed seam shoulders recede into the formwork reveals. Skip
        # the existing leaf, its canopy and the small dedication plate.
        for i in range(1,21):
            h=.167+i*(25.722-.167)/21
            spans=[(-1.636,1.636)]
            if side==0 and h<2.594:spans=[(-1.636,-.626),(.626,1.636)]
            if side==3 and h<2.153:spans=[(-1.636,.558),(1.055,1.636)]
            for lo,hi in spans:
                # Narrow, sloping edges catch alternately sun and shadow.
                section=[(2.015,h-.009),(2.023,h-.005),
                         (2.007,h+.003),(2.019,h+.006)]
                foot.add([pos(x,u,z) for x,z in section for u in (lo,hi)],
                         [(0,1,3,2),(2,3,5,4),(4,5,7,6)],dry)
        for j in range(117):
            u=rng.uniform(-1.522,1.522)
            if side==0 and abs(u)<.611:continue
            h=.211+rng.triangular(0,.211,.021)
            fleck(foot,2.022+rng.uniform(0,.002),u,h,rng.uniform(.005,.019),
                  rng.uniform(.006,.026),rng.choice((dry,stain,grey)))
        # Irregular pale edges around existing lower tie ends.
        for j in range(3):
            h=.167+(j+.5)*(25.722-.167)/21
            for u in (-1.48,-.48,.48,1.48):
                if side==0 and abs(u)<.61:continue
                for z in (h-.392,h+.392):
                    for i in range(7):
                        a=tau*i/7+rng.uniform(-.15,.15)
                        fleck(foot,2.022,u+.026*cos(a),z+.026*sin(a),
                              .006,.008,rng.choice((dry,patch,lime)))
        e.asset(label+' · formwork seams and lower aggregate',foot)

    # The leaf already has a central vent, hardware and header. Return
    # the two jambs to concrete and fold the grille perimeter.
    jamb=Form()
    for s in (-1,1):
        jamb.box(root+Vector((2.046,.527*s,1.271)),(.063,.037,2.319),grey)
        jamb.box(root+Vector((2.072,.507*s,1.271)),(.023,.011,2.281),black)
        jamb.box(root+Vector((2.079,.397*s,.475)),(.031,.029,.387),rail)
        jamb.box(root+Vector((2.079,0,.475+.186*s)),(.033,.816,.021),alu)
        for h in (.323,.626):
            jamb.stem(root+Vector((2.094,.396*s,h)),root+Vector((2.099,.396*s,h)),
                      .008,.007,grey,8)
    # A chamfer on the existing plaque, leaving the face and pins free.
    for s in (-1,1):
        jamb.box(root+Vector((.806+s*.201,-2.081,1.598)),(.008,.007,1.027),plate)
        jamb.box(root+Vector((.806,-2.081,1.598+s*.513)),(.402,.007,.008),plate)
    e.asset('East leaf · channel edging and plaque bevel',jamb,.001)
    return e.finish([('ClockBaseClose',4.683,-6.841,(.994,-1.844,DATUM+1.902),27.38),
                     ('ClockElevation',27.435,-16.324,(.031,-.196,DATUM+28.788),48.93)],
                    tower_datum_m=DATUM,gis_height_m=H)
