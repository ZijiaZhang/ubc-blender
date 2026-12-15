"""Thunderbird Stadium, 6288 Stadium Road. Open-air seating and field.

The Garden coordinates fit the inner and outer UBC arcs separately.
The parking datum is almost ten metres above the west touchline.
"""
from math import cos, sin, pi, ceil, atan2
from random import Random
import bpy
from mathutils import Matrix, Vector
import Garden_Materials as gm
from Campus_Access import Grade, group
from RecreationStudies_Fabric import Form, Run, Site, scan_table

MODULE = 'StadiumMall'
VIEWS = ('StadiumWest','StadiumField')
SCANS = scan_table('STAD')
for i,v in enumerate((.94,1.,1.05)):
    SCANS['STAD | Carpet '+str(i)] = ('Ground/leafy_grass_Diffuse.jpg',[.167*v,.403*v,.121*v])

BAY = .7411/12
BACK = 34.473
RISE = .285
GOING = .774
DECK = 80.903
FACES = ((0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7))


def xy(d,a):
    """d in metres away from the field. a increases towards the north."""
    t = d/BACK
    r = 103.89648+(137.60538-103.89648)*t
    return (-197.86139+.80074*t+r*cos(a),-1545.42763+.15593*t+r*sin(a))


def p(d,a,z):
    return Vector((*xy(d,a),z))


def ring(f,d,e,a,b,z,w,k):
    f.add([p(i,j,h) for h in (z,w) for i,j in ((d,a),(e,a),(e,b),(d,b))],FACES,k)


def grade(d):
    # Cross section follows NRCan HRDEM. Flat at the east apron.
    return 91.264+2.036*(max(0.,19.42-d)/19.42)**1.37


class Stand(Site):
    def __init__(self,scene):
        self.frame = scene.objects['EPSG 32610 · Garden frame']
        self.M = self.frame.matrix_world.copy()
        self.code = 'STAD'
        self.col = group(scene,'175 | Stadium Road · Thunderbird Stadium',MODULE)
        self.col['sources'] = 'VBL10214, VBST10244, field 4169, UBC Heritage SOS pp 2–8, UBC Sport Facilities, AFTN 2022'
        self.origin = Vector((-86.,-1545.,87.))
        self.tin = Grade(scene)
        self.rng = Random(10214)
        self.stats = dict(uid='VBL10214',roof_peak_m=93.3,entry_m=87.0,field_base_m=77.23,
                          panes=0,doors=0,door_fits={},benches=0,towers=0,controller_legs=[])
        self.shell, self.trim, self.lights, self.glass, self.entries = (Form() for _ in range(5))
        self.site, self.bars, self.letters, self.walk = (Form() for _ in range(4))
        self.finishes()
        self.ochre = self.basic('Gold enamel',(.784,.502,.072),.476,.158)
        self.seats = [self.basic('Blue bench '+str(i),(.137*v,.217*v,.275*v),.504,.14)
                      for i,v in enumerate((.81,.95,1.04,1.11))]
        self.bright = self.basic('Centre seats',(.012,.136,.437),.387,.049)
        self.soffit = [self.basic('Fir '+str(i),(.212*v,.094*v,.037*v),.713)
                       for i,v in enumerate((.68,.89,.98,1.18))]
        self.split = [self.basic('Split stone '+str(i),rgb,.844) for i,rgb in enumerate((
            (.216,.147,.103),(.264,.195,.143),(.293,.24,.187),(.157,.122,.103),
            (.186,.159,.124),(.248,.233,.192),(.324,.249,.219)))]


