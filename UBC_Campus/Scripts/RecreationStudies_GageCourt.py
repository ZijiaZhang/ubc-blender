"""Walter Gage commonsblock, apartments and West Coast Suites."""
from math import cos, sin, pi
from RecreationStudies_Fabric import Site, Run, Form, scan_table
from RecreationStudies_Estate import Plan

MODULE = 'GageCourtMall'
VIEWS = ('GageCourt','GageApartments','GageCommons')
SCANS = scan_table('WGR1')

WGR1 = [
    (388.474,95.946),(392.182,99.739),(358.191,99.707),(358.19,106.877),(355.522,106.891),
    (355.515,105.599),(355.57,99.67),(328.627,99.62),(332.532,95.818),(332.56,86.893),
    (324.186,86.908),(324.128,73.521),(332.571,73.504),(332.561,69.146),(329.034,65.627),
    (354.287,65.615),(354.287,57.954),(357.581,57.964),(357.58,59.104),(357.581,65.613),
    (365.941,65.609),(365.963,59.399),(376.637,59.371),(376.941,60.791),(371.944,65.632),
    (391.976,65.692),(388.46,69.511),(388.479,75.396),(396.322,75.387),(396.32,78.267),
    (395.624,78.267),(395.624,78.78),(388.2,78.771),(388.205,85.835),(392.028,85.838),
    (392.025,91.649),(388.474,91.648)]

WGR2 = [
    (467.977,119.895),(468.013,128.437),(453.819,128.378),(453.82,127.501),(450.473,127.508),
    (450.481,131.022),(447.038,131.022),(447.039,130.596),(440.756,130.594),(440.76,131.052),
    (434.095,131.06),(434.095,130.5),(428.174,130.5),(428.178,130.952),(424.728,130.963),
    (424.73,128.959),(421.846,128.954),(421.846,129.584),(414.897,129.575),(414.898,128.945),
    (408.936,128.96),(408.936,129.478),(405.47,129.473),(405.476,127.527),(403.285,127.523),
    (399.198,131.385),(399.198,126.295),(396.21,126.296),(396.21,122.759),(395.727,122.757),
    (395.714,116.382),(396.302,116.388),(396.319,113.051),(404.003,113.049),(404.01,116.337),
    (405.336,116.337),(405.341,111.547),(408.679,111.548),(408.679,112.258),(415.048,112.261),
    (415.048,111.486),(421.63,111.453),(421.628,112.251),(427.839,112.241),(427.848,111.588),
    (431.26,111.579),(431.261,113.585),(434.263,113.588),(434.263,113.258),(440.601,113.249),
    (440.598,113.689),(443.909,113.696),(443.912,113.181),(450.828,113.182),(450.824,115.233),
    (458.369,115.204),(458.378,105.129),(459.74,105.147),(459.814,91.077),(465.619,91.109),
    (465.621,89.775),(463.546,89.786),(463.534,81.135),(470.691,81.15),(470.691,83.124),
    (474.288,83.124),(474.29,86.346),(480.074,86.345),(475.594,91.164),(475.598,92.938),
    (477.712,92.954),(477.772,107.003),(476.201,106.996),(476.201,114.076),(477.663,114.074),
    (477.686,121.001),(469.383,121.002),(469.382,119.895)]

WGR3 = [
    (458.856,72.014),(458.863,75.658),(455.58,75.661),(455.58,75.162),(452.566,75.161),
    (452.569,70.727),(444.094,70.732),(444.023,67.506),(444.773,67.499),(444.723,61.447),
    (444.233,61.411),(444.232,58.193),(442.387,58.282),(442.359,54.678),(442.836,54.644),
    (442.48,45.452),(445.5,45.453),(445.389,43.886),(442.699,43.924),(442.675,40.944),
    (438.107,40.981),(438.088,43.454),(433.988,43.451),(433.985,43.042),(421.005,43.035),
    (421.003,39.431),(419.265,39.432),(419.254,35.258),(412.274,35.36),(412.267,28.686),
    (415.813,28.676),(415.796,22.793),(420.484,27.388),(421.096,27.376),(422.04,25.867),
    (425.697,25.821),(425.699,24.989),(432.133,24.987),(432.132,25.658),(438.126,25.641),
    (438.128,25.086),(441.317,25.086),(441.355,33.259),(442.691,33.261),(442.692,30.682),
    (445.945,30.687),(445.946,31.093),(452.088,31.09),(452.091,30.553),(455.191,30.548),
    (455.179,39.027),(453.099,39.023),(453.103,40.571),(460.791,40.539),(460.784,43.929),
    (460.205,43.93),(460.206,50.056),(460.831,50.054),(460.823,53.122),(462.474,53.117),
    (462.481,56.418),(461.877,56.417),(461.878,62.48),(462.413,62.479),(462.42,65.741),
    (460.183,65.738),(460.185,67.957),(464.418,72.025)]


