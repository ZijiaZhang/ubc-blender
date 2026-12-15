"""Additional bike groups, walks and entrance returns at 6245 Agronomy
and 2385 East Mall. All bicycles are built here in metric dimensions."""
from math import cos, pi, sin, tau
from mathutils import Vector

from EastEngineering_Facades import Exterior, Face
from EastEngineering_Dempster import Approach
from EastEngineering_Streetside import Streetside


MODULE = 'ScienceEdge'
VIEWS = ('DempsterNorth','PaperApproach')
UID = 'VBL10363'
CAST = 'Architecture/concrete_wall_007_base.jpg'
SCANS = {
    'DMSC | Walk': (CAST,[1.183,1.167,1.125]),
    'DMSC | Sill': (CAST,[1.492,1.442,1.341]),
    'DMSC | Joint': (CAST,[.701,.687,.651]),
    'DMSC | Tyre mark': (CAST,[.627,.614,.584]),
    'DMSC | Aged bricks': (CAST,[1.057,.614,.477]),
}


def cycle(e,x,y,angle,colour,step_through=False):
    f = Face(x,y,angle)
    g = e.form('Bicycle frames, cranks and wheels')
    def h(u):
        return e.ground(*f.point(u,0.,0.).xy)+.027
    lo,hi = h(-.532),h(.532)
    def pt(u,d,z):
        return f.point(u,d+.047*z,z+lo+(hi-lo)*(u+.532)/1.064)
    def rod(a,b,r,mat,sides=7):
        g.stem(pt(*a),pt(*b),r,r,mat,sides)
    def wheel(u,r,d,w,mat,n=26):
        p = (u+r,d,.342)
        for j in range(1,n+1):
            q = (u+r*cos(tau*j/n),d,.342+r*sin(tau*j/n))
            rod(p,q,w,mat,6)
            p = q
    for u in (-.532,.532):
        wheel(u,.32,0.,.024,e.black,32)
        wheel(u,.296,0.,.009,e.alloy,28)
        wheel(u,.313,.022,.003,e.slate,28)
        rod((u,-.074,.342),(u,.074,.342),.023,e.alloy,10)
        for i in range(20):
            a = tau*i/20
            rod((u,(-1)**i*.035,.342),(u+.293*cos(a),0.,.342+.293*sin(a)),.0026,e.zinc,4)
        # Front and rear mudguards bend over the wheel centres.
        a = (u+.344,0.,.456)
        for j in range(1,14):
            t = .294+j*.197
            b = (u+.364*cos(t),0.,.342+.364*sin(t))
            rod(a,b,.019,e.steel,6)
            a = b
    crank = (-.084,.0,.316)
    seat = (-.223,0.,.836)
    head = (.357,0.,.896)
    neck = (.395,.0,.697)
    for a,b,r in ((seat,crank,.0175),(neck,crank,.024),(seat if not step_through else (-.135,0.,.497),head,.016),
                  (neck,head,.026),(seat,(-.248,0.,.949),.012), (head,(.349,0.,.997),.012)):
        rod(a,b,r,colour if r>.014 else e.alloy)
    for side in (-1,1):
        left = (-.532,side*.061,.342)
        right = (.532,side*.061,.342)
        rod(left,crank,.012,colour)
        rod(left,seat,.01,colour)
        rod(right,neck,.016,colour)
        rod((.349,0.,.996),(.349,.234*side,1.039),.012,e.alloy)
        rod((.349,.234*side,1.039),(.259,.296*side,1.019),.018,e.black)
        pedal = (-.084+side*.124,.089*side,.316+side*.093)
        rod((-.084,.089*side,.316),pedal,.016,e.alloy)
        f.put(g,pedal[0],pedal[1]+.057*side+.017,
              pt(*pedal).z,.079,.12,.023,e.black)
    g.crown(pt(-.252,0.,.968),(.141,.087,.034),e.black,e.rng,1)
    rod((-.084,-.098,.316),(-.084,.098,.316),.023,e.alloy)
    for u,z,r in ((-.532,.342,.046),(-.084,.316,.089)):
        rod((u,.062,z),(u,.074,z),r,e.steel,14)
    for side in (-1,1):
        rod((-.532,.073,.342+side*.042),(-.084,.073,.316+side*.086),.006,e.black)
    if step_through:
        for side in (-1,1):
            rod((-.529,.072*side,.342),(-.716,.083*side,.749),.005,e.steel)
            rod((-.236,.06*side,.733),(-.739,.083*side,.749),.007,e.steel)
        for k in range(7):
            rod((-.344-k*.061,.082,.743),(-.344-k*.061,-.082,.743),.005,e.steel)
        f.put(g,-.737,.044,pt(-.737,0.,.71).z,.031,.087,.052,colour)
    e.box('Parked bicycle',pt(0.,0.,.485),(1.729,.274,.984),f.R)


