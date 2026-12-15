"""Doug Mitchell Thunderbird Sports Centre, 6066 Thunderbird Boulevard.

Exterior geometry only. The retained rink and arena have different roof
levels in the UBC structural inventory. Garden positions are metres.
"""
from math import ceil, sin, cos, pi
from mathutils import Vector
from RecreationStudies_Fabric import Site, Run, Form, scan_table

MODULE = 'ArenaMall'
VIEWS = ('ArenaNorth','ArenaGate')
SCANS = scan_table('THUN')


def build(scene):
    s = Site(scene,'THUN','VBL10307',146,'Thunderbird · Doug Mitchell Sports Centre',
             MODULE,'VBL10307, VBST10389, VBST10626, UBC D21 D22 D24, Vaughan Hoy east and west views')
    cream = s.basic('Bone panel',(.446,.407,.328),.784,.036)
    grey = s.basic('Pale metal',(.354,.377,.411),.454,.47)
    silver = s.basic('Fascia',(.214,.247,.265),.352,.669)
    white = s.basic('Ceramic white',(.657,.668,.634),.421,.29)
    clerestory = s.basic('Frosted channel glass',(.392,.472,.508),.249,.286)
    navy = s.basic('Arena blue',(.009,.033,.123),.47,.264)
    blue = s.basic('Bollard paint',(.021,.102,.288),.399,.223)
    mulch = s.basic('Aggregate',(.143,.127,.097))
    amber = s.basic('Amber diffuser',(.813,.621,.332),.298,.158)
    bronze = s.basic('Anodized bronze',(.279,.146,.048),.406,.651)
    fir = [s.basic('Laminated fir '+str(i),(.414*t,.207*t,.061*t),.648,.072)
           for i,t in enumerate((.719,.823,.956,1.,1.091))]
    lo = 90.84
    arena,retained = 114.61,107.938
    bowl,ribs,caps,plant,timber,porch,street = (Form() for _ in range(7))
    s.stats.update(roof_peak_m=arena,retained_rink_m=retained,sheet_ribs=0,
                   upper_panels=0,glulam_pairs=0,seat_blocks=0)
    def vent(w,u,z,width,height):
        w.box(s.trim,.119,u,z,.198,width,height,s.black)
        n = ceil(height/.135)
        for j in range(n):
            w.box(s.trim,.239,u,z-height/2+(j+.5)*height/n,.171,width-.061,.068,s.dark)
        for side in (-1,1):
            w.box(s.trim,.257,u+side*width/2,z,.141,.067,height+.065,s.al)

    def lower(w,top,collider=True):
        s.wall(w,lo,top,cream,collider)
        pitch = w.length/max(1,round(w.length/2.964))
        for j in range(1,round(w.length/pitch)+1):
            u = j*pitch-.014
            w.box(s.trim,.006,u,(lo+top)/2,.013,.019,top-lo,s.stain)
        for h in (94.572,96.383,98.471,100.425,102.691):
            if h+.2>top:
                continue
            if h in (96.383,100.425):
                w.box(s.trim,.026,w.length/2,h,.076,w.length,.281,s.stone)
                w.box(s.trim,.039,w.length/2,h-.161,.078,w.length,.029,mulch)
            else:
                w.box(s.trim,.007,w.length/2,h,.016,w.length,.023,s.stain)

    def metal(w,base,left,right,clear=False):
        n = max(1,ceil(w.length/.425))
        for j in range(n):
            u,v = w.length*j/n,w.length*(j+1)/n
            z0,z1 = left+(right-left)*j/n,left+(right-left)*(j+1)/n
            w.panel(bowl,u,v,base,z0,z1,.064,clerestory if clear else grey)
            w.box(ribs,.094,u,(base+z0)/2,.077,.049,z0-base,silver)
            s.stats['sheet_ribs'] += 1
        s.beam(w.p(.185,0,left-.112),w.p(.185,w.length,right-.112),.361,.233,silver,caps)
        w.box(s.trim,.079,w.length/2,base,.227,w.length,.114,s.al)
        s.stats['upper_panels'] += n

    # Rounded outer perimeter follows the short GIS chords instead of
    # assuming that the two end curves have identical radii.
    ring = [(358.295,-1164.907),(409.921,-1164.924),(417.995,-1162.939),
            (424.804,-1158.902),(430.023,-1153.113),(433.797,-1146.250),
            (435.658,-1139.797),(435.630,-1122.597),(433.674,-1114.978),
            (429.862,-1108.193),(424.814,-1102.624),(417.671,-1098.511),
            (410.172,-1096.822),(358.27,-1096.813),(352.879,-1097.496),
            (351.085,-1098.414),(343.743,-1102.477),(338.268,-1108.445),
            (334.593,-1115.562),(332.378,-1122.564),(332.423,-1131.407),
            (332.461,-1139.249),(334.436,-1146.760),(337.810,-1153.323),
            (344.061,-1159.155),(350.944,-1162.820)]
    def height(y):
        return arena-4.094*((y+1130.87)/34.053)**2
    walls = []
    for j,(a,b) in enumerate(zip(ring,ring[1:]+ring[:1])):
        w = Run(a,b)
        walls.append(w)
        x,y = w.p(0,w.length/2,0).xy
        top = 103.864 if j in (0,12) else 104.082
        lower(w,top)
        metal(w,top,height(a[1]),height(b[1]),j in (1,3,5,10,14,17,22,24))
        if j in (1,4,6,17,19,21,24):
            u = .807
            h = s.ground(*w.p(.293,u,0).xy)
            s.line(w.p(.186,u,h+.842),w.p(.186,u,top+.11),.097,silver)
            s.line(w.p(.186,u,h+.842),w.p(.352,u,h+.486),.083,silver)
            for k in range(4):
                w.box(s.trim,.157,u,h+1.244+1.719*k,.33,.261,.064,s.dark)
        if j in (2,4,16,18,20,22,23,24):
            for i in (0,1):
                vent(w,w.length*(i+.5)/2,101.481,w.length*.371,1.347)
    # Horizontal section chords generate a smooth arched roof whose
    # endpoints follow both curved returns. The batten lines follow it.
    def limits(y):
        pts = []
        for a,b in zip(ring,ring[1:]+ring[:1]):
            if min(a[1],b[1])<=y<=max(a[1],b[1]) and a[1]!=b[1]:
                pts.append(a[0]+(b[0]-a[0])*(y-a[1])/(b[1]-a[1]))
        return min(pts),max(pts)
    ys = sorted(set([p[1] for p in ring]+[-1164.3+i*.957 for i in range(71)]))
    prev = None
    for i,y in enumerate(ys):
        x0,x1 = limits(y)
        a,b = Vector((x0,y,height(y))),Vector((x1,y,height(y)))
        if prev:
            u,v = prev
            if (u-v).length<.001:
                caps.add((u,b,a),[(0,1,2)],s.roof)
            elif (b-a).length<.001:
                caps.add((u,v,b),[(0,1,2)],s.roof)
            else:
                caps.add((u,v,b,a),[(0,1,2,3)],s.roof)
        if (a-b).length>.16:
            s.beam(a,b,.043,.046,s.al,ribs)
        prev = a,b
    for x,y in ((343.582,-1132.18),(366.08,-1148.96),(403.28,-1148.96),(424.266,-1131.117)):
        z = height(y)
        plant.box((x,y,z+.166),(3.71,2.946,1.087),silver)
        plant.box((x,y,z+.769),(3.846,3.073,.194),s.pearl)
        for j in range(6):
            plant.box((x,y-1.501,z+.156+j*.078),(3.425,.114,.044),s.dark)
    # Portal groups sit below the rough horizontal concrete bands.
    for w,xy,n in ((walls[0],(383.906,-1165.017),8),(walls[6],(436.226,-1133.319),3)):
        u = (w.r.transposed() @ (Vector((*xy,0))-w.o)).y
        x,y = w.p(.436,u,0).xy
        z = s.ground(x,y)+.067
        s.door(w,xy,z,n,metal=True)
        w.box(s.trim,.622,u,z+2.653,1.737,n*1.065+.614,.147,silver)
        w.box(s.site,.549,u,z-.037,1.293,n*1.064+.394,.088,s.tread)
    # The secondary western entrance is protected by a short bridge.
    link = s.volume([(353.343,-1101.031),(422.034,-1101.031),
                     (422.034,-1069.971),(353.343,-1069.971)],lo,102.768,cream)
    wz = s.ground(353.125,-1093.954)+.093
    s.door(link[3],(353.343,-1093.954),wz,4)
    s.window(link[3],20.373,27.28,wz+2.441,wz+5.361,6,(wz+3.992,))
    s.trim.box((351.446,-1093.914,wz+3.236),(4.797,7.652,.293),silver)
    for y in (-1097.427,-1090.433):
        s.trim.box((349.51,y,wz+1.562),(.263,.277,3.21),fir[1])
        s.solid('West support',(349.51,y,wz+1.562),(.292,.292,3.21))
    s.strip((343.206,-1093.954,s.ground(343.206,-1093.954)+.035),
            (353.328,-1093.954,wz),4.748,seams=9)
    service = s.volume([(337.811,-1082.746),(350.931,-1082.763),(350.93,-1089.745),
                        (353.416,-1089.745),(353.416,-1066.162),(337.813,-1066.156)],lo,102.479,s.stone)
    vent(service[0],6.618,100.446,8.017,1.784)
    vent(service[-1],7.122,100.236,9.474,1.814)
    # Original north rink, the service stair, and the practice rink share
    # a footprint but step in height and are distinct at Thunderbird Blvd.
    def rink(x0,x1,y0,y1,peak,rise):
        level = peak-rise
        sides = [Run((x0,y0),(x1,y0)),Run((x1,y0),(x1,y1)),
                 Run((x1,y1),(x0,y1)),Run((x0,y1),(x0,y0))]
        for i,w in enumerate(sides):
            lower(w,level-2.087)
            if i%2:
                metal(w,level-2.087,level,level)
            else:
                for j in range(14):
                    u,v = w.length*j/14,w.length*(j+1)/14
                    metal(w.interval(u,v),level-2.087,
                          peak-rise*(j/7-1)**2,peak-rise*((j+1)/7-1)**2)
        for j in range(28):
            a,b = x0+(x1-x0)*j/28,x0+(x1-x0)*(j+1)/28
            z0,z1 = peak-rise*(j/14-1)**2,peak-rise*((j+1)/14-1)**2
            caps.add(((a,y0,z0),(b,y0,z1),(b,y1,z1),(a,y1,z0)),[(0,1,2,3)],s.roof)
            s.beam((a,y0,z0),(a,y1,z0),.063,.082,s.al,ribs)
        return sides
    north = rink(341.769,379.382,-1070.935,-1001.449,retained,2.137)
    practice = rink(379.397,422.145,-1075.219,-1017.415,108.395,2.705)
    s.volume([(379.361,-1017.472),(389.155,-1017.472),
              (389.155,-1015.364),(379.383,-1015.359)],lo,101.951,cream)
    for w in (north[2],practice[2]):
        for j in range(3):
            a,b = j*w.length/3+1.715,(j+1)*w.length/3-1.715
            s.window(w,a,b,99.273,100.552,7,(99.99,),d=.178,tone=s.al)
    for j in range(6):
        u = 3.386+j*10.704
        s.window(north[3],u,u+6.583,99.331,100.513,6,d=.161)
    short = s.volume([(337.629,-1055.169),(341.818,-1055.169),(341.818,-1049.838),
                      (337.629,-1049.838)],lo,100.149,s.stone)
    z = s.ground(337.589,-1052.453)+.058
    s.door(short[3],(337.613,-1052.453),z,1,metal=True)
    # Sloping timber roof and paired glulam posts on the east forecourt.
    # Door centre and orientation are fixed by the six-leaf UBC point.
    front = Run((432.155,-1114.731),(432.155,-1075.27))
    z = s.ground(432.506,-1091.416)+.081
    s.stats['east_entry_level_m'] = round(z,4)
    u = 23.315
    s.wall(front,lo,z+6.844,cream)
    s.wall(Run((422.008,-1075.241),(422.008,-1114.693)),lo,z+6.844,cream,False)
    for a,b in (((422.005,-1114.731),(432.155,-1114.731)),((432.155,-1075.27),(422.005,-1075.27))):
        s.wall(Run(a,b),lo,z+6.844,cream)
    s.shell.box((427.078,-1094.994,z+6.889),(10.178,39.444,.188),s.roof)
    s.door(front,(432.155,-1091.416),z,6)
    for a,b in ((13.51,u-3.112),(u+3.112,31.828)):
        s.window(front,a,b,z+.113,z+2.381,3,d=.158,tone=white,sill=False)
    s.window(front,13.51,31.828,z+2.469,z+6.436,14,(z+4.126,),d=.171,tone=white,sill=False)
    front.box(s.trim,.121,9.834,z+2.023,.315,7.091,4.16,s.pearl)
    s.window(front,7.022,12.539,z+1.087,z+2.198,5,d=.329,tone=s.dark,sill=False)
    front.box(s.trim,.405,9.827,z+1.021,.645,5.881,.138,silver)
    front.box(s.trim,.413,9.827,z+2.712,.132,4.184,.551,navy)
    s.sign(front,9.827,z+2.718,.495,3.461,'TICKETS',white)
    for j in range(19):
        front.box(s.trim,.294,9.827,z+3.116+j*.056,.094,6.971,.031,s.al)
    front.box(s.trim,.188,3.114,z+2.311,.404,6.201,4.781,navy)
    # The two long edges rise gradually towards the north. Each bay has
    # a steel seat, twin timbers, connecting bolts and a downlight.
    def canopy(t):
        return z+5.501+.066*(t-3.11)
    for i in range(10):
        t = 3.11+3.379*i
        h = canopy(t)
        g = s.ground(*front.p(2.671,t,0).xy)
        front.box(porch,2.671,t,g+.114,.633,.742,.334,s.stone)
        front.box(porch,2.671,t,g+.364,.384,.571,.32,s.dark)
        for side in (-1,1):
            a,b = front.p(2.671,t+side*.148,g+.386),front.p(3.602,t+side*.148,h)
            s.beam(a,b,.231,.297,fir[(i+side)%5],timber)
            front.box(timber,1.047,t+side*.148,h-.125,5.917,.235,.449,fir[(i+2)%5])
            for k in (.147,.187,.887,.935):
                p = a.lerp(b,k)
                s.line(p-Vector((0,.172,0)),p+Vector((0,.172,0)),.029,s.dark)
        s.solid('Glulam pair',front.p(2.802,t,(h+g)/2),(.719,.622,h-g))
        s.stats['glulam_pairs'] += 1
        if not i:
            continue
        a = t-3.379
        p = [(d,v) for d,v in ((-2.374,a),(4.081,a),(4.081,t),(-2.374,t))]
        porch.add([front.p(d,v,canopy(v)+off) for off in (0.,.246) for d,v in p],
                  [(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],s.pearl)
        for d in (4.091,-2.346):
            s.beam(front.p(d,a,canopy(a)+.084),front.p(d,t,h+.084),.289,.394,navy,porch)
        for k in range(18):
            v = a+3.379*(k+.5)/18
            front.box(porch,.801,v,canopy(v)-.035,6.194,.051,.078,silver)
        ft = a+1.689
        s.lights.stem(front.p(2.664,ft,canopy(ft)-.738),front.p(2.664,ft,canopy(ft)),.114,.059,s.dark,12)
        s.lights.stem(front.p(2.664,ft,canopy(ft)-.781),front.p(2.664,ft,canopy(ft)-.731),.177,.162,amber,12)
    front.box(porch,3.16,u,z+4.388,.157,.111,2.181,s.dark)
    s.lights.stem(front.p(3.127,u,z+4.211),front.p(3.261,u,z+4.211),.627,.627,bronze,40)
    s.lights.stem(front.p(3.262,u,z+4.211),front.p(3.279,u,z+4.211),.539,.539,amber,40)
    # Paving apron. A continuous physical contact spans the fine joints.
    for i in range(12):
        t = 6.559+i*2.212
        g = s.ground(*front.p(6.015,t,0).xy)
        s.strip(front.p(.008,t,z),front.p(6.015,t,g+.039),2.201,seams=8)
    for i in range(6):
        x,y = 441.598,-1082.491-i*2.009
        g = s.ground(x,y)
        street.stem((x,y,g-.071),(x,y,g+.934),.084,.081,s.dark,12)
        street.stem((x,y,g+.782),(x,y,g+.834),.089,.089,white,12)
        s.solid('Bollard',(x,y,g+.472),(.177,.177,.958))
    for x,y in ((440.138,-1080.538),(438.247,-1102.598)):
        g = s.ground(x,y)
        street.stem((x,y,g-.012),(x,y,g+1.026),.296,.32,s.black,16)
        for j in range(19):
            t = j*2*pi/19
            street.box((x+.303*cos(t),y+.303*sin(t),g+.495),(.058,.06,.871),fir[j%5])
        street.stem((x,y,g+.972),(x,y,g+1.052),.366,.359,s.dark,24)
        s.solid('Receptacle',(x,y,g+.52),(.694,.694,1.053))
    for i in range(3):
        x,y = 443.851,-1078.307+i*2.098
        g = s.ground(x,y)
        street.box((x,y,g+.227),(.726,1.991,.521),s.stone)
        for j in range(6):
            street.box((x-.238+j*.088,y,g+.523),(.079,1.724,.091),fir[j%5])
        s.solid('Benched curb',(x,y,g+.276),(.723,1.994,.559))
        s.stats['seat_blocks'] += 1
    s.put(bowl,'Rink and upper bowl cladding')
    s.put(ribs,'Panel joints and standing seams')
    s.put(caps,'Roof curves and edges')
    s.put(plant,'Ventilation equipment')
    s.put(timber,'Paired glulam portal frames')
    s.put(porch,'Entrance fascia and soffit')
    s.put(street,'East plaza furniture')
    s.eye('ArenaNorth',329.321,-993.189,(349.784,-1001.533,100.416),22.2)
    s.eye('ArenaGate',455.934,-1083.422,(432.327,-1091.418,z+3.683),21.1)
    return s.finish()
