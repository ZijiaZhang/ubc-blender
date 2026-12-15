"""Health Sciences Parkade on East Mall, exterior only.

Both side runs use the elevations of HRDEM roof profiles. The opening at
the north adjoins the party wall of FBIC, which belongs to HealthMall.
See Documentation/Research/EastEngineering_Parkade.md.
"""
from math import atan2, ceil, pi

from mathutils import Matrix, Vector

from EastEngineering_Facades import Exterior, Face, edge


MODULE = 'HealthParkade'
UID = 'VBL10357'
VIEWS = ('HealthEast','HealthNorth','HealthSouth')
CAST = 'Architecture/concrete_wall_007_base.jpg'
SCANS = {
    'PARH | Portland cement': (CAST,[1.483,1.46,1.391]),
    'PARH | Older panel': (CAST,[1.338,1.304,1.213]),
    'PARH | Rain line': (CAST,[.826,.769,.654]),
    'PARH | Runoff': (CAST,[.431,.408,.365]),
    'PARH | Pavement': (CAST,[1.231,1.186,1.134]),
    'PARH | Parking deck': (CAST,[.751,.759,.755]),
}
# UBCV PARH boundary in the parent Garden frame. Four offset corners,
# two recessed middle stairs and the setback against FBIC at the north.
P = [(197.9312,-540.5891),(197.9286,-532.9921),(193.7481,-533.0027),
     (193.7481,-535.5221),(137.1768,-535.4481),(137.1768,-532.8419),
     (133.0393,-532.8750),(133.0460,-540.4222),(131.8752,-540.4156),
     (131.8782,-550.8500),(131.2183,-550.8487),(131.2304,-584.1459),
     (132.6268,-584.1492),(132.6291,-588.7138),(131.4343,-588.7070),
     (131.4355,-619.5704),(131.9493,-619.5702),(131.9489,-631.3081),
     (131.5167,-631.3047),(131.5406,-632.9936),(133.4986,-632.9893),
     (133.4988,-639.9887),(137.1062,-639.9926),(137.1058,-637.5587),
     (190.2987,-637.3979),(190.2945,-639.3952),(197.5560,-639.3946),
     (197.5609,-634.5006),(195.5959,-634.4887),(195.6003,-632.6733),
     (199.2758,-632.6716),(199.2775,-619.4929),(200.2979,-619.4782),
     (200.1394,-588.5990),(198.5765,-588.5991),(198.5696,-584.1564),
     (200.1457,-584.1585),(200.0124,-553.5258),(198.9684,-553.5080),
     (198.9570,-540.5909)]