def roof(s):
    fascia, wood, masts, cables = (Form() for _ in range(4))
    def edge(w,h1,h2,panels):
        # Raised rectangular precast panels with the narrow horizontal
        # connecting neck visible between adjacent castings.
        n = w.length/panels
        def z(u):
            return h1+(h2-h1)*u/w.length
        for i in range(panels):
            u,v = i*n+.013,(i+1)*n-.013
            for x,y,b,t,d,k in ((u,v,-1.255,.031,.036,s.tread),
                                (u,v,-.784,-.44,.082,s.roof),
                                (u+n*.128,v-n*.128,-1.057,-.173,.082,s.roof),
                                (u,v,-1.268,-1.215,.042,s.stain)):
                verts = [w.p(q,r,z(r)+j) for j in (b,t)
                         for q,r in ((-.096,x),(d,x),(d,y),(-.096,y))]
                fascia.add(verts,FACES,k)
        s.beam(w.p(.012,0,h1+.034),w.p(.012,w.length,h2+.034),.091,.067,s.al)

    for i in range(24):
        a,b = (i-12)*BAY/2,(i-11)*BAY/2
        for j in range(9):
            d,e = j*BACK/9,(j+1)*BACK/9
            h1,h2 = grade(d),grade(e)
            s.shell.add([p(x,y,h-t) for t in (.277,0.) for x,y,h in
                         ((d,a,h1),(e,a,h2),(e,b,h2),(d,b,h1))],FACES,s.roof)
            wood.add([p(x,y,h-.281) for x,y,h in ((d,b,h1),(e,b,h2),(e,a,h2),(d,a,h1))],
                     [(0,1,2,3)],s.rng.choice(s.soffit))
            for side in (-1,1):
                if i==(0 if side<0 else 23):
                    t = a if side<0 else b
                    if side<0:
                        edge(Run(xy(d,t),xy(e,t)),h1,h2,1)
                    else:
                        edge(Run(xy(e,t),xy(d,t)),h2,h1,1)
            s.beam(p(d,a,h1-.641),p(e,a,h2-.641),.244,.821,s.stone)
            if i==23:
                s.beam(p(d,b,h1-.641),p(e,b,h2-.641),.244,.821,s.stone)
            for q in (.25,.75):
                x = d+q*(e-d)
                h = h1+(h2-h1)*q-.456
                s.beam(p(x,a,h),p(x,b,h),.128,.363,s.soffit[0],wood)
        edge(Run(xy(0,b),xy(0,a)),93.30,93.30,1)
        edge(Run(xy(BACK,a),xy(BACK,b)),91.264,91.264,2)
    for i in range(12):
        a = (i-5.5)*BAY
        # Inclined precast shaft and ferrules. The cap is a simplified
        # stepped silhouette, without the original carved motifs.
        foot = p(20.87,a,80.85)
        head = p(17.01,a,104.834)
        masts.stem(foot,head,.41,.263,s.stone,10)
        joint = foot.lerp(head,.728)
        masts.stem(joint,joint+Vector((0,0,.264)),.337,.337,s.dark,12)
        w = Run(xy(17.01,a-.01),xy(17.01,a+.01))
        for j in range(3):
            w.box(masts,-.077*j,w.length/2,104.379+j*.227,.903+.103*j,.895+.225*j,.179,s.stain)
            w.box(masts,-.572-.14*j,w.length/2,104.437+j*.231,.392,.39,.214,s.stone)
        for d in (3.22,32.945):
            for sign in (-1,1):
                toe = p(d,a+sign*BAY*.39,grade(d)+.088)
                cables.stem(joint,toe,.021,.021,s.rail,7)
                cables.stem(toe,joint.lerp(toe,.933),.05,.044,s.dark,8)
                cables.box(toe,(.347,.294,.232),s.rail,w.r)
        s.stats['towers'] += 1
    for a in (-.148,.148):
        w = Run(xy(.938,a-.02),xy(.938,a+.02))
        for i in range(6):
            u = (.5+i)*w.length/6
            w.box(s.lights,.0,u,93.711,.368,.593,.379,s.dark)
            w.box(s.lights,-.191,u,93.711,.039,.494,.293,s.white)
            w.box(s.lights,.0,u,93.352,.123,.106,.481,s.rail)
    s.put(fascia,'Precast fascia')
    s.put(wood,'Fir soffit and purlins')
    s.put(masts,'Twelve inclined towers')
    s.put(cables,'Suspension and anchorage')


