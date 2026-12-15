"""Gage towers. Four independently surveyed elevations around each stair core."""
from RecreationStudies_Fabric import Run, Site, Form, scan_table
from RecreationStudies_Estate import Plan

MODULE = 'GageTowersMall'
VIEWS = ('GageEast','GageNorth','GageSouth')
SCANS = scan_table('WGR4')

# Each wing starts at the blade tip and runs counterclockwise to the balcony.
# WGR6 southeast has a square return in place of the other diagonal joints.
EAST = (
    [(395.352,55.581),(396.958,56.832),(400.590,56.836),(400.589,57.961),(406.723,57.966),
     (406.722,60.413),(411.193,60.416),(411.194,58.042),(417.235,58.046),(417.236,56.490)],
    [(423.614,56.495),(422.344,57.937),(422.341,61.983),(421.329,61.983),(421.325,67.927),
     (419.021,67.926),(419.018,72.078),(421.128,72.080),(421.124,78.281),(422.607,78.282)],
    [(422.604,84.761),(420.795,83.595),(417.076,83.593),(417.076,82.162),(411.125,82.159),
     (411.126,79.993),(406.734,79.989),(406.732,82.208),(400.869,82.205),(400.868,83.856)],
    [(394.071,83.851),(395.625,82.157),(395.624,78.267),(396.320,78.267),(396.321,72.163),
     (399.066,72.165),(399.069,67.880),(396.699,67.879),(396.703,61.673),(395.348,61.673)])

NORTH = (
    [(349.872,104.387),(351.660,105.619),(355.515,105.599),(355.522,106.891),(361.618,106.859),
     (361.632,109.255),(365.743,109.232),(365.732,107.162),(371.909,107.128),(371.901,105.760)],
    [(378.474,105.725),(376.928,107.501),(376.948,111.288),(375.563,111.295),(375.597,117.333),
     (373.349,117.345),(373.372,121.530),(375.506,121.518),(375.540,127.819),(377.025,127.810)],
    [(377.060,134.262),(375.092,132.800),(371.494,132.819),(371.488,131.688),(365.206,131.722),
     (365.193,129.169),(361.060,129.192),(361.071,131.345),(355.217,131.377),(355.224,132.809)],
    [(348.392,132.846),(349.983,130.758),(349.963,127.080),(350.953,127.074),(350.920,121.125),
     (353.570,121.110),(353.547,116.968),(351.345,116.981),(351.311,110.665),(349.907,110.673)])

SOUTH = (
    [(336.087,31.247),(337.662,32.478),(341.227,32.475),(341.223,33.989),(347.508,33.945),
     (347.510,36.105),(351.636,36.091),(351.625,33.856),(357.676,33.846),(357.680,32.177)],
    [(362.844,32.182),(362.846,33.205),(362.849,37.292),(361.663,37.286),(361.668,43.594),
     (359.377,43.594),(359.375,48.012),(361.577,47.992),(361.599,54.324),(363.189,54.322)],
    [(363.203,60.497),(361.375,59.111),(357.580,59.104),(357.581,57.964),(351.793,57.947),
     (351.793,55.617),(347.376,55.615),(347.374,58.260),(341.392,58.268),(341.393,59.143)],
    [(335.192,59.161),(336.493,57.740),(336.496,53.800),(337.439,53.802),(337.436,48.110),
     (339.625,48.115),(339.624,43.775),(337.323,43.766),(337.299,37.484),(336.078,37.484)])


