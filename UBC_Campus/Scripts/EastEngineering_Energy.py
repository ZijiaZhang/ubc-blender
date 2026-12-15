"""Campus Energy Centre, 6130 Agronomy Road.

The projecting zinc screen uses the GIS boundary. The smaller wall below
is set back, allowing the tall public glass and the north canopy to read.
See Documentation/Research/EastEngineering_Energy.md for source conflicts.
"""
from math import ceil, pi

from mathutils import Vector

from EastEngineering_Facades import Exterior, Face, edge


MODULE = 'EnergyMall'
UID = 'VBL10339'
VIEWS = ('EnergyNorth','EnergyWest','EnergyEast')
CAST = 'Architecture/concrete_wall_007_base.jpg'
SCANS = {
    'CEC | Pale formwork': (CAST,[1.831,1.799,1.641]),
    'CEC | Weathered concrete': (CAST,[1.51,1.483,1.414]),
    'CEC | Cast curbs': (CAST,[1.293,1.239,1.143]),
    'CEC | Aggregate': (CAST,[.752,.723,.611]),
    'CEC | Wet earth': (CAST,[.214,.145,.091]),
    'CEC | Fir': ('Architecture/fine_grained_wood_base.jpg',[2.473,1.767,.937]),
}
P = [(268.0144,-875.6994),(268.0484,-831.1971),(232.5710,-831.1694),(232.5374,-875.6729)]