def parking(s):
    rock = Form()
    pin = (-60.622,-1545.710)
    centre = -.0032
    cuts = [-6*BAY+i*BAY/2 for i in range(12)]+[centre-.019,centre+.019]
    cuts += [i*BAY/2 for i in range(1,13)]
    for i,(a,b) in enumerate(zip(cuts,cuts[1:])):
        inside = i==12
        d = 33.32 if inside else 32.844
        w = Run(xy(d,a),xy(d,b))
        s.wall(w,85.61,90.994,s.black if inside else s.stain)
        if inside:
            s.door(w,pin,s.ground(*pin)+.021,2)
            s.window(w,.127,w.length-.127,89.367,89.957,6,(),.105,s.dark)
            for u in (.327,w.length-.327):
                w.box(s.entries,.126,u,88.094,.254,.474,2.645,s.blue)
            continue
        s.window(w,.042,w.length-.042,89.128,89.988,max(1,round(w.length/1.04)),(),.09,s.dark)
        # Battered stone, individual irregular angular faces rising from
        # slightly buried footings to the clerestory sill.
        def patch(u,z,t=0.):
            return w.p(.093+(89.17-z)*.229+t,u,z)
        rock.add([patch(u,z) for u,z in ((0,86.34),(w.length,86.34),
                                        (w.length,89.142),(0,89.142))],[(0,1,2,3)],s.stain)
        for j in range(8):
            z = 86.562+j*.318
            n = max(1,round(w.length/s.rng.uniform(.372,.561)))
            edges = [0]+[(k+s.rng.uniform(-.21,.21))*w.length/n for k in range(1,n)]+[w.length]
            for u,v in zip(edges,edges[1:]):
                t = s.rng.uniform(.023,.078)
                corners = [(u+.011,z+.05),(u+.064,z+.012),(v-.035,z+.014),
                           (v-.012,z+.217),(v-.081,z+.304),(u+.026,z+.298)]
                points = [patch(x,h,s.rng.uniform(-.004,t)) for x,h in corners]
                points.append(patch((u+v)/2,z+.16,t+.018))
                rock.add(points,[(k,(k+1)%6,6) for k in range(6)],s.rng.choice(s.split))
        w.box(rock,.148,w.length/2,89.087,.319,w.length,.089,s.stone)
        s.solid('Sloping wall',w.p(.312,w.length/2,88.056),(.483,w.length,2.217),w.r)
    for side in (-1,1):
        a = side*BAY*6
        west,east = xy(19.61,a),xy(32.844,a)
        w = Run(west,east) if side<0 else Run(east,west)
        s.wall(w,82.494,90.962,s.ochre)
        c,e = sorted((a,side*(5.5*BAY+.0061)))
        s.wall(Run(xy(19.614,e),xy(19.614,c)),81.668,90.962,s.blue)
        s.window(w,.151,w.length-.151,89.059,89.918,12,(),.104,s.dark)
        for j in range(19):
            w.box(s.trim,.049,(j+.5)*w.length/19,88.037,.107,.054,2.009,s.blue)
    s.put(rock,'Battered Squamish stone')


