"""Green College historic buildings. Exterior only.

Local frames are derived independently from the three UBC footprints.
The covered walk joins the main entrance paths across the court.
"""
from math import ceil, sin, pi
from RecreationStudies_Fabric import Site, Run, Form, scan_table
from RecreationStudies_Estate import Plan, Estate

MODULE = 'GrahamMall'
VIEWS = ('GrahamCourt','GrahamHall')
SCANS = scan_table('GRN7')


class College(Estate):
    def __init__(self,s):
        super().__init__(s)
        self.grey = s.basic('Warm stucco',(.237,.216,.185),.885)
        self.slate = s.basic('Grey stucco',(.131,.137,.134),.884)
        self.green = s.basic('Dark green enamel',(.019,.039,.031),.422,.139)
        self.red = s.basic('House plate',(.297,.044,.021),.39,.218)
        self.old = s.basic('Lead cames',(.104,.116,.109),.416,.572)
        self.timber_colour = s.basic('Aged fir',(.218,.124,.063),.752)
        self.shingle = [s.basic('Split shake '+str(i),(.073*k,.069*k,.059*k),.848)
                        for i,k in enumerate((.751,.832,.92,1.,1.096,1.207))]
        self.brick = [s.basic('Old brick '+str(i),(.253*k,.081*k,.043*k),.812)
                      for i,k in enumerate((.641,.816,1.,1.119,1.24))]
        self.frame = self.green
        self.trim = self.green
        self.cream = self.slate
        self.light = s.basic('Walk lamp',(.744,.502,.228),.395,.106)
        self.glazing, self.base, self.path = Form(),Form(),Form()

    def bond(self,w,lo,hi):
        s = self.s
        n = ceil((hi-lo)/.087)
        for i in range(n):
            h = (hi-lo)/n
            a = .0
            while a<w.length-.014:
                b = min(w.length,a+(.117 if i%2 and not a else .242))
                w.box(self.base,.021,(a+b)/2,lo+h*(i+.5),.055,b-a-.009,h-.009,s.rng.choice(self.brick))
                a = b
        w.box(self.base,.064,w.length/2,hi,.186,w.length+.113,.088,self.soap)

    def leaded(self,w,u,b,width,h,n,arch=False):
        s = self.s
        self.window(w,u,b,width,h,n,False,self.green,.159)
        lo = u-width/2
        rows = max(2,round(h/.261))
        for i in range(1,rows):
            z = b+i*h/rows
            if arch and i<rows-2:
                for t in (-1,1):
                    w.box(self.glazing,.189,u+t*(width-width/n)/2,z,.016,width/n,.016,self.old)
            else:
                w.box(self.glazing,.189,u,z,.021,width,.014,self.old)
        for j in range(n):
            for k in (1,2):
                full = not arch or j in (0,n-1)
                a = b if full else b+h*.779
                w.box(self.glazing,.188,lo+(j+k/3)*width/n,(a+b+h)/2,.016,.014,b+h-a,self.old)
        if arch:
            for i in range(21):
                x = i/20
                p = w.p(.234,lo+width*x,b+h*.698+.276*sin(x*pi))
                if i:
                    s.beam(prev,p,.065,.093,self.green,self.glazing)
                prev = p
        else:
            w.box(self.glazing,.184,u,b+.688*h,.091,width,.061,self.green)

    def named_door(self,w,xy,z,name):
        s = self.s
        s.door(w,xy,z,1,.156)
        u = (xy[0]-w.o.x)*w.r[0][1]+(xy[1]-w.o.y)*w.r[1][1]
        w.box(s.entries,.213,u,z+1.134,.067,.969,2.253,self.green)
        for v in (-.204,.204):
            for dz in (.539,1.609):
                w.box(s.entries,.249,u+v,z+dz,.053,.356,.918,self.trim)
        w.box(s.entries,.301,u,z+1.736,.088,.698,.919,self.green)
        w.panel(s.glass,u-.309,u+.309,z+1.344,z+2.139,z+2.139,.352,s.rng.choice(s.daylight))
        for x in (-.103,.103):
            w.box(s.entries,.371,u+x,z+1.745,.044,.029,.786,self.green)
        for h in (1.593,1.878):
            w.box(s.entries,.371,u,z+h,.039,.621,.024,self.green)
        x = u+1.187 if u+1.852<w.length else u-1.187
        w.box(s.entries,.135,x,z+1.525,.067,1.103,.269,self.soap)
        w.box(s.entries,.171,x,z+1.525,.039,1.089,.251,self.red)
        s.sign(w,x,z+1.571,.193,.936,name)
        s.sign(w,x,z+1.465,.195,.363,'GREEN COLLEGE')

    def finish(self):
        super().finish()
        self.s.put(self.glazing,'Leaded casements')
        self.s.put(self.base,'Brick and cut stone')
        self.s.put(self.path,'Cedar colonnade and pergola')


