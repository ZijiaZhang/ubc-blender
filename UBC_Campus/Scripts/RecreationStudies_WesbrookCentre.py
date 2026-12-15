"""Wesbrook Community Centre and the single-storey childcare extension."""
from RecreationStudies_Fabric import Run, Form, Site, scan_table

MODULE='WesbrookCentreMall'
VIEWS=('WesbrookCentre','WesbrookPlaza')
SCANS=scan_table('WCOM')

MAIN = [
    (307.037,-1854.466),(307.061,-1864.044),(310.308,-1866.168),(307.669,-1873.915),(341.623,-1886.282),
    (344.978,-1876.978),(343.738,-1876.536),(344.787,-1874.027),(358.378,-1878.819),(358.352,-1869.243),
    (353.594,-1867.336),(353.585,-1864.065),(358.049,-1864.054),(357.976,-1835.932),(306.989,-1836.063),
    (307.001,-1840.498)]

WEST = [
    (307.001,-1840.498),(304.44,-1840.499),(304.43,-1837.965),(273.582,-1838.085),(273.608,-1844.781),
    (271.908,-1844.788),(271.966,-1859.4),(304.512,-1859.275),(304.493,-1854.468),(307.037,-1854.466)]


class Centre:
    def __init__(self,s):
        self.s=s
        self.roof,self.wood,self.metal,self.slats,self.joints=(Form() for _ in range(5))
        self.steel=[s.basic('Folded zinc '+str(i),(.247*t,.314*t,.356*t),.339,.53)
                    for i,t in enumerate((.481,.711,.806,.936,1.112,1.259))]
        self.cedar=[s.basic('Fir board '+str(i),(.524*t,.251*t,.084*t),.696)
                    for i,t in enumerate((.587,.752,.851,1.032,1.176))]
        self.red=s.basic('Smoked brick',(.111,.081,.069),.886)
        self.joint=s.basic('Masonry joints',(.187,.167,.142),.877)
        self.grey=s.basic('Frit',(.092,.182,.226),.311,.244)
        self.green=s.basic('Lime trim',(.391,.552,.045),.451,.179)
        self.bulb=s.basic('Light strip',(.913,.702,.398),.214)
        s.stats.update(roof_ribs=0,cedar_fins=0)

    def clad(self,w,a,b,lo,hi):
        n=max(1,round((b-a)/.498))
        for j in range(n):
            d=.123 if j%4 in (1,2) else .074
            u=a+(j+.5)*(b-a)/n
            w.box(self.metal,d,u,(lo+hi)/2,.119,(b-a)/n-.012,hi-lo,self.s.rng.choice(self.steel))
            w.box(self.metal,d+.077,u-.5*(b-a)/n,(lo+hi)/2,.058,.023,hi-lo,self.steel[3])

    def brick(self,w,lo,hi):
        n=round((hi-lo)/.089)
        for i in range(n):
            z=lo+(hi-lo)*i/n
            w.panel(self.joints,0,w.length,z,z+.007,z+.007,.004,self.joint)
            if i%4==1:
                for j in range(int(w.length/.243)):
                    u=.113+j*.243
                    w.panel(self.joints,u,u+.009,z+.007,z+.089,z+.089,.004,self.joint)

    def screen(self,w,a,b,lo,hi,d=.318):
        s=self.s
        n=round((b-a)/.136)
        w.box(self.slats,d-.122,(a+b)/2,(lo+hi)*.5,.061,b-a,hi-lo,self.cedar[0])
        for i in range(n):
            w.box(self.slats,d,a+(i+.5)*(b-a)/n,(lo+hi)/2,.217,(b-a)/n-.021,hi-lo,s.rng.choice(self.cedar))
        s.stats['cedar_fins']+=n

    def rail(self,w,d,a,b,z):
        count=round((b-a)/1.627)
        for i in range(count):
            u=a+(b-a)*(i+.5)/count
            w.box(self.metal,d,u,z+.588,.027,(b-a)/count-.031,.91,self.grey)
            w.box(self.metal,d+.008,a+(b-a)*i/count,z+.542,.078,.037,1.144,self.s.rail)
        w.box(self.metal,d,(a+b)/2,z+1.116,.093,b-a,.052,self.s.al)

    def curve(self,x0,x1,y0,y1,h0,h1,n):
        # Curved roof in ruled strips, with the deepest glulam ends exposed
        # on the high south eave. The north eave falls away to the lane.
        s=self.s
        def point(x,t,z):
            return (x,y0+(y1-y0)*t,h0+(h1-h0)*t*t+z)
        for j in range(18):
            a,b=j/18,(j+1)/18
            q=[point(x,t,z) for z in (-.259,0.) for x,t in ((x0,a),(x1,a),(x1,b),(x0,b))]
            self.roof.add(q,[(4,5,6,7)],s.roof)
            self.roof.add(q,[(0,3,2,1)],self.cedar[2])
            self.roof.add(q,[(0,4,7,3),(1,2,6,5)],s.al)
            for i in range(n):
                x=x0+(i+.5)*(x1-x0)/n
                s.beam(point(x,a,-.476),point(x,b,-.476),.205,.447,self.cedar[1],self.wood)
                s.beam(point(x,a,.023),point(x,b,.023),.077,.041,s.al,self.roof)
        for t,h in ((0.,h0),(1.,h1)):
            self.roof.box(((x0+x1)/2,point(x0,t,0)[1],h-.166),(x1-x0,.124,.346),s.al)
        s.stats['roof_ribs']+=n

    def main(self):
        s=self.s
        walls=s.volume(MAIN,83.798,92.961,self.red)
        self.curve(305.942,359.445,-1867.197,-1835.424,96.46,94.272,12)
        # South-facing clerestory and opposite service strip below the curved deck.
        south=Run((307.063,-1864.051),(358.053,-1864.051))
        north=walls[13]
        s.window(south,.22,south.length-.24,92.864,96.004,27,(),.043,s.al)
        s.window(north,.213,north.length-.142,92.617,93.937,31,(),.061,s.al)
        for w in (walls[12],Run((307.001,-1836.063),(307.057,-1864.044))):
            for j in range(15):
                a,b=w.length*j/15,w.length*(j+1)/15
                def peak(u):
                    return 96.183-2.188*((w.p(0,u,0).y+1867.197)/31.773)**2
                w.panel(s.glass,a,b,92.856,peak(a),peak(b),.04,s.rng.choice(s.daylight))
                s.stats['panes']+=1
                w.box(self.metal,.057,a,(peak(a)+92.856)/2,.156,.061,peak(a)-92.856,s.al)
        w=walls[12]
        self.brick(w,85.159,89.092)
        for a,b in ((.178,5.751),(7.937,15.326),(16.821,23.919)):
            s.window(w,a,b,85.448,89.079,round((b-a)/1.627),(88.294,),.128,s.al)
        s.window(w,.119,w.length-.091,89.397,92.974,16,(),.121,s.al)
        for a,b in ((1.662,5.977),(8.633,10.557),(15.17,18.847)):
            self.screen(w,a,b,89.364,94.496)
        w.box(self.wood,.672,13.921,89.144,1.554,27.71,.328,s.stone)
        self.rail(w,1.409,.236,27.423,89.316)
        w=walls[13]
        self.clad(w,.036,14.16,89.121,93.941)
        self.brick(w,85.368,89.214)
        for a,b in ((1.821,6.641),(16.441,18.827),(27.295,28.713),(37.346,38.547),(46.771,50.522)):
            s.window(w,a,b,85.661,89.011,2,(88.199,),.147,s.al)
        for j in range(23):
            w.box(self.metal,.051,8.641,85.493+j*.142,.079,3.876,.125,s.stain)
        w=walls[3]
        self.brick(w,85.01,89.132)
        for a,b in ((.171,9.377),(12.311,18.583),(20.738,24.132),(26.963,35.881)):
            s.window(w,a,b,85.268,88.738,max(2,round((b-a)/1.267)),(87.173,),.125,s.al)
        s.window(w,.219,w.length-.219,89.347,93.519,23,(92.549,),.117,s.pearl)
        for a,b in ((10.196,14.674),(16.393,19.811),(25.451,27.598)):
            self.screen(w,a,b,89.306,93.914)
        for h in (89.143,93.783):
            w.box(self.wood,.732,w.length/2,h,1.667,w.length+.338,.285,s.al)
            for j in range(10):
                w.box(self.wood,.715,1.651+j*3.603,h-.211,1.476,.184,.231,self.cedar[1])
        self.rail(w,1.461,.123,w.length-.139,89.296)
        self.clad(walls[4],0,walls[4].length,89.06,93.796)
        self.clad(walls[2],.023,walls[2].length,89.024,93.778)
        self.clad(walls[1],0,walls[1].length,85.051,93.651)
        s.window(walls[0],.213,8.513,85.356,92.824,6,(88.715,89.893),.124,s.al)
        # Folded aluminium over the cafe frontage and projecting glazed end.
        for j in (7,8,9):
            w=walls[j]
            s.window(w,.135,w.length-.126,85.37,88.856,max(3,round(w.length/1.517)),(88.113,),.123,s.al)
            if j==8:
                s.window(w,.361,w.length-.294,89.277,93.262,6,(92.686,),.103,s.pearl)
                self.rail(w,.41,.188,w.length-.191,89.293)
            else:
                self.clad(w,0,w.length,89.064,93.611)
            w.box(self.wood,.494,w.length/2,89.036,1.236,w.length+.041,.277,s.al)
            for i in range(8):
                w.box(self.wood,.124+i*.117,w.length*.5,88.879,.113,w.length,.084,s.rng.choice(self.cedar))
        w=walls[7]
        for i in (2.098,4.478,6.879,12.549):
            s.window(w,i-.496,i+.496,89.626,93.073,1,(),.233,s.rail)
        w=walls[10]
        pin=(352.806,-1866.296)
        z=s.ground(*pin)+.076
        s.door(w,pin,z,1)
        s.window(w,1.682,3.097,z+.103,z+2.825,1,(z+2.234,),.125,s.al)
        s.window(w,.126,3.105,z+2.953,92.894,3,(89.132,),.124,s.al)
        s.window(walls[11],.068,4.35,z+.183,92.646,3,(88.443,89.113),.112,s.al)
        w.box(self.wood,.912,1.637,z+2.854,2.131,3.479,.118,s.rail)
        s.sign(walls[12],7.698,89.139,1.456,10.683,'WESBROOK COMMUNITY CENTRE',s.dark)
        a=walls[7].p(2.886,2.46,0)
        g=s.ground(*a.xy)+.018
        h=g+.477
        s.strip((a.x,a.y,g),walls[7].p(1.647,2.46,h),3.826,3,rails=(-1,1))
        s.strip(walls[7].p(1.647,2.46,h),walls[7].p(.023,2.46,h),3.827)

    def west(self):
        # DP12017-5 sheets DP-10 and 11 set 91.610 m as the roof high point.
        s=self.s
        walls=s.volume(WEST,83.507,89.518,self.red)
        self.curve(269.033,304.673,-1860.705,-1837.659,91.61,90.177,10)
        for j in (0,1,3,4,5,7,8):
            w=walls[j]
            self.clad(w,.003,w.length-.009,85.031,89.658)
            if j in (3,5,7):
                for i in range(7):
                    a,b=i*w.length/7,(i+1)*w.length/7
                    def h(t):
                        return 91.367-1.433*((w.p(0,t,0).y+1860.705)/23.046)**2
                    w.panel(self.metal,a,b,89.496,h(a),h(b),.052,self.steel[i%5])
        w=walls[2]
        self.brick(w,85.098,89.466)
        for a,b in ((.877,1.316),(2.231,2.643),(3.933,6.016),(8.675,10.77),(11.862,12.24),
                    (13.237,13.699),(14.654,16.73),(17.668,18.092),(22.22,22.637),
                    (23.587,24.093),(25.227,25.686)):
            s.window(w,a,b,85.664,87.693,1,(),.126,s.dark)
        for x in (19.048,26.72):
            s.window(w,x,x+2.221,85.641,86.122,1,(),.126,s.dark)
        s.window(w,.189,w.length-.146,89.266,89.828,19,(),.131,s.dark)
        w=walls[6]
        self.clad(w,.021,w.length-.029,85.356,91.335)
        for a,b in ((4.423,10.166),(14.804,20.548),(25.082,30.844)):
            s.window(w,a,b,85.103,88.526,6,(87.572,),.233,s.pearl)
            self.screen(w,a,b,88.583,91.331,d=.309)
            w.box(self.wood,1.164,(a+b)/2,90.517,2.181,b-a+.383,.221,self.cedar[3])
            for u in (a,b):
                w.box(self.wood,.329,u,86.796,.146,.083,3.545,self.green)
        for x in (1.722,11.962,22.376):
            w.box(self.wood,1.072,x,90.598,2.144,.202,.532,self.cedar[1])
        w=walls[5]
        s.window(w,4.112,6.287,85.637,87.784,2,(),.243,self.green)
        s.window(w,9.106,11.477,85.184,88.251,2,(87.314,),.237,self.green)
        self.screen(w,9.087,11.49,88.293,90.54,d=.362)

    def finish(self):
        self.s.put(self.roof,'Curved standing seam roof')
        self.s.put(self.wood,'Glulam ends')
        self.s.put(self.metal,'Folded cladding')
        self.s.put(self.slats,'Cedar screens')
        self.s.put(self.joints,'Smoked brick joints')


def build(scene):
    s=Site(scene,'WCOM','VBL10168',325,'Wesbrook · Community Centre',MODULE,
           'UBC WCOM. Structure 197 and 684. DP12017 and DP12017-5 elevations')
    s.stats.update(roof_peak_m=96.46,west_peak_m=91.61)
    c=Centre(s)
    c.main()
    c.west()
    c.finish()
    s.eye('WesbrookCentre',372.762,-1868.994,(354.989,-1865.483,89.917),20.734)
    s.eye('WesbrookPlaza',316.087,-1897.434,(324.286,-1879.554,89.94),21.097)
    return s.finish()

