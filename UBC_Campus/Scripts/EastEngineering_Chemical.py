"""Chemical & Biological Engineering, CERC and the north Digital Design Studio.

Exterior at 2360 East Mall, including the second detached GIS polygon in
the service yard. See Documentation/Research/EastEngineering_Chemical.md.
"""
from math import ceil, pi
from mathutils import Matrix, Vector

from EastEngineering_Facades import Exterior, Face, edge


MODULE = 'ChemicalMall'
UID = 'VBL10062'
VIEWS = ('ChemicalWest','ChemicalNorth','ChemicalSouth')
CAST = 'Architecture/concrete_wall_007_base.jpg'
SCANS = {
    'CHBE | Salt face': (CAST,[2.019,2.118,2.314]),
    'CHBE | Plinth': (CAST,[1.212,1.169,1.114]),
    'CHBE | Band': (CAST,[1.518,1.542,1.562]),
    'CHBE | Manganese': (CAST,[.587,.609,.666]),
    'CHBE | Oyster brick': (CAST,[.724,.735,.796]),
    'CHBE | Grey brick': (CAST,[.662,.676,.739]),
    'CHBE | Slate brick': (CAST,[.491,.504,.562]),
}
P = [(198.7132,-713.1350),(198.7077,-707.4409),(202.8785,-707.4376),
     (202.8464,-671.0718),(181.1426,-671.0918),(181.1094,-707.6294),
     (185.8621,-707.5971),(185.8682,-713.3021),(151.0417,-713.3339),
     (151.0365,-707.3477),(155.4833,-707.3428),(155.4505,-671.0933),
     (130.4948,-671.1159),(130.5276,-707.3439),(137.6857,-707.3649),
     (137.6978,-707.5571),(137.6671,-713.5513),(144.2300,-713.5457),
     (144.2321,-716.2106),(138.7228,-716.2158),(138.7402,-734.9170),
     (197.5265,-734.8632),(197.5090,-716.2027),(191.7076,-716.2077),
     (191.7048,-713.1415)]
SHED = [(173.3536,-686.9719),(173.2603,-678.2479),
        (161.9151,-678.3699),(162.0083,-687.0939)]