def build(scene):
    e = Exterior(scene,'Campus Energy Centre',MODULE,UID,'CEC',
                 'VBL10339, DIALOG, Canadian Wood Council Figs. 3.2, 3.5 and 3.7 and HRDEM 1m',SCANS)
    light,cast,walk,gravel,soil,fir = e.scans
    zinc = e.paint('Blue grey zinc',(.208,.244,.292),.464,.478)
    older = e.paint('Zinc variation',(.184,.223,.269),.491,.476)
    pale = e.paint('Seam',(.268,.303,.357),.446,.448)
    patina = e.paint('Patinated zinc',(.141,.179,.211),.584,.405)
    dark = e.paint('Vent backing',(.029,.041,.055),.603,.286)
    steel = e.paint('Shadow line',(.042,.053,.064),.343,.514)
    pewter = e.paint('Gutter lining',(.233,.239,.251),.398,.646)
    gold = e.paint('Weathered grass',(.214,.178,.057),.801,.008)
    green = e.paint('Sedge',(.074,.127,.027),.791,.019)
    top = e.paint('Fresh growth',(.172,.237,.066),.743,.031)
    blades = e.form('Air intakes and reveals')
    screen = e.form('Staggered zinc courses')
    perforations = e.form('Ventilated zinc strips')
    fascia = e.form('Lower cast panels')
    boards = e.form('Board form relief')
    skin = e.form('Screen support framing',True)
    roof = e.form('Stepped standing seam roof')
    flues = e.form('Roof stacks and collars')
    pads = e.form('Rain garden curbs',True)
    planting = e.form('Rain garden sedges')
    street = e.form('Street fixtures')
    rng = e.rng
    east,D = edge(P,0)
    north,W = edge(P,1)
    west,_ = edge(P,2)
    south,_ = edge(P,3)
    wallbase = 95.831
    sill = 100.052
    W0 = 232.558
    # Setback under the 0.91 m screen is interrupted by the entrance lobby
    # facing Agronomy Road. The two rear returns form a narrow service bay.
    ground = [(266.745,-874.481),(266.768,-834.913),(253.581,-834.892),
              (253.58,-832.073),(233.475,-832.059),(233.444,-874.443),
              (246.639,-874.448),(246.641,-872.861),(255.319,-872.87),
              (255.319,-874.464)]
    e.prism(ground,wallbase,100.078,cast)
    def cap(x):
        return 114.038-.2074*(x-W0)
    # Upper envelope uses three separate planes sloping to the east.
    # Remaining height above these slopes is an open perimeter screen.
    for x0,x1,z0,z1 in ((233.462,242.385,113.769,112.795),
                         (242.385,254.024,110.363,109.641),
                         (254.024,266.783,106.322,105.937)):
        y0,y1 = -874.457,-832.073
        q = [(x0,y0,z0),(x1,y0,z1),(x1,y1,z1),(x0,y1,z0)]
        e.body.add([(x,y,100.044) for x,y,_ in q]+q,
                   [(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],dark)
        n = ceil((x1-x0)/.572)
        for i in range(n):
            t = (i+.5)/n
            x,h = x0+(x1-x0)*t,z0+(z1-z0)*t
            roof.box((x,(y0+y1)/2,h+.021),((x1-x0)/n,y1-y0,.073),pewter)
            roof.box((x-.5*(x1-x0)/n,(y0+y1)/2,h+.079),(.042,y1-y0,.091),pale)
        roof.box((x1-.017,(y0+y1)/2,z1-.703),(.131,y1-y0,1.45),steel)
    # Ventilated zinc. Retain real openings in the perforated bands.
    # Separate head, sill and punched strips ensure the recess has depth.
    e.stats['panels'] = 0
    e.stats['perforated'] = 0
    def panel(f,a,b,z,h,cut=False):
        w = b-a
        mat = rng.choice((zinc,zinc,zinc,zinc,older,pale))
        if not cut:
            f.put(screen,(a+b)*.5,-.013,z+h/2,w-.012,.061,h-.012,mat)
        else:
            # Thin continuous flanges and staggered vertical ligaments.
            for t in (.103,.897):
                f.put(perforations,(a+b)*.5,-.017,z+t*h,w-.012,.064,h*.173,mat)
            n = max(3,round(w/.118))
            pitch = w/n
            pts,quads = [],[]
            for j in range(n):
                x = a+(j+.5)*pitch
                k = len(pts)
                pts.extend(f.point(x+dx,.018,z+h*t)
                           for dx,t in ((-.031,.164),(.031,.164),(.031,.838),(-.031,.838)))
                quads.append((k,k+1,k+2,k+3))
            perforations.add(pts,quads,mat)
            e.stats['perforated'] += 1
        e.stats['panels'] += 1

    def veil(f,a,b,z0,upper,mode):
        n = ceil((b-a)/2.103)
        step = (b-a)/n
        for k in range(n):
            u = a+step*k
            h = upper(u)-z0
            if h>.21:
                f.put(skin,u,-.273,z0+h/2,.064,.114,h,steel)
            if k%2==0 and h>2.:
                for j in range(ceil(h/2.257)):
                    f.put(blades,u,-.541,z0+.18+2.257*j,.061,.752,.082,steel)
        for j in range(ceil((max(upper(a),upper(b))-z0)/.376)):
            z = z0+j*.376
            x = a-(j%3)*step/3
            while x<b:
                u,v = max(x,a),min(x+step,b)
                x += step
                if v-u<.108:
                    continue
                h = min(.376,upper((u+v)/2)-z)
                if h<.041:
                    continue
                perforate = ((mode=='top' and z>110.08 and j%4!=2)
                             or (mode=='window' and z<103.712)
                             or (mode=='duct' and j>4 and rng.random()<.453))
                panel(f,u,v,z,h,perforate)
        e.span(skin,f.point(a,-.034,upper(a)),f.point(b,-.034,upper(b)),.209,.128,pewter)
        f.put(skin,(a+b)/2,-.434,z0,b-a,.957,.116,zinc)
        f.put(e.flash,(a+b)/2,-.622,z0-.073,b-a-.217,.061,.026,e.opal)

    # The western public display is a double-height glazed rectangle
    # interrupted by a deep intake grille, with a narrow return at the corner.
    u0,u1 = 4.586,30.016
    veil(west,0.,u0,sill,lambda u:114.005,'window')
    veil(west,u0,u1,109.508,lambda u:114.005,'top')
    veil(west,u1,D,98.51,lambda u:114.005,'top')
    e.window(west,u0,u1,96.563,102.676,23,3,-.812,e.alloy,True)
    e.window(west,u0,u1,105.314,109.507,23,2,-.81,e.alloy,True)
    e.grille(west,(u0+u1)*.5,103.978,u1-u0,2.567,17,-.287)
    for i in range(24):
        u = u0+i*(u1-u0)/23
        west.put(blades,u,-.205,103.994,.067,.317,2.718,e.alloy)
        if i in (0,23):
            west.put(skin,u,-.452,103.073,.132,1.047,12.988,steel)
        if i in (0,5,11,17,23):
            west.put(blades,u,-.691,103.075,.207,.139,12.788,fir)
    for h in (102.617,105.313,109.527):
        west.put(blades,(u0+u1)*.5,-.435,h,u1-u0,.96,.172,zinc)
    e.window(west,1.004,u0,96.543,99.958,3,2,-.803,e.alloy,True)
    e.window(west,1.061,u0,100.027,103.761,3,3,-.782,e.alloy,True)
    # Main screen wraps the northeast corner. Transparent bands show
    # through the metal skin above the door approach.
    def north_height(u):
        return cap(north.point(u,0.,0.).x)
    veil(north,.025,14.455,sill,north_height,'window')
    veil(north,14.455,30.197,sill,north_height,'top')
    veil(north,30.197,W,sill,north_height,'window')
    veil(east,0.,17.26,98.837,lambda u:106.609,'duct')
    veil(east,17.26,35.835,sill,lambda u:106.609,'plain')
    veil(east,35.835,D,sill,lambda u:106.609,'window')
    veil(south,.021,W,100.039,lambda u:cap(south.point(u,0.,0.).x),'duct')

    def formwork(f,a,b,h0,h1,d):
        n = max(1,round((h1-h0)/.154))
        step = (h1-h0)/n
        for j in range(n):
            z = h0+(j+.5)*step
            u = a-2.613*(j%3)/3
            while u<b:
                c,g = max(a,u),min(b,u+2.613)
                if g-c>.012:
                    f.put(boards,(c+g)/2,d+rng.uniform(0.,.008),z,g-c-.007,.071,step-.007,
                          light if rng.random()<.87 else cast)
                u += 2.613
        f.put(fascia,(a+b)/2,d-.055,(h0+h1)/2,b-a,.122,h1-h0,cast)
    formwork(north,14.462,29.166,96.233,sill,-.814)
    e.window(north,29.192,34.538,96.514,99.987,5,2,-.787,e.alloy,True)
    e.window(north,.919,13.979,100.162,103.695,10,3,-.792,e.alloy,True)
    e.window(north,30.215,34.519,100.162,103.579,4,3,-.783,e.alloy,True)
    e.window(east,37.571,D-1.184,100.129,103.744,5,3,-1.167,e.alloy,True)
    formwork(east,1.357,15.349,96.171,98.847,-1.183)
    formwork(east,18.225,34.218,96.171,100.026,-1.187)
    e.window(east,34.242,40.669,96.557,99.973,5,2,-1.191,e.alloy,True)
    # Sources disagree at the north facade. The timber case study places
    # the public doors in a deeper glazed recess near the northeast corner.
    # Retain entrance 440 as the GIS walk marker without moving the survey.
    entry,z = e.door('Lobby',260.481,-834.811,pi,2,e.alloy)
    e.stats['north_route_anchor_m'] = [245.6733,-831.3105]
    e.window(entry,-6.127,-1.142,z+.094,99.977,4,2,.097,e.alloy,True)
    e.window(entry,1.134,6.57,z+.092,99.971,5,2,.101,e.alloy,True)
    e.window(entry,-1.087,1.103,z+2.526,99.963,2,d=.136,mat=e.alloy,clear=True)
    entry.put(e.signs,.0,.221,z+2.733,1.931,.102,.369,steel)
    e.letters(entry,'6130',.0,.286,z+2.745,.621)
    entry.put(fascia,.31,1.868,100.094,14.338,3.597,.151,light)
    for j in range(5):
        entry.put(e.flash,-5.314+j*2.78,2.391,100.004,.187,.213,.039,e.opal)
    # Full-height glazing returns onto the west side of the lobby.
    e.window(Face(253.583,-834.874,pi/2),.06,2.71,96.498,99.996,2,2,.073,e.alloy,True)
    e.door(981,266.761,-858.916,pi/2,2,e.alloy,False)
    e.door(982,255.308,-874.039,-pi/2,1,e.alloy,False)
    e.door(983,246.686,-874.029,pi/2,1,e.alloy,False)
    f = Face(267.948,-858.372,pi/2)
    f.put(fascia,0.,.137,102.672,3.679,.188,1.284,steel)
    e.window(f,-1.754,1.765,102.172,103.195,3,d=.238,mat=e.alloy)
    formwork(south,10.138,13.958,96.177,100.137,-1.113)
    formwork(south,22.924,34.013,96.177,100.137,-1.113)
    f = Face(238.867,-874.494,0.)
    f.put(fascia,0.,.024,98.308,7.117,.112,3.889,steel)
    for i in range(18):
        f.put(fascia,0.,.096,96.478+.214*i,6.939,.084,.204,e.alloy)
    for u in (-3.623,3.623):
        f.put(fascia,u,.207,98.261,.164,.347,3.937,zinc)
    formwork(west,u1,43.173,96.291,98.551,-.824)

    # Three closely grouped stack outlets in plan, a larger rear outlet,
    # and three separate shorter exhaust heads along the central roof break.
    for i,y in enumerate((-863.901,-866.506,-869.114,-870.891)):
        x = 239.342 if i<3 else 238.412
        h = 115.918 if i<3 else 115.003
        r = .603 if i<3 else .722
        flues.stem((x,y,112.744),(x,y,h),r,r,e.alloy,24)
        for z0 in (113.783,h-.624,h-.102):
            flues.stem((x,y,z0),(x,y,z0+.056),r+.034,r+.034,e.zinc,24)
        flues.stem((x,y,h+.002),(x,y,h+.014),r-.082,r-.082,e.black,24)
    for y in (-844.699,-851.673,-858.69):
        x = 245.572
        flues.stem((x,y,109.931),(x,y,111.589),.586,.586,e.alloy,20)
        flues.stem((x,y,111.451),(x,y,111.741),.681,.681,zinc,20)
        flues.stem((x,y,111.741),(x,y,111.75),.531,.531,dark,20)
    # The high rim at the southeast surrounds a sunken roof enclosure.
    roof.box((261.828,-866.694,106.599),(9.238,10.311,.517),dark)
    for j in range(13):
        roof.box((257.586+j*.701,-866.712,106.991),(.403,9.477,.421),patina)
    for y in (-871.873,-861.537):
        roof.box((261.844,y,107.139),(9.372,.081,1.103),e.zinc)

    # Three rain gardens along Health Sciences Mall. Sample the curb at
    # short intervals to follow the existing TIN. Paths between them retain
    # the open approach to the display window.
    e.pavement(219.648,222.931,-874.597,-828.975,walk)
    e.pavement(230.057,233.203,-874.239,-832.318,walk)
    e.pavement(222.96,230.044,-845.393,-840.893,walk)
    e.pavement(222.96,230.044,-859.339,-854.833,walk)
    e.pavement(223.848,267.112,-831.961,-828.835,walk)
    e.pavement(253.654,266.785,-834.721,-831.982,walk)
    e.pavement(268.17,272.291,-858.934,-831.604,walk)
    for idx,(x0,x1,y0,y1) in enumerate(((223.341,229.525,-840.758,-831.996),
                                         (223.122,229.507,-854.536,-845.549),
                                         (223.062,229.929,-874.359,-859.485))):
        for a,b in (((x0,y0),(x1,y0)),((x1,y0),(x1,y1)),
                    ((x1,y1),(x0,y1)),((x0,y1),(x0,y0))):
            p,q = Vector(a),Vector(b)
            count = ceil((p-q).length/1.934)
            for j in range(count):
                r,s = p.lerp(q,j/count),p.lerp(q,(j+1)/count)
                e.span(pads,(*r,e.ground(*r)+.032),(*s,e.ground(*s)+.032),.179,.271,cast)
        for j in range(132+idx*28):
            x,y = rng.uniform(x0+.22,x1-.22),rng.uniform(y0+.224,y1-.231)
            z0 = e.ground(x,y)+.036
            p = Vector((x,y,z0))
            for k in range(11):
                w = Vector((rng.uniform(.014,.035),rng.uniform(-.028,.031),0.))
                d = Vector((rng.uniform(-.193,.196),rng.uniform(-.205,.194),rng.uniform(.191,.496)))
                q = p+d*.57+Vector((0.,0.,.062))
                planting.add((p-w,p+w,q+w*.643,q-w*.643,p+d),[(0,1,2,3),(3,2,4)],
                             rng.choice((green,green,top,gold)))
        if idx!=1:
            x,y = x0-.11,(y0+y1)*.5
            z0 = e.ground(x,y)
            street.box((x,y,z0+.225),(.43,2.575,.446),cast)
            for k in range(6):
                street.box((x-.182+k*.074,y,z0+.471),(.066,2.68,.073),fir)
            e.box('Seat',(x,y,z0+.247),(.468,2.661,.498))
    # Low blue identification board near the entry.
    f = Face(258.627,-830.807,pi)
    z = e.ground(258.627,-830.807)
    f.put(e.signs,0.,.0,z+.951,1.803,.088,.689,e.navy)
    e.letters(f,'Campus Energy Centre',.0,.061,z+1.084,1.553)
    e.letters(f,'6130 Agronomy Road',.0,.062,z+.827,1.182)
    for u in (-.931,.931):
        f.put(street,u,.0,z+.67,.063,.086,1.411,e.alloy)
    e.box('Name board',f.point(0.,0.,z+.692),(1.927,.093,1.418))
    for j in range(5):
        x,y = 254.163+j*.683,-833.402
        h = e.ground(x,y)
        a,b = Vector((x,y,h+.661)),Vector((x+.491,y,h+.661))
        for p in (a,b):
            street.stem(p-Vector((0.,0.,.691)),p,.03,.03,pewter,10)
        street.stem(a,b,.031,.031,pewter,10)
    e.box('Racks',(255.776,-833.402,e.ground(255.776,-833.402)+.319),(3.307,.089,.702))
    return e.finish((
        (VIEWS[0],266.32,-823.459,(259.478,-834.271,99.187),21.167),
        (VIEWS[1],220.387,-836.451,(233.282,-848.347,103.916),19.728),
        (VIEWS[2],272.467,-852.621,(266.729,-840.227,100.613),20.365)))