def terraces(s):
    steps, benches, tunnels = Form(),Form(),Form()
    slots = [-5.5*BAY,-3.5*BAY,-1.5*BAY,1.5*BAY,3.5*BAY,5.5*BAY]
    # Narrow aisles keep an even rise on both sides of the central box.
    for a in slots:
        s.strip(p(1.651,a,DECK),p(18.679,a,DECK+22*RISE),1.332,44,depth=.247)
    for index,(a,b) in enumerate(zip(slots,slots[1:])):
        a,b = a+.0061,b-.0061
        for j in range(22):
            d = 1.651+j*GOING
            z = DECK+(j+1)*RISE
            for k in range(5):
                lo,hi = a+k*(b-a)/5,a+(k+1)*(b-a)/5
                ring(steps,d,d+GOING,lo,hi,z-.473,z,s.tread)
                ring(steps,d,d+.044,lo,hi,z-.036,z+.002,s.stone)
                if index==2 and j>=16:
                    continue
                w = Run(xy(d+.547,lo),xy(d+.547,hi))
                central = index==2 and k in (1,2,3)
                tone = s.bright if central else s.rng.choice(s.seats)
                for off in (-.084,.084):
                    w.box(benches,off,w.length/2,z+.342,.159,w.length-.017,.07,tone)
                for t in (.133,.867):
                    w.box(benches,0,t*w.length,z+.144,.231,.107,.339,s.al)
                if central:
                    w.box(benches,.157,w.length/2,z+.562,.059,w.length-.015,.455,s.bright)
                    for u in range(1,7):
                        w.box(benches,.11,u*w.length/7,z+.581,.091,.019,.447,s.dark)
                s.stats['benches'] += 1
        # Four tangent planes per bank approximate the continuously fanned
        # seated area. The actual stairs have independent sloped contacts.
        for k in range(4):
            t = a+(k+.5)*(b-a)/4
            bot,top = p(1.651,t,DECK+.331),p(18.679,t,DECK+.331+22*RISE)
            w = Run(tuple(bot.xy),tuple(top.xy))
            mat = w.r @ Matrix.Rotation(atan2(top.z-bot.z,w.length),3,'X')
            s.solid('Bench bank',(bot+top)/2-mat.col[2]*.142,
                    ((b-a)*112./4,(top-bot).length,.328),mat)
    # The west parapet conceals the drops at the foot of the flights.
    end = 5.5*BAY+.0061
    for side in (-1,1):
        a = side*end
        w = Run(xy(0,a),xy(19.587,a)) if side<0 else Run(xy(19.587,a),xy(0,a))
        h = (81.815,88.735) if side<0 else (88.735,81.815)
        w.panel(steps,0,w.length,77.1,*h,.003,s.blue)
        w.panel(steps,w.length*.007,w.length*.993,77.112,*h,-.329,s.tread)
        s.beam(w.p(-.139,0,h[0]),w.p(-.139,w.length,h[1]),.496,.231,s.tread)
        s.solid('Flank wall',w.p(-.148,w.length/2,82.82),(.373,w.length,9.81),w.r)
    for i in range(24):
        a,b = (i-12)*end/12,(i-11)*end/12
        ring(steps,.067,1.651,a,b,DECK-.612,DECK,s.tread)
        ring(steps,.033,.217,a,b,DECK-.151,DECK+.627,s.stone)
        ring(steps,.014,.241,a,b,DECK+.609,DECK+.697,s.tread)
        w = Run(xy(.188,b),xy(.188,a))
        s.wall(w,76.913,DECK-.169,s.blue)
        w.box(s.trim,.067,w.length/2,DECK-.274,.139,w.length,.277,s.stone)
        ring(steps,18.679,19.634,a,b,86.623,DECK+22*RISE,s.tread)
        rear = Run(xy(19.614,b),xy(19.614,a))
        s.wall(rear,82.317,91.072,s.ochre)
        s.window(rear,.128,rear.length-.128,89.351,89.979,3,(),.096,s.dark)
        rear.box(s.trim,.178,.041,88.853,.562,.362,4.267,s.stone)
        if i in (2,7,16,21):
            s.door(rear,tuple(rear.p(0,rear.length/2,0).xy),87.172,1,.117,True)
    for a in (-.092,.092):
        w = Run(xy(.152,a+.033),xy(.152,a-.033))
        z = s.ground(*w.p(0,w.length/2,0).xy)
        u = w.length/2
        w.box(tunnels,.076,u,z+1.382,.237,4.839,2.844,s.black)
        w.box(tunnels,.211,u,z+1.057,.105,2.987,2.213,s.dark)
        for side in (-1,1):
            s.beam(w.p(.482,u+side*2.507,z-.209),w.p(.482,u,z+2.621),.471,.947,s.stone,tunnels)
            s.beam(w.p(.777,u+side*2.462,z+.162),w.p(.777,u,z+2.909),.151,.404,s.tread,tunnels)
            for j in range(6):
                w.box(tunnels,.273,u+side*(j+.5)*.23,z+1.024,.042,.036,2.008,s.al)
    # Field-facing press volume and lower central row break.
    w = Run(xy(14.52,.069),xy(14.52,-.069))
    w.box(s.shell,-2.523,w.length/2,88.274,5.113,w.length,4.723,s.stone)
    s.window(w,.183,w.length-.183,88.53,89.859,10,(),.153,s.dark)
    w.box(s.trim,.081,w.length/2,87.276,.272,w.length-.078,1.594,s.ochre)
    w.box(s.trim,.122,w.length/2,86.114,.243,w.length,.961,s.blue)
    w.box(s.trim,.193,w.length/2,88.044,.419,w.length+.174,.842,s.tread)
    s.solid('Field booth',w.p(-2.486,w.length/2,88.261),(5.282,w.length,4.779),w.r)
    s.put(steps,'Raked landings')
    s.put(benches,'Bench boards and brackets')
    s.put(tunnels,'Field access portals')