class Court:
    def __init__(self,s):
        self.s = s
        self.profile,self.guard,self.cap,self.trim = Form(),Form(),Form(),Form()
        self.peach = s.basic('Painted guards',(.533,.402,.334),.654)
        self.metal = s.basic('Anodized mullion',(.065,.057,.047),.411,.573)
        self.bronze = s.basic('Bronze panels',(.175,.123,.096),.518,.37)
        self.brass = s.basic('Suite letters',(.631,.408,.177),.376,.468)
        self.fir = [s.basic('Cedar '+str(i),(.282*k,.116*k,.038*k),.701)
                    for i,k in enumerate((.541,.746,.87,1.011,1.152))]
        self.rib = s.basic('Rib in shade',(.172,.166,.152),.923)
        self.bulb = s.basic('Opal downlight',(.953,.76,.471),.118)
        self.glass = s.basic('Smoked clerestory',(.079,.136,.149),.267,.349)

    def wood(self,w,u,width,d,depth,z):
        s = self.s
        count = round(depth/.149)
        for j in range(count):
            w.box(self.cap,d-depth/2+(j+.5)*depth/count,u,z,depth/count-.009,width,.081,s.rng.choice(self.fir))
        for x in (u-width*.329,u,u+width*.329):
            for y in (d-depth*.317,d+depth*.334):
                w.box(s.lights,y,x,z-.097,.17,.172,.126,self.metal)
                w.box(s.lights,y,x,z-.166,.14,.14,.022,self.bulb)

    def commons(self):
        s = self.s
        # The survey wraps the projecting entrance canopy. Ground entry is
        # recessed on the two surveyed path centrelines behind the projection.
        low,top = 86.383,95.046
        poly = WGR1[:21]+WGR1[24:]
        shell = s.volume(poly,low,top,s.tread)
        walls = {i if i<=20 else i+3:w for i,w in enumerate(shell)}
        for i,w in walls.items():
            g = s.ground(*w.p(.108,w.length*.5,0).xy)
            w.box(self.trim,.023,w.length*.5,top-.667,.191,w.length,1.337,s.stone)
            w.box(self.cap,.072,w.length*.5,top,.243,w.length+.138,.075,s.al)
            if i in (1,6,14,19,24):
                n = max(1,round(w.length/6.675))
                pitch = w.length/n
                for j in range(n):
                    u = pitch*(j+.5)
                    w.box(self.profile,.115,u-pitch*.5,91.514,.48,.34,7.136,s.stone)
                    if i in (1,6) and j%3==0:
                        for m in range(36):
                            w.box(self.profile,.081,u-pitch*.5+(m+.5)*pitch/36,90.522,.18,.072,6.469,s.stone)
                    else:
                        s.window(w,u-pitch*.5+.209,u+pitch*.5-.227,90.888,93.626,5,
                                 (92.994,),.143,self.metal)
                    if g<89.951:
                        w.box(self.profile,.024,u,90.49,.136,pitch,.317,s.stain)
                        if i==6:
                            s.window(w,u-pitch*.5+.228,u+pitch*.5-.229,89.334,90.271,4,(),.104,self.metal)
            if i in (2,5,15,18,27,31):
                w.box(self.profile,.034,w.length*.5,93.959,.269,w.length,2.018,s.tread)
                if i==31:
                    s.door(w,(392.614,77.455),s.ground(392.614,77.455)+.029,1)
                else:
                    s.window(w,.194,w.length-.196,91.384,92.882,5,(),.101,self.metal)
            if i in (8,9,11,12,33,34,35):
                n = max(1,round(w.length/.135))
                for j in range(n):
                    w.box(self.profile,.029,w.length*(j+.5)/n,90.226,.116,.065,6.972,s.stone)
        self.loading(walls[10])
        self.lobby(walls[20])
        p = Plan((332.56,65.631),(388.29,65.631))
        # Low monitor centred on the DSM rise across the roof.
        crown = p.rectangle(s,3.45,46.885,12.637,23.372,top-.041,95.853,s.stain,False)
        for w in crown:
            w.box(self.cap,.074,w.length*.5,95.498,.171,w.length,.587,self.glass)
            for j in range(round(w.length/1.82)):
                w.box(self.cap,.159,j*1.82,95.498,.108,.071,.676,s.al)
        for i in range(3):
            x = 13.811+i*9.347
            p.box(self.cap,x,17.113,96.244,4.16,5.175,.867,s.stone)
            p.box(self.cap,x,17.113,96.749,4.383,5.334,.161,s.al)
        for i in range(14):
            p.box(self.cap,2.079+3.997*i,5.739,95.067,.049,9.782,.035,s.stain)

    def loading(self,w):
        s = self.s
        g = s.ground(*w.p(.274,6.227,0).xy)+.031
        for j in range(96):
            w.box(self.profile,.076,(j+.5)*w.length/96,90.214,.151,.066,6.856,s.stone)
        a,b=3.149,9.556
        w.box(self.trim,.183,(a+b)*.5,g+1.766,.063,b-a,3.635,s.black)
        for i in range(42):
            w.box(self.trim,.247,a+(i+.5)*(b-a)/42,g+1.78,.085,.054,3.534,s.white)
        for t in (.086,.496,2.948,3.519):
            w.box(self.trim,.276,(a+b)/2,g+t,.104,b-a,.117,s.white)
        pin = tuple(w.p(0.,10.712,0).xy)
        s.door(w,pin,g,1,.231,True)
        for u in (2.836,9.882):
            self.trim.stem(w.p(.462,u,g-.224),w.p(.462,u,g+1.119),.087,.084,s.pearl,10)
            s.solid('Loading post',w.p(.462,u,g+.443),(.178,.178,1.36),w.r)
        w.box(self.trim,.301,6.058,g+3.868,.728,10.526,.211,s.tread)

    def lobby(self,w):
        s = self.s
        pin = (368.486,65.503)
        z = s.ground(*pin)+.038
        s.door(w,pin,z,2)
        for a,b,n in ((.138,1.477,1),(3.664,w.length-.108,2)):
            s.window(w,a,b,z+.132,z+2.813,n,(z+2.221,),.126,self.metal)
        s.window(w,1.471,3.658,z+2.376,z+2.811,2,(),.126,self.metal)
        roof = s.volume(WGR1[20:25],93.811,95.033,s.tread,False)
        self.wood(w,2.956,5.936,3.094,6.168,93.784)
        front = roof[1]
        front.box(self.trim,.046,4.414,94.24,.112,7.729,.478,s.blue)
        s.sign(front,4.414,94.237,.119,6.919,'Walter H. Gage Residence')
        for u in (.153,5.782):
            w.box(self.profile,5.95,u,(93.817+z)/2,.338,.304,93.87-z,s.stone)
            s.solid('Entrance support',w.p(5.95,u,(93.817+z)/2),(.339,.305,93.87-z),w.r)
        a = w.p(8.361,3.254,0)
        s.strip((a.x,a.y,s.ground(*a.xy)+.035),w.p(.022,3.254,z),6.429,seams=6)

    def apartment_bay(self,w,a,b,z):
        s = self.s
        # Permit A2.01, six windows and recessed grilles below the end pairs.
        a,b = a+.083,b-.083
        width = b-a
        curtain = [s.pearl,s.tread]
        lo,hi = z+.613,z+2.161
        w.box(self.profile,.048,(a+b)/2,z+1.317,.099,width,1.986,s.black)
        marks = [a+width*t for t in (0,.125,.25,.5,.75,.875,1)]
        for i,(x,y) in enumerate(zip(marks,marks[1:])):
            bottom = lo-.467 if i in (2,3) else lo
            for l,h in ((lo,hi),(bottom,lo)):
                if h-l>.01:
                    w.panel(s.glass,x+.022,y-.022,l,h,h,.108,s.rng.choice(s.daylight))
                    s.stats['panes'] += 1
            if s.rng.random()<.447:
                fraction = s.rng.uniform(.311,.91)
                w.panel(self.trim,x+.047,x+(y-x)*fraction,lo+.021,hi-.023,hi-.023,.116,s.rng.choice(curtain))
            if i in (0,1,4,5):
                for j in range(6):
                    w.box(self.profile,.144,(x+y)/2,lo-.463+j*.079,.086,y-x-.013,.052,s.stone)
        for j,x in enumerate(marks):
            w.box(self.trim,.137,x,z+1.165,.114,.089 if j==3 else .045,2.094,self.metal)
        for t in (z+.118,lo,hi):
            w.box(self.trim,.128,(a+b)/2,t,.109,width,.053,self.metal)
        w.box(self.trim,.078,(a+b)/2,hi+.126,.239,width+.161,.222,s.stone)

    def apartments(self):
        s = self.s
        walls = s.volume(WGR2,88.581,103.104,s.stone)
        for j,w in enumerate(walls):
            u = w.length*.5
            w.box(self.cap,.017,u,103.171,.264,w.length+.061,.134,s.al)
            for k in range(5):
                w.box(self.profile,.016,u,92.018+k*2.66,.074,w.length,.024,self.rib)
            if j in (1,5,7,9,11,13,15,17,19,21,27,29,31,32,36,38,40,42,44,46,48,
                     50,52,55,57,61,62,70,72,74):
                n = max(1,round(w.length/6.665))
                if j in (5,13,15,21,27,31,36,44,46,50):
                    n = 1
                for i in range(n):
                    a,b = i*w.length/n,(i+1)*w.length/n
                    for level in range(4):
                        self.apartment_bay(w,a,b,92.163+level*2.668)
                    if s.ground(*w.p(.117,(a+b)/2,0).xy)<90.349:
                        s.window(w,a+.391,b-.398,90.118,91.562,3,(),.112,self.metal)
            elif w.length>3.7:
                w.box(self.trim,.048,.229,96.295,.123,.032,13.661,self.rib)
        pin = (454.483,115.816)
        g = s.ground(*pin)+.032
        w = walls[54]
        s.door(w,pin,g,1)
        for a,b in ((.169,3.062),(4.279,7.301)):
            s.window(w,a,b,g+.241,g+2.591,3,(g+2.166,),.113,self.metal)
        for z in (g+3.268,g+5.934,g+8.601):
            s.window(w,.252,w.length-.255,z,z+1.768,7,(),.114,self.metal)
        w.box(self.cap,1.115,3.693,g+2.842,2.237,7.473,.351,s.tread)
        self.wood(w,3.693,7.276,1.102,2.197,g+2.631)
        w.box(self.trim,2.252,3.717,g+2.842,.069,3.159,.282,s.blue)
        s.sign(w,3.717,g+2.848,2.291,2.827,'GAGE APARTMENTS')
        a=w.p(2.412,3.654,0)
        s.strip((a.x,a.y,s.ground(*a.xy)+.029),w.p(.012,3.654,g),5.31,seams=2)
        for x in (409.365,420.864,432.721,444.767,461.773):
            s.site.box((x,121.446,103.273),(1.936,2.231,.352),s.stain)
            s.site.box((x,121.446,103.456),(2.191,2.456,.106),s.al)

    def suite_bay(self,w,a,b,z,guard):
        s = self.s
        u=(a+b)*.5
        width = b-a
        if guard:
            # Inset window plane behind weathered concrete balcony upstand.
            s.window(w,a+.144,b-.144,z+.478,z+2.481,4,(),.062,self.metal,False)
            w.box(self.guard,.258,u,z+.261,.253,width,.514,s.tread)
            w.box(self.guard,.273,u,z+.926,.136,width,.527,self.peach)
            w.box(self.guard,.263,u,z+2.683,.541,width,.369,s.tread)
            for x in (a+.083,b-.083):
                w.box(self.guard,.199,x,z+1.449,.406,.169,2.912,s.tread)
        else:
            s.window(w,a+.072,b-.077,z+.257,z+2.009,5,(),.116,self.metal,False)
            n = round(width/.118)
            for j in range(n):
                w.box(self.profile,.076,a+width*(j+.5)/n,z+2.504,.13,.073,.915,s.tread)
            for x in (u-width*.271,u+width*.271):
                w.box(self.profile,.162,x,z+2.189,.039,.229,.108,self.rib)

    def west_coast(self):
        s = self.s
        walls = s.volume(WGR3,89.023,99.726,s.tread)
        for j,w in enumerate(walls):
            w.box(self.cap,.045,w.length*.5,99.801,.26,w.length+.073,.151,s.al)
            w.box(self.profile,.033,w.length*.5,90.866,.163,w.length,.936,s.stain)
            for i in range(3):
                z = 91.081+i*2.841
                if j in (1,3,6,8,10,12,14,21,23,27,28,36,38,40,44,46,48,53,55,57,59,61,63) or (j in (19,34) and i):
                    n = max(1,round(w.length/6.391))
                    for k in range(n):
                        self.suite_bay(w,k*w.length/n,(k+1)*w.length/n,z,
                                       j in (1,6,10,12,21,27,36,40,44,48,53,57,59,63))
                elif w.length>2.7:
                    for h in (-.042,.061):
                        w.box(self.profile,.009,w.length*.5,z+h,.028,w.length,.023,s.stain)
        pin = (423.55,25.848)
        s.door(walls[34],pin,s.ground(*pin)+.041,1)
        # The recorded main point sits against the inside corner. Leave a
        # full jamb next to the timber feature wall shown in the entry photos.
        w = walls[19]
        g = s.ground(442.674,40.666)+.031
        pin = tuple(w.p(0,.957,0).xy)
        s.door(w,pin,g,1)
        s.window(w,1.551,w.length-.083,g+.122,g+2.63,3,(g+1.089,),.115,self.metal)
        w.box(self.cap,1.623,2.252,g+2.945,3.272,4.849,.542,s.stone)
        w.box(self.cap,1.634,2.246,g+3.236,3.381,4.952,.078,self.bronze)
        self.wood(w,2.273,4.711,1.628,3.218,g+2.646)
        w.box(self.trim,3.287,2.817,g+2.954,.057,2.018,.279,s.dark)
        s.sign(w,2.812,g+2.964,3.322,1.739,'5961   Student Union Blvd')
        ret = walls[18]
        u = ret.length/2
        ret.box(self.trim,.051,u,g+1.217,.107,ret.length,2.442,self.fir[0])
        for i in range(26):
            a,b = pi*i/26,pi*(i+1)/26
            def point(theta):
                r = min((u-.043)/max(.001,abs(cos(theta))),1.729/max(.001,sin(theta)))
                return ret.p(.119,u+r*cos(theta),g+.518+r*sin(theta))
            self.profile.add([ret.p(.119,u,g+.518),point(a),point(b)],[(0,1,2)],self.fir[i%5])
        s.sign(ret,u,g+1.906,.156,2.312,'WEST COAST SUITES',self.brass)
        for x,y,h in ((424.392,32.169,100.238),(448.712,51.728,100.391),(452.196,66.354,100.323)):
            self.cap.box((x,y,(h+99.715)/2),(3.684,4.276,h-99.715),s.stone)
            self.cap.box((x,y,h),(3.813,4.399,.103),s.al)

    def walk_cover(self):
        # 2020 L800 Section A. Independent heights on either side of the break.
        s = self.s
        cyan = [s.basic('Frit '+str(i),rgb,.239,.24) for i,rgb in enumerate((
            (.157,.381,.482),(.194,.448,.562),(.241,.507,.585),(.31,.561,.619),
            (.226,.472,.558),(.142,.287,.383)))]
        for y0,y1,h in ((30.482,45.372,93.865),(44.842,59.342,94.574)):
            x0,x1 = 365.987,372.678
            dy=(y1-y0)/10
            dx=(x1-x0)/4
            for y in (y0+.969,y0+3.451,y0+6.217,y1-5.191,y1-1.547):
                x=366.28
                g=s.ground(x,y)
                self.cap.box((x,y,(g+h)/2),(.259,.31,h-g+.251),s.white)
                s.solid('Walk support',(x,y,(g+h)/2),(.26,.311,h-g+.134))
                self.cap.box((369.334,y,h+.119),(6.716,.194,.273),s.white)
                self.cap.box((x,y,g+.136),(.371,.397,.336),s.stone)
                for u in (367.631,369.336,371.038):
                    self.trim.box((u,y,h-.034),(.092,.126,.135),s.rail)
            for j in range(11):
                self.cap.box(((x0+x1)/2,y0+dy*j,h-.138),(x1-x0,.051,.103),s.pearl)
            for i in range(5):
                self.cap.box((x0+dx*i,(y0+y1)/2,h-.12),(.052,y1-y0,.117),s.pearl)
            for i in range(4):
                for j in range(10):
                    x,y=x0+dx*i,y0+dy*j
                    points=[(a,b,h-.111) for a,b in ((x,y),(x+dx,y),(x+dx,y+dy),(x,y+dy))]
                    for face in ((0,1,2),(2,3,0)):
                        self.cap.add(points,[face,tuple(reversed(face))],s.rng.choice(cyan))

    def lift(self):
        # UBC 2020 permit A1.04, A2.01, A2.02. The current footprint
        # still omits this addition in the apartment block's northeast notch.
        s = self.s
        p = Plan((468.009,120.937),(477.687,120.951))
        walls = p.rectangle(s,-.065,5.196,0.,6.397,89.767,103.249,self.bronze)
        p.rectangle(s,1.813,5.203,2.427,6.461,103.197,104.769,self.bronze,False)
        p.box(self.cap,3.498,4.444,104.776,3.602,4.173,.067,self.metal)
        p.box(self.cap,2.561,3.193,103.265,5.461,6.56,.081,self.metal)
        for w in walls[1:3]:
            for j in range(4):
                u = .211+(w.length-.435)*j/3
                w.box(self.trim,.009,u,97.649,.029,.023,11.203,self.metal)
            for j in range(4):
                for t in (.194,.742):
                    w.box(self.trim,.018,w.length*.5,92.181+2.675*j+t,.044,w.length,.023,self.metal)
        door = tuple(walls[2].p(0,4.274,0).xy)
        s.door(walls[2],door,s.ground(*door)+.022,1,.088,True)
        s.stats.update(lift_top_m=104.809,lift_source='DP20030')

    def finish(self):
        s = self.s
        s.put(self.profile,'Ribbed concrete and vents')
        s.put(self.trim,'Courtyard trim')
        s.put(self.guard,'Suite rail panels')
        s.put(self.cap,'Porches and roof plant')


def build(scene):
    s = Site(scene,'WGR1','VBL10263',265,'Walter Gage · Entrance court and suites',MODULE,
             'UBC WGR1 WGR2 WGR3 survey. DP20030. NRCan surface raster and exterior photos')
    s.stats.update(roof_peak_m=96.83,apartments_uid='VBL10301',apartments_top_m=103.238,
                   suites_uid='VBL10396',suites_top_m=100.445)
    c = Court(s)
    c.commons()
    c.apartments()
    c.lift()
    c.walk_cover()
    c.west_coast()
    c.finish()
    s.eye('GageCourt',437.635,49.876,(440.604,41.027,93.544),20.35)
    s.eye('GageApartments',443.329,103.186,(454.564,115.367,95.999),21.8)
    s.eye('GageCommons',369.373,49.338,(368.679,65.237,92.977),22.6)
    return s.finish()

