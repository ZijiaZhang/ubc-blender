"""FERIC, 2601 East Mall. The south entrance sits between splayed stair
wings and an inset, lower canopy. All transforms are in Garden metres.
"""
from math import atan2, cos, sin, pi, hypot
from mathutils import Vector, Matrix
from Maquette import Form
from Mall_Earth import SCANS as ESB_SCANS
from ScienceStudies_Biomedical import Exterior
from ScienceStudies_Ocean import Face

UID='VBL10020'
MODULE='FericMall'
VIEWS=('FericFront','FericLane')
TINTS={'Cement':(1.362,1.344,1.302),'Light curb':(1.614,1.608,1.514),
       'Rain wash':(.816,.814,.748),'Rough face':(1.264,1.185,1.068)}
SCANS={**ESB_SCANS,**{'FERC | '+k:('Architecture/concrete_wall_007_base.jpg',list(v))
                     for k,v in TINTS.items()}}
RING=((86.264,-1231.815),(86.266,-1227.202),(72.256,-1227.196),(72.252,-1237.026),
      (70.544,-1238.459),(70.543,-1241.413),(65.622,-1241.411),(65.608,-1275.261),
      (70.960,-1275.263),(70.959,-1278.007),(72.757,-1279.676),(74.366,-1277.871),
      (74.367,-1275.224),(78.047,-1275.226),(78.050,-1269.355),(84.246,-1269.358),
      (84.244,-1275.028),(87.478,-1275.029),(87.476,-1277.854),(89.211,-1279.762),
      (91.204,-1277.468),(91.205,-1275.087),(96.275,-1275.088),(96.290,-1241.251),
      (91.202,-1241.249),(91.204,-1238.598),(89.293,-1236.776),(87.658,-1238.627),
      (87.372,-1238.627),(87.375,-1231.816))


class Cedar:
    """Exposed structural timber and lapped cladding for the two research sites."""
    def __init__(self,e):
        self.e=e
        self.posts=e.paint('Red cedar',(.293,.072,.039),.635,.021)
        self.char=e.paint('Wet red cedar',(.151,.026,.016),.714,.014)
        self.stain=e.paint('Aged red stain',(.369,.103,.056),.664,.015)
        self.siding=e.paint('Silver grey boards',(.463,.471,.454),.726,.021)
        self.paint=e.paint('Edge finish',(.612,.609,.571),.427,.148)
        self.blind=e.paint('Inner frame',(.142,.087,.066),.336,.566)
        self.shadow=e.use('IBLC | Shadow')
        self.alu=e.use('Garden | Aluminium')
        self.glass=[e.use('Street | Reflected daylight '+str(i)) for i in range(5)]

    def boards(self,f,w,u,d,b,lo,hi,red=False):
        n=max(1,round((hi-lo)/.168))
        dz=(hi-lo)/n
        for j in range(n):
            k=self.e.rng.choices([self.posts,self.stain,self.char],[14,3,1])[0] if red else self.siding
            r=w.R@Matrix.Rotation(.084,3,'Y')
            f.box(w.pt(u,d,lo+(j+.5)*dz),(.053,b,dz-.009),k,r)

    def post(self,f,w,u,d,z,h,width,depth):
        w.box(f,u,d,z+(.5*h),width,depth,h,self.posts)
        for sign in (-1,1):
            w.box(f,u+sign*(width/2-.021),d+depth/2,z+h*.5,.036,.037,h-.019,self.stain)
        w.box(f,u,d+depth/2,z+.5*h,.008,.013,h-.025,self.char)
        for dz in (.218,h-.197):
            w.box(f,u,d+depth/2,z+dz,.049,.035,.049,self.blind)

    def window(self,f,w,u,d,z,b,h,n=2):
        w.box(f,u,d,z,b,.149,h,self.char)
        for j in range(n):
            x=u+(j-(n-1)*.5)*b/n
            w.box(f,x,d+.097,z,b/n-.079,.063,h-.122,self.e.rng.choice(self.glass))
            self.e.stats['windows']+=1
            if j:
                w.box(f,x-b/(2*n),d+.136,z,.053,.073,h-.043,self.posts)
        w.box(f,u,d+.157,z-h/2,b+.069,.218,.056,self.alu)
        w.box(f,u,d+.123,z+h/2,b+.116,.179,.074,self.stain)


