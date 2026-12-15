"""Woodward Instructional Resources Centre, VBL10102. External envelope only.

West boundary meets Woodward Library at x=269.04. 718 is on a raised
landing. The four doors to the level approach 96 sit on the north court.
"""
from math import atan2, sin, cos, pi, hypot
from mathutils import Vector, Matrix
from Maquette import Form
from Mall_Earth import SCANS as ESB_SCANS
from ScienceStudies_Biomedical import Exterior
from ScienceStudies_Ocean import Face

UID='VBL10102'
MODULE='InstructionMall'
VIEWS=('InstructionNorth','InstructionSouth')
TINTS={'Shuttered grey':(1.494,1.441,1.339),'Aggregate':(1.087,1.030,.934),
       'Fascia':(1.625,1.589,1.535),'Water stain':(.682,.648,.611),
       'Wall cap':(1.879,1.884,1.807)}
SCANS={**ESB_SCANS,**{'IRC | '+k:('Architecture/concrete_wall_007_base.jpg',list(v))
                     for k,v in TINTS.items()}}
RING=((269.041,-497.560),(274.060,-497.557),(274.060,-511.569),(285.013,-511.553),
      (285.015,-513.821),(309.517,-513.787),(309.509,-507.982),(310.484,-507.979),
      (310.473,-500.043),(309.660,-500.044),(309.657,-497.737),(315.550,-497.729),
      (316.076,-496.821),(317.473,-497.552),(315.620,-500.829),(315.638,-513.775),
      (333.129,-513.751),(333.114,-503.507),(332.040,-501.792),(332.056,-497.714),
      (342.917,-497.749),(343.417,-497.215),(344.206,-497.592),(344.667,-497.636),
      (345.052,-497.567),(345.468,-497.423),(345.883,-497.121),(346.128,-496.624),
      (346.268,-495.994),(346.228,-467.069),(309.785,-467.121),(309.763,-451.025),
      (307.735,-451.028),(307.724,-443.235),(302.880,-441.719),(302.877,-439.142),
      (291.807,-439.158),(291.313,-441.850),(287.241,-443.327),(287.251,-450.748),
      (273.003,-450.767),(273.013,-457.072),(273.823,-457.071),(273.832,-463.241),
      (272.788,-463.243),(272.792,-466.749),(269.037,-466.748))