def graham(c):
    s = c.s
    f = Plan((22.789,470.134),(31.699,468.927))
    eave = 72.531
    roof = 77.699
    # The broad western portion contains the entrance recessed under the
    # taller wing. The survey outline includes the covered walk.
    lower = [(.862,0.),(8.991,0.),(9.624,-.837),(12.935,-.837),(13.647,.05),
             (34.286,.049),(34.286,.419),(36.582,.419),(36.582,3.585),
             (35.549,3.585),(35.549,6.944),(36.704,6.944),(36.704,10.569),
             (34.451,10.569),(34.451,10.948),(8.387,10.948),
             (8.387,16.308),(.862,16.308)]
    walls = f.mass(s,lower,63.192,eave,c.slate)
    for w in walls:
        if w.length>1.01:
            c.ashlar(w,64.701,66.582,.296)
            w.box(c.paints,.027,w.length/2,69.088,.117,w.length+.042,.093,c.green)
            w.box(c.paints,.039,w.length/2,69.179,.133,w.length+.049,.028,c.green)
    pin = (24.457,476.001)
    g = s.ground(*pin)+.046
    c.named_door(walls[-1],pin,g,'GRAHAM HOUSE')
    for x in (1.961,5.802):
        c.leaded(walls[0],x,66.753,2.536,1.856,4)
        c.leaded(walls[0],x,69.827,2.391,1.937,3)
    c.leaded(walls[2],1.651,66.597,2.874,2.023,4)
    c.leaded(walls[2],1.651,69.611,2.783,2.165,4)
    for i in range(5):
        u = 2.133+i*4.094
        c.leaded(walls[4],u,66.786,2.782 if i<4 else 2.117,1.882,4 if i<4 else 3)
        c.leaded(walls[4],u,69.741,2.366,1.828,3)
    for j in (7,9,11):
        w = walls[j]
        c.leaded(w,w.length/2,69.696,1.873,1.995,3)
    for u in (2.861,6.691,14.064,20.318):
        c.leaded(walls[14],u,69.671,1.36,2.064,2)
    for j in (0,4,7,12,14,16):
        w = walls[j]
        c.downpipe(w,.191,s.ground(*w.p(.211,.211,0).xy),eave-.141)
    c.hip(f,-.438,36.763,-.56,11.506,eave,roof,amount=.398)
    c.hip(f,-1.971,8.975,3.128,16.735,eave-.136,76.774,amount=.41)
    for i,x in enumerate((4.822,11.337,19.641,28.426)):
        w = f.edge((0.,0.),(34.286,0.))
        c.dormer(w,x,-.913,eave+.724,2.199,1.589,2,True)
    rear = f.edge((34.451,10.948),(8.387,10.948))
    for u in (3.031,8.29,13.665,18.638,23.573):
        c.dormer(rear,u,-.935,eave+.685,2.452,1.477,3)
    for pts in ([(8.387,10.834),(14.257,10.834),(14.257,11.728),
                 (13.536,12.564),(9.307,12.564),(8.387,11.879)],
                [(20.472,10.834),(26.609,10.834),(26.609,11.518),
                 (25.495,12.553),(21.616,12.553),(20.472,11.59)]):
        bay = f.mass(s,pts,68.477,eave-.089,c.slate,False)
        for k in (2,3,4):
            w = bay[k]
            c.leaded(w,w.length/2,69.267,w.length-.243,2.683,4 if k==3 else 1)
        c.hip(f,pts[0][0]-.321,pts[1][0]+.333,8.963,12.913,eave-.153,74.707)
    projection = f.rectangle(s,15.213,19.79,10.844,12.026,68.294,72.443,c.slate,False)
    c.leaded(projection[2],2.291,69.155,4.141,2.678,4)
    c.hip(f,14.98,20.034,9.025,12.342,72.332,74.123)
    stack = f.rectangle(s,2.948,4.437,7.126,8.373,71.92,77.485,c.slate,False)
    for w in stack:
        c.bond(w,74.53,77.467)
    f.box(c.base,3.689,7.751,77.566,1.742,1.486,.209,s.stone)
    # Outdoor retaining wall towards the shaded lower garden.
    edge = f.edge((8.496,17.157),(22.183,17.157))
    for w in (edge,f.edge((22.183,17.566),(8.496,17.566))):
        z = s.ground(*w.p(0.,w.length/2,0.).xy)
        w.box(c.base,-.191,w.length/2,z+.029,.422,w.length,1.744,s.stone)
        c.ashlar(w,z-.527,z+.83,.304)
    s.solid('Garden wall',edge.p(-.203,edge.length/2,z+.161),(.495,edge.length,1.608),edge.r)
    s.eye('GrahamCourt',39.093,454.428,(38.876,469.858,70.213),20.2)
    s.eye('GrahamHall',39.517,495.015,(38.489,480.189,70.051),20.8)


