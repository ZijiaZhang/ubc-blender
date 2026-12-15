"""Robert F. Osborne Centre units 1 and 2 and the covered connection.

The modern footprints break at the covered pedestrian passage. Preserve
that gap at ground level and use the older plan for the canopy overhead.
"""
from math import ceil, pi, sin, cos
from mathutils import Vector
from RecreationStudies_Fabric import Form, Run, Site, scan_table

MODULE = 'OsborneMall'
VIEWS = ('OsborneOne','OsborneTwo')
SCANS = scan_table('OSB1')


class Concrete:
    def __init__(self,s):
        self.s = s
        self.liners,self.cap,self.rust,self.bushes = (Form() for _ in range(4))
        self.shadow = s.basic('Chamfer shadow',(.074,.073,.062),.94)
        self.glassbar = s.basic('Bronze frame',(.049,.042,.033),.377,.526)
        self.band = s.basic('Blue vision strip',(.038,.086,.123),.479,.124)
        self.orange = s.basic('Weathered truss',(.267,.098,.035),.636,.335)
        self.navy = s.basic('Directional sign',(.018,.034,.089),.411,.248)
        self.honey = s.basic('Lamp cover',(.695,.506,.225),.355)
        self.green = [s.basic('Shrub '+str(i),rgb,.902) for i,rgb in enumerate((
            (.028,.061,.015),(.068,.131,.029),(.103,.153,.039),(.045,.111,.033),
            (.022,.046,.009),(.091,.162,.047)))]
        self.streaks = [s.basic('Mineral '+str(i),(.156*v,.15*v,.137*v),.852)
                        for i,v in enumerate((.719,.962,1.139,1.259))]
        self.s.stats.update(tee_ribs=0,hoops=0,clumps=0)

    def weather(self,w,low,high,plain=False):
        s = self.s
        n = max(1,round(w.length/3.153))
        levels = [z for z in (96.263,97.338,99.652,100.371,102.824) if low<z<high]
        for z in levels:
            w.box(self.liners,.005,w.length*.5,z,.014,w.length,.021,self.shadow)
        for i in range(n):
            u = (i+.5)*w.length/n
            if i:
                w.box(self.liners,.004,u-w.length/n/2,(low+high)/2,.017,.012,high-low,self.s.stain)
            if plain:
                continue
            for j in range(5):
                x = u+s.rng.uniform(-.446,.446)*w.length/n
                h = min(s.rng.uniform(.107,1.102),high-low-.026)
                w.box(self.rust,.009,x,high-h/2,.024,s.rng.uniform(.012,.047),h,s.rng.choice(self.streaks))
            for z in levels:
                for a in (-.26,.26):
                    t = u+a*w.length/n
                    self.rust.stem(w.p(.002,t,z+.102),w.p(.017,t,z+.102),.024,.017,s.stain,7)
        w.box(self.liners,.015,w.length/2,low+.078,.067,w.length,.156,s.stain)

    def capline(self,w,z,depth=.245):
        w.box(self.cap,.025,w.length/2,z-.083,depth,w.length+.105,.169,self.s.pearl)
        w.box(self.cap,.048,w.length/2,z-.184,depth+.035,w.length+.117,.033,self.s.stain)
        for j in range(1,ceil(w.length/3.12)):
            w.box(self.cap,.038+depth/2,j*3.12,z-.091,.018,.013,.177,self.s.rail)

    def door(self,w,point,leaves,head,title=None):
        s = self.s
        z = s.ground(*point)+.046
        u = (w.r.transposed() @ (Vector((*point,0.))-w.o)).y
        s.door(w,point,z,leaves,.164)
        a,b = u-leaves*.495,u+leaves*.495
        for i,j in ((.196,a-.149),(b+.149,w.length-.196)):
            if j-i>.394:
                s.window(w,i,j,z+.102,z+2.375,max(1,round((j-i)/1.057)),(),.149,
                         self.glassbar,False)
                w.box(self.liners,.205,(i+j)/2,z+.931,.048,j-i,.193,self.band)
        if title:
            w.box(self.liners,.188,w.length/2,z+2.603,.182,w.length-.259,.451,self.glassbar)
            s.sign(w,w.length/2,z+2.611,.287,min(w.length-.492,4.235),title)
        h = z+(2.867 if title else 2.432)
        if head>h+.198:
            s.window(w,.149,w.length-.149,h,head,max(2,round(w.length/1.373)),(),
                     .148,self.glassbar,False)
            if head-h>1.263:
                w.box(self.liners,.211,w.length/2,h+.607,.057,w.length-.312,.145,self.band)
        return z

    def bicycle(self,x,y,n,angle=0.):
        s = self.s
        for j in range(n):
            base = Vector((x-.887*j*sin(angle),y+.887*j*cos(angle),0))
            base.z = s.ground(base.x,base.y)
            def pt(a,h):
                return base+Vector((a*cos(angle),a*sin(angle),h))
            for t in (-.423,.423):
                s.line(pt(t,-.033),pt(t,.612),.027,s.pearl)
                s.line(pt(t,-.021),pt(t,.038),.082,s.rail)
            for i in range(10):
                a,b = i*pi/10,(i+1)*pi/10
                s.line(pt(.423*cos(a),.612+.423*sin(a)),pt(.423*cos(b),.612+.423*sin(b)),.027,s.pearl)
            s.line(pt(-.423,.483),pt(.423,.483),.021,s.pearl)
            w = Run(tuple(pt(-.442,0).xy),tuple(pt(.442,0).xy))
            s.solid('Bicycle rail',pt(0,.499),(.083,w.length,1.039),w.r)
            s.stats['hoops'] += 1

    def hedge(self,x,a,b,scale):
        s = self.s
        r = s.rng
        for i in range(ceil((b-a)/1.146)):
            y = a+i*1.146
            u = x+r.uniform(-.347,.347)
            g = s.ground(u,y)
            h = scale*r.uniform(.676,1.269)
            for j in range(5):
                t = j*2.334
                v = Vector((u+.437*cos(t),y+.514*sin(t),g+h*(.622 if j else .887)))
                k = r.choice(self.green[:4])
                self.bushes.crown(v,(.684,.729,.619*h),k,r,1)
                for q in range(3):
                    p = v+Vector((r.uniform(-.528,.528),r.uniform(-.417,.417),r.uniform(.128,.544)*h))
                    self.bushes.crown(p,(.303,.272,.281*h),r.choice(self.green),r,1)
                s.stats['clumps'] += 1

    def finish(self):
        self.s.put(self.liners,'Pour joints and bronze spandrels')
        self.s.put(self.cap,'Aluminium drip and coping')
        self.s.put(self.rust,'Runoff and form ties')
        self.s.put(self.bushes,'Gym planting beds')