class Gage:
    def __init__(self,s):
        self.s = s
        self.frames,self.blades,self.parapets,self.plant = (Form() for i in range(4))
        self.anodized = s.basic('Bronze frame',(.078,.057,.048),.383,.573)
        self.darkwood = s.basic('Balcony hardwood',(.091,.043,.033),.714)
        self.faded = s.basic('Faded hardwood',(.15,.078,.053),.691)
        self.felt = s.basic('Tar seams',(.059,.061,.053),.846)
        self.dust = s.basic('Rain shadow',(.132,.127,.106),.92)
        self.pale = s.basic('Ivory blinds',(.488,.477,.406),.603)
        self.blinds = [s.basic('Sheer drape '+str(i),rgb,.595) for i,rgb in
                       enumerate(((.38,.395,.392),(.204,.209,.203),(.504,.465,.382)))]
        self.base,self.step = 92.858,2.716
        self.top = self.base + 16*self.step
        s.stats.update(above_ground=17,balconies=0,roof_peak_m=141.34,north_uid='VBL10394',
                       south_uid='VBL10395',main_roof_m=self.top)

    def ribbon(self,w,x0,x1,z,parts,d=-.115):
        s = self.s
        b,t = z+.878,z+2.521
        x = x0
        for a in parts:
            y = x+a*(x1-x0)
            w.panel(s.glass,x+.017,y-.017,b,t,t,d,s.rng.choice(s.daylight))
            s.stats['panes'] += 1
            # Alternating open ends and partially drawn curtains.
            r = s.rng.random()
            if r < .596:
                gap = (y-x)*s.rng.uniform(.14,.72) if r<.377 else .052
                u,v = (x+.038,y-gap) if r<.232 else (x+gap,y-.038)
                k = s.rng.choice(self.blinds)
                w.panel(self.frames,u,v,b+.017,t-.021,t-.021,d+.008,k)
                if r>.37:
                    for j in range(1,4):
                        a = u+(v-u)*j/4
                        w.panel(self.frames,a-.011,a+.011,b+.017,t-.021,t-.021,d+.013,self.pale)
            w.box(self.frames,d+.029,x,(b+t)/2,.074,.041,t-b+.027,self.anodized)
            x = y
        w.box(self.frames,d+.029,x1,(b+t)/2,.074,.045,t-b+.027,self.anodized)
        for h in (b,t):
            w.box(self.frames,d+.021,(x0+x1)*.5,h,.119,x1-x0,.051,self.anodized)

    def precast(self,w,z,parts):
        # Horizontal slab and upstand, continuous across a room pair.
        u = w.length*.5
        w.box(self.blades,-.113,u,z+.349,.226,w.length,.1068e1,self.s.tread)
        w.box(self.blades,-.027,u,z-.127,.075,w.length,.027,self.dust)
        for x in (.126,w.length-.13):
            for h in (z+.627,z+.079):
                w.panel(self.blades,x-.018,x+.018,h-.018,h+.018,h+.018,.004,self.dust)
        self.ribbon(w,0,w.length,z,parts)

    def balcony(self,w,z):
        s = self.s
        length = w.length
        split = length*.476
        # Thin triangular slab with the glazing returning diagonally to the fin.
        w.box(self.parapets,-1.432,length*.5,z-.095,2.864,length,.19,s.stone)
        w.box(self.parapets,-.104,split*.5,z+.436,.208,split,.876,s.tread)
        self.ribbon(w,0,split,z,(.157,.302,.541))
        a = tuple(w.p(-.114,split,0).xy)
        b = tuple(w.p(-2.694,length-.099,0).xy)
        ret = Run(a,b)
        ret.box(self.blades,-.125,ret.length*.5,z+.431,.25,ret.length,.881,s.stone)
        self.ribbon(ret,0,ret.length,z,(.5,.246,.254),-.085)
        ret.box(self.frames,-.15,ret.length*.5,z+2.53,.164,ret.length,.026,s.black)
        centre = (length+split)*.5
        w.box(self.parapets,-.098,centre,z+.301,.196,length-split,.609,s.tread)
        for u in (split+.112,centre,length-.168):
            w.box(self.parapets,-.111,u,z+.864,.094,.073,.561,self.anodized)
        for h in (.809,.973):
            w.box(self.parapets,-.054,centre,z+h,.089,length-split-.188,.153,
                  self.darkwood if h<.9 else self.faded)
        w.box(self.parapets,-.066,centre,z+1.081,.143,length-split-.122,.054,self.anodized)
        for u in (split+.223,length-.306):
            w.box(self.parapets,.006,u,z+.562,.013,.122,.047,self.dust)
        s.stats['balconies'] += 1

    def wing(self,pts,pin,tag):
        s = self.s
        base,top = self.base,self.top
        edges = [Run(a,b) for a,b in zip(pts,pts[1:])]
        for j,w in enumerate(edges):
            if j in (3,5,7,9):
                continue
            h = top+.755 if j in (0,1,2,8) else top+.534
            w.box(self.blades,-.142,w.length*.5,(h+86.35)/2,.284,w.length,h-86.35,s.tread)
            w.box(self.blades,-.048,w.length*.5,h,.227,w.length,.052,s.al)
            for i in range(17):
                z = base+i*self.step
                for a in (-.083,.045):
                    w.panel(self.blades,0.,w.length,z+a,z+a+.019,z+a+.019,.006,self.dust)
            if j==0:
                w.box(self.blades,.007,w.length-.111,(h+86.35)/2,.058,.173,h-86.35,s.stain)
                for i in range(16):
                    w.box(self.blades,.039,w.length-.111,base+i*self.step,.024,.16,.018,s.rail)
            s.solid('Shear wall',w.p(-.142,w.length*.5,89.635),(.304,w.length,6.57),w.r)
        for i in range(16):
            z = base+self.step*i
            self.precast(edges[3],z,(.127,.304,.297,.156,.116))
            self.precast(edges[5],z,(.227,.491,.282))
            self.precast(edges[7],z,(.097,.139,.312,.321,.131))
            self.balcony(edges[9],z)
        for j in (3,5,7,9):
            w = edges[j]
            w.box(self.blades,-.132,w.length*.5,top+.184,.265,w.length,.754,s.tread)
            w.box(self.blades,-.095,w.length*.5,top+.577,.21,w.length,.05,s.al)
            if j==9:
                # Recess below the cantilever at grade.
                w = Run(tuple(w.p(-2.671,0,0).xy),tuple(w.p(-2.671,w.length,0).xy))
                for u in (.105,w.length-.105):
                    w.box(self.blades,1.332,u,(86.34+base)/2,2.692,.211,base-86.34,s.stone)
                    s.solid('Undercroft',w.p(1.332,u,89.61),(2.693,.23,6.534),w.r)
            s.wall(w,86.34,base-.08,s.stone)
            g = s.ground(*w.p(.17,w.length*.5,0).xy)
            w.box(self.blades,.025,w.length*.5,g+.092,.074,w.length,.776,s.stain)
            if pin and j==3:
                s.door(w,pin,s.ground(*pin)+.046,1,label=tag)
                s.window(w,2.529,w.length-.251,g+.672,base-.251,3,(),.097,self.anodized)
            elif j!=5:
                s.window(w,.282,w.length-.282,g+.756,base-.325,5,(),.102,self.anodized)
            else:
                for u in (.514,w.length-.514):
                    for t in range(8):
                        w.box(self.frames,.049,u,g+.484+t*.054,.085,.611,.037,self.anodized)

    def tower(self,group,centre,entry,pin,label,peak):
        s = self.s
        for j,wing in enumerate(group):
            self.wing(wing+[group[(j+1)%4][0]],pin if j==entry else None,label)
        outline = [pt for row in group for pt in row]
        s.volume(outline,self.top-.176,self.top,s.stone,False)
        x,y = centre
        p = Plan((x,y),(x+1,y))
        cap = [(-4.619,-6.118),(4.619,-6.118),(6.118,-4.619),(6.118,4.619),
               (4.619,6.118),(-4.619,6.118),(-6.118,4.619),(-6.118,-4.619)]
        walls = p.mass(s,cap,self.top-.074,peak-.066,s.tread,False)
        for j,w in enumerate(walls):
            w.box(self.plant,0,w.length*.5,peak-.053,.34,w.length+.166,.106,s.al)
            if j%2==0:
                for k in range(6):
                    w.box(self.plant,.011,1.923,peak-1.469+.101*k,.131,2.051,.074,s.dark)
                for u in (3.185,6.121):
                    w.box(self.plant,.012,u,(self.top+peak)/2,.028,.031,peak-self.top,self.dust)
        for x in (-4.5,4.5):
            for y in (-8.451,8.451):
                p.box(self.plant,x,y,self.top+.144,.502,.512,.311,s.stain)
                p.box(self.plant,x,y,self.top+.345,.594,.563,.117,s.al)

    def finish(self):
        self.s.put(self.frames,'Bronze frames and blinds')
        self.s.put(self.blades,'Precast returns and tie holes')
        self.s.put(self.parapets,'Balcony slabs and hardwood guards')
        self.s.put(self.plant,'Octagonal plant rooms')


def build(scene):
    s = Site(scene,'WGR4','VBL10393',255,'Walter Gage · Residence towers',MODULE,
             'UBC WGR4 WGR5 WGR6 survey. NRCan DSM. UBC Magazine and campus photographs')
    c = Gage(s)
    c.tower(EAST,(408.944,70.014),3,(396.68,77.34),'WGR4',141.34)
    c.tower(NORTH,(363.385,119.294),0,(357.212,107.545),'WGR5',141.331)
    c.tower(SOUTH,(349.549,45.886),2,(356.401,57.483),'WGR6',141.366)
    c.finish()
    s.eye('GageEast',428.711,94.36,(406.624,72.103,105.883),20.4)
    s.eye('GageNorth',331.68,138.342,(361.31,119.241,107.021),21.61)
    s.eye('GageSouth',375.019,23.128,(350.738,42.136,104.294),22.91)
    return s.finish()