def build(scene):
    e=Exterior(scene,'FERC',UID,'234 | East Mall · Forest Operations',MODULE)
    e.col['sources']='UBC Vancouver buildings, facilities and archives, East Mall panoramas and NRCan DSM'
    p,high=e.survey(RING)
    cast,pale,drip,plinth=[e.scan(k,v) for k,v in TINTS.items()]
    broom=e.use('Earth | Broom finish',3.33)
    zinc,alu,slate=[e.use('Garden | '+k) for k in ('Pewter','Aluminium','Slate')]
    white=e.use('IBLC | Porcelain')
    opal=e.use('Barber | Opal')
    gap=e.use('IBLC | Shadow')
    c=Cedar(e)
    roof=e.paint('Roof membrane',(.53,.548,.541),.687,.027)
    grey=e.paint('Gravel',(.142,.157,.158),.746,.044)
    navy=e.paint('Lettering',(.027,.039,.062),.518,.193)
    bronze=e.paint('Anodized bronze',(.086,.049,.036),.338,.579)
    # Four stepped roof plates within the low perimeter. The rear annex
    # is lower again and has a distinct darker roof on the aerial.
    main=p[3:28]+[(87.372,-1238.627),(87.374,-1241.259),(72.25,-1241.332)]
    ground=main[:12]+[(78.358,-1269.356),(78.357,-1268.639),
                      (81.457,-1268.637),(81.459,-1269.356)]+main[12:]
    body,attic,trim=Form(),Form(),Form()
    e.body(body,ground,90.671,95.456,plinth,roof,cast)
    e.body(body,main,95.438,99.986,c.char,roof,cast)
    annex=p[28:]+p[:4]+[(72.25,-1241.319),(87.377,-1241.277)]
    e.body(body,annex,90.648,96.519,cast,grey,plinth)
    e.asset('Main block and lower north annex',body,solid=True)
    for a,b,y0,y1,z in [(67.531,94.331,-1273.836,-1242.887,100.623),
                         (69.411,91.604,-1271.812,-1244.338,101.413),
                         (72.183,87.771,-1268.653,-1246.688,102.169),
                         (74.281,79.417,-1267.184,-1246.801,102.951)]:
        pts=[(a,y0),(b,y0),(b,y1),(a,y1)]
        e.body(attic,pts,99.963,z,c.posts,roof,c.char)
        for u,v in zip(pts,pts[1:]+pts[:1]):
            w=Face(u,v)
            w.box(attic,w.length/2,0,z,w.length+.067,.141,.102,alu)
    for i,j in [(8,12),(17,21),(24,27),(3,5)]:
        pts=p[i:j+1]
        if i==3:
            pts=[(74.177,-1241.23),(74.17,-1238.444)]+pts
        if i==24:
            pts=[(91.202,-1241.249)]+p[25:28]+[(87.654,-1241.242)]
        e.body(attic,pts,99.928,101.083,c.posts,roof,c.char)
    attic.box((76.483,-1251.748,(102.896+high)/2),(2.548,3.481,max(.161,high-102.896)),zinc)
    for a,b in zip(main,main[1:]+main[:1]):
        w=Face(a,b)
        w.box(attic,w.length/2,.038,99.956,w.length+.042,.354,.193,c.posts)
        w.box(attic,w.length/2,.031,100.078,w.length+.067,.388,.065,alu)
    e.asset('Stepped flat roofs and angled stair caps',attic)
    # Continuous colour changes and the split post give the projecting
    # timber a different profile from the infill between supports.
    for i,label in [(6,'West'),(22,'East')]:
        w=Face(p[i],p[i+1])
        f=Form()
        step=w.length/8
        for j in range(8):
            u=step*(j+.5)
            b=step-.278
            c.boards(f,w,u,.066,b,92.703,93.774)
            c.boards(f,w,u,.062,b,93.774,95.366)
            c.boards(f,w,u,.091,b,95.386,96.971,True)
            c.boards(f,w,u,.079,b,96.971,99.896)
            c.window(f,w,u,.137,94.514,b*.596,1.127,2)
            c.window(f,w,u,.138,98.019,b-.186,1.881,3)
            c.post(f,w,j*step,.264,92.318,7.823,.266,.633)
            w.box(f,u,.301,96.803,b,.497,.114,c.char)
            w.box(f,u,.183,92.496,b,.442,.343,drip)
            if j in (0,7):
                c.post(f,w,u,.398,92.469,7.662,.423,.847)
        c.post(f,w,w.length,.244,92.381,7.717,.276,.593)
        e.asset(label+' timber frame, shingles and grouped windows',f)
    for i in (3,4,8,9,10,11,17,18,19,20,24,25,26):
        w=Face(p[i],p[i+1])
        c.boards(trim,w,w.length/2,.083,w.length,92.416,95.097,True)
        c.post(trim,w,.013,.116,92.52,8.657,.169,.286)
        for k in range(9):
            c.window(trim,w,w.length*.5,.104,95.426+k*.589,w.length-.109,.557,1)
        c.boards(trim,w,w.length/2,.098,w.length,100.511,100.992,True)
    e.asset('Recessed and angled stair glazing',trim)
    side=Form()
    for i in (5,7,12,16,21,23):
        w=Face(p[i],p[i+1])
        c.boards(side,w,w.length/2,.054,w.length,92.678,99.817)
        c.window(side,w,w.length/2,.162,94.398,w.length*.631,1.137,2)
        c.window(side,w,w.length/2,.182,98.063,w.length*.777,1.791,3)
        c.boards(side,w,w.length/2,.231,w.length,95.293,96.728,True)
    for i in (0,1,2,28):
        w=Face(p[i],p[(i+1)%30])
        c.boards(side,w,w.length/2,.053,w.length,92.575,96.36)
        n=max(1,round(w.length/3.151))
        for j in range(n):
            c.post(side,w,w.length*j/n,.171,92.371,4.156,.219,.284)
            c.window(side,w,w.length*(j+.5)/n,.119,94.689,w.length*.688/n,1.113,2)
    e.asset('South returns and north annex',side)

    entry,piers,hard,racks=Form(),Form(),Form(),Form()
    w=Face(p[14],p[15])
    c.boards(entry,w,w.length/2,.116,w.length,95.633,99.835,True)
    c.window(entry,w,w.length/2,.216,98.486,4.991,1.891,5)
    for i in (13,15):
        edge=Face(p[i],p[i+1])
        c.boards(entry,edge,edge.length/2,.015,edge.length,92.627,99.812,True)
        for t in (.169,.82):
            c.post(piers,edge,t*edge.length,.128,92.337,7.743,.297,.392)
    for t in (.428,w.length-.428):
        for d in (4.971,5.512):
            c.post(piers,w,t,d,92.359,7.893,.358,.362)
            w.box(piers,t,d,92.534,.417,.431,.388,pale)
            w.box(piers,t,d,96.742,.451,.433,.274,c.char)
        w.box(piers,t,2.942,99.854,.388,5.881,.371,c.posts)
    w.box(piers,w.length/2,5.525,99.853,w.length+.126,.413,.383,c.posts)
    w.box(piers,w.length/2,2.846,96.259,w.length+.443,6.087,.341,c.stain)
    w.box(piers,w.length/2,2.866,96.475,w.length+.516,6.174,.106,zinc)
    for j in range(19):
        w.box(piers,w.length*(j+.5)/19,2.866,96.047,.128,5.991,.184,c.posts)
    for j in range(3):
        w.box(piers,w.length*(j+1)/4,3.081,95.923,.271,.261,.109,opal)
    e.asset('Canopy and paired glulam columns',piers,solid=True)
    door_x,door_y=79.913,-1268.507
    z=e.ground(door_x,door_y)+.029
    entry.box((80.489,-1268.626,z+1.566),(2.891,.232,3.136),gap)
    for j in (0,1):
        x=door_x+j*1.092
        entry.box((x,-1268.739,z+1.163),(1.062,.091,2.317),c.posts)
        entry.box((x,-1268.817,z+1.216),(.943,.061,2.033),c.glass[j])
        entry.box((x,-1268.853,z+1.032),(.996,.053,.09),bronze)
        entry.box((x+.403*(1-2*j),-1268.913,z+1.123),(.037,.083,.627),alu)
        entry.box((x,-1268.801,z+2.729),(1.043,.089,.639),c.glass[2])
    entry.box((80.461,-1268.944,z+.034),(2.397,.496,.051),zinc)
    entry.box((83.176,-1269.475,94.764),(1.418,.084,.597),pale)
    e.text('2601',83.167,-1269.541,94.776,.872,navy,-pi/2)
    e.stats['doors'][481]=[door_x,door_y,round(z,3),2]
    e.asset('Inset pair and stair returns',entry)
    # Sand-coloured unit pavers with a grey inlay and half bond.
    tones=[e.paint('Paver '+str(j),v,.736,.012) for j,v in enumerate([
        (.361,.271,.183),(.326,.241,.162),(.422,.333,.241),(.332,.286,.216)])]
    for j in range(89):
        y=-1283.683+.166*j
        a,b=(74.849,87.221) if y<-1275.326 else (78.147,84.144)
        if y>-1269.346:
            a,b=78.382,81.437
        x=a-.169*(j%2)
        while x<b-.027:
            left,right=max(a,x)+.005,min(x+.338,b)-.005
            if right-left>.013:
                tone=plinth if j in (5,6,44,45) else e.rng.choice(tones)
                e.paving(hard,left,right,y,y+.167,1,1,[tone],offset=.023)
            x+=.338
    for x in (76.622,80.964,85.316):
        y=-1281.296
        z=e.ground(x,y)
        racks.stem((x,y,z-.033),(x,y,z+.728),.143,.137,plinth,16)
        racks.stem((x,y,z+.725),(x,y,z+.767),.142,.143,zinc,16)
        e.collider('Bollard',(x,y,z+.38),(.288,.288,.787))
    for i in range(4):
        x=75.683
        y=-1276.379-i*1.049
        z=e.ground(x,y)
        q=[(x-.371,y,z)]+[(x-.371*cos(k*pi/15),y,z+.447+.372*sin(k*pi/15)) for k in range(16)]
        q.append((x+.371,y,z))
        for a,b in zip(q,q[1:]):
            racks.stem(a,b,.029,.029,bronze,12)
        e.collider('Bike hoop',(x,y,z+.427),(.783,.078,.858))
    e.asset('Staggered forecourt paving',hard)
    e.asset('Hoops and cast posts',racks)
    shrub=Form()
    greens=[e.paint('Hedge '+str(i),v,.717,.034) for i,v in enumerate(
            [(.012,.041,.014),(.032,.067,.018),(.053,.121,.036),(.101,.157,.041)])]
    for j in range(31):
        x=85.787+e.rng.uniform(-.659,.654)
        y=-1275.381-j*.093
        z=e.ground(x,y)
        shrub.crown((x,y,z+.351),(.481,.458,.532),e.rng.choice(greens[:2]),e.rng,1)
        for k in range(14):
            a=e.rng.random()*2*pi
            r=e.rng.uniform(.192,.487)
            shrub.crown((x+r*cos(a),y+r*sin(a),z+.861-r*r),
                        (.157,.137,.131),e.rng.choice(greens),e.rng,0)
    e.asset('South clipped hedges',shrub)
    return e.finish([('FericFront',80.178,-1286.729,(80.308,-1272.738,96.154),18.812),
                     ('FericLane',102.153,-1266.216,(94.617,-1255.352,96.407),18.539)],
                    highest_m=round(high,4),annex_m=96.519)