def build(scene):
    e = Exterior(scene,'Chemical and Biological Engineering',MODULE,UID,'CHBE',
                 'UBCV 10062 and VSBL10288, HRDEM 1 m, UBC DP23010, Formosis and UBCPT',SCANS)
    white,cast,band,dark,pale,grey,soot = e.scans
    zinc,steel = e.zinc,e.steel
    mortar = e.paint('Warm mortar',(.294,.283,.274),.833,.019)
    ceramic = e.paint('Silver spandrel',(.332,.371,.392),.423,.318)
    pearl = e.paint('Light composite',(.664,.686,.693),.403,.341)
    darkglass = e.paint('Opaque glass',(.048,.096,.126),.276,.396)
    satin = e.paint('Prefinished aluminium',(.129,.156,.176),.411,.509)
    honey = e.paint('Amber timber',(.367,.198,.076),.679,.079)
    membrane = e.paint('Roofing felt',(.104,.105,.099),.84,.035)
    frames,flash = e.frames,e.flash
    brick = e.form('Running bond')
    blades = e.form('Projecting sunshades')
    fins = e.form('Digital studio fins')
    walls = e.form('Laboratory piers and soffits')
    roof = e.form('Roofs and skylights')
    risers = e.form('External service stacks')
    plant = e.form('Roof plant and ductwork')
    steelwork = e.form('Covered entrances')
    approach = e.form('Racks and exterior furniture')
    rng = e.rng
    low = 95.574

    # The south exit cuts into the lower floor. The remainder of the high
    # lecture and research wing continues across this opening.
    exit_x = 168.42
    e.prism([P[19],(138.739,-734.917),(158.714,-734.899),(158.72,-730.695),
             (177.917,-730.682),(177.923,-734.882)]+P[21:23],low,100.653,dark)
    e.prism(P[19:23],100.641,122.384,dark)
    e.prism([P[16],P[8],P[9],P[14],P[15]],low,125.132,white)
    e.prism(P[6:8]+[P[24],P[0],P[1]],low,125.13,white)
    e.prism([P[17],P[18],P[23],P[24]],low,121.995,darkglass)
    e.prism(P[9:15],low,105.216,white)
    # The upper east exterior is a freestanding screen with open cutouts.
    e.prism(P[1:7],low,100.687,white)
    e.prism([(181.116,-707.603),(196.763,-707.577),(196.727,-677.024),
             (181.138,-677.045)],100.65,105.214,white)
    e.prism(SHED,low,102.374,cast)
    # DP23010 A011 and A300. The main addition closes the southern end of
    # the court, leaving the detached north storage building and drive.
    digital = [P[7],(185.866,-707.615),(181.109,-707.626),(181.133,-697.412),
               (155.473,-697.434),P[10],P[9],P[8]]
    e.prism(digital,low,107.138,satin)

    def ashlar(f,L,holes,lo=96.656,hi=122.38):
        # A physical mortar backing set forward of the windows. Individual
        # faces are clipped at the reveals and have independent tone and depth.
        e.stats.setdefault('brick_faces',0)
        rows = round((hi-lo)/.084)
        pitch = (hi-lo)/rows
        step = .274
        for j in range(rows):
            z = lo+j*pitch
            intervals = [(0.,L)]
            for a,b,z0,z1 in holes:
                if z+pitch<=z0 or z>=z1:
                    continue
                spans = []
                for c,d in intervals:
                    if c<a:
                        spans.append((c,min(a,d)))
                    if d>b:
                        spans.append((max(c,b),d))
                intervals = spans
            for a,b in intervals:
                if b-a<.019:
                    continue
                pts = [f.point(x,.117,h) for x,h in ((a,z),(b,z),(b,z+pitch),(a,z+pitch))]
                brick.add(pts,[(0,1,2,3)],mortar)
                u = (int(a/step)-1+(j%2)*.5)*step
                while u<b:
                    c,d = max(a,u+.004),min(b,u+step-.004)
                    u += step
                    if d-c<.017:
                        continue
                    depth = rng.uniform(.122,.127)
                    brick.add([f.point(x,depth,h) for x,h in ((c,z+.004),(d,z+.004),
                               (d,z+pitch-.004),(c,z+pitch-.004))],[(0,1,2,3)],
                              rng.choice((dark,grey,grey,grey,pale,soot,grey,pale)))
                    e.stats['brick_faces'] += 1
        f.put(walls,L/2,.038,96.366,L,.193,.596,cast)
        f.put(flash,L/2,.084,hi+.016,L+.171,.293,.099,satin)
        for a,b,z0,z1 in holes:
            for u in (a,b):
                f.put(flash,u,.058,(z0+z1)/2,.038,.152,z1-z0+.043,satin)
            f.put(flash,(a+b)/2,.072,z1,b-a,.163,.049,satin)

    # Six visible levels, including the higher auditorium base. Side
    # windows have opening lights either side of two broad fixed panes.
    def punched(f,a,b,z):
        e.window(f,a,b,z,z+1.993,(a+.684,(a+b)/2,b-.684),d=.038)
        for c in (a+.319,b-.319):
            f.put(flash,c,.105,z+1.481,.623,.03,.026,e.alloy)
        return a-.044,b+.044,z-.074,z+2.049

    def solar(f,a,b,lo,n):
        # Glass shadow boxes and three folded horizontal shades per floor.
        for j in range(n):
            z = lo+j*4.117
            e.window(f,a,b,z,z+2.18,2,2,d=.042)
            if j<n-1:
                f.put(frames,(a+b)/2,.052,z+3.126,b-a,.074,1.864,ceramic)
                for dz in (2.261,3.117,3.984):
                    f.put(blades,(a+b)/2,.339,z+dz,b-a+.039,.604,.073,satin)
                    f.put(blades,(a+b)/2,.637,z+dz+.007,b-a+.053,.044,.073,e.alloy)
                f.put(blades,(a+b)/2,.117,z+3.076,.025,.091,1.778,satin)
        return a-.049,b+.049,lo-.092,lo+(n-1)*4.117+2.248

    for i in (19,21):
        f,L = edge(P,i)
        holes = []
        for j in range(5):
            z = 101.894+j*4.117
            holes.append(punched(f,2.098,8.344,z))
            if j<2:
                holes.append(punched(f,L-6.522,L-1.338,z))
        holes.append(solar(f,L-6.522,L-1.338,110.128,3))
        ashlar(f,L,holes)
    # South facade, central deeply recessed double exit and upper shading.
    south,L = edge(P,20)
    holes = [(19.942,39.217,96.246,100.662)]
    for x in (159.817,163.686,173.126,176.991):
        z = e.ground(x,-733.643)
        walls.stem((x,-733.643,z-.163),(x,-733.643,100.694),.293,.293,cast,20)
        e.box('Undercroft column',(x,-733.643,(100.69+z)/2),(.535,.535,100.69-z))
    for j in range(12):
        a = .811+j*(L-1.633)/12
        b = a+(L-1.633)/12-.707
        holes.append(solar(south,a,b,110.128,3))
        for z in (101.894,106.011):
            holes.append(punched(south,a,b,z))
    ashlar(south,L,holes)
    north = Face(197.509,-716.2027,pi)
    holes = [(5.696,53.341,96.282,121.988)]
    for j in range(5):
        for a,b in ((.843,5.338),(53.682,58.176)):
            holes.append(punched(north,a,b,101.894+j*4.117))
    ashlar(north,58.782,holes)
    rear = Face(185.861,-713.303,pi)
    for i in range(5):
        z = 101.894+i*4.117
        for j in range(5):
            a = .784+j*6.87
            punched(rear,a,a+5.792,z)
    # The glazed escape stair and banks of three exposed exhaust pipes
    # sit on the north edge of each flanking tower.
    for side in (-1,1):
        x0,x1 = ((137.686,151.042) if side<0 else (185.865,198.709))
        y = -707.331 if side<0 else -707.397
        f = Face(x1,y,pi)
        L = x1-x0
        u = L-2.686 if side<0 else 2.686
        b = 1.617 if side<0 else L-1.617
        mid = 4.053 if side<0 else L-4.053
        e.window(f,u-2.383,u+2.383,105.318,124.936,2,10,.164,steel,True)
        e.window(f,mid-.921,mid+.921,105.353,122.643,1,9,.178,steel)
        f.put(risers,b,.17,116.204,3.019,.568,21.912,steel)
        for j in (-1,0,1):
            c = b+j*.889
            risers.stem(f.point(c,.668,105.221),f.point(c,.668,126.733),.318,.318,e.alloy,14)
            risers.stem(f.point(c,.668,126.703),f.point(c,.668,127.098),.319,.406,zinc,14)
            risers.stem(f.point(c,.668,127.092),f.point(c,.668,127.112),.348,.348,e.black,14)
        for j in range(6):
            f.put(risers,b,.751,105.647+j*4.124,3.136,.741,.109,satin)
        for s in (-1,1):
            f.put(risers,b+s*1.541,.462,116.113,.129,1.221,21.724,pearl)
        f = Face(x0 if side<0 else x1,y if side<0 else -713.137,side*pi/2)
        for i in range(52):
            f.put(walls,2.921,.041,96.825+i*.544,5.833,.117,.529,pearl)
        e.window(f,.108 if side<0 else 4.498,1.351 if side<0 else 5.728,
                 96.667,124.937,1,14,.173,steel,True)
        f.put(flash,2.926,.09,125.091,6.049,.318,.193,e.alloy)

    # Low west laboratories. The northernmost 24.7 m also contain CERC.
    def light_wall(i,n,skip=(),screen=False):
        f,L = edge(P,i)
        h = 105.313 if i not in (2,3) else 105.271
        pitch = L/n
        f.put(flash,L/2,.082,h,L+.121,.283,.123,e.alloy)
        f.put(walls,L/2,.043,96.434,L,.184,.351,cast)
        f.put(walls,L/2,.025,104.79,L,.343,1.06,white)
        f.put(walls,L/2,.026,101.282,L,.348,1.967,white)
        for j in range(n):
            a = pitch*j
            b = a+pitch
            left,right = a+.613,b-.576
            if j not in skip:
                e.window(f,left,right,97.526,99.693,3,d=.079,mat=e.alloy)
            if not screen:
                e.window(f,left,right,102.007,104.241,3,d=.086,mat=e.alloy)
            f.put(walls,a,.041,102.814,1.172 if j else .637,.354,4.957,white)
            if screen:
                f.put(walls,a+.085,-.16,103.115,.091,.344,2.273,satin)
                if j%2:
                    e.span(risers,f.point(left,-.362,101.986),f.point(right,-.362,104.206),.107,.134,satin)
            if j%2:
                f.put(flash,a,.232,100.754,.23,.163,.129,e.opal)
            if j in skip:
                e.grille(f,left+.322,100.062,.722,.429,6,.067)
        f.put(walls,L-.263,.021,102.876,.638,.369,4.889,white)

    light_wall(12,5,(1,))
    light_wall(11,4,(0,))
    light_wall(2,5,(),True)
    light_wall(3,3,(2,),True)
    for i in (4,10):
        f,L = edge(P,i)
        for u in (2.609,7.498,14.813,22.126):
            e.grille(f,u,99.645,2.145,.924,12)
            e.window(f,u-1.336,u+1.326,102.169,104.264,3,d=.086,mat=e.alloy)
        f.put(flash,L/2,.046,105.276,L,.315,.124,zinc)
    e.door(944,182.927,-671.093,pi,colour=pearl,glass=False)
    e.door(945,153.485,-671.091,pi,colour=pearl,glass=False)
    e.door(235,130.509,-681.311,-pi/2,colour=e.alloy)
    e.door(173,exit_x,-730.685,0.,2)
    for s in (-1,1):
        south0 = Face(exit_x,-730.69,0.)
        e.window(south0,min(1.175*s,3.847*s),max(1.175*s,3.847*s),
                 96.574,99.874,2,d=.107,clear=True)
    # Paired entrance at the jamb of the tower and the atrium. Deep
    # canopy with narrow cantilever beams above both exterior approaches.
    for idx,x,y,a,over in ((438,144.23,-714.783,-pi/2,9.937),
                           (403,191.709,-714.86,pi/2,8.196)):
        f,z = e.door(idx,x,y,a,2)
        e.window(f,-1.146,1.144,z+2.491,z+3.662,2,d=.085,clear=True)
        e.window(f,-1.137,1.131,z+4.134,121.862,2,10,d=.095,clear=True)
        f.put(steelwork,0.,over/2,100.358,2.466,over,.143,steel)
        e.box('Canopy',f.point(0.,over/2,100.358),(2.398,over,.148),f.R)
        for u in (-1.213,1.213):
            f.put(steelwork,u,over/2,100.293,.141,over+.121,.266,satin)
        for j in range(10):
            d = (j+.5)*over/10
            f.put(steelwork,.0,d,100.244,2.326,.096,.161,satin)
            if j%3==0:
                f.put(steelwork,.0,d,100.147,.481,.087,.044,e.opal)
        f.put(e.signs,0.,over+.061,100.189,2.487,.084,.377,e.navy)
        e.letters(f,'2360',0.,over+.117,100.182,.58)
        f.put(e.signs,-1.103,.244,z+1.412,.226,.114,.312,e.navy)
    # Studio elevation on the north end of the extension. Local datum
    # follows the TIN at the court instead of assuming the older survey.
    f = Face(181.133,-697.427,pi)
    width = 25.66
    f.put(walls,width/2,.031,98.01,width,.16,3.621,ceramic)
    f.put(fins,width/2,.392,99.626,width+.142,.913,.114,steel)
    for a,b in ((6.86,10.383),(23.19,24.811)):
        e.window(f,a,b,99.716,107.082,2,3,.164,satin)
    for j in range(86):
        u = (j+.5)*width/86
        if not (6.836<u<10.418 or 23.151<u<24.868):
            f.put(fins,u,.246,103.394,.051,.518,7.456,ceramic)
            f.put(fins,u+.027,.489,103.393,.087,.059,7.435,e.alloy)
        if not 9.774<u<17.889:
            f.put(fins,u,.135,98.038,.046,.098,3.073,satin)
    f.put(flash,width/2,.179,107.156,width+.127,.517,.165,zinc)
    e.door('DDS',170.545,-697.412,pi,colour=steel)
    f.put(e.doors,12.756,.152,97.947,3.11,.102,3.179,steel)
    for j in range(17):
        f.put(flash,12.756,.213,96.516+j*.173,2.991,.069,.15,ceramic)
    e.grille(f,22.053,97.994,1.721,2.996,29,.206)
    roof.box((168.266,-702.312,107.621),(24.089,5.465,1.05),ceramic)
    roof.box((168.266,-702.312,108.181),(24.147,5.541,.126),zinc)
    # Central store remains freestanding. Keep both driveway gaps.
    for i in range(4):
        f,L = edge(SHED,i)
        f.put(flash,L/2,.046,102.428,L+.129,.289,.144,pearl)
        if i!=1:
            e.grille(f,L/2,100.641,4.487,1.875,21)
    f = Face(173.263,-678.247,pi)
    for x in (3.194,7.859):
        f.put(walls,x,.058,98.347,4.145,.14,3.937,steel)
        for j in range(21):
            f.put(flash,x,.124,96.501+j*.18,4.036,.054,.162,satin)
    for x in (156.535,180.037):
        f = Face(x,-670.154,pi)
        h = e.ground(x,-670.154)
        approach.stem((x,-670.154,h-.067),(x,-670.154,h+1.161),.063,.063,zinc,10)
    # Roof texture, twin lines of four skylights and ancillary stacks.
    for x0,x1,y0,y1,h in ((138.777,197.473,-734.806,-716.242,122.405),
                           (130.604,155.398,-707.204,-671.213,105.241),
                           (181.249,196.665,-707.412,-677.156,105.237),
                           (137.817,150.947,-713.419,-707.462,125.188),
                           (185.976,198.615,-713.058,-707.688,125.172)):
        roof.box(((x0+x1)/2,(y0+y1)/2,h),(x1-x0,y1-y0,.076),membrane)
        for y in (y0,y1):
            roof.box(((x0+x1)/2,y,h+.099),(x1-x0,.147,.226),zinc)
        for x in (x0,x1):
            roof.box((x,(y0+y1)/2,h+.099),(.146,y1-y0,.224),zinc)
    for x in (134.129,146.761):
        for j in range(4):
            y = -675.976-j*7.724
            roof.box((x,y,105.557),(2.119,4.39,.628),e.alloy)
            roof.box((x,y,105.91),(1.929,4.214,.143),darkglass)
            for s in (-1,0,1):
                roof.box((x,y+2.024*s,105.994),(2.013,.063,.049),zinc)
    for x,y,h,w,d,z in ((141.92,-684.633,105.279,3.504,9.687,106.877),
                        (140.856,-702.393,105.283,5.247,5.332,107.857),
                        (163.658,-729.407,122.441,4.983,4.507,126.663),
                        (149.452,-721.523,122.437,10.221,5.014,124.76),
                        (186.134,-698.735,105.211,3.156,8.101,106.775)):
        plant.box((x,y,(z+h)/2),(w,d,z-h),e.alloy)
        plant.box((x,y,z+.077),(w+.191,d+.146,.177),zinc)
        e.grille(Face(x+w/2,y,pi/2),0.,(h+z)/2,d-.435,z-h-.477,17,.075)
        for j in range(ceil(w/.251)):
            plant.box((x-w/2+.251*j,y-d/2,(h+z)/2),(.042,.117,z-h),pearl)
    for j in range(3):
        x = 137.654+j*.863
        plant.stem((x,-700.223,106.633),(x,-681.292,106.633),.301,.301,zinc,12)
        for k in range(11):
            y = -699.674+k*1.743
            plant.stem((x,y-.022,106.633),(x,y+.022,106.633),.33,.33,e.alloy,12)

    # Route 6037 reaches the west recess and 3124 serves the east.
    e.pavement(128.552,144.161,-716.171,-713.603,cast)
    e.pavement(191.758,205.424,-716.145,-713.226,cast)
    e.pavement(164.374,172.336,-734.873,-730.753,band)
    e.pavement(138.773,197.489,-737.421,-734.937,cast)
    e.pavement(127.569,129.562,-713.589,-671.076,cast)
    e.pavement(130.471,155.413,-671.061,-668.969,cast)
    e.pavement(181.191,202.795,-671.022,-668.935,cast)
    # Bike parking shown on A011 outside both entrances and the south wall.
    for x,y,n in ((133.841,-708.113,5),(133.89,-712.736,5),
                  (137.341,-727.013,6),(199.421,-708.541,3)):
        for i in range(n):
            u,v = (x+.752*i,y) if n<6 else (x,y+.785*i)
            z = e.ground(u,v)
            a = Vector((u,v,z+.859))
            b = Vector((u,v+.607,z+.859))
            for p in (a,b):
                approach.stem(p-Vector((0.,0.,.891)),p,.031,.031,steel,10)
                approach.stem(p-Vector((0.,0.,.862)),p-Vector((0.,0.,.811)),.106,.106,zinc,10)
            approach.stem(a,b,.031,.031,steel,10)
        w,d = ((n-1)*.752+.131,.684) if n<6 else (.092,4.618)
        e.box('Bike loops',(x+(w-.131)/2,y+d/2,e.ground(x,y)+.411),(w,d,.887))
    for x,y in ((128.749,-698.827),(136.782,-715.222),(153.388,-736.623),(196.721,-714.193)):
        z = e.ground(x,y)
        approach.box((x,y,z+.026),(.573,.416,.021),steel)
        for j in range(11):
            approach.box((x-.252+j*.05,y,z+.041),(.022,.392,.017),zinc)
    return e.finish((
        (VIEWS[0],120.087,-714.638,(141.378,-715.084,102.667),20.913),
        (VIEWS[1],177.994,-665.543,(174.381,-697.353,105.619),26.541),
        (VIEWS[2],133.048,-749.284,(152.684,-734.861,107.17),20.425)))