def coach(c):
    s = c.s
    f = Plan((8.835,468.139),(10.943,467.806))
    shape = [(0.,0.),(2.134,0.),(2.134,-2.56),(3.377,-2.56),(3.377,-3.795),
             (8.539,-3.796),(9.52,-3.057),(9.52,-2.428),(9.873,-2.427),
             (9.873,9.441),(.057,9.441),(.057,8.623),(-.774,8.623),
             (-.774,5.694),(.002,5.694)]
    walls = f.mass(s,shape,64.619,69.121,c.grey)
    for w in walls:
        if w.length>.297:
            c.bond(w,65.556,66.353)
            w.box(c.paints,.058,w.length/2,68.998,.175,w.length,.186,c.green)
    pin = (19.097,469.827)
    c.named_door(walls[8],pin,s.ground(*pin)+.029,'COACH HOUSE')
    c.leaded(walls[8],2.617,66.438,4.018,2.386,5,True)
    c.leaded(walls[8],9.369,66.338,3.702,2.407,5,True)
    c.leaded(walls[4],2.581,66.467,3.223,2.216,4,True)
    c.leaded(walls[12],1.439,66.596,1.909,2.029,3)
    for u in (2.563,7.589):
        c.leaded(walls[9],u,66.711,2.779,1.837,4)
    for w in (walls[8],walls[9],walls[14]):
        c.downpipe(w,.15,65.841,69.056)
    c.hip(f,-.413,10.654,-.629,9.827,69.091,71.465,amount=.328)
    c.hip(f,2.075,9.831,-4.059,4.184,69.074,71.377,amount=.306)
    c.hip(f,-1.167,2.119,5.347,9.02,69.101,70.216)