def playing_surface(s):
    turf,mark,frames = Form(),Form(),Form()
    # 4169, including the east extension at midfield. Follow the imported
    # terrain crown. Each end zone replaces the corresponding turf strips.
    image = next((im for im in bpy.data.images if 'leafy_grass' in (im.name+im.filepath)
                  and 'diffuse' in (im.name+im.filepath).lower()),None)
    shades = []
    for i in range(3):
        tag = s.key('Carpet '+str(i))
        m,bs = gm.basic(tag,(.068,.161,.042),.882,0.,tag)
        if image is not None:
            mix = m.node_tree.nodes.new('ShaderNodeMixRGB')
            mix.blend_type = 'MULTIPLY'
            mix.inputs[0].default_value = 1.
            mix.inputs[2].default_value = (*SCANS[tag][1],1.)
            tex = m.node_tree.nodes.new('ShaderNodeTexImage')
            tex.image = image
            m.node_tree.links.new(tex.outputs['Color'],mix.inputs[1])
            m.node_tree.links.new(mix.outputs[0],bs.inputs['Base Color'])
        gm.meters[tag] = 1.245
        shades.append(tag)
    cx,cy = -157.402,-1545.349
    blue = s.basic('End zones',(.008,.027,.106),.862)
    stripe = s.basic('Boundary paint',(.612,.608,.553),.887)
    def surface(x,y,h=.038):
        return Vector((x,y,s.ground(x,y)+h))
    def patch(a,b,c,d,mat):
        nx,ny = ceil(abs(b-a)/1.16),ceil(abs(d-c)/1.16)
        for j in range(ny+1):
            y = c+(d-c)*j/ny
            row = [surface(a+(b-a)*i/nx,y) for i in range(nx+1)]
            if j:
                for i in range(nx):
                    turf.add([prev[i],prev[i+1],row[i+1],row[i]],[(0,1,2),(0,2,3)],mat)
            prev = row
    def line(x,y,u,v,width=.098,k=None):
        n = max(1,ceil(((u-x)**2+(v-y)**2)**.5/1.36))
        dx,dy = u-x,v-y
        t = width/2/(dx*dx+dy*dy)**.5
        for j in range(n+1):
            a,b = cx+x+dx*j/n,cy+y+dy*j/n
            pair = [surface(a+side*dy*t,b-side*dx*t,.075) for side in (1,-1)]
            if j:
                mark.add([prev[0],pair[0],pair[1],prev[1]],[(0,1,2,3)],k or stripe)
            prev = pair
    yard = .9144
    side,goal,end = 32.5*yard,55*yard,75*yard
    for i in range(-11,11):
        y = cy+i*5*yard
        patch(cx-side,cx+side,y,y+5*yard,shades[i%3])
        line(-side,i*5*yard,side,i*5*yard)
    for sign in (-1,1):
        lo,hi = sorted((sign*goal,sign*end))
        patch(cx-side,cx+side,cy+lo,cy+hi,blue)
        lo,hi = sorted((sign*end,sign*74.87))
        patch(cx-side,cx+side,cy+lo,cy+hi,shades[1])
        lo,hi = sorted((sign*side,sign*37.34))
        patch(cx+lo,cx+hi,cy-70.915,cy+70.915,shades[0])
        line(sign*side,-end,sign*side,end,.144)
        line(-side,sign*end,side,sign*end,.144)
        line(-side,sign*goal,side,sign*goal,.132)
        for j in range(-54,55):
            if j%5:
                for x in (side-.616,7.88):
                    line(sign*x,j*yard,sign*(x-.518),j*yard,.071)
        # Field lettering laid flat on the surveyed grade.
        y = cy+sign*(goal+end)/2
        a,b = ((cx-22,y),(cx+22,y)) if sign>0 else ((cx+22,y),(cx-22,y))
        face = Run(a,b)
        count = len(s.letters.v)
        s.sign(face,22,0.,0.,34.165,'THUNDERBIRDS',stripe)
        for j in range(count,len(s.letters.v)):
            v = face.r.transposed() @ (s.letters.v[j]-face.o)
            pt = face.p(-v.z,v.y,0.)
            s.letters.v[j] = surface(pt.x,pt.y,.063+.147*v.x)
        # Secondary yellow soccer pitch.
        line(sign*31.625,-50.19,sign*31.625,50.19,.097,s.ochre)
        line(-31.625,sign*50.19,31.625,sign*50.19,.097,s.ochre)
        for width,length in ((20.16,16.5),(9.16,5.5)):
            line(-width,sign*(50.19-length),width,sign*(50.19-length),.087,s.ochre)
            for m in (-1,1):
                line(m*width,sign*(50.19-length),m*width,sign*50.19,.087,s.ochre)
        # Portable soccer frames visible in photographs.
        for m in (-1,1):
            post = surface(cx+m*3.66,cy+sign*50.19)
            back = post+Vector((0.,sign*1.842,0.))
            high = post+Vector((0.,0.,2.44))
            frames.stem(post,high,.054,.054,s.white,10)
            s.line(post,back,.036,s.rail)
            s.line(back,high,.027,s.rail)
            s.solid('Field upright',post+Vector((0.,0.,1.221)),(.11,.11,2.448))
        s.line(high,high-Vector((7.32,0,0)),.054,s.white)
    patch(cx+37.34,-99.693,-1558.884,-1531.635,shades[1])
    for i in range(72):
        a,b = i*pi/36,(i+1)*pi/36
        line(9.15*cos(a),9.15*sin(a),9.15*cos(b),9.15*sin(b),.099,s.ochre)
    s.put(turf,'Stadium field')
    s.put(mark,'Sidelines and markings')
    s.put(frames,'Goal frames')