def build(scene):
    e = Exterior(scene,'Health Sciences Parkade',MODULE,UID,'PARH',
                 'UBCV PARH, HRDEM 1 m, FBIC A002, EXO 2023 and 2024 Google Street View',SCANS)
    cast,old,damp,soot,walk,deck = e.scans
    iron = e.paint('Black bronze',(.048,.042,.039),.429,.519)
    angle = e.paint('Louvre edge',(.191,.177,.154),.417,.637)
    patina = e.paint('Rain-darkened aluminium',(.091,.086,.074),.509,.508)
    shadow = e.paint('Soffit shade',(.012,.015,.017),.861,.013)
    line = e.paint('Traffic line',(.721,.702,.633),.651,.103)
    yellow = e.paint('Safety yellow',(.711,.397,.029),.692,.144)
    blue = e.paint('Parking blue',(.015,.121,.338),.373,.296)
    roof = e.form('Ramp paving and edge walls',True)
    edges = e.form('Panels and exposed beams')
    recess = e.form('Shadow recesses')
    rain = e.form('Washed joints')
    blades = e.form('Black bronze louvres')
    bands = e.form('Louvre frames')
    canopy = e.form('Glazed awnings')
    stripes = e.form('Parking lines and wheel stops')
    poles = e.form('Roof lamps')
    planters = e.form('Cast planting beds',True)
    foliage = e.form('Planting and ground cover')
    street = e.form('Loading and walk details')
    rng = e.rng

    # Three long ramp planes fall in opposite directions. Flat aprons
    # across either end join the high portions of each ramp.
    lanes = ((131.937,148.722,105.242,102.335),
             (148.722,182.524,102.338,105.242),
             (182.524,199.061,105.243,102.337))
    y0,y1 = -617.772,-554.946
    def ramp(x0,x1,a,b,z0,z1):
        q = [(x0,a,z0),(x1,a,z0),(x1,b,z1),(x0,b,z1)]
        lower = [(x,y,h-.23) for x,y,h in q]
        roof.add(lower+q,[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),
                          (2,3,7,6),(3,0,4,7)],deck)
        if a < -636.:
            return
        e.prism([(x0+.831,a+.012),(x1-.781,a+.012),
                 (x1-.781,b-.012),(x0+.831,b-.012)],92.302,min(z0,z1)-.223,shadow)
        for i in range(4):
            j = (i+1)%4
            roof.add([(q[i][0],q[i][1],min(z0,z1)-.241),
                      (q[j][0],q[j][1],min(z0,z1)-.241),lower[j],lower[i]],[(0,1,2,3)],soot)
    for x0,x1,a,b in lanes:
        ramp(x0,x1,y0,y1,a,b)
    ramp(132.202,198.617,y1,-535.559,105.264,105.264)
    ramp(132.167,199.192,-632.739,y0,105.284,105.284)
    ramp(137.174,190.205,-637.384,-632.739,105.287,105.287)
    # Reserve a dark set-back at the two exterior vehicle mouths.
    for j in range(3):
        x0,x1 = ((137.127,145.542),(160.246,171.716),(185.041,190.287))[j]
        e.body.box(((x0+x1)/2,-637.236,97.831),(x1-x0,.397,3.413),shadow)
    # Project the lower vehicle bay backing behind the visible jambs.
    for i,(x0,x1) in enumerate(((145.546,160.229),(171.736,185.042))):
        e.body.box(((x0+x1)/2,-636.33,97.817),(x1-x0,.221,3.868),shadow)
    # North and south barriers and the short split-level cross returns.
    for x0,x1,y in ((137.18,193.702,-535.499),(137.107,190.291,-637.427),
                    (148.739,182.51,y0),(131.972,148.69,y1),(182.591,198.949,y1)):
        width = x1-x0
        n = ceil(width/7.743)
        for i in range(n):
            x = x0+(i+.5)*width/n
            roof.box((x,y,105.756),(width/n-.018,.236,1.117),cast if i%4 else old)
            edges.box((x,y,106.314),(width/n,.275,.102),damp)
    for x in (148.723,182.524):
        for j in range(12):
            a,b = y0+(y1-y0)*j/12,y0+(y1-y0)*(j+1)/12
            z0 = 105.276-2.9*min(j,12-j)/12
            z1 = 105.276-2.9*min(j+1,11-j)/12
            e.span(roof,(x,a,z0+.454),(x,b,z1+.454),.214,1.089,old)
        for y in (y0,y1):
            poles.box((x,y,105.761),(.344,.346,1.185),cast)
    # Pavement paint aligns with the local deck normal on each strip.
    slots = []
    for x0,x1,a,b in lanes:
        slope = (b-a)/(y1-y0)
        rot = Matrix.Rotation(atan2(b-a,y1-y0),3,'X')
        rows = 4 if x1-x0>20. else 2
        for r in range(rows):
            s = 1 if r%2==0 else -1
            x = x0+(r//2)*(x1-x0)*.5+.5*(x1-x0)*2/rows*(1-s)*.5
            if s<0:
                x += (x1-x0)/rows
            x += s*2.731
            for j in range(25):
                y = y0+.558+j*2.567
                h = a+(y-y0)*slope
                stripes.box((x,y,h+.013),(5.18,.089,.023),line,rot)
                if j==24:
                    continue
                p = Vector((x,y+1.2835,h+.027+slope*1.2835))
                stripes.box(p+Vector((-s*1.813,0.,.053)),(.167,1.621,.113),cast,rot)
                slots.append((p,rot,s))
            e.stats.setdefault('stalls',0)
            e.stats['stalls'] += 24
    for y,sign in ((-539.036,1),(-633.411,-1)):
        for j in range(21):
            x = 140.132+j*2.528
            stripes.box((x,y,105.306),(.087,5.066,.021),line)
            if j:
                stripes.box((x-1.264,y+sign*1.791,105.352),(1.634,.178,.118),cast)
        e.stats['stalls'] += 20
    for x,y in ((145.746,-538.714),(165.224,-538.713),(186.552,-538.724),
                (145.726,-634.43),(165.381,-634.423),(185.216,-634.417)):
        poles.stem((x,y,105.22),(x,y,105.778),.147,.135,cast,12)
        poles.stem((x,y,105.721),(x,y,109.128),.052,.044,e.zinc,12)
        poles.box((x,y,109.153),(.728,.387,.132),iron)
        poles.box((x,y,109.084),(.648,.343,.042),e.opal)

    # The long elevations are almost entirely screened. Streaks start
    # below movement joints in the pale concrete. Individual blade edges
    # remain visible obliquely from either sidewalk.
    def stains(f,u,h,d):
        for j in range(4):
            x = u+rng.uniform(-.137,.137)
            drop = rng.uniform(.073,.667)
            f.put(rain,x,d,h-.5*drop,.009+j*.006,.005,drop,damp if j else soot)
    def bank(i,n):
        f,L = edge(P,i)
        pitch = L/n
        for j in range(n):
            u = (j+.5)*pitch
            xy = f.point(u,0.,0.)
            z = e.ground(*xy.xy)
            f.put(edges,u,-.04,105.946,pitch-.016,.438,.994,old if j%4 else cast)
            f.put(edges,u,-.04,96.887,pitch-.016,.448,.985,cast)
            f.put(recess,u,-.336,101.408,pitch,.143,8.361,shadow)
            f.put(recess,u,-.641,(96.491+z)/2,pitch,.119,max(.186,96.661-z),shadow)
            f.put(bands,u-pitch/2,.06,101.396,.097,.17,8.179,angle)
            f.put(edges,u-pitch/2,-.313,(96.459+z)/2,.361,.56,max(.284,96.537-z),old)
            f.put(bands,u,.138,105.437,pitch,.152,.088,iron)
            for k in range(59):
                h = 97.393+k*.137
                f.put(blades,u,.018,h,pitch-.061,.217,.089,iron)
                f.put(blades,u,.117,h+.034,pitch-.054,.055,.015,angle)
            if i in (30,32,36,38):
                for m in range(ceil(pitch/.123)):
                    x = u-pitch*.5+.079+.123*m
                    f.put(bands,x,.159,101.391,.024 if m%8==0 else .009,.027,8.041,angle)
            stains(f,u-pitch/2,106.404,.181)
            stains(f,u+pitch*.434,97.334,.186)
            e.box('Facade guard',f.point(u,-.089,(z+106.21)*.5),
                  (pitch,.39,106.37-z),f.R)
        for u in (0.,L):
            f.put(bands,u,.054,101.396,.111,.185,8.103,angle)
        f.put(edges,L/2,.057,106.427,L+.119,.346,.081,damp)
        e.stats['screen_sections'] = e.stats.get('screen_sections',0)+n
    for i,n in ((8,2),(10,6),(14,6),(16,2),(18,1),(30,2),(32,6),(36,6),(38,2)):
        bank(i,n)
    # Glazing is set back between deep fins. The centre recesses on the
    # long facades retain the gaps in the planting bed and their canopies.
    def core(i,anchor,ratio=0.):
        f,L = edge(P,i)
        ref,x,y = anchor
        u = (Vector((x,y,0.))-f.origin).dot(f.R @ Vector((1.,0.,0.)))
        w = min(L-.635,4.013)
        u = min(max(u,.341+w*.5),L-.341-w*.5)
        p = f.point(u,0.,0.)
        z = e.ground(*p.xy)
        high = 108.142 if ref in (105,668,574,575) else 107.614
        if i!=28:
            f.put(e.body,L/2,-1.156,(high+92.42)/2,L,2.304,high-92.42,old)
        for sign in (-1,1):
            v = u+sign*(w+.35)/2
            f.put(edges,v,.145,(high+z)*.5,.369,.763,high-z+.129,cast)
            for j in range(4):
                f.put(rain,v,.534,z+2.641+j*2.749,.371,.018,.024,damp)
        f.put(edges,u,.186,high-.436,w+.341,.609,.886,cast)
        e.window(f,u-w*.5,u+w*.5,z+2.891,high-1.019,5,4,.15,iron,True)
        e.grille(f,u,high-1.02,w-.016,.412,5,.196)
        e.door(ref,p.x,p.y,atan2(f.R[1][0],f.R[0][0]),1,iron)
        for s in (-1,1):
            a,b = sorted((u+s*.648,u+s*(w*.5-.053)))
            if b-a>.089:
                e.window(f,a,b,z+.146,z+2.55,1,d=.153,mat=iron,clear=True)
        if ratio>0:
            for j in range(5):
                v = u-w*.5+w*(j+.5)/5
                e.span(canopy,f.point(v,.201,z+4.034),f.point(v,1.693,z+3.173),w/5-.041,.071,e.glass[2])
            for j in range(6):
                v = u-w*.5+w*j/5
                e.span(canopy,f.point(v,.189,z+4.052),f.point(v,1.73,z+3.138),.084,.103,iron)
            f.put(canopy,u,1.736,z+3.115,w+.198,.177,.145,iron)
        f.put(e.signs,u,.23,z+2.739,w,.079,.332,e.navy)
        e.letters(f,'HEALTH SCIENCES',u,.286,z+2.739,min(1.911,w*.83))
    core(6,(574,133.218,-536.194))
    core(12,(667,132.628,-586.191),1.)
    core(20,(575,133.499,-634.771))
    core(34,(669,197.494,-584.949),1.)
    core(0,(668,196.103,-536.807))
    # Southeast accessible recess. At grade a 1.8 m slot separates
    # the elevator core from the southern louvre bank.
    e.prism(P[24:29]+[(190.29,-634.486)],92.323,109.392,old)
    e.prism([P[28],P[29],(193.422,-632.673),(193.422,-634.496)],92.47,109.388,cast)
    e.door(105,195.601,-633.447,pi/2,1,iron)
    access,L = edge(P,25)
    e.window(access,.407,4.73,96.231,108.538,5,5,.11,iron,True)
    access.put(e.signs,5.851,.136,99.647,1.81,.127,1.973,blue)
    e.letters(access,'P',5.851,.221,99.737,.922)
    access.put(e.signs,5.859,.137,98.241,2.386,.122,.513,e.navy)
    e.letters(access,'2250',5.859,.217,98.238,.964)
    for i in (3,23):
        f,L = edge(P,i)
        n = 8
        for j in range(n):
            step = L/n
            u = (j+.5)*step
            for h in (99.009,102.089,105.164):
                f.put(edges,u,-.042,h,step-.018,.384,1.137,old if (j+i)%3 else cast)
                f.put(edges,u,-.737,h-.346,step,.991,.232,damp)
                f.put(rain,u,.147,h+.416,step,.014,.016,damp)
                if h<104:
                    f.put(recess,u,-.817,h+1.511,step,.176,2.153,shadow)
                stains(f,u-step/2+.164,h+.487,.151)
            if i==3 or j not in (2,6):
                f.put(edges,u-step/2,-.231,100.296,.474,.574,11.597,cast)
    # Entry and exit signage. Only the exterior approach and the shallow
    # mouth of each opening are modeled. No drivable levels are provided.
    for idx,x,y,label in ((800,178.101,-637.427,'ENTRY'),(1042,153.241,-637.501,'EXIT')):
        e.stats['doors'][str(idx)] = [x,y,e.ground(x,y)]
        f = Face(x,y,0.)
        f.put(e.signs,0.,.384,99.046,5.246,.174,.826,blue)
        e.letters(f,label,0.,.481,99.059,1.498)
        f.put(street,0.,.634,98.498,4.981,.099,.106,yellow)
        for j in range(9):
            f.put(street,-2.331+j*.576,.694,98.498,.267,.035,.11,iron)
        for j in (-1,1):
            f.put(street,j*2.33,.628,98.79,.024,.038,.582,iron)
            p = f.point(j*5.644,.868,0.)
            z = e.ground(*p.xy)
            street.stem((p.x,p.y,z-.073),(p.x,p.y,z+1.051),.091,.087,yellow,12)
            e.box('Driveway post',(p.x,p.y,z+.525),(.167,.167,1.093))

    # Raised beds along the two public walks. Leave the six surveyed
    # approaches open and leave the tree trunks to the campus inventory.
    ivy = e.paint('Ivy',(.031,.071,.017),.762,.042)
    young = e.paint('New ivy',(.102,.157,.029),.788,.027)
    for x,s in ((126.572,1.),(204.929,-1.)):
        for a,b in ((-627.115,-588.816),(-584.01,-540.839)):
            n = ceil((b-a)/2.064)
            for j in range(n):
                y0a,y1a = a+(b-a)*j/n,a+(b-a)*(j+1)/n
                h0,h1 = e.ground(x,y0a),e.ground(x,y1a)
                e.span(planters,(x,y0a,h0+.204),(x,y1a,h1+.204),.238,.669,old)
                e.span(edges,(x,y0a,h0+.531),(x,y1a,h1+.531),.281,.051,damp)
                e.span(edges,(x+1.642*s,y0a,h0+.217),(x+1.642*s,y1a,h1+.217),3.178,.423,soot)
                for k in range(6):
                    y = rng.uniform(y0a,y1a)
                    u = x+s*rng.uniform(.124,1.68)
                    z = h0+(h1-h0)*(y-y0a)/(y1a-y0a)+.432
                    p,q = Vector((u,y,z)),Vector((u-.462*s,y+.116,z+rng.uniform(.177,.44)))
                    foliage.stem(p,q,.014,.007,damp,6)
                    for m in range(10):
                        origin = p.lerp(q,m*.109)
                        R = Matrix.Rotation(2.4*m+k,3,'Z')
                        v = R @ Vector((rng.uniform(.131,.238),0.,rng.uniform(-.143,.11)))
                        w = R @ Vector((0.,rng.uniform(.055,.113),.031))
                        foliage.add([origin,origin+v*.43-w,origin+v,origin+v*.47+w],
                                    [(0,1,2),(0,2,3)],young if m>=8 and k%3 else ivy)
            for y in (a,b):
                h = e.ground(x,y)
                planters.box((x+1.814*s,y,h+.24),(3.627,.258,.637),cast)
    e.pavement(123.651,126.394,-634.05,-532.906,walk)
    e.pavement(126.405,132.463,-588.542,-584.257,walk)
    e.pavement(126.405,133.014,-540.224,-533.116,walk)
    e.pavement(126.405,133.282,-637.025,-633.122,walk)
    e.pavement(198.77,205.103,-588.434,-584.197,walk)
    e.pavement(198.006,205.103,-540.447,-533.18,walk)
    e.pavement(195.759,205.103,-634.39,-632.773,walk)
    e.pavement(160.41,171.606,-641.399,-637.686,walk)
    e.pavement(185.154,190.218,-641.328,-637.555,walk)
    # A few unbranded parked cars give the open top deck scale. Each
    # body is lofted through several chamfered cross sections.
    cars = e.form('Roof vehicles')
    paint = [e.paint('Enamel '+str(i),rgb,.249,.516) for i,rgb in enumerate((
        (.41,.43,.447),(.51,.505,.492),(.114,.148,.184),(.207,.031,.025),
        (.038,.049,.072),(.053,.086,.148),(.155,.152,.142)))]
    glass = e.paint('Tinted auto glass',(.025,.041,.056),.167,.594)
    red = e.paint('Rear lenses',(.324,.026,.015),.304,.34)
    for slot,rot,s in rng.sample(slots,31):
        c = rng.choice(paint)
        length,width,height = rng.uniform(.89,1.06),rng.uniform(.94,1.031),rng.uniform(.94,1.111)
        r = rot @ Matrix.Rotation((pi if s<0. else 0.)+rng.uniform(-.036,.036),3,'Z')
        def pos(x,y,z):
            return slot+r @ Vector((length*x,width*y,height*z))
        for seq,material in (
                (((-2.213,.671,.296,.698),(-2.042,.871,.223,.849),(-1.462,.928,.217,.91),
                  (1.138,.926,.212,.897),(2.031,.878,.213,.75),(2.207,.693,.277,.62)),c),
                (((-1.704,.806,.841,.866),(-.913,.807,.873,1.431),(-.646,.79,.885,1.476),
                  (.453,.79,.872,1.446),(1.314,.837,.858,.901)),glass)):
            pts = []
            for x,w,z0,z1 in seq:
                pts.extend(pos(x,y,h) for y,h in ((-.946*w,z0),(.946*w,z0),(w,z0+.18*(z1-z0)),
                           (.847*w,z1-.067*(z1-z0)),(.712*w,z1),(-.712*w,z1),(-.847*w,z1-.067*(z1-z0)),(-w,z0+.18*(z1-z0))))
            faces = [(i*8+j,i*8+(j+1)%8,i*8+8+(j+1)%8,i*8+8+j)
                     for i in range(len(seq)-1) for j in range(8)]
            faces.extend((tuple(reversed(range(8))),tuple(range(len(pts)-8,len(pts)))))
            cars.add(pts,faces,material)
        cars.box(pos(-.186,0.,1.46),(1.231*length,1.154*width,.065),c,r)
        for k in (-1.,1.):
            cars.box(pos(-2.105,k*.593,.565),(.225,.371,.143),red,r)
            cars.box(pos(2.117,k*.572,.52),(.195,.435,.134),e.opal,r)
            cars.box(pos(-.286,k*.691,1.147),(.097,.068,.579),c,r)
            for x in (-1.376,1.371):
                cars.stem(pos(x,k*.725,.319),pos(x,k*.966,.319),.32*height,.32*height,e.black,12)
                cars.stem(pos(x,k*.966,.319),pos(x,k*.986,.319),.213,.203,e.alloy,12)

    return e.finish((
        (VIEWS[0],205.593,-594.35,(199.619,-582.345,99.118),19.961),
        (VIEWS[1],120.142,-544.416,(132.866,-536.362,98.122),22.537),
        (VIEWS[2],178.025,-658.611,(175.266,-637.442,100.884),22.771)))