def commons(c):
    s = c.s
    f = Plan((3.186,490.641),(22.256,487.785))
    shape = [(0.,0.),(.344,0.),(.344,-1.14),(1.564,-1.14),(1.564,-1.448),
             (7.248,-1.448),(7.248,-1.72),(12.206,-1.72),(12.206,-.702),
             (19.282,-.702),(19.282,4.891),(0.,4.89)]
    walls = f.mass(s,shape,61.698,68.491,c.slate)
    for w in walls:
        if w.length>.281:
            c.ashlar(w,62.048,63.193,.317)
            w.box(c.paints,.041,w.length/2,65.741,.141,w.length,.173,c.green)
    pin = (17.744,487.750)
    c.named_door(walls[8],pin,s.ground(*pin)+.027,'GREEN COMMONS')
    for i in (4,6):
        w = walls[i]
        c.leaded(w,w.length/2,66.335,w.length-.911,1.678,5)
    rear = walls[10]
    c.leaded(rear,11.965,62.656,5.176,2.719,6)
    for u in (3.166,8.013,13.167,17.214):
        c.leaded(rear,u,66.121,2.357,1.843,3)
    c.leaded(walls[11],2.261,65.532,2.655,2.161,3)
    c.hip(f,-.331,19.673,-1.932,5.267,68.376,69.634,amount=.389)
    for u in (6.882,12.621):
        f.box(c.drain,u,1.602,69.683,.723,.447,.29,c.iron)
        f.box(c.drain,u,1.602,69.863,.793,.536,.147,c.zinc)
    stack = f.rectangle(s,.574,1.963,2.843,4.006,62.052,70.484,s.stain)
    for w in stack:
        c.ashlar(w,62.086,66.044,.311)
        c.bond(w,66.073,70.436)
    f.box(c.base,1.271,3.435,70.537,1.624,1.371,.202,s.stone)
    # The view from the court service lane shows freestanding open ribs,
    # and trailing ivy following the edge of the commons.
    leaves = [s.basic('Ivy '+str(j),(.026*k,.086*k,.013*k),.87)
              for j,k in enumerate((.682,.837,.969,1.461))]
    head = max(65.656,max(s.ground(*f.xy(x,y)) for x in (.016,2.311)
                           for y in (5.335,8.206,11.077,13.948))+2.435)
    for x in (.016,2.311):
        for y in (5.335,8.206,11.077,13.948):
            z = s.ground(*f.xy(x,y))
            f.box(c.path,x,y,(head+z)/2,.184,.203,head+.156-z,c.timber_colour)
            s.solid('Pergola post',f.p(x,y,(head+z)/2),(.201,.194,head+.072-z),f.w.r)
            for j in range(7):
                c.path.crown(f.p(x+.202*sin(j*2.56),y+.274*sin(j*2.017),head-.144-j*.244),
                             (.323,.381,.372),s.rng.choice(leaves),s.rng,1)
        f.box(c.path,x,9.432,head+.031,.163,10.162,.263,c.timber_colour)
    for j in range(21):
        f.box(c.path,1.117,5.017+j*.471,head+.193,3.321,.129,.182,c.timber_colour)


def walk(c):
    s = c.s
    w = Run((20.6,459.1),(23.7,483.4))
    roof = 69.549
    for lane in (-1.307,1.307):
        w.box(c.path,lane,w.length/2,roof-.346,.228,w.length+.511,.322,c.timber_colour)
        for j in (0,1,2,3,5,6,8,9,10):
            u = j*w.length/10
            x,y = w.p(lane,u,0).xy
            g = s.ground(x,y)
            w.box(c.path,lane,u,g+.314,.438,.442,.782,s.stone)
            w.box(c.path,lane,u,g+.723,.493,.499,.124,s.tread)
            h = roof-g-1.031
            w.box(c.path,lane,u,g+.731+h/2,.218,.245,h,c.timber_colour)
            s.solid('Colonnade',w.p(lane,u,g+1.668),(.456,.466,3.349),w.r)
            for sign in (-1,1):
                if 0<u+.562*sign<w.length:
                    s.beam(w.p(lane,u,roof-1.223),w.p(lane,u+.821*sign,roof-.404),
                           .139,.139,c.timber_colour,c.path)
            if j%2:
                w.box(s.lights,lane*.854,u,roof-.779,.162,.183,.343,c.light)
    for j in range(11):
        w.box(c.path,0,j*w.length/10,roof-.243,3.183,.149,.256,c.timber_colour)
    for i in range(22):
        w.box(c.path,(i-10.5)*.148,w.length/2,roof-.148,.144,w.length+.542,.09,
              s.rng.choice((c.timber_colour,c.frame,c.timber_colour)))
    w.box(c.path,0,w.length/2,roof-.033,3.434,w.length+.566,.127,c.iron)


def build(scene):
    s = Site(scene,'GRN7','VBL10189',225,'Green College · Graham House court',MODULE,
             'VBL10176 VBL10189 VBL10435, UBC Green College exterior archive, UBCV routes 2903 2962 2963')
    s.stats.update(roof_peak_m=77.7,coach_uid='VBL10176',commons_uid='VBL10435',
                   coach_roof_m=71.471,commons_roof_m=69.634)
    c = College(s)
    graham(c)
    coach(c)
    commons(c)
    walk(c)
    c.finish()
    return s.finish()
