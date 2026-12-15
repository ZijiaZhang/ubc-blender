"""Football Academic Centre, 6298 Stadium Road. Exterior only."""
from math import ceil, cos, sin, pi
from RecreationStudies_Fabric import Site, Run, Form, scan_table
from RecreationStudies_Timber import Boards

MODULE = 'FootballMall'
VIEWS = ('FootballEntry','FootballField')
SCANS = scan_table('FOOT')


def build(scene):
    s = Site(scene,'FOOT','VBL10246',185,'Stadium Road · Football Academic Centre',MODULE,
             'VBL10246, VBST10297, UBC Living Labs timber profiles pp 7–8, UBC Athletics, D23')
    # The entry is on the long east edge of a skewed Garden rectangle.
    east = Run((-72.891,-1489.873),(-80.839,-1471.682))
    pin = (-75.384,-1483.891)
    def xy(d,u):
        return tuple(east.p(d,u,0).xy)
    def volume(d0,d1,u0,u1,z0,z1,k,hit=False):
        return s.volume([xy(d0,u0),xy(d1,u0),xy(d1,u1),xy(d0,u1)],z0,z1,k,hit)
    base = s.ground(*pin)+.047
    top = 91.54
    roof = 90.807
    s.stats.update(roof_peak_m=top,main_roof_m=roof,threshold_m=round(base,3),metal_ribs=0)
    boards = Boards(s,(.511,.263,.105))
    folded,panels,apron,plant,evergreens = (Form() for _ in range(5))
    dark = s.basic('Folded graphite',(.063,.081,.103),.468,.514)
    rib = s.basic('Rib crown',(.103,.121,.138),.419,.566)
    electric = s.basic('Sign blue',(.012,.072,.497),.334,.243)
    frost = s.basic('Etched glass',(.247,.309,.325),.283,.123)
    mulch = s.basic('Garden bark',(.061,.034,.012),.946)
    leaves = [s.basic('Cedar spray '+str(i),(.037*k,.089*k,.016*k),.874)
              for i,k in enumerate((.65,.87,1.04,1.31))]
    # The west soffit extends over the two glazed sectional openings.
    south,front,north,west = volume(-9.006,.046,.412,19.114,85.774,roof-.117,dark,True)
    def metal(w,u,v,b,t):
        n = ceil((v-u)/.103)
        for i in range(n):
            h = u+(v-u)*(i+.5)/n
            w.box(folded,.023,h,(t+b)*.5,.046,.033,t-b,rib)
        w.box(folded,.026,(u+v)/2,b,.131,v-u,.044,s.dark)
        s.stats['metal_ribs'] += n
    def cedar(w,u,v,b,t):
        n = ceil((t-b)/.141)
        for j in range(n):
            h = b+(j+.5)*(t-b)/n
            w.box(boards.b,.041,(u+v)/2,h,.078,v-u,(t-b)/n-.006,s.rng.choice(boards.shades[2:]))
            for k in range(3):
                length = s.rng.uniform(.23,.885)
                mid = s.rng.uniform(u+length/2,v-length/2)
                w.box(boards.b,.081,mid,h+s.rng.uniform(-.045,.045),.004,length,.007,
                      s.rng.choice(boards.shades[2:]))
            if j%2==1:
                w.box(boards.b,.082,s.rng.uniform(u+.102,v-.102),h+.014,.005,.034,.012,boards.dark)
            s.stats['boards'] += 1
    for w in (south,north):
        metal(w,.012,w.length-.012,base-.103,roof-.192)
        w.box(s.trim,.04,w.length/2,base-.177,.127,w.length,.238,s.stone)
    metal(front,.012,9.607,base-.092,roof-.177)
    cedar(front,9.608,front.length-.011,base+.519,roof-.177)
    front.box(s.trim,.048,(9.608+front.length)/2,base+.22,.107,front.length-9.608,.615,dark)
    for a,b,n in ((11.178,13.468,2),(17.248,18.416,1)):
        s.window(front,a,b,base+1.279,base+2.394,n,(),.157,s.black,False)
    # The surveyed single entrance has two translucent leaves in photographs.
    s.door(front,pin,base,2,.114)
    for u in (5.568,6.558):
        front.box(s.entries,.136,u,base+1.462,.012,.809,1.382,frost)
    front.box(s.lights,.158,7.872,base+2.03,.184,.182,.281,s.black)
    front.box(s.lights,.16,7.872,base+1.892,.148,.139,.035,s.white)
    # Blue blade, standing cap, individual seams and raised lettering.
    blade = volume(-.941,.622,1.571,5.142,86.391,top-.074,electric,True)
    for w in blade[:3]:
        for i in range(15):
            w.box(panels,.009,w.length/2,base+.212+i*.286,.018,w.length,.007,s.blue)
        w.box(panels,.024,w.length/2,top-.052,.135,w.length+.097,.104,electric)
    w = blade[1]
    s.sign(w,w.length/2,top-.923,.038,1.58,'UBC FOOTBALL')
    s.sign(w,w.length/2,top-1.181,.038,1.968,'ACADEMIC CENTRE')
    s.sign(w,w.length/2,top-2.293,.037,.839,'UBC',s.white)
    # Field wall. The west glazing and transoms describe the closed position.
    cedar(west,0,7.827,base+.159,roof-.175)
    metal(west,7.831,west.length-.005,base-.094,roof-.185)
    for a,b in ((.715,7.315),(8.297,14.482),(14.784,18.079)):
        s.window(west,a,b,base+.207,base+2.865,5 if a<14 else 3,
                 (base+.787,base+1.336,base+1.862,base+2.403),.168,s.dark,False)
        west.box(panels,.183,(a+b)/2,base+.126,.137,b-a,.203,s.dark)
        for u in (a-.096,b+.096):
            west.box(panels,.127,u,base+1.507,.244,.179,2.995,s.dark)
        west.box(panels,.161,(a+b)/2,base+2.977,.301,b-a+.397,.173,s.dark)
    # Long dark roof with a warm soffit and narrow drip, following the GIS edge.
    rim = volume(-10.804,.001,.001,east.length,roof-.167,roof-.038,dark)
    for w in rim:
        w.box(panels,.043,w.length/2,roof-.061,.127,w.length+.117,.113,s.dark)
    for i in range(75):
        east.box(boards.p,-5.399,(i+.5)*east.length/75,roof-.214,
                 10.788,east.length/75-.004,.097,s.rng.choice(boards.shades))
    east.box(boards.p,.227,10.171,roof-.183,.526,18.597,.208,boards.shades[4])
    east.box(panels,.503,10.171,roof-.065,.121,18.633,.128,s.dark)
    for u in (.532,19.006):
        s.line(east.p(.179,u,base-.196),east.p(.179,u,roof-.449),.056,s.dark)
        s.line(east.p(.179,u,roof-.449),east.p(.455,u,roof-.093),.056,s.dark)
        for z in (base+.446,base+2.486):
            east.box(panels,.145,u,z,.214,.138,.041,s.rail)
    # Rooftop plant behind the fine dark screen seen above the entrance.
    cage = volume(-4.579,-2.703,4.155,8.766,roof,91.413,s.stain)
    for w in cage:
        for i in range(5):
            w.box(plant,.114,w.length/2,roof+.079+.117*i,.083,w.length,.039,dark)
        for j in range(ceil(w.length/.091)):
            w.box(plant,.168,.046+.091*j,roof+.289,.015,.016,.592,s.dark)
    # Cast planter with rounded shrubs and a tapered evergreen.
    east.box(apron,.994,3.314,base+.155,(.76),3.921,.607,s.stone)
    east.box(apron,.994,3.314,base+.468,.668,3.784,.041,mulch)
    s.solid('Planter',east.p(.994,3.314,base+.186),(.768,3.927,.594),east.r)
    for u in (1.859,2.441,3.036,3.667,4.358,4.892):
        evergreens.crown(east.p(.994,u,base+.518),(.237,.237,.218),s.rng.choice(leaves),s.rng,1)
    for i in range(27):
        r = .237*(1-i/34)
        h = base+.638+i*.046
        evergreens.crown(east.p(.994+.533*r*cos(i*2.38),2.196+.533*r*sin(i*2.38),h),
                         (r,r,.208),s.rng.choice(leaves),s.rng,1)
    z = s.ground(*xy(.743,14.334))
    east.box(apron,.743,14.334,z+.41,.583,4.604,.154,s.tread)
    for u in (12.133,16.532):
        east.box(apron,.743,u,z+.151,.583,.193,.459,s.stone)
    s.solid('Bench',east.p(.743,14.334,z+.231),(.596,4.608,.521),east.r)
    boards.put()
    s.put(folded,'Ribbed steel')
    s.put(panels,'Canopy and blue blade')
    s.put(apron,'Entry furniture')
    s.put(plant,'Mechanical screen')
    s.put(evergreens,'Cedar planter')
    s.eye('FootballEntry',*xy(9.861,2.927),east.p(0,7.264,base+1.913),21.6)
    s.eye('FootballField',*xy(-16.375,15.646),east.p(-9.,11.565,base+1.792),19.6)
    return s.finish()