def build(scene):
    e=Exterior(scene,'IRC',UID,'163 | Health Sciences Mall · Woodward IRC',MODULE)
    e.col['sources']='UBC Vancouver, Learning Spaces IRC, 2016 Woodward access photo, NRCan DSM'
    p,high=e.survey(RING)
    cast,rough,pale,dirt,cap=[e.scan(k,v) for k,v in TINTS.items()]
    broom=e.use('Earth | Broom finish',3.33)
    zinc,alu,slate=[e.use('Garden | '+k) for k in ('Pewter','Aluminium','Slate')]
    white=e.use('IBLC | Porcelain')
    opal=e.use('Barber | Opal')
    gap=e.use('IBLC | Shadow')
    glass=[e.use('Street | Reflected daylight '+str(i)) for i in range(5)]
    black=e.paint('Dark anodized metal',(.027,.029,.033),.252,.665)
    honey=e.paint('Ochre trim',(.578,.237,.053),.46,.227)
    clay=e.paint('Ochre fins',(.449,.192,.078),.494,.203)
    scarlet=e.paint('Red doors',(.322,.026,.014),.377,.221)
    blue=e.paint('UBC navy',(.012,.025,.094),.372,.167)
    grey=e.paint('Membrane',(.198,.212,.218),.802,.013)
    smoke=e.paint('Aged glass',(.172,.247,.286),.253,.398)
    base,trim,doors,metal,upper,facade,plant=tuple(Form() for _ in range(7))
    # Model the setbacks around the surveyed portal centres under the slab.
    ground=[p[0],(270.95,-497.559),(270.95,-496.134),(272.59,-496.134),
            (272.59,-497.558)]+p[1:11]+[(310.854,-497.736),(310.854,-496.441),
            (315.394,-496.441)]+p[11:29]+[(346.262,-491.753),(345.532,-491.753),
            (345.532,-488.874),(346.257,-488.874),(346.241,-476.088),
            (345.507,-476.088),(345.507,-473.246),(346.236,-473.246)]+p[29:30]+[
            (314.094,-467.115),(314.094,-468.563),(309.785,-468.563)]+p[31:46]+[
            (272.792,-467.006),(269.037,-467.006)]
    e.body(base,ground,86.9,94.176,cast,dirt,dirt)
    e.body(base,p,94.168,95.038,cast,grey,rough)
    e.asset('Portal recesses and lecture wings',base,solid=True)
    for i in range(len(p)-1):
        w=Face(p[i],p[i+1])
        w.box(trim,w.length/2,0,95.034,w.length+.018,.216,.103,cap)
        w.box(trim,w.length/2,.009,94.794,w.length,.041,.034,dirt)
        if w.length>4:
            n=round(w.length/1.562)
            for j in range(n):
                u=w.length*(j+.5)/n
                w.box(trim,u,.013,94.491,.014,.028,.602,rough)
                for dx in (-.417,.417):
                    w.box(trim,u+dx,.019,94.572,.031,.017,.031,dirt)

    # Sloped cap of the polygonal lecture theatre in the north bed.
    q=[(287.262,-466.431),(309.784,-466.395)]+p[31:39]
    fz=lambda y:98.495+.107*(y+466.431)
    n=len(q)
    upper.add([(x,y,94.976) for x,y in q]+[(x,y,fz(y)) for x,y in q],
              [(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)],cast)
    upper.add([(x,y,fz(y)) for x,y in q],[tuple(range(n))],grey)
    for a,b in zip(q,q[1:]+q[:1]):
        w=Face(a,b)
        for j in range(max(1,round(w.length/1.562))):
            u=(j+.5)*w.length/max(1,round(w.length/1.562))
            z=fz(w.pt(u,0,0).y)
            w.box(trim,u,.01,(95.027+z)/2,.021,.033,z-95.027,dirt)
        upper.stem((*a,fz(a[1])),(*b,fz(b[1])),.091,.091,cap,8)

    # The DSM shows one long high bar above otherwise low roofs.
    x0,x1,y0,y1=273.542,345.711,-489.632,-473.301
    upper.box(((x0+x1)/2,(y0+y1)/2,101.414),(x1-x0,y1-y0,12.842),rough)
    upper.box((309.624,-481.426,109.312),(68.632,12.048,3.149),cast)
    upper.box((309.624,-481.426,110.921),(68.835,12.242,.146),grey)
    corners=[(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
    for si,(a,b) in enumerate(zip(corners,corners[1:]+corners[:1])):
        w=Face(a,b)
        n=18 if si%2==0 else 4
        dx=w.length/n
        for j in range(n):
            u=(j+.5)*dx
            w.box(facade,u,.071,101.828,dx-.027,.158,12.068,pale)
            w.box(facade,u,.176,102.557,dx-.083,.087,3.685,gap)
            for row in range(22):
                w.box(facade,u,.242,100.797+row*.157,dx-.131,.124,.061,black)
            w.box(facade,u,.406,104.188,dx-.114,.451,.289,honey)
            for k in (-1,1):
                w.box(facade,u+k*dx*.322,.483,102.336,dx*.238,.683,3.379,
                      clay if j%5 else honey)
            w.box(facade,u-dx/2,.622,102.182,.181,1.531,4.698,cast)
            w.box(facade,u,.592,104.685,dx-.014,1.486,.768,cast)
            w.box(facade,u,.607,107.859,dx-.014,1.524,1.094,cast)
            w.box(facade,u,1.019,106.177,dx-.027,.116,2.324,black)
            for k in range(3):
                u1=u+dx*(k-1)/3
                for z,h in ((105.432,.577),(106.549,1.505)):
                    w.box(facade,u1,1.102,z,dx/3-.066,.045,h-.059,e.rng.choice(glass))
                    e.stats['windows']+=1
            w.box(facade,u,1.119,105.766,dx-.063,.071,.102,black)
            w.box(facade,u-dx/2,1.181,106.128,.212,.341,2.418,cast)
            w.box(facade,u,1.314,105.081,dx-.165,.164,.049,dirt)
            for k in range(5):
                u1=u+dx*(k-2)/5
                w.box(facade,u1,1.359,108.159,.028,.017,.026,rough)
                w.post(metal,u1,1.18,108.367,109.063,.021,zinc,8)
            w.box(metal,u,1.18,109.051,dx+.013,.036,.041,alu)
        # Recessed top course behind the outer parapet.
        for j in range(n):
            u=(j+.5)*dx
            w.box(facade,u,-1.567,109.678,dx-.194,.474,1.294,black)
            for k in range(3):
                w.box(facade,u+dx*(k-1)*.305,-1.295,109.698,dx*.288,.084,1.105,e.rng.choice(glass))
            e.stats['windows']+=3
    # Three half-round ribbed concrete stair heads break the southern elevation.
    for x,r in ((274.938,1.915),(318.697,2.218),(344.376,1.872)):
        y=-494.029
        arc=[(x-r*cos(i*pi/30),y-r*sin(i*pi/30)) for i in range(31)]
        plan=arc+[(x+r,-489.44),(x-r,-489.44)]
        e.body(upper,plan,94.926,108.841,pale,grey,rough)
        for a,b in zip(plan,plan[1:]+plan[:1]):
            w=Face(a,b)
            count=max(1,round(w.length/.193))
            for j in range(count):
                w.box(facade,w.length*(j+.5)/count,.038,101.761,.078,.113,13.429,cast)
            w.box(facade,w.length/2,.029,108.812,w.length+.017,.126,.154,cap)
    e.asset('Lectern and upper block',upper,solid=True)
    e.asset('Deep fins and ribbon frames',facade)

    # Low dome daylighting on the one-storey wings. The high plant hood
    # inherits its top datum from the municipal building-height attribute.
    for x,y in [(277.13,-460.82),(281.58,-460.82),(285.84,-460.82),
                (280.6,-504.1),(290.7,-504.1),(301.5,-504.1),
                (323.1,-503.27),(323.1,-509.19)]:
        for z,a,b,k in [(95.023,1.226,1.226,zinc),(95.226,1.194,1.035,opal),
                        (95.429,1.035,.761,opal),(95.632,.761,.067,opal)]:
            plant.stem((x,y,z),(x,y,z+.204),a,b,k,24)
    plant.box((318.346,-482.825,112.711),(7.412,6.984,3.536),pale)
    plant.box((318.346,-482.825,114.459),(7.765,7.279,.194),grey)
    plant.box((318.346,-482.825,(114.501+high)/2),(2.518,2.433,high-114.501),zinc)
    for z in range(12):
        plant.box((318.346,-486.351,111.441+.201*z),(5.882,.221,.133),black)
    e.asset('Roof lights and screened plant',plant)

    def portal(idx,x,y,angle,n=1,z=None,finish=None):
        if z is None:
            z=e.ground(x,y)+.021
        rotation=Matrix.Rotation(angle,3,'Z')
        def block(u,d,h,span,depth,height,tone):
            doors.box(Vector((x,y,z))+rotation@Vector((d,u,h)),
                      (depth,span,height),tone,rotation)
        width=.836 if n==4 else .926
        W=n*width
        block(0,0,1.278,W+.176,.177,2.62,black)
        for i in range(n):
            u=width*(i-(n-1)/2)
            block(u,.106,1.092,width-.019,.073,2.163,finish or zinc)
            block(u,.114,2.351,width-.034,.057,.267,glass[1])
            if n>1:
                block(u,.149,1.453,.597,.048,.367,black)
                block(u,.179,1.453,.542,.021,.314,glass[(i+1)%5])
                block(u,.162,.37,width-.044,.046,.036,rough)
                for side in (-1,1):
                    block(u+.196*side,.179,1.453,.023,.025,.343,alu)
            hand=u+width*(.352 if i%2==0 else -.352)
            block(hand,.171,1.011,.114,.039,.254,black)
            block(hand,.222,1.017,.036,.067,.192,alu)
            block(u,.154,.123,width-.042,.018,.139,zinc)
        block(0,.136,.041,W+.127,.264,.058,alu)
        e.stats['doors'][idx]=[x,y,round(z,3),n]

    portal(96,311.807,-468.493,pi/2,4,finish=scarlet)
    portal(126,315.271,-467.091,pi/2)
    portal(168,345.586,-490.292,0,2,finish=scarlet)
    portal(191,271.797,-496.091,-pi/2)
    portal(209,345.553,-474.645,0,2,finish=scarlet)
    portal(528,313.155,-496.381,-pi/2,4,finish=scarlet)
    landing=91.387
    portal(718,270.961,-466.944,pi/2,4,landing,scarlet)
    for i,x,y in [(805,304.804,-442.268),(806,303.563,-441.882),
                  (807,302.245,-439.105),(808,292.392,-439.115),
                  (809,284.114,-450.704),(810,282.749,-450.706),
                  (811,273.742,-450.719)]:
        portal(i,x,y,pi/2-.303 if i in (805,806) else pi/2)
    for i,x,y in [(1466,274.915,-511.612),(1467,282.628,-511.604),
                  (1468,285.957,-513.864),(1469,296.409,-513.849),
                  (1470,298.517,-513.847),(1471,307.549,-513.835),
                  (1472,317.565,-513.814)]:
        portal(i,x,y,-pi/2)
    portal(1473,333.181,-512.718,0)
    e.asset('Recessed hall entrances and service leaves',doors)
    # The west entry face is raised above the descending library path.
    stair,pave=Form(),Form()
    start=-457.824
    end=-461.804
    width=3.632
    x=270.939
    foot=e.ground(x,start)
    for i in range(10):
        y=start-(i+.5)*.398
        z=foot+(landing-foot)*(i+1)/10
        stair.box((x,y,(z+89.42)/2),(width,.399,z-89.42),rough)
        stair.box((x,y+.174,z-.021),(width,.119,.041),cap)
        stair.box((x,y+.171,z-.009),(width-.073,.023,.023),dirt)
    stair.box((x,-464.409,90.389),(width,5.218,2*(landing-90.389)),rough)
    e.collider('Raised landing',(x,-464.409,landing-.817),(width,5.212,1.634))
    angle=atan2(landing-foot,end-start)-pi
    e.collider('Ten risers',(x,(start+end)/2,(foot+landing)/2-.053),
               (width,hypot(landing-foot,end-start),.124),angle,'X')
    for u in (269.204,272.642):
        a,b=(u,start+.197,foot+1.002),(u,end,landing+.994)
        metal.stem(a,b,.028,.028,alu,12)
        metal.stem(b,(u,end-.728,landing+.994),.028,.028,alu,12)
        for t in (0,.5,1):
            q=Vector(a).lerp(Vector(b),t)
            metal.stem(q-Vector((0,0,1.099)),q,.026,.026,alu,12)
    stair.box((268.929,-462.361,90.998),(.301,9.094,4.216),rough)
    e.collider('Library retaining wall',(268.929,-462.361,90.998),(.301,9.094,4.216))
    for y in (-458.161,-460.145,-462.142):
        stair.box((273.792,y,93.169),(.111,.223,.223),black,Matrix.Rotation(pi/4,3,'X'))
    for y,label in [(-458.161,'2198'),(-460.145,'2194')]:
        stair.box((273.782,y,92.694),(.113,.432,.238),black)
        e.text(label,273.711,y,92.694,.317,white)
    stair.box((268.374,-457.691,90.63),(1.133,.108,.686),blue)
    e.text('Woodward Library',268.374,-457.626,90.737,.974,white,pi/2)
    e.text('IRC',268.374,-457.626,90.476,.236,white,pi/2)
    for i,y in enumerate((-466.981,-497.861)):
        sign=1 if i==0 else -1
        u=311.901 if not i else 313.078
        stair.box((u,y,94.628),(4.011,.209,.529),blue)
        e.text('P. A. Woodward Instructional Resources Centre',u,y+sign*.128,
               94.641,3.681,white,sign*pi/2)
    e.asset('West stairs and entry signs',stair)
    e.asset('Drips and casting joints',trim)
    e.asset('Roof guards and polished handrails',metal)
    for a,b,c,d,n,m in [(269.114,272.766,-457.816,-454.293,4,4),
        (309.848,315.789,-467.119,-455.749,6,12),
        (310.761,315.443,-468.471,-467.137,5,2),
        (310.511,315.522,-496.434,-513.736,5,19)]:
        e.paving(pave,a,b,min(c,d),max(c,d),n,m,[broom,broom,broom,rough])
    e.asset('Approach joints',pave)
    leaves=[e.paint('Shrub '+str(i),v,.723,.008) for i,v in enumerate(
        [(.016,.043,.018),(.043,.083,.023),(.069,.103,.039),(.298,.024,.057)])]
    hedge=Form()
    for a,b,n in [((268.464,-458.063),(268.364,-465.816),24),
                  ((317.815,-458.395),(317.881,-463.618),18),
                  ((321.024,-465.687),(344.806,-465.404),44),
                  ((334.791,-499.291),(343.182,-500.961),22)]:
        for i in range(n):
            t=(i+.5)/n
            x=a[0]+t*(b[0]-a[0])+e.rng.uniform(-.181,.202)
            y=a[1]+t*(b[1]-a[1])+e.rng.uniform(-.289,.362)
            z=93.104 if x<270 else e.ground(x,y)+.422
            hedge.crown((x,y,z),(.623,.631,.627),e.rng.choice(leaves[:3]),e.rng,1)
            for j in range(16):
                az=e.rng.random()*2*pi
                h=e.rng.uniform(.121,.582)
                r=.574*cos(h*1.4)
                hedge.crown((x+r*cos(az),y+r*sin(az),z+h),(.124,.118,.116),
                            e.rng.choices(leaves,[5,5,4,2 if x<270 else 0])[0],e.rng,0)
    e.asset('Lecture theatre shrub beds',hedge)
    return e.finish([('InstructionNorth',270.093,-451.847,(271.605,-466.801,96.328),17.434),
                     ('InstructionSouth',309.729,-517.742,(315.918,-491.931,100.231),20.719)],
                    membrane_m=110.994,highest_m=round(high,4),landing_m=landing)