def first(c):
    s = c.s
    ribs,folds = Form(),Form()
    # The main twin roofs sit lower than the highest central service spine.
    for side in (-1,1):
        x0,x1,y0,y1,end,other = (
            (245.804,287.686,-1068.009,-1040.549,-1067.393,-1040.621) if side<0 else
            (245.863,287.537,-1024.763,-997.489,-999.375,-1024.847))
        lo,hi = sorted((end,other))
        walls = s.volume([(x0+.941,lo),(x1-.971,lo),(x1-.971,hi),(x0+.941,hi)],
                         94.021,103.053)
        for i,w in enumerate(walls):
            c.weather(w,95.684,101.727 if i%2 else 103.042)
            if i%2:
                s.window(w,.131,w.length-.131,101.715,102.953,14,(),.123,c.glassbar,False)
                w.box(ribs,.091,w.length/2,101.652,.243,w.length,.124,s.stone)
                for u in (.107,w.length-.107):
                    w.box(ribs,.342,u,99.369,.903,.241,7.367,s.tread)
            else:
                w.box(ribs,.028,w.length/2,99.767,.095,w.length,.042,s.stain)
        street = walls[0 if side<0 else 2]
        pin,n = ((266.572,-1067.393),4) if side<0 else ((265.991,-999.375),2)
        u = abs(pin[0]-street.o.x)
        c.door(street.interval(u-3.334,u+3.334),pin,n,98.953)
        for t in (2.04,9.06,30.88,37.72):
            street.box(s.lights,.138,t,99.768,.278,.618,.217,s.al)
            street.box(s.lights,.177,t,99.653,.209,.531,.029,s.white)
        # Open-ended double tees overhang the exposed end wall. The east
        # and west fascias project out in front of the clerestories.
        z = 104.127
        roof = s.volume([(x0,y0),(x1,y0),(x1,y1),(x0,y1)],z-.252,z-.073,s.tread,False)
        for j,w in enumerate(roof):
            c.capline(w,z)
            if j%2:
                w.box(ribs,-.101,w.length/2,z-.667,.297,w.length,1.023,s.stone)
                c.weather(w,z-1.112,z-.187)
        for j in range(18):
            x = x0+(j+.5)*(x1-x0)/18
            ribs.box((x,(y0+y1)/2,z-.677),(.146,y1-y0,1.016),s.stone)
            ribs.box((x,(y0+y1)/2,z-.304),(.274,y1-y0,.181),s.tread)
            ribs.box((x,(y0+y1)/2,z-.071),(.023,y1-y0,.029),s.stain)
            s.stats['tee_ribs'] += 1
        outer = -1070.598 if side<0 else -994.833
        canopy = 98.692 if side<0 else 99.241
        a,b = sorted((outer,end))
        cover = s.volume([(261.68,a),(271.75,a),(271.75,b),(261.68,b)],
                         canopy-.432,canopy-.063,s.stone,False)
        for w in cover:
            c.capline(w,canopy)
        for x in (261.825,271.62):
            ribs.box((x,(a+b)/2,97.327),(.217,b-a,4.029),s.stone)
            s.solid('Canopy wing',(x,(a+b)/2,97.217),(.222,b-a,4.328))
    # Glazed double-height doors within deep end portals and the lower
    # pair of side connections to the gym floors.
    core = s.volume([(249.112,-1040.588),(283.48,-1040.588),(283.48,-1024.78),
                     (249.378,-1024.78)],94.012,102.193,s.stone)
    for j in (1,3):
        w = core[j]
        for i in (0,1):
            e = w.interval(.147,4.684) if i==0 else w.interval(w.length-4.655,w.length-.145)
            s.window(e,.033,e.length-.033,99.157,101.685,4,(),.121,c.glassbar)
            e.box(c.liners,.173,e.length/2,100.168,.036,e.length,.162,c.band)
            s.window(e,.052,e.length-.052,96.12,98.364,4,(),.12,c.glassbar,False)
            e.box(s.trim,.147,e.length/2,98.769,.331,e.length+.019,.744,s.stone)
    mid = s.volume([(244.203,-1035.801),(288.105,-1035.801),
                    (288.105,-1029.62),(244.203,-1029.62)],94.062,103.728,s.stone)
    for i,w in enumerate(mid):
        c.weather(w,95.923,103.551)
        if i%2:
            pt = (288.105,-1033.35) if i==1 else (244.203,-1033.438)
            c.door(w,pt,2,102.387,'Robert F. Osborne Centre   Unit 1')
            length = 1.829 if i==1 else .622
            for u in (.108,w.length-.108):
                w.box(folds,length/2,u,99.608,length+.083,.221,7.965,s.stone)
                s.solid('Entrance return',w.p(length/2,u,99.608),(length+.083,.249,7.965),w.r)
                s.line(w.p(length-.183,u,95.812),w.p(length-.183,u,103.257),.068,s.stain)
            w.box(folds,length/2,w.length/2,103.052,length+.051,w.length,1.186,s.stone)
            for u in (1.751,4.416):
                s.lights.stem(w.p(length*.53,u,102.305),w.p(length*.53,u,102.473),.118,.114,c.honey,12)
    for x in (249.243,283.416):
        # Daylight ridges flank the flat central plant area.
        for t in (-1,1):
            a,b = sorted((x,x+t*1.712))
            points = [(a,-1035.795,104.876 if t>0 else 103.648),
                      (b,-1035.795,103.648 if t>0 else 104.876),
                      (b,-1029.623,103.648 if t>0 else 104.876),
                      (a,-1029.623,104.876 if t>0 else 103.648)]
            folds.add(points,[(0,1,2,3)],s.pearl)
            for u in (-1035.795,-1029.623):
                folds.add([(a,u,103.586),(b,u,103.586),(x,u,104.874)],
                          [(0,1,2) if u< -1032 else (0,2,1)],s.stone)
                s.beam((x,u,104.874),(x+t*1.712,u,103.642),.129,.103,s.white,folds)
    s.volume([(262.177,-1041.817),(271.47,-1041.817),
              (271.47,-1023.38),(262.177,-1023.38)],102.063,105.121,s.stone,False)
    for x in (264.176,268.863):
        folds.box((x,-1032.364,105.602),(2.086,8.812,.992),s.stone)
        folds.box((x,-1032.364,106.086),(2.267,8.935,.182),s.al)
        for k in range(6):
            folds.box((x,-1036.815,105.261+k*.124),(1.968,.197,.047),s.dark)
    c.bicycle(294.562,-1038.226,5,pi/2)
    c.hedge(288.717,-1065.28,-1044.16,1.369)
    c.hedge(244.033,-1066.332,-1045.794,1.081)
    c.hedge(244.264,-1028.351,-1003.187,1.604)
    notice = Run((287.417,-996.734),(284.219,-996.734))
    z = s.ground(285.818,-996.734)
    notice.box(ribs,0.,1.599,z+.931,.136,2.842,1.129,c.navy)
    for u in (.304,2.894):
        notice.box(ribs,0.,u,z+.37,.126,.095,.887,s.rail)
    s.sign(notice,1.599,z+.933,.081,2.476,'Robert F. Osborne Centre')
    s.solid('Identification board',notice.p(0,1.599,z+.799),(.127,2.838,1.694),notice.r)
    for i in range(114):
        x = 272.134+i*.144
        g = s.ground(x,-1069.943)
        ribs.box((x,-1069.943,g+.843),(.029,.027,1.796),s.dark)
        if i%14==0:
            ribs.box((x,-1069.943,g+.875),(.084,.079,1.897),s.dark)
    for h in (.181,1.607):
        s.line((272.119,-1069.943,s.ground(272.119,-1069.943)+h),
               (288.419,-1069.943,s.ground(288.419,-1069.943)+h),.031,s.dark)
    s.solid('Service fence',(280.261,-1069.943,96.058),(16.331,.095,2.034))
    s.put(ribs,'Unit one double tees and blade walls')
    s.put(folds,'Unit one portals and skylights')