def lights(s):
    fittings = Form()
    for x,ys in ((-199.445,(-50.,0.,50.)),(-112.72,(-45.1,45.1))):
        sign = 1 if x<-150 else -1
        for off in ys:
            y = -1545.349+off
            z = s.ground(x,y)
            pole = (x,y,z)
            top = z+24.174
            fittings.stem(pole,(x,y,top),.274,.108,s.al,12)
            fittings.stem((x,y,z-.17),(x,y,z+.792),.412,.398,s.stone,12)
            s.solid('Floodlight pole',(x,y,z+2.317),(.557,.557,4.682))
            for j in range(2):
                h = top-.321+j*.541
                fittings.box((x,y,h),(.123,4.104,.134),s.rail)
                for i in range(-3,4):
                    a = y+i*.603
                    fittings.stem((x,a,h+.086),(x+sign*.433,a,h-.086),.184,.237,s.dark,8)
                    fittings.stem((x+sign*.433,a,h-.086),(x+sign*.457,a,h-.096),.214,.212,s.white,8)
    # Unlit scoreboard. Leave score, event information and logos blank.
    w = Run((-163.417,-1464.871),(-151.417,-1464.871))
    z = max(s.ground(*w.p(0,u,0).xy) for u in (1.,6.,11.))
    for u in (2.,10.):
        w.box(fittings,0.,u,z+2.01,.437,.427,7.041,s.rail)
        s.solid('Scoreboard pier',w.p(0,u,z+1.791),(.431,.441,6.77),w.r)
    w.box(fittings,0.,6.,z+5.,.451,11.847,6.332,s.blue)
    w.box(fittings,.255,6.,z+6.427,.077,7.263,2.262,s.black)
    w.box(fittings,.255,6.,z+4.243,.077,10.817,1.838,s.black)
    s.sign(w,6.,z+2.396,.258,10.649,'THUNDERBIRD STADIUM',s.ochre)
    s.sign(w,1.902,z+4.779,.314,1.715,'HOME')
    s.sign(w,10.071,z+4.779,.314,1.817,'GUEST')
    s.put(fittings,'Pitch floodlights and scoreboard')


def build(scene):
    s = Stand(scene)
    roof(s)
    parking(s)
    terraces(s)
    playing_surface(s)
    lights(s)
    s.eye('StadiumWest',-123.227,-1573.088,(-82.,-1545.617,87.572),20.4)
    s.eye('StadiumField',-164.84,-1531.807,(-84.,-1545.316,88.056),29.6)
    return s.finish()