def build(scene):
    e = Exterior(scene,'Engineering south walk',MODULE,UID,'DMSC',
                 'UBC walk 814 and driveway 119. DMP UBC photography, Pulp and Paper Centre and BPI.',SCANS)
    e.stats['other_uids'] = ['VBL10045']
    paving,sill,joint,soot,clay = e.scans
    a,s = Approach(e),Streetside(e)
    ox = e.paint('Oxide red',(.297,.031,.018),.401,.392)
    smoke = e.paint('Dove grey',(.284,.347,.373),.408,.571)
    dark = e.paint('Garden drain',(.093,.101,.108),.548,.413)
    glass = e.paint('Smoked transom',(.059,.094,.087),.194,.451)
    details = e.form('Cladding and base flashing')
    lights = e.form('Lamp rims and exterior downlights')
    drains = e.form('Maintenance covers')
    # Curb turns of walk 814. The 1.5 m strip east of Dempster has no
    # new furniture. Reinstate the north return beyond the scored wall.
    for x0,x1,y0,y1 in ((26.842,28.516,-792.792,-774.242),
                         (26.806,38.844,-774.144,-772.919),
                         (26.802,28.472,-805.065,-797.321),
                         (47.855,49.303,-804.479,-798.754),
                         (107.931,109.656,-801.832,-791.141),
                         (108.148,110.342,-782.301,-779.661),
                         (110.584,111.921,-789.718,-775.17)):
        e.pavement(x0,x1,y0,y1,paving,1.066)
    for y in (-773.067,-775.021,-788.773,-800.471):
        s.channel((26.953,y),(28.349,y),.111)
    # Ground-side tie holes, laps around the four existing opal globes,
    # returns on the rolled north cap and its rain slots.
    north = Face(47.9783,-774.2227,pi-.00311)
    for j in range(8):
        u = (j+.5)*19.3113/8
        north.put(details,u,.041,95.198,2.39,.115,.106,joint)
        north.put(details,u,.051,100.736,2.394,.194,.081,sill)
        for k in range(5):
            north.put(details,u-1.031+.504*k,.143,100.757,.249,.017,.023,dark)
    for k in range(4):
        u = (2*k+1)*19.3113/8
        z = e.ground(*north.point(u,.231,0.).xy)+2.53
        for d in (.202,.279):
            for i in range(18):
                a0,a1 = tau*i/18,tau*(i+1)/18
                lights.stem(north.point(u+.156*cos(a0),d,z+.163*sin(a0)),
                            north.point(u+.156*cos(a1),d,z+.163*sin(a1)),.007,.007,e.alloy,5)
        north.put(lights,u,.152,z+.181,.361,.224,.029,smoke)
    for x in (28.867,47.697):
        for z in (95.351,98.197,100.708):
            details.box((x,-774.017,z),(.181,.183,.044),smoke)
        details.stem((x,-774.017,95.167),(x,-774.017,101.121),.049,.051,e.alloy,10)
    for x in (28.968,29.792,30.624):
        for y in (-793.419,-796.77):
            lights.stem((x,y,98.716),(x,y,98.781),.119,.119,e.steel,12)
            lights.stem((x,y,98.714),(x,y,98.721),.096,.096,e.opal,12)
    # A third rack group appears at the west end of the south glass,
    # adjacent to the existing directory and the two older rack banks.
    a.hoops(Face(27.759,-811.59,0.),0.,0.,3,.697)
    cycle(e,27.907,-811.519,pi/2,smoke)
    cycle(e,28.609,-811.297,-pi/2,e.steel,True)
    for x,y in ((36.39,-813.407),(27.476,-813.42)):
        z = e.ground(x,y)
        for r,h,m in ((.354,.032,dark),(.319,.037,soot),(.293,.041,dark)):
            drains.stem((x,y,z-.025),(x,y,z+h),r,r,m,24)
        for i in range(-4,5):
            w = (.28**2-(i*.056)**2)**.5
            drains.box((x,y+i*.056,z+.044),(w*2,.013,.012),s.pewter)

    # Pulp and Paper. Place the opposite bike bank on the northern
    # margin of the paved recess so the central two-leaf doors stay clear.
    a.hoops(Face(106.326,-783.768,0.),0.,0.,4,.687)
    cycle(e,106.888,-783.862,-pi/2,ox,True)
    f = Face(102.2967,-787.8103,pi/2)
    z = 96.138
    for side in (-1,1):
        f.put(details,.143*side,.291,z+1.132,.039,.104,.517,e.alloy)
        f.put(details,1.148*side,.228,z+2.222,.052,.118,.188,ox)
    f.put(details,-1.311,.237,z+1.222,.141,.134,.224,smoke)
    f.put(details,-1.311,.317,z+1.222,.094,.044,.139,e.black)
    for x in (103.403,105.531):
        for y in (-790.152,-788.443,-786.856):
            lights.stem((x,y,100.123),(x,y,100.224),.098,.098,e.steel,12)
            lights.stem((x,y,100.119),(x,y,100.131),.077,.077,e.opal,12)
    # Thin masonry border below the rhododendrons and sill of the
    # low wing. A continuous strip is split into brick-sized units.
    for k in range(33):
        y = -798.205+k*.206
        x = 107.598
        z = e.ground(x,y)
        s.small.box((x,y,z+.089),(.157,.196,.199),clay if k%5 else joint)
        s.small.box((x,y,z+.196),(.188,.203,.046),sill)
    a.bed(Face(107.158,-798.301,pi/2),.139,6.758,.147)
    s.channel((103.431,-788.976),(103.431,-786.718),.098)
    # Preserve the first pass's addresses. Two observed circular door
    # notices get a pale trim and dark rim around the individual panes.
    for sign in (-1,1):
        for k in range(21):
            u,v = tau*k/21,tau*(k+1)/21
            details.stem(f.point(sign*.549+.343*cos(u),.273,96.91+.343*sin(u)),
                         f.point(sign*.549+.343*cos(v),.273,96.91+.343*sin(v)),.009,.009,ox,6)
    e.stats['additional_rack_spaces'] = a.count
    e.stats['parked_bikes'] = 3
    return e.finish((
        (VIEWS[0],33.217,-767.129,(39.517,-774.185,99.626),21.363),
        (VIEWS[1],111.355,-787.669,(104.137,-787.669,98.428),21.719)))