def second(c):
    s = c.s
    roofs,shutters,link = Form(),Form(),Form()
    def block(x,y,u,v,h):
        walls = s.volume([(x,y),(u,y),(u,v),(x,v)],94.832,h-.196)
        for w in walls:
            c.weather(w,96.055,h-.313)
            c.capline(w,h)
        # Felt seams and patch plates around the short roof ventilators.
        for j in range(1,ceil((u-x)/1.452)):
            roofs.box((x+1.452*j,(y+v)/2,h-.187),(.034,v-y-.018,.027),s.stain)
        return walls
    south = block(192.666,-1080.153,214.611,-1043.681,103.319)
    north = block(192.741,-1036.293,214.219,-1007.617,103.37)
    long = block(214.595,-1072.061,232.304,-1043.729,103.281)
    low = block(214.207,-1035.881,232.768,-1014.824,100.181)
    middle = block(200.225,-1043.744,228.755,-1036.265,103.203)
    e,w = middle[1],middle[3]
    c.door(e,(228.755,-1040.117),2,99.139,'Osborne Centre   Unit 2')
    c.door(w,(200.225,-1040.168),2,99.197)
    # Ground-level return walls conceal the back of the two entrance roofs.
    for u in (.114,w.length-.114):
        w.box(shutters,.612,u,97.493,1.208,.228,3.179,s.stone)
    w.box(roofs,.597,w.length/2,99.485,1.216,w.length,.583,s.stone)
    blue = s.basic('Court blue',(.079,.186,.271),.694)
    def court(v,n,doors=False):
        width = v.length/n
        v.box(shutters,.045,v.length/2,96.563,.092,v.length,.887,blue)
        for j in range(n):
            mid = width*(j+.5)
            v.box(shutters,.155,j*width+.146,99.537,.327,.288,7.176,s.stone)
            if doors and j==n-1:
                for direction in (-1,1):
                    u = mid+direction*1.283
                    pin = tuple(v.p(0,u,0).xy)
                    g = s.ground(*pin)+.044
                    s.door(v,pin,g,2,.125,True)
                    for dx in (-.493,.493):
                        v.box(shutters,.177,u+dx,g+1.135,.017,.936,2.212,blue)
                    v.box(s.lights,.218,u,g+2.649,.353,.443,.177,s.al)
                    v.box(s.lights,.214,u,g+2.551,.293,.348,.033,s.white)
                continue
            for dx in (-.373,.373):
                v.box(shutters,.033,mid+width*dx,99.312,.069,.062,4.447,blue)
            for z in (97.089,101.537):
                v.box(shutters,.033,mid,z,.069,width*.746,.063,blue)
    for v in (south[3],north[3]):
        court(v,4)
        for u in (1.32,v.length-1.32):
            v.box(shutters,.073,u,99.655,.139,.129,7.081,s.stone)
        # Low, grouped service louvers on the lane.
        for j in range(10):
            v.box(shutters,.057,v.length/2,96.494+j*.076,.131,3.781,.043,s.dark)
    # Blade walls extend past the two recessed end faces in the UBC survey.
    for x,y,z,length in ((192.532,-1006.44,103.37,2.338),(214.212,-1006.448,103.37,2.216),
                         (232.495,-1073.182,103.281,2.319)):
        roofs.box((x,y,(z+95.727)/2),(.431,length,z-95.727),s.stone)
        roofs.box((x,y,z-.042),(.472,length+.056,.139),s.pearl)
        s.solid('End blade',(x,y,98.977),(.425,length,6.557))
    court(long[0],3,True)
    court(long[1],3)
    for v in (north[2],):
        s.window(v,.524,v.length-.527,100.658,102.26,12,d=.104,tone=c.glassbar)
        for u in (.14,v.length-.14):
            v.box(shutters,.081,u,99.182,.168,.265,6.817,s.stone)
        for j in range(2):
            v.box(shutters,.137,v.length/2,100.342+j*2.163,.289,v.length,.392,s.stone)
    for v in (low[2],low[1]):
        count = 5 if v.length<20 else 6
        step = v.length/count
        for j in range(count):
            u = j*step
            s.window(v,u+.381,u+step-.381,97.042,99.183,2,(98.634,),.124,c.glassbar)
            v.box(shutters,.156,u+.062,97.933,.281,.241,3.946,s.tread)
    for v in (south[0],):
        for i in range(2):
            a,b = (1.025,4.571) if i==0 else (v.length-4.571,v.length-1.025)
            s.window(v,a,b,97.187,98.843,3,d=.119,tone=c.glassbar)
            s.window(v,a,b,100.517,102.176,3,d=.119,tone=c.glassbar)
        for j in range(3):
            u = (j+.5)*v.length/3
            v.box(s.lights,.103,u,99.493,.238,.489,.203,s.al)
            v.box(s.lights,.127,u,99.381,.17,.416,.027,s.white)
    for x,y in ((203.303,-1023.414),(209.026,-1058.933),(223.671,-1063.215)):
        roofs.box((x,y,103.181),(3.677,2.124,.257),s.stone)
        for i in range(3):
            roofs.box((x,y+.577*(i-1),103.323),(3.071,.217,.061),s.rail)
    for x,y in ((205.161,-1017.447),(206.897,-1057.555)):
        roofs.box((x,y,103.704),(2.111,2.078,.936),s.pearl)
        roofs.box((x,y,104.204),(2.208,2.171,.134),s.white)
        for direction in (-1,1):
            for j in range(15):
                a = (j-7)*.246
                roofs.box((x+a,y+direction*1.718,103.749),(.023,.031,1.209),s.rail)
                roofs.box((x+direction*1.718,y+a,103.749),(.031,.023,1.209),s.rail)
            for z in (103.543,104.363):
                roofs.box((x,y+direction*1.718,z),(3.462,.042,.041),s.rail)
                roofs.box((x+direction*1.718,y,z),(.042,3.462,.041),s.rail)
    # Open breezeway. 2021 street photographs show two concrete piers,
    # orange diagonals, corrugated underside and the original 6108 sign.
    x0,x1 = 228.747,249.122
    y0,y1 = -1043.681,-1035.857
    h = 100.137
    link.box(((x0+x1)/2,(y0+y1)/2,h-.107),(x1-x0,y1-y0,.213),s.al)
    for i in range(1,51):
        link.box(((x0+x1)/2,y0+.152*i,h-.223),(x1-x0,.043,.069),s.dark)
    for y in (y0,y1):
        side = Run((x0,y),(x1,y)) if y==y0 else Run((x1,y),(x0,y))
        side.box(link,0,side.length*.5,99.301,.325,side.length,1.523,s.stone)
        c.capline(side,h)
        c.weather(side,98.562,99.955)
        for x in (234.57,243.354):
            link.box((x,y,97.294),(.419,.414,2.803),s.stone)
            s.solid('Open passage pier',(x,y,97.324),(.424,.416,2.823))
        for x,label,width in ((236.836,'Osborne Centre   Unit 2',2.401),
                              (239.114,'6108',.851),(241.592,'Osborne Centre   Unit 1',2.401)):
            u = abs(x-side.o.x)
            side.box(link,.183,u,98.883,.084,width+.307,.393,c.navy)
            s.sign(side,u,98.879,.238,width,label)
    for i in range(9):
        x = x0+1.094+i*2.22
        for z in (99.324,99.819):
            link.box((x,(y0+y1)/2,z),(.072,y1-y0-.217,.067),c.orange)
        for j in range(14):
            a,b = y0+.175+j*.534,y0+.175+(j+1)*.534
            za,zb = (99.327,99.814) if j%2==0 else (99.814,99.327)
            s.beam((x,a,za),(x,b,zb),.048,.044,c.orange,link)
        if i%2==0:
            y = -1039.688
            s.lights.stem((x,y,99.084),(x,y,99.357),.226,.149,s.dark,12)
            s.lights.stem((x,y,98.995),(x,y,99.097),.154,.173,c.honey,12)
    c.bicycle(233.162,-1042.954,2)
    c.bicycle(233.162,-1037.636,2)
    s.put(link,'6108 passage and orange trusses')
    s.put(shutters,'Unit two sunshades and grilles')
    s.put(roofs,'Unit two end blades and roofwork')


def build(scene):
    s = Site(scene,'OSB1','VBL10251',195,'Thunderbird · Robert F. Osborne Centre',MODULE,
             'VBL10251 & VBL10296, VBST10302 & VBST10378, UBC Archives, Chris Miller 2021')
    s.stats.update(second_uid='VBL10296',roof_peak_m=106.177,second_roof_m=103.37)
    c = Concrete(s)
    first(c)
    second(c)
    c.finish()
    s.eye('OsborneOne',301.966,-1033.754,(286.233,-1034.186,99.387),21.4)
    s.eye('OsborneTwo',239.616,-1022.256,(236.302,-1038.419,98.649),21.8)
    return s.finish()
